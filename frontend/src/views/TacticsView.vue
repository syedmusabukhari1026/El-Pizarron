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
          <input v-model.trim="tacticDraft.title" placeholder="Bernabeu High Press Trap" required />

          <label>Opponent</label>
          <select v-model="tacticDraft.opponent" required>
            <option value="Real Madrid">Real Madrid</option>
            <option value="FC Barcelona">FC Barcelona</option>
          </select>

          <label>Formation</label>
          <input v-model.trim="tacticDraft.formation" placeholder="4-3-3" required />

          <label>Secret Starting Lineup</label>
          <input
            v-model.trim="tacticDraft.secret_lineup"
            class="lineup-input-tight"
            placeholder="Yamal - Olmo - Raphinha - Lewandowski"
            required
          />
          <button
            type="button"
            class="create-lineup-btn"
            @click="router.push('/lineup-builder')"
          >
            Create
          </button>

          <label>Tactical Notes</label>
          <textarea v-model.trim="tacticDraft.notes" rows="2" placeholder="Compact midfield block & quick transition"></textarea>

          <label>Status</label>
          <select v-model="tacticDraft.status">
            <option value="READY">READY</option>
            <option value="DRAFT">DRAFT</option>
          </select>

          <button class="primary" type="submit" :disabled="submitting">
            {{ submitting ? 'Saving...' : 'Save Match Tactic' }}
          </button>
        </form>
      </section>

      <section class="card card-madrid">
        <h2>Stored Tactical Plans ({{ filteredRecords.length }})</h2>
        <p class="subtitle">Encrypted lineups decrypted by FastAPI from PostgreSQL.</p>

        <div class="table-toolbar">
          <select v-model="clubFilter" aria-label="Filter by opponent">
            <option value="ALL">All Opponents</option>
            <option value="Real Madrid">vs Real Madrid</option>
            <option value="FC Barcelona">vs FC Barcelona</option>
          </select>
          <button type="button" class="secondary" @click="fetchTactics">Refresh</button>
        </div>

        <p v-if="loading">Loading stored records...</p>
        <p v-else-if="filteredRecords.length === 0">No matching El Clásico tactical plans found.</p>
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
              <tr v-for="item in filteredRecords" :key="item.id">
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
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { tacticDraft, resetTacticDraft } from '../stores/tacticDraft';

const router = useRouter();
const records = ref([]);
const clubFilter = ref('ALL');
const loading = ref(true);
const submitting = ref(false);
const error = ref('');
const success = ref('');

const filteredRecords = computed(() => {
  if (clubFilter.value === 'ALL') {
    return records.value;
  }
  return records.value.filter((item) => item.opponent === clubFilter.value);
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
      body: JSON.stringify({
        title: tacticDraft.title,
        opponent: tacticDraft.opponent,
        formation: tacticDraft.formation,
        notes: tacticDraft.notes,
        secret_lineup: tacticDraft.secret_lineup,
        status: tacticDraft.status,
      }),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.message || 'Failed to save tactic';
      return;
    }
    success.value = 'El Clásico tactic saved to database.';
    resetTacticDraft();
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
