/** Stockage local des jetons JWT (SimpleJWT). */

const ACCESS = 'orientia_access'
const REFRESH = 'orientia_refresh'

export function setTokens(access, refresh) {
  if (access) localStorage.setItem(ACCESS, access)
  if (refresh) localStorage.setItem(REFRESH, refresh)
}

export function clearTokens() {
  localStorage.removeItem(ACCESS)
  localStorage.removeItem(REFRESH)
}

export function getAccessToken() {
  return localStorage.getItem(ACCESS)
}

export function getRefreshToken() {
  return localStorage.getItem(REFRESH)
}

export function isAuthenticated() {
  return Boolean(getAccessToken())
}
