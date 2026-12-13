<template>
  <div class="app-shell">
    <div class="rivalry-stripe"></div>
    <nav class="nav">
      <router-link :to="user ? '/tactics' : '/login'" class="brand brand-link">
        <span class="nav-crest-pair">
          <ClubLogo club="FC Barcelona" :size="30" />
          <span class="nav-vs-dot">VS</span>
          <ClubLogo club="Real Madrid" :size="30" />
        </span>
        <span class="brand-title-wrap">
          <span class="brand-main">EL-PIZARRÓN</span>
          <span class="brand-sub">EL CLÁSICO · BLAUGRANA vs BLANCO</span>
        </span>
      </router-link>
      <div class="nav-links">
        <template v-if="user">
          <span class="user-pill">
            <ClubLogo :club="user.club || 'FC Barcelona'" :size="18" />
            <span>{{ user.username ? `${user.username} (${user.email})` : user.email }}</span>
            <span class="role-tag">{{ user.role }}</span>
          </span>
          <router-link to="/tactics">Tactical Board</router-link>
          <router-link to="/change-password">Password</router-link>
          <button class="logout-btn" @click="handleLogout">Logout</button>
          <button class="delete-account-btn" :disabled="deletingAccount" @click="handleDeleteAccount">
            {{ deletingAccount ? 'Deleting...' : 'Delete Account' }}
          </button>
        </template>
        <template v-else>
          <router-link to="/login">Login</router-link>
          <router-link to="/register">Register</router-link>
        </template>
      </div>
    </nav>
    <main :class="['container', isLoginRoute ? 'container-login' : '']">
      <router-view @auth-changed="loadUser" />
    </main>
    <footer class="footer">
      <div class="footer-inner">
        <ClubLogo club="FC Barcelona" :size="20" />
        <span>El-Pizarrón Matchday Tactical System · FC Barcelona vs Real Madrid Edition</span>
        <ClubLogo club="Real Madrid" :size="20" />
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import ClubLogo from './components/ClubLogo.vue';
import { resetTacticDraft } from './stores/tacticDraft';
import { isTabAuthenticated, clearTabAuthenticated } from './stores/tabSession';

const router = useRouter();
const route = useRoute();
const user = ref(null);
const deletingAccount = ref(false);
const isLoginRoute = computed(() => route.path === '/login');

async function loadUser() {
  if (!isTabAuthenticated()) {
    user.value = null;
    return;
  }
  try {
    const res = await fetch('/api/v1/auth/me', { credentials: 'include' });
    if (res.ok) {
      const body = await res.json();
      user.value = body.data;
      localStorage.removeItem('elpizarron_force_register');
    } else {
      user.value = null;
      clearTabAuthenticated();
    }
  } catch {
    user.value = null;
  }
}

async function handleLogout() {
  clearTabAuthenticated();
  resetTacticDraft();
  await fetch('/api/v1/auth/logout', { method: 'POST', credentials: 'include' });
  user.value = null;
  router.push('/login');
}

async function handleDeleteAccount() {
  const confirmed = window.confirm(
    'Permanently delete your account and all saved tactical plans? Next time you enter El-Pizarrón you will register a brand-new account.'
  );
  if (!confirmed) return;

  deletingAccount.value = true;
  try {
    const res = await fetch('/api/v1/auth/account', {
      method: 'DELETE',
      credentials: 'include',
    });
    if (res.ok) {
      clearTabAuthenticated();
      user.value = null;
      resetTacticDraft();
      localStorage.setItem('elpizarron_force_register', '1');
      sessionStorage.setItem('elpizarron_deleted_flash', '1');
      router.push('/register');
    }
  } finally {
    deletingAccount.value = false;
  }
}

onMounted(loadUser);
watch(() => route.path, loadUser);
</script>
