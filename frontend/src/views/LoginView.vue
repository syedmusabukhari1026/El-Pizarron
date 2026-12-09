<template>
  <div class="card">
    <h2>Login</h2>
    <p v-if="error" class="error">{{ error }}</p>
    <form @submit.prevent="submitLogin">
      <label>Email</label>
      <input v-model="email" type="email" placeholder="coach@elpizarron.com" required />

      <label>Password</label>
      <input v-model="password" type="password" required />

      <button class="primary" type="submit">Sign In</button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';

const emit = defineEmits(['auth-changed']);
const router = useRouter();

const email = ref('');
const password = ref('');
const error = ref('');

async function submitLogin() {
  error.value = '';
  const res = await fetch('/api/v1/auth/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      email: email.value,
      password: password.value,
    }),
  });
  const body = await res.json();
  if (!res.ok) {
    error.value = body.message || 'Invalid credentials';
    return;
  }
  emit('auth-changed');
  router.push('/tactics');
}
</script>
