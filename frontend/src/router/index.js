import { createRouter, createWebHistory } from 'vue-router';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import ChangePasswordView from '../views/ChangePasswordView.vue';
import TacticsView from '../views/TacticsView.vue';
import LineupBuilderView from '../views/LineupBuilderView.vue';
import LineupViewerView from '../views/LineupViewerView.vue';

const routes = [
  { path: '/', redirect: '/tactics' },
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

router.beforeEach(async (to) => {
  let authenticated = false;
  try {
    const res = await fetch('/api/v1/auth/me', { credentials: 'include' });
    authenticated = res.ok;
  } catch {
    authenticated = false;
  }

  if (to.meta.requiresAuth && !authenticated) {
    const forceRegister = localStorage.getItem('elpizarron_force_register') === '1';
    return forceRegister ? '/register' : '/login';
  }
  if (to.meta.guestOnly && authenticated) {
    return '/tactics';
  }
  return true;
});

export default router;
