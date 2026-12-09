<template>
  <div class="card">
    <h2>Change Password</h2>
    <p v-if="error" class="error">{{ error }}</p>
    <p v-if="success" class="success">{{ success }}</p>
    <form @submit.prevent="submitChangePassword">
      <label>Current Password</label>
      <input v-model="oldPassword" type="password" required />

      <label>New Password (min 6 characters)</label>
      <input v-model="newPassword" type="password" minlength="6" required />

      <button class="primary" type="submit">Update Password</button>
    </form>
  </div>
</template>

<script setup>
import { ref } from 'vue';

const oldPassword = ref('');
const newPassword = ref('');
const error = ref('');
const success = ref('');

async function submitChangePassword() {
  error.value = '';
  success.value = '';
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
    error.value = body.message || 'Password update failed';
    return;
  }
  success.value = body.message || 'Password updated successfully';
  oldPassword.value = '';
  newPassword.value = '';
}
</script>
