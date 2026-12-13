<template>
  <div class="clasico-login-stage">
    <div class="clasico-login-card">
      <!-- Diagonal Blaugrana vs Blanco ambient glow -->
      <div class="login-diagonal-bg"></div>

      <!-- Left Wing: Lionel Messi (Blaugrana) -->
      <div class="login-wing login-wing-barca">
        <img
          src="/images/messi-barca.jpg"
          alt="Lionel Messi FC Barcelona Blaugrana"
          class="wing-player-img wing-player-left"
        />
        <div class="wing-fade wing-fade-left"></div>
        <div class="wing-club-tag wing-tag-barca">
          <ClubLogo club="FC Barcelona" :size="26" />
          <div>
            <span class="wing-club-name">FC BARCELONA</span>
            <span class="wing-club-sub">BLAUGRANA · #10</span>
          </div>
        </div>
      </div>

      <!-- Center: Broadcast Login Form -->
      <div class="login-center-panel">
        <div class="login-brand-hero">
          <div class="login-crests-row">
            <ClubLogo club="FC Barcelona" :size="36" />
            <span class="login-wordmark">EL PIZARRÓN</span>
            <ClubLogo club="Real Madrid" :size="36" />
          </div>
          <div class="login-rivalry-tagline">BLAUGRANA · EL CLÁSICO · BLANCO</div>
        </div>

        <h1 class="login-sport-heading">
          ONLINE MEMBER LOGIN<br />
          <span>FOR COACHES &amp; ANALYSTS</span>
        </h1>

        <div v-if="error" class="alert-error login-alert">{{ error }}</div>

        <form class="login-sport-form" @submit.prevent="submitLogin">
          <div class="sport-field">
            <label for="login-email">EMAIL ADDRESS</label>
            <input
              id="login-email"
              v-model.trim="email"
              type="email"
              placeholder="coach@elpizarron.com"
              autocomplete="email"
              required
            />
          </div>

          <div class="sport-field">
            <label for="login-password">PASSWORD</label>
            <input
              id="login-password"
              v-model="password"
              type="password"
              placeholder="••••••••"
              autocomplete="current-password"
              required
            />
          </div>

          <button class="login-sport-submit" type="submit" :disabled="submitting">
            <span>{{ submitting ? 'SIGNING IN...' : 'SUBMIT · ENTER WAR ROOM' }}</span>
          </button>
        </form>

        <div class="login-sport-footer">
          <p class="login-cookie-note">Protected via HttpOnly JWT session cookie</p>
          <p class="login-register-prompt">
            Ready to lead your El Clásico squad?
            <router-link to="/register">Register here!</router-link>
          </p>
        </div>
      </div>

      <!-- Right Wing: Cristiano Ronaldo (Blanco) -->
      <div class="login-wing login-wing-madrid">
        <img
          src="/images/ronaldo-madrid.jpg"
          alt="Cristiano Ronaldo Real Madrid Blanco"
          class="wing-player-img wing-player-right"
        />
        <div class="wing-fade wing-fade-right"></div>
        <div class="wing-club-tag wing-tag-madrid">
          <div>
            <span class="wing-club-name">REAL MADRID</span>
            <span class="wing-club-sub">LOS BLANCOS · #7</span>
          </div>
          <ClubLogo club="Real Madrid" :size="26" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import ClubLogo from '../components/ClubLogo.vue';
import { markTabAuthenticated } from '../stores/tabSession';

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
      error.value = body.detail || body.message || 'Invalid email or password';
      return;
    }
    markTabAuthenticated();
    localStorage.removeItem('elpizarron_force_register');
    emit('auth-changed');
    router.push('/tactics');
  } catch {
    error.value = 'Unable to reach server';
  } finally {
    submitting.value = false;
  }
}
</script>
