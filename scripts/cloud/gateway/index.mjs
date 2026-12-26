// ADK gateway (Cloud Run, viewer/ARCHITECTURE.md §13a): the deployed viewer's only door to the VM. It checks the
// Firebase login, starts and stops the VM, and passes /api/* to the viewer server on the VM's internal address.
import { createServer } from 'node:http'
import { Readable } from 'node:stream'
import { createRemoteJWKSet, jwtVerify } from 'jose'

const { FIREBASE_PROJECT, VM_NAME = 'adk', VM_ZONE = 'europe-central2-a', PORT = '8080' } = process.env
if (!FIREBASE_PROJECT) throw new Error('FIREBASE_PROJECT is not set')
const ORIGINS = (process.env.ORIGINS ?? `https://${FIREBASE_PROJECT}.web.app https://${FIREBASE_PROJECT}.firebaseapp.com`).split(' ')
const VM_PORT = 3100
const ADDRESS_TTL_MS = 10_000
const JWKS = createRemoteJWKSet(new URL('https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com'))
const META = 'http://metadata.google.internal/computeMetadata/v1'
const PASSED_HEADERS = ['content-type', 'accept', 'last-event-id']

async function metadata(path) {
  const r = await fetch(META + path, { headers: { 'Metadata-Flavor': 'Google' } })
  if (!r.ok) throw new Error(`metadata ${path}: ${r.status}`)
  return r.text()
}

/** The VM resource (`suffix` '' = read it, '/start', '/stop'), with the gateway's own service account. */
async function compute(suffix = '', method = 'GET') {
  const project = await metadata('/project/project-id')
  const { access_token: token } = JSON.parse(await metadata('/instance/service-accounts/default/token'))
  const url = `https://compute.googleapis.com/compute/v1/projects/${project}/zones/${VM_ZONE}/instances/${VM_NAME}${suffix}`
  const r = await fetch(url, { method, headers: { Authorization: `Bearer ${token}` } })
  if (!r.ok) throw new Error(`compute ${method} ${suffix || '/'}: ${r.status} ${await r.text()}`)
  return r.json()
}

async function signedIn(req, url) {
  const header = req.headers.authorization ?? ''
  const token = header.startsWith('Bearer ') ? header.slice(7) : url.searchParams.get('token')
  if (!token) return false
  try {
    await jwtVerify(token, JWKS, { issuer: `https://securetoken.google.com/${FIREBASE_PROJECT}`, audience: FIREBASE_PROJECT })
    return true
  }
  catch {
    return false
  }
}

let address = { ip: null, at: 0 }
async function vmAddress() {
  if (Date.now() - address.at < ADDRESS_TTL_MS) return address.ip
  const vm = await compute()
  address = { ip: vm.status === 'RUNNING' ? vm.networkInterfaces[0].networkIP : null, at: Date.now() }
  return address.ip
}

/** `status` as Compute Engine says (RUNNING, TERMINATED, STAGING, STOPPING…); `ready` = the viewer server answers. */
async function vmState() {
  const vm = await compute()
  const ip = vm.status === 'RUNNING' ? vm.networkInterfaces[0].networkIP : null
  address = { ip, at: Date.now() }
  const ready = ip ? await fetch(`http://${ip}:${VM_PORT}/api/launch`, { signal: AbortSignal.timeout(2000) }).then(r => r.ok, () => false) : false
  return { status: vm.status, ready }
}

function send(res, status, body) {
  res.writeHead(status, { 'content-type': 'application/json' }).end(JSON.stringify(body))
}

async function proxy(req, res, url) {
  const ip = await vmAddress()
  if (!ip) return send(res, 503, { statusMessage: 'Maszyna jest wyłączona.' })
  url.searchParams.delete('token')
  const headers = Object.fromEntries(PASSED_HEADERS.filter(h => req.headers[h]).map(h => [h, req.headers[h]]))
  const body = req.method === 'GET' || req.method === 'HEAD' ? undefined : Readable.toWeb(req)
  // a closed tab ends the upstream request too: an event stream would stay open on the VM otherwise
  const abort = new AbortController()
  res.on('close', () => abort.abort())
  const upstream = await fetch(`http://${ip}:${VM_PORT}${url.pathname}${url.search}`, { method: req.method, headers, body, duplex: 'half', signal: abort.signal })
  // fetch has already decoded the body: its length and encoding no longer hold
  const out = Object.fromEntries([...upstream.headers].filter(([k]) => k !== 'content-encoding' && k !== 'content-length'))
  res.writeHead(upstream.status, out)
  if (upstream.body) Readable.fromWeb(upstream.body).pipe(res)
  else res.end()
}

function cors(req, res) {
  const origin = req.headers.origin
  if (origin && ORIGINS.includes(origin)) res.setHeader('Access-Control-Allow-Origin', origin)
  res.setHeader('Vary', 'Origin')
  res.setHeader('Access-Control-Allow-Headers', 'Authorization, Content-Type, Last-Event-ID')
  res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, PATCH, DELETE, OPTIONS')
}

async function route(req, res, url) {
  if (!(await signedIn(req, url))) return send(res, 401, { statusMessage: 'Zaloguj się ponownie.' })
  if (url.pathname === '/vm' && req.method === 'GET') return send(res, 200, await vmState())
  if (url.pathname === '/vm/start' && req.method === 'POST') return send(res, 202, await compute('/start', 'POST'))
  if (url.pathname === '/vm/stop' && req.method === 'POST') return send(res, 202, await compute('/stop', 'POST'))
  if (url.pathname.startsWith('/api/')) return proxy(req, res, url)
  send(res, 404, { statusMessage: 'Nie ma takiego adresu.' })
}

createServer(async (req, res) => {
  cors(req, res)
  if (req.method === 'OPTIONS') return res.writeHead(204).end()
  try {
    await route(req, res, new URL(req.url, 'http://gateway'))
  }
  catch (e) {
    console.error(e)
    if (res.headersSent) res.destroy()
    else send(res, 502, { statusMessage: String(e.message ?? e) })
  }
}).listen(Number(PORT))
