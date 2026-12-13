<template>
  <div class="auth-wrap">
    <div class="card">
      <h2>Create Matchday Account</h2>
      <p class="subtitle">Register a coach profile for El Clásico tactical planning.</p>
      <div v-if="error" class="alert-error">{{ error }}</div>
      <form @submit.prevent="submitRegister">
        <label>Email Address</label>
        <input v-model.trim="email" type="email" placeholder="coach@elpizarron.com" required />

        <label>Password (minimum 6 characters)</label>
        <input v-model="password" type="password" minlength="6" placeholder="••••••••" required />

        <label>Coaching Staff Role</label>
        <select v-model="role">
          <option value="user">Tactical Coach (user)</option>
          <option value="admin">Head Analyst (admin)</option>
        </select>

        <button class="primary" type="submit" :disabled="submitting">
          {{ submitting ? 'Creating Account...' : 'Register' }}
        </button>
      </form>
      <div class="auth-footer">
        Already registered? <router-link to="/login">Sign in</router-link>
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
const role = ref('user');
const error = ref('');
const submitting = ref(false);

async function submitRegister() {
  error.value = '';
  submitting.value = true;
  try {
    const res = await fetch('/api/v1/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        email: email.value.toLowerCase(),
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
  } catch {
    error.value = 'Unable to reach server';
  } finally {
    submitting.value = false;
  }
}
</script>
