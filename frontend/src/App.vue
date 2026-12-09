<template>
  <div>
    <nav class="nav">
      <strong>El-Pizarron Tactical Board</strong>
      <div>
        <template v-if="user">
          <span>{{ user.email }} ({{ user.role }})</span>
          <router-link to="/tactics">Tactics</router-link>
          <router-link to="/change-password">Change Password</router-link>
          <button @click="handleLogout">Logout</button>
        </template>
        <template v-else>
          <router-link to="/login">Login</router-link>
          <router-link to="/register">Register</router-link>
        </template>
      </div>
    </nav>
    <div class="container">
      <router-view @auth-changed="loadUser" />
    </div>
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
