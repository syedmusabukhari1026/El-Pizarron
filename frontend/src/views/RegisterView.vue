<template>
  <div class="auth-wrap auth-wrap-wide">
    <section class="card auth-glass-card">
      <div class="auth-crest-banner">
        <ClubLogo club="FC Barcelona" :size="34" />
        <div class="rivalry-mini-header">EL CLÁSICO · COACHING STAFF REGISTRATION</div>
        <ClubLogo club="Real Madrid" :size="34" />
      </div>
      <h2>Create Coaching Account</h2>
      <p class="subtitle">Enter your username, email address, club affiliation, and coaching role.</p>
      <div v-if="wasAccountDeleted" class="alert-success">
        Previous account deleted. Create a new coaching account below to enter El-Pizarrón.
      </div>
      <div v-if="error" class="alert-error">{{ error }}</div>

      <form @submit.prevent="submitRegister">
        <label for="reg-username">Username:</label>
        <input
          id="reg-username"
          v-model.trim="username"
          type="text"
          minlength="3"
          maxlength="50"
          placeholder="coach_xavi"
          autocomplete="username"
          required
        />

        <label for="reg-email">Email Address:</label>
        <input
          id="reg-email"
          v-model.trim="email"
          type="email"
          placeholder="coach.xavi@barca.com"
          autocomplete="email"
          required
        />

        <label for="reg-password">Password (min 6 characters):</label>
        <input
          id="reg-password"
          v-model="password"
          type="password"
          minlength="6"
          placeholder="••••••••"
          autocomplete="new-password"
          required
        />

        <label for="reg-role">Role:</label>
        <select id="reg-role" v-model="role" required>
          <option value="user">Coach (user)</option>
          <option value="admin">Head Manager (admin)</option>
        </select>

        <label for="reg-club">Club Affiliation:</label>
        <select id="reg-club" v-model="club" required>
          <option value="FC Barcelona">FC Barcelona (Blaugrana)</option>
          <option value="Real Madrid">Real Madrid (Los Blancos)</option>
        </select>

        <template v-if="role === 'user'">
          <label for="reg-manager-email">Reporting Head Manager Email:</label>
          <input
            id="reg-manager-email"
            v-model.trim="managerEmail"
            type="email"
            placeholder="manager@barca.com (links your account to Head Manager)"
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
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import ClubLogo from '../components/ClubLogo.vue';
import { markTabAuthenticated } from '../stores/tabSession';

const emit = defineEmits(['auth-changed']);
const router = useRouter();
const username = ref('');
const email = ref('');
const password = ref('');
const role = ref('user');
const club = ref('FC Barcelona');
const managerEmail = ref('');
const error = ref('');
const submitting = ref(false);
const wasAccountDeleted = ref(false);

onMounted(() => {
  if (sessionStorage.getItem('elpizarron_deleted_flash') === '1') {
    wasAccountDeleted.value = true;
    sessionStorage.removeItem('elpizarron_deleted_flash');
  }
});

function extractErrorMessage(body) {
  if (!body) return 'Registration failed';
  if (typeof body.detail === 'string') return body.detail;
  if (Array.isArray(body.detail) && body.detail.length > 0) {
    return body.detail[0].msg || 'Invalid registration input';
  }
  return body.message || 'Registration failed';
}

async function submitRegister() {
  error.value = '';
  if (username.value.includes('@')) {
    error.value = 'Enter a username (without @) in Username, and your email in Email Address.';
    return;
  }
  submitting.value = true;
  try {
    const res = await fetch('/api/v1/auth/register', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        username: username.value.trim(),
        email: email.value.trim().toLowerCase(),
        password: password.value,
        role: role.value,
        club: club.value,
        manager_email: role.value === 'user' && managerEmail.value ? managerEmail.value.trim().toLowerCase() : null,
      }),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = extractErrorMessage(body);
      return;
    }
    markTabAuthenticated();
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
