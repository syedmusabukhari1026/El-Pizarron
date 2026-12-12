<template>
  <div>
    <div class="rivalry-banner">
      <span>FC BARCELONA · BLAUGRANA</span>
      <span class="vs-pill">EL CLÁSICO TACTICAL BOARD</span>
      <span>REAL MADRID · LOS BLANCOS</span>
    </div>

    <div class="grid-layout">
      <section class="card">
        <h2>New Clásico Match Plan</h2>
        <p class="subtitle">Submitted over relative /api/v1/tactics.</p>
        <div v-if="error" class="alert-error">{{ error }}</div>
        <div v-if="success" class="alert-success">{{ success }}</div>

        <form @submit.prevent="createTactic">
          <label>Match Plan Title</label>
          <input v-model="form.title" placeholder="Bernabeu High Press Trap" required />

          <label>Opponent</label>
          <select v-model="form.opponent" required>
            <option value="Real Madrid">Real Madrid</option>
            <option value="FC Barcelona">FC Barcelona</option>
          </select>

          <label>Formation</label>
          <input v-model="form.formation" placeholder="4-2-3-1" required />

          <label>Secret Starting Lineup</label>
          <input v-model="form.secret_lineup" placeholder="Yamal - Olmo - Raphinha - Lewandowski" required />

          <label>Tactical Notes</label>
          <textarea v-model="form.notes" rows="2" placeholder="Compact midfield block & quick transition"></textarea>

          <label>Status</label>
          <select v-model="form.status">
            <option value="READY">READY</option>
            <option value="DRAFT">DRAFT</option>
          </select>

          <button class="primary" type="submit" :disabled="submitting">
            {{ submitting ? 'Saving...' : 'Save Match Tactic' }}
          </button>
        </form>
      </section>

      <section class="card card-madrid">
        <h2>Stored Tactical Plans ({{ records.length }})</h2>
        <p class="subtitle">Encrypted lineups decrypted by FastAPI from PostgreSQL.</p>
        <p v-if="loading">Loading stored records...</p>
        <p v-else-if="records.length === 0">No El Clásico tactical plans stored yet. Add one on the left.</p>
        <div v-else class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Plan Title</th>
                <th>Opponent</th>
                <th>Formation</th>
                <th>Secret Lineup</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in records" :key="item.id">
                <td>#{{ item.id }}</td>
                <td><strong>{{ item.title }}</strong></td>
                <td>
                  <span :class="['club-badge', clubClass(item.opponent)]">
                    {{ item.opponent }}
                  </span>
                </td>
                <td>{{ item.formation }}</td>
                <td>{{ item.secret_lineup }}</td>
                <td>
                  <span :class="['badge', item.status === 'READY' ? 'badge-ready' : 'badge-draft']">
                    {{ item.status }}
                  </span>
                </td>
                <td>
                  <button class="danger" @click="deleteTactic(item.id)">Delete</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';

const records = ref([]);
const loading = ref(true);
const submitting = ref(false);
const error = ref('');
const success = ref('');

const form = ref({
  title: '',
  opponent: 'Real Madrid',
  formation: '',
  notes: '',
  secret_lineup: '',
  status: 'READY',
});

function clubClass(opponent) {
  const name = (opponent || '').toLowerCase();
  if (name.includes('barca') || name.includes('barcelona')) {
    return 'club-barca';
  }
  if (name.includes('madrid')) {
    return 'club-madrid';
  }
  return 'club-neutral';
}

async function fetchTactics() {
  loading.value = true;
  try {
    const res = await fetch('/api/v1/tactics', { credentials: 'include' });
    if (res.ok) {
      const body = await res.json();
      records.value = body.data || [];
    }
  } finally {
    loading.value = false;
  }
}

async function createTactic() {
  error.value = '';
  success.value = '';
  submitting.value = true;
  try {
    const res = await fetch('/api/v1/tactics', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(form.value),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.message || 'Failed to save tactic';
      return;
    }
    success.value = 'El Clásico tactic saved to database.';
    form.value = {
      title: '',
      opponent: 'Real Madrid',
      formation: '',
      notes: '',
      secret_lineup: '',
      status: 'READY',
    };
    await fetchTactics();
  } catch {
    error.value = 'Unable to reach server';
  } finally {
    submitting.value = false;
  }
}

async function deleteTactic(id) {
  const res = await fetch(`/api/v1/tactics/${id}`, {
    method: 'DELETE',
    credentials: 'include',
  });
  if (res.ok) {
    await fetchTactics();
  }
}

onMounted(fetchTactics);
</script>
