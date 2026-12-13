<template>
  <div class="auth-wrap auth-wrap-wide">
    <section class="card auth-glass-card">
      <div class="auth-crest-banner">
        <ClubLogo club="FC Barcelona" :size="34" />
        <div class="rivalry-mini-header">EL CLÁSICO · COACHING STAFF REGISTRATION</div>
        <ClubLogo club="Real Madrid" :size="34" />
      </div>
      <h2>Create Coaching Account</h2>
      <p class="subtitle">Select your club, role, and optional Head Manager username/email.</p>
      <div v-if="wasAccountDeleted" class="alert-success">
        Previous account deleted. Create a new coaching account below to enter El-Pizarrón.
      </div>
      <div v-if="error" class="alert-error">{{ error }}</div>

      <form @submit.prevent="submitRegister">
        <label>Email / Username:</label>
        <input v-model.trim="email" type="email" placeholder="coach.xavi@barca.com" required />

        <label>Password (min 6 characters):</label>
        <input v-model="password" type="password" minlength="6" placeholder="••••••••" required />

        <label>Role:</label>
        <select v-model="role">
          <option value="user">Coach (user)</option>
          <option value="admin">Head Manager (admin)</option>
        </select>

        <label>Club Affiliation:</label>
        <select v-model="club">
          <option value="FC Barcelona">FC Barcelona (Blaugrana)</option>
          <option value="Real Madrid">Real Madrid (Los Blancos)</option>
        </select>

        <template v-if="role === 'user'">
          <label>Head Manager Email / Username (Optional):</label>
          <input
            v-model.trim="managerEmail"
            type="email"
            placeholder="manager@barca.com (links you under this Head Manager)"
          />
        </template>

        <button class="primary" type="submit" :disabled="submitting">
          {{ submitting ? 'Registering...' : 'Register Account' }}
        </button>
      </form>
      <p class="auth-switch">
        Already registered? <router-link to="/login">Sign in</router-link>
      </p>
    </section>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import ClubLogo from '../components/ClubLogo.vue';

const emit = defineEmits(['auth-changed']);
const router = useRouter();
const email = ref('');
const password = ref('');
const role = ref('user');
const club = ref('FC Barcelona');
const managerEmail = ref('');
const error = ref('');
const submitting = ref(false);
const wasAccountDeleted = ref(localStorage.getItem('elpizarron_force_register') === '1');

async function submitRegister() {
  error.value = '';
  submitting.value = true;
  try {
    const res = await fetch('/api/v1/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        email: email.value.trim().toLowerCase(),
        password: password.value,
        role: role.value,
        club: club.value,
        manager_email: role.value === 'user' && managerEmail.value ? managerEmail.value.trim().toLowerCase() : null,
      }),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.detail || body.message || 'Registration failed';
      return;
    }
    localStorage.removeItem('elpizarron_force_register');
    emit('auth-changed');
    router.push('/tactics');
  } catch {
    error.value = 'Unable to reach authentication server';
  } finally {
    submitting.value = false;
  }
}
</script>
