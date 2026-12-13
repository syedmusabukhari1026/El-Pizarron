<template>
  <div class="auth-wrap">
    <div class="card">
      <h2>El Clásico War Room Sign In</h2>
      <p class="subtitle">Authenticate via HttpOnly session cookie.</p>
      <div v-if="error" class="alert-error">{{ error }}</div>
      <form @submit.prevent="submitLogin">
        <label>Email Address</label>
        <input v-model.trim="email" type="email" placeholder="coach@elpizarron.com" required />

        <label>Password</label>
        <input v-model="password" type="password" placeholder="••••••••" required />

        <button class="primary" type="submit" :disabled="submitting">
          {{ submitting ? 'Signing In...' : 'Enter Tactical Board' }}
        </button>
      </form>
      <div class="auth-footer">
        Need an account? <router-link to="/register">Create one</router-link>
      </div>
    </div>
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
const submitting = ref(false);

async function submitLogin() {
  error.value = '';
  submitting.value = true;
  try {
    const res = await fetch('/api/v1/auth/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        email: email.value.toLowerCase(),
        password: password.value,
      }),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.message || 'Invalid email or password';
      return;
    }
    emit('auth-changed');
    router.push('/tactics');
  } catch {
    error.value = 'Unable to reach server';
  } finally {
    submitting.value = false;
  }
}
</script>
