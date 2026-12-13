<template>
  <div class="app-shell">
    <div class="rivalry-stripe"></div>
    <nav class="nav">
      <router-link to="/tactics" class="brand brand-link">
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
            <span>{{ user.email }}</span>
            <span class="role-tag">{{ user.role }}</span>
          </span>
          <router-link to="/tactics">Tactical Board</router-link>
          <router-link to="/change-password">Password</router-link>
          <button class="logout-btn" @click="handleLogout">Logout</button>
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

const router = useRouter();
const route = useRoute();
const user = ref(null);
const isLoginRoute = computed(() => route.path === '/login');

async function loadUser() {
  try {
    const res = await fetch('/api/v1/auth/me', { credentials: 'include' });
    if (res.ok) {
      const body = await res.json();
      user.value = body.data;
    } else {
      user.value = null;
    }
  } catch {
    user.value = null;
  }
}

async function handleLogout() {
  await fetch('/api/v1/auth/logout', { method: 'POST', credentials: 'include' });
  user.value = null;
  router.push('/login');
}

onMounted(loadUser);
watch(() => route.path, loadUser);
</script>
