import { describe, expect, it } from 'bun:test'
import { defaultSaveMessage, gatewayFailing, gatewayUrl, machinePhase, saveMessage } from './machine'

describe('machinePhase', () => {
  it('tells off, starting, ready and stopping apart', () => {
    expect(machinePhase(null)).toBe('unknown')
    expect(machinePhase({ status: 'TERMINATED', ready: false })).toBe('off')
    expect(machinePhase({ status: 'STAGING', ready: false })).toBe('starting')
    expect(machinePhase({ status: 'RUNNING', ready: false })).toBe('starting')
    expect(machinePhase({ status: 'RUNNING', ready: true })).toBe('ready')
    expect(machinePhase({ status: 'STOPPING', ready: false })).toBe('stopping')
  })
})

describe('gatewayUrl', () => {
  it('joins the base and the path, and adds the token for a stream', () => {
    expect(gatewayUrl('https://gw.run.app/', '/api/live/stream')).toBe('https://gw.run.app/api/live/stream')
    expect(gatewayUrl('https://gw.run.app', '/api/live/stream', 'a b')).toBe('https://gw.run.app/api/live/stream?token=a%20b')
    expect(gatewayUrl('https://gw.run.app', '/api/x?y=1', 't')).toBe('https://gw.run.app/api/x?y=1&token=t')
  })
})

describe('the commit name of „Zapisz wyniki”', () => {
  it('suggests the date like the results committed by hand', () => {
    expect(defaultSaveMessage(new Date(2026, 11, 7))).toBe('benchmarks 07.12')
  })

  it('takes one trimmed line and refuses an empty or too long one', () => {
    expect(saveMessage('  benchmarks 17.12\n po poprawkach ')).toBe('benchmarks 17.12 po poprawkach')
    expect(saveMessage('   ')).toBeNull()
    expect(saveMessage(42)).toBeNull()
    expect(saveMessage('x'.repeat(201))).toBeNull()
  })
})

describe('gatewayFailing', () => {
  it('flags overload, server errors and no answer, not a machine that is off', () => {
    expect(gatewayFailing(null)).toBe(true)
    expect(gatewayFailing(429)).toBe(true)
    expect(gatewayFailing(502)).toBe(true)
    expect(gatewayFailing(503)).toBe(false)
    expect(gatewayFailing(200)).toBe(false)
    expect(gatewayFailing(401)).toBe(false)
  })
})
