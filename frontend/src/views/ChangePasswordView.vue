<template>
  <div class="auth-wrap">
    <div class="card card-madrid auth-glass-card">
      <div class="auth-crest-banner">
        <ClubLogo club="FC Barcelona" :size="28" />
        <div class="rivalry-mini-header">CREDENTIAL SECURITY</div>
        <ClubLogo club="Real Madrid" :size="28" />
      </div>
      <h2>Change Coach Password</h2>
      <p class="subtitle">Rotate your bcrypt credentials stored in PostgreSQL.</p>
      <div v-if="error" class="alert-error">{{ error }}</div>
      <div v-if="success" class="alert-success">{{ success }}</div>
      <form @submit.prevent="submitChangePassword">
        <label>Current Password:</label>
        <input v-model="oldPassword" type="password" placeholder="••••••••" required />

        <label>New Password (minimum 6 characters):</label>
        <input v-model="newPassword" type="password" minlength="6" placeholder="••••••••" required />

        <button class="primary" type="submit" :disabled="submitting">
          {{ submitting ? 'Updating...' : 'Update Password' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import ClubLogo from '../components/ClubLogo.vue';

const oldPassword = ref('');
const newPassword = ref('');
const error = ref('');
const success = ref('');
const submitting = ref(false);

async function submitChangePassword() {
  error.value = '';
  success.value = '';
  if (oldPassword.value === newPassword.value) {
    error.value = 'New password must differ from current password';
    return;
  }
  submitting.value = true;
  try {
    const res = await fetch('/api/v1/auth/change-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        old_password: oldPassword.value,
        new_password: newPassword.value,
      }),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.detail || body.message || 'Password update failed';
      return;
    }
    success.value = body.message || 'Password updated successfully';
    oldPassword.value = '';
    newPassword.value = '';
  } catch {
    error.value = 'Unable to reach server';
  } finally {
    submitting.value = false;
  }
}
</script>
