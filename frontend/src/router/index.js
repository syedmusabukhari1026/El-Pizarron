import { createRouter, createWebHistory } from 'vue-router';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import ChangePasswordView from '../views/ChangePasswordView.vue';
import TacticsView from '../views/TacticsView.vue';
import LineupBuilderView from '../views/LineupBuilderView.vue';
import LineupViewerView from '../views/LineupViewerView.vue';
import { isTabAuthenticated, clearTabAuthenticated } from '../stores/tabSession';

const routes = [
  { path: '/', name: 'EntryGate', component: LoginView, meta: { entryRoot: true } },
  { path: '/login', component: LoginView, meta: { guestOnly: true } },
  { path: '/register', component: RegisterView, meta: { guestOnly: true } },
  { path: '/change-password', component: ChangePasswordView, meta: { requiresAuth: true } },
  { path: '/tactics', component: TacticsView, meta: { requiresAuth: true } },
  { path: '/lineup-builder', component: LineupBuilderView, meta: { requiresAuth: true } },
  { path: '/lineup/:id', component: LineupViewerView, meta: { requiresAuth: true } },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

async function clearServerCookieQuietly() {
  try {
    await fetch('/api/v1/auth/logout', { method: 'POST', credentials: 'include' });
  } catch {
    // ignore network errors while clearing stale cookies
  }
}

router.beforeEach(async (to) => {
  const forceRegister = localStorage.getItem('elpizarron_force_register') === '1';

  // Opening the root link (e.g. http://localhost:5173/ copied from terminal)
  // always resets any leftover session and opens Login (or Register if account was deleted).
  if (to.meta.entryRoot) {
    clearTabAuthenticated();
    await clearServerCookieQuietly();
    return forceRegister ? '/register' : '/login';
  }

  const tabHasAuth = isTabAuthenticated();
  let authenticated = false;

  if (tabHasAuth) {
    try {
      const res = await fetch('/api/v1/auth/me', { credentials: 'include' });
      authenticated = res.ok;
      if (!authenticated) {
        clearTabAuthenticated();
      }
    } catch {
      authenticated = false;
      clearTabAuthenticated();
    }
  } else {
    await clearServerCookieQuietly();
  }

  if (to.meta.requiresAuth && !authenticated) {
    return forceRegister ? '/register' : '/login';
  }
  if (to.meta.guestOnly && authenticated) {
    return '/tactics';
  }
  return true;
});

export default router;
