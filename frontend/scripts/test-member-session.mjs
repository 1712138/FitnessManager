import assert from 'node:assert/strict'
import test from 'node:test'
import { clearMemberSession, getMemberSession, saveMemberSession,
  touchMemberSession, IDLE_LIMIT_MS, SESSION_LIMIT_MS } from '../src/memberSession.js'

const entries = new Map()
globalThis.sessionStorage = {
  getItem: key => entries.get(key) ?? null,
  setItem: (key, value) => entries.set(key, value),
  removeItem: key => entries.delete(key)
}

function withClock(callback) {
  const realNow = Date.now
  let now = 1_000_000
  Date.now = () => now
  try { callback(advance => { now += advance }) }
  finally { Date.now = realNow; clearMemberSession() }
}

test('an idle kiosk removes the prior member and rejects reload access', () => {
  withClock(advance => {
    saveMemberSession({ name: 'Demo Member' })
    advance(IDLE_LIMIT_MS)
    assert.equal(getMemberSession(), null)
    assert.equal(sessionStorage.getItem('member_checkin'), null)
  })
})

test('activity extends idle time but never extends the absolute session limit', () => {
  withClock(advance => {
    saveMemberSession({ name: 'Demo Member' })
    for (let i = 0; i < SESSION_LIMIT_MS / 60_000; i++) {
      advance(60_000)
      if (i < SESSION_LIMIT_MS / 60_000 - 1) assert.equal(touchMemberSession(), true)
    }
    assert.equal(getMemberSession(), null)
  })
})
