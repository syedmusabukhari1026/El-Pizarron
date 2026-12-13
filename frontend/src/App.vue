<template>
  <div class="app-shell">
    <div class="rivalry-stripe"></div>
    <nav class="nav">
      <div class="brand">
        <span class="crest-split">
          <span class="crest-fcb">FCB</span>
          <span class="crest-rma">RMA</span>
        </span>
        <span>El-Pizarron · El Clásico</span>
      </div>
      <div class="nav-links">
        <template v-if="user">
          <span class="user-pill">
            {{ user.email }}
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
    <main class="container">
      <router-view @auth-changed="loadUser" />
    </main>
    <footer class="footer">
      El-Pizarron Matchday Tactical System · FC Barcelona vs Real Madrid Edition
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue';
import { useRouter, useRoute } from 'vue-router';

const router = useRouter();
const route = useRoute();
const user = ref(null);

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
