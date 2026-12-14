// Shared kiosk: expire member details after inactivity, even across reloads.
export const IDLE_LIMIT_MS = 3 * 60 * 1000
export const SESSION_LIMIT_MS = 15 * 60 * 1000
const KEY = 'member_checkin'

export function saveMemberSession(member) {
  const now = Date.now()
  sessionStorage.setItem(KEY, JSON.stringify({ ...member, started_at: now, last_activity_at: now }))
}

export function clearMemberSession() {
  sessionStorage.removeItem(KEY)
}

export function getMemberSession() {
  let member
  try { member = JSON.parse(sessionStorage.getItem(KEY) || 'null') } catch { member = null }
  const now = Date.now()
  if (!member || !Number.isFinite(member.started_at) || !Number.isFinite(member.last_activity_at)
      || now - member.started_at >= SESSION_LIMIT_MS || now - member.last_activity_at >= IDLE_LIMIT_MS) {
    clearMemberSession()
    return null
  }
  return member
}

export function touchMemberSession() {
  const member = getMemberSession()
  if (!member) return false
  const now = Date.now()
  if (now - member.last_activity_at > 2000) {
    member.last_activity_at = now
    sessionStorage.setItem(KEY, JSON.stringify(member))
  }
  return true
}
