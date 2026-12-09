<template>
  <div class="card">
    <h2>Register Coach Account</h2>
    <p v-if="error" class="error">{{ error }}</p>
    <form @submit.prevent="submitRegister">
      <label>Email</label>
      <input v-model="email" type="email" placeholder="coach@elpizarron.com" required />

      <label>Password (min 6 characters)</label>
      <input v-model="password" type="password" minlength="6" required />

      <label>Role</label>
      <select v-model="role">
        <option value="user">user</option>
        <option value="admin">admin</option>
      </select>

      <button class="primary" type="submit">Create Account</button>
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
const role = ref('user');
const error = ref('');

async function submitRegister() {
  error.value = '';
  const res = await fetch('/api/v1/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      email: email.value,
      password: password.value,
      role: role.value,
    }),
  });
  const body = await res.json();
  if (!res.ok) {
    error.value = body.message || 'Registration failed';
    return;
  }
  emit('auth-changed');
  router.push('/tactics');
}
</script>
