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
        <!-- Split-in-2 Dark / Light Theme Button -->
        <div class="theme-split-btn" role="group" aria-label="Dark and Light theme switch">
          <button
            type="button"
            :class="['theme-half', 'theme-half-dark', theme === 'dark' ? 'is-active' : '']"
            title="Switch to Dark Stadium Theme"
            @click="setTheme('dark')"
          >
            <svg viewBox="0 0 20 20" width="13" height="13" fill="currentColor" aria-hidden="true">
              <path d="M17.293 13.293A8 8 0 016.707 2.707a8.001 8.001 0 1010.586 10.586z" />
            </svg>
            <span>Dark</span>
          </button>
          <button
            type="button"
            :class="['theme-half', 'theme-half-light', theme === 'light' ? 'is-active' : '']"
            title="Switch to Light Blanco Theme"
            @click="setTheme('light')"
          >
            <svg viewBox="0 0 20 20" width="14" height="14" fill="currentColor" aria-hidden="true">
              <path
                fill-rule="evenodd"
                d="M10 2a1 1 0 011 1v1a1 1 0 11-2 0V3a1 1 0 011-1zm4 8a4 4 0 11-8 0 4 4 0 018 0zm-.464 4.95l.707.707a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414zm2.12-10.607a1 1 0 010 1.414l-.706.707a1 1 0 11-1.414-1.414l.707-.707a1 1 0 011.414 0zM17 11a1 1 0 100-2h-1a1 1 0 100 2h1zm-7 4a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.05 6.464A1 1 0 106.465 5.05l-.708-.707a1 1 0 00-1.414 1.414l.707.707zm1.414 8.486l-.707.707a1 1 0 01-1.414-1.414l.707-.707a1 1 0 011.414 1.414zM4 11a1 1 0 100-2H3a1 1 0 000 2h1z"
                clip-rule="evenodd"
              />
            </svg>
            <span>Light</span>
          </button>
        </div>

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
const theme = ref(localStorage.getItem('elpizarron_theme') === 'light' ? 'light' : 'dark');
const isLoginRoute = computed(() => route.path === '/login');

function setTheme(nextTheme) {
  theme.value = nextTheme;
  localStorage.setItem('elpizarron_theme', nextTheme);
  document.documentElement.setAttribute('data-theme', nextTheme);
}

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

onMounted(() => {
  document.documentElement.setAttribute('data-theme', theme.value);
  loadUser();
});
watch(() => route.path, loadUser);
</script>
