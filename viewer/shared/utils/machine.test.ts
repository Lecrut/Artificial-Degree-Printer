import { describe, expect, it } from 'bun:test'
import { gatewayUrl, machinePhase } from './machine'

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
