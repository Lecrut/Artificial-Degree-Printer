import { describe, expect, it } from 'bun:test'
import { isEmail, isPublicPath, longEnough, resetCode, returnPath } from './authForm'

describe('isEmail', () => {
  it('takes an address and refuses anything else', () => {
    expect(isEmail('ala@uczelnia.pl')).toBe(true)
    expect(isEmail('  ala@uczelnia.pl ')).toBe(true)
    expect(isEmail('ala')).toBe(false)
    expect(isEmail('ala@uczelnia')).toBe(false)
    expect(isEmail('a la@uczelnia.pl')).toBe(false)
    expect(isEmail('')).toBe(false)
  })
})

describe('resetCode', () => {
  it('reads the code of a password reset link only', () => {
    expect(resetCode({ mode: 'resetPassword', oobCode: 'abc' })).toBe('abc')
    expect(resetCode({ mode: 'verifyEmail', oobCode: 'abc' })).toBeNull()
    expect(resetCode({ mode: 'resetPassword' })).toBeNull()
    expect(resetCode({ mode: 'resetPassword', oobCode: ['a', 'b'] })).toBeNull()
  })
})

describe('returnPath', () => {
  it('stays inside the site', () => {
    expect(returnPath('/live?console=1')).toBe('/live?console=1')
    expect(returnPath('//evil.example')).toBe('/')
    expect(returnPath('https://evil.example')).toBe('/')
    expect(returnPath(undefined)).toBe('/')
  })

  it('never leads back to a login page (Firebase Hosting serves /auth/login/ with the slash)', () => {
    expect(returnPath('/auth/login/')).toBe('/')
    expect(returnPath('/auth/login?to=/live')).toBe('/')
    expect(returnPath('/live/')).toBe('/live/')
  })

  it('a password needs 12 characters', () => {
    expect(longEnough('12345678901')).toBe(false)
    expect(longEnough('123456789012')).toBe(true)
  })
})

describe('isPublicPath', () => {
  it('knows a login page with or without the trailing slash', () => {
    expect(isPublicPath('/auth/login')).toBe(true)
    expect(isPublicPath('/auth/login/')).toBe(true)
    expect(isPublicPath('/auth/action/')).toBe(true)
    expect(isPublicPath('/')).toBe(false)
    expect(isPublicPath('/live/')).toBe(false)
  })
})
