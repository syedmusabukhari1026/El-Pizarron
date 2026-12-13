const TAB_AUTH_KEY = 'elpizarron_active_tab_auth';
/* global __SERVER_BOOT_ID__ */
const CURRENT_BOOT_ID = typeof __SERVER_BOOT_ID__ !== 'undefined' ? __SERVER_BOOT_ID__ : 'prod';

export function markTabAuthenticated() {
  sessionStorage.setItem(TAB_AUTH_KEY, CURRENT_BOOT_ID);
}

export function clearTabAuthenticated() {
  sessionStorage.removeItem(TAB_AUTH_KEY);
}

export function isTabAuthenticated() {
  return sessionStorage.getItem(TAB_AUTH_KEY) === CURRENT_BOOT_ID;
}
