import { createRouter, createWebHistory } from 'vue-router';
import LoginView from '../views/LoginView.vue';
import RegisterView from '../views/RegisterView.vue';
import ChangePasswordView from '../views/ChangePasswordView.vue';
import TacticsView from '../views/TacticsView.vue';

const routes = [
  { path: '/', redirect: '/tactics' },
  { path: '/login', component: LoginView },
  { path: '/register', component: RegisterView },
  { path: '/change-password', component: ChangePasswordView, meta: { requiresAuth: true } },
  { path: '/tactics', component: TacticsView, meta: { requiresAuth: true } },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach(async (to) => {
  if (!to.meta.requiresAuth) {
    return true;
  }
  try {
    const res = await fetch('/api/v1/auth/me', { credentials: 'include' });
    if (!res.ok) {
      return '/login';
    }
    return true;
  } catch {
    return '/login';
  }
});

export default router;
