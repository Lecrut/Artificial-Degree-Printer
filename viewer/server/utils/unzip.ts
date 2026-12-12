import { inflateRawSync } from 'node:zlib'

// Reading the zip the author drops back (stored, or deflated when they packed it again); no dependency.

/** The TeX of a zip: its `thesis.tex`, or its only `.tex` (as `adk/orchestration/run/author_import.py::read_import`). */
export function texOfZip(zip: Buffer): string | null {
  let end = zip.length - 22
  while (end >= 0 && zip.readUInt32LE(end) !== 0x06054B50) end--
  if (end < 0) return null
  const texs: { name: string, method: number, size: number, offset: number }[] = []
  for (let i = 0, at = zip.readUInt32LE(end + 16); i < zip.readUInt16LE(end + 10); i++) {
    if (zip.readUInt32LE(at) !== 0x02014B50) return null
    const nameLength = zip.readUInt16LE(at + 28)
    const name = zip.toString('utf-8', at + 46, at + 46 + nameLength)
    if (name.toLowerCase().endsWith('.tex')) texs.push({ name, method: zip.readUInt16LE(at + 10), size: zip.readUInt32LE(at + 20), offset: zip.readUInt32LE(at + 42) })
    at += 46 + nameLength + zip.readUInt16LE(at + 30) + zip.readUInt16LE(at + 32)
  }
  const entry = texs.find(e => e.name.split('/').pop() === 'thesis.tex') ?? (texs.length === 1 ? texs[0] : undefined)
  if (!entry) return null
  const start = entry.offset + 30 + zip.readUInt16LE(entry.offset + 26) + zip.readUInt16LE(entry.offset + 28)
  const data = zip.subarray(start, start + entry.size)
  return (entry.method === 8 ? inflateRawSync(data) : data).toString('utf-8')
}
