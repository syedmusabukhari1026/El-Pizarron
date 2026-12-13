<template>
  <div>
    <div class="rivalry-banner">
      <div class="banner-club-side banner-club-left">
        <ClubLogo club="FC Barcelona" :size="36" />
        <div class="banner-club-text">
          <span class="banner-club-title">FC BARCELONA</span>
          <span class="banner-club-nick">BLAUGRANA</span>
        </div>
      </div>

      <span class="vs-pill">
        {{ isAdmin ? 'EL CLÁSICO HEAD MANAGER · ADMIN CONSOLE' : `${coachClub.toUpperCase()} COACH TACTICAL BOARD` }}
      </span>

      <div class="banner-club-side banner-club-right">
        <div class="banner-club-text banner-club-text-right">
          <span class="banner-club-title">REAL MADRID</span>
          <span class="banner-club-nick">LOS BLANCOS</span>
        </div>
        <ClubLogo club="Real Madrid" :size="36" />
      </div>
    </div>

    <!-- Coach Identity & Head Manager Link Strip -->
    <section v-if="!isAdmin && currentUser" class="card coach-identity-bar">
      <div class="telemetry-grid">
        <div class="telemetry-box">
          <span class="telemetry-label">Coach Account:</span>
          <strong class="telemetry-value">
            {{ currentUser.username ? `${currentUser.username} · ${currentUser.email}` : currentUser.email }}
          </strong>
        </div>
        <div class="telemetry-box">
          <span class="telemetry-label">Your Club (Starting XI):</span>
          <strong class="telemetry-value telemetry-club-val">
            <ClubLogo :club="coachClub" :size="20" />
            <span>{{ coachClub }}</span>
          </strong>
        </div>
        <div class="telemetry-box">
          <span class="telemetry-label">Reporting Head Manager:</span>
          <strong class="telemetry-value">
            {{ currentUser.manager_email || 'Unassigned (Ask Head Manager to assign)' }}
          </strong>
        </div>
        <div class="telemetry-box">
          <span class="telemetry-label">Opponent Analysis Target:</span>
          <strong class="telemetry-value telemetry-club-val">
            <ClubLogo :club="rivalClub" :size="20" />
            <span>{{ rivalClub }} (Your Guess Slots)</span>
          </strong>
        </div>
      </div>
    </section>

    <!-- Admin-Only Proxy, Network & Underworking Coaches Roster -->
    <section v-if="isAdmin" class="card admin-telemetry-card">
      <div class="admin-telemetry-header">
        <div class="card-title-with-logo">
          <ClubLogo :club="currentUser?.club || 'FC Barcelona'" :size="36" />
          <div>
            <h3>Head Manager Command &amp; Underworking Staff</h3>
            <p class="subtitle">
              Head Manager: <strong>{{ currentUser?.email }}</strong> ({{ currentUser?.club || 'FC Barcelona' }}) · Overseeing only your assigned underworking coaches
            </p>
          </div>
        </div>
        <span class="admin-role-chip">HEAD MANAGER · ADMIN</span>
      </div>

      <div class="telemetry-grid">
        <div class="telemetry-box">
          <span class="telemetry-label">Head Manager Account:</span>
          <strong class="telemetry-value">
            {{ currentUser?.username ? `${currentUser.username} · ${currentUser.email}` : (currentUser?.email || 'admin') }}
          </strong>
        </div>
        <div class="telemetry-box">
          <span class="telemetry-label">Underworking Coaches:</span>
          <strong class="telemetry-value">{{ underworkingCoaches.length }} Assigned</strong>
        </div>
        <div class="telemetry-box">
          <span class="telemetry-label">Client / Proxy IP:</span>
          <strong class="telemetry-value">{{ whoami.x_real_ip || whoami.client_ip || '127.0.0.1' }}</strong>
        </div>
        <div class="telemetry-box">
          <span class="telemetry-label">X-Forwarded-For:</span>
          <strong class="telemetry-value">{{ whoami.x_forwarded_for || 'Direct Localhost' }}</strong>
        </div>
      </div>

      <form class="assign-coach-bar" @submit.prevent="assignCoach">
        <input
          v-model.trim="coachEmailToAssign"
          type="email"
          placeholder="Assign underworking coach email (e.g. coach@barca.com)"
          required
        />
        <button type="submit" class="secondary" :disabled="assigningCoach">
          {{ assigningCoach ? 'Assigning...' : 'Assign Underworking Coach' }}
        </button>
      </form>
      <p v-if="assignMessage" class="assign-feedback">{{ assignMessage }}</p>
    </section>

    <!-- COACH VIEW (role === 'user') -->
    <div v-if="!isAdmin" class="grid-layout">
      <section class="card">
        <div class="card-title-with-logo">
          <ClubLogo :club="coachClub" :size="30" />
          <h2>New {{ coachClub }} Match Plan</h2>
        </div>
        <p class="subtitle">
          Only <strong>{{ coachClub }}</strong> lineups save to Secret Starting Lineup; <strong>{{ rivalClub }}</strong> lineups save to Opponent Lineups.
        </p>
        <div v-if="error" class="alert-error">{{ error }}</div>
        <div v-if="success" class="alert-success">{{ success }}</div>

        <form @submit.prevent="createTactic">
          <label>Match Plan Title:</label>
          <input v-model.trim="tacticDraft.title" placeholder="El Clasico High Press Trap" />

          <label>Opponent (Locked to Rival Club):</label>
          <input :value="rivalClub" disabled class="locked-opponent-input" />

          <label>{{ coachClub }} Formation:</label>
          <input v-model.trim="tacticDraft.formation" placeholder="4-3-3" required />

          <label>Secret Starting Lineup ({{ coachClub }} XI Only):</label>
          <input
            v-model.trim="tacticDraft.secret_lineup"
            class="lineup-input-tight"
            :placeholder="coachClub === 'FC Barcelona' ? 'Build your FC Barcelona XI below' : 'Build your Real Madrid XI below'"
          />
          <button
            type="button"
            class="create-lineup-btn"
            @click="openPitchBuilder('own')"
          >
            Create {{ coachClub }} Lineup on 2D Pitch
          </button>

          <label>Opponent Lineup Slots Mentioned (Your Guess) Analysis ({{ rivalClub }}):</label>
          <textarea
            v-model.trim="tacticDraft.opponent_lineup_analysis"
            class="lineup-input-tight"
            rows="2"
            :placeholder="`Optional: predict ${rivalClub} lineup slots for match analysis`"
          ></textarea>
          <button
            type="button"
            class="opponent-analysis-btn"
            @click="openPitchBuilder('opponent')"
          >
            Make {{ rivalClub }} Lineup (Your Guess Analysis)
          </button>

          <label>Tactical Notes:</label>
          <textarea v-model.trim="tacticDraft.notes" rows="2" placeholder="Compact midfield block & quick transition"></textarea>

          <label>Status:</label>
          <select v-model="tacticDraft.status">
            <option value="READY">READY</option>
            <option value="DRAFT">DRAFT</option>
          </select>

          <button class="primary" type="submit" :disabled="submitting">
            {{ submitting ? 'Saving...' : `Save ${coachClub} Match Tactic` }}
          </button>
        </form>
      </section>

      <div class="plans-stack">
        <!-- BOX 1: Club's Own Secret Starting Lineups -->
        <section class="card card-madrid">
          <div class="plans-header-row">
            <div class="card-title-with-logo">
              <ClubLogo :club="coachClub" :size="30" />
              <div>
                <h2>My {{ coachClub }} Tactical Plans ({{ ownLineupRecords.length }})</h2>
                <p class="subtitle">
                  Encrypted {{ coachClub }} Secret Starting Lineups decrypted from PostgreSQL.
                </p>
              </div>
            </div>
            <span class="scope-pill scope-user">
              MGR: {{ currentUser?.manager_email || 'UNASSIGNED' }}
            </span>
          </div>

          <div class="table-toolbar">
            <span class="toolbar-hint">Click <strong>See Lineup</strong> to view your {{ coachClub }} Starting XI on the 2D pitch.</span>
            <button type="button" class="secondary" @click="refreshAll">Refresh</button>
          </div>

          <p v-if="loading" class="empty-state-msg">Loading stored records...</p>
          <p v-else-if="ownLineupRecords.length === 0" class="empty-state-msg">No {{ coachClub }} tactical plans saved yet.</p>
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
                <tr v-for="(item, idx) in ownLineupRecords" :key="item.id">
                  <td class="id-cell">#{{ idx + 1 }}</td>
                  <td><strong class="plan-title-text">{{ item.title }}</strong></td>
                  <td>
                    <span :class="['club-badge', clubClass(item.opponent)]">
                      <ClubLogo :club="item.opponent" :size="16" />
                      <span>{{ item.opponent }}</span>
                    </span>
                  </td>
                  <td>
                    <span class="formation-pill">{{ item.formation }}</span>
                  </td>
                  <td>
                    <div class="see-lineup-cell">
                      <button
                        type="button"
                        class="see-lineup-btn"
                        @click="viewFullLineup(item.id, 'own', idx + 1)"
                      >
                        See Lineup
                      </button>
                      <span class="lineup-count-note">
                        {{ countLineupPlayers(item.secret_lineup) }} players · 2D Pitch
                      </span>
                    </div>
                  </td>
                  <td>
                    <span :class="['badge', item.status === 'READY' ? 'badge-ready' : 'badge-draft']">
                      {{ item.status }}
                    </span>
                  </td>
                  <td>
                    <button type="button" class="danger" @click="deleteOwnLineup(item)">Delete</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- BOX 2: Separate Opponent Predicted Lineups Box -->
        <section class="card card-opponent-box">
          <div class="plans-header-row">
            <div class="card-title-with-logo">
              <ClubLogo :club="rivalClub" :size="30" />
              <div>
                <h2>Opponent Lineups · {{ rivalClub }} Analysis ({{ opponentLineupRecords.length }})</h2>
                <p class="subtitle">
                  Your predicted <strong>{{ rivalClub }}</strong> starting XI lineups for match preparation.
                </p>
              </div>
            </div>
            <span class="scope-pill scope-admin">OPPONENT XI</span>
          </div>

          <p v-if="loading" class="empty-state-msg">Loading opponent lineups...</p>
          <p v-else-if="opponentLineupRecords.length === 0" class="empty-state-msg">
            No {{ rivalClub }} opponent lineups saved yet. Click <strong>Make {{ rivalClub }} Lineup</strong> on the left to add one.
          </p>
          <div v-else class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Match Plan</th>
                  <th>Opponent Club</th>
                  <th>Formation</th>
                  <th>Opponent Lineup</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(item, idx) in opponentLineupRecords" :key="`opp-${item.id}`">
                  <td class="id-cell">#{{ idx + 1 }}</td>
                  <td><strong class="plan-title-text">{{ item.title }}</strong></td>
                  <td>
                    <span :class="['club-badge', clubClass(item.opponent)]">
                      <ClubLogo :club="item.opponent" :size="16" />
                      <span>{{ item.opponent }}</span>
                    </span>
                  </td>
                  <td>
                    <span class="formation-pill">{{ getOpponentFormation(item) }}</span>
                  </td>
                  <td>
                    <div class="see-lineup-cell">
                      <button
                        type="button"
                        class="see-lineup-btn"
                        @click="viewFullLineup(item.id, 'opponent', idx + 1)"
                      >
                        See Lineup
                      </button>
                      <span class="lineup-count-note">
                        {{ countLineupPlayers(item.opponent_lineup_analysis) }} players · 2D Pitch
                      </span>
                    </div>
                  </td>
                  <td>
                    <button type="button" class="danger" @click="deleteOpponentLineup(item)">
                      Delete
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>

    <!-- ADMIN VIEW (role === 'admin'): Underworking Coaches' Lineups Only (No Creation Form) -->
    <div v-else :class="tacticDraft.editingId ? 'grid-layout' : 'admin-single-layout'">
      <section v-if="tacticDraft.editingId" class="card admin-edit-card">
        <div class="plans-header-row">
          <div>
            <h2>Edit Coach Tactical Plan #{{ tacticDraft.editingId }}</h2>
            <p class="subtitle">
              Underworking Coach: <strong>{{ tacticDraft.ownerLabel }}</strong> · Head Manager: <strong>{{ currentUser?.email }}</strong>
            </p>
          </div>
          <span class="scope-pill scope-admin">ADMIN EDIT</span>
        </div>

        <div v-if="error" class="alert-error">{{ error }}</div>
        <div v-if="success" class="alert-success">{{ success }}</div>

        <form @submit.prevent="updateCoachTactic">
          <label>Match Plan Title:</label>
          <input v-model.trim="tacticDraft.title" required />

          <label>Opponent:</label>
          <input :value="tacticDraft.opponent" disabled class="locked-opponent-input" />

          <label>Formation:</label>
          <input v-model.trim="tacticDraft.formation" required />

          <label>Secret Starting Lineup ({{ tacticDraft.coachClub }}):</label>
          <input
            v-model.trim="tacticDraft.secret_lineup"
            class="lineup-input-tight"
            required
          />
          <button
            type="button"
            class="create-lineup-btn"
            @click="openPitchBuilder('own')"
          >
            Edit {{ tacticDraft.coachClub }} Lineup on 2D Pitch
          </button>

          <label>Opponent Lineup Slots Mentioned (Your Guess) Analysis:</label>
          <textarea
            v-model.trim="tacticDraft.opponent_lineup_analysis"
            class="lineup-input-tight"
            rows="2"
          ></textarea>
          <button
            type="button"
            class="opponent-analysis-btn"
            @click="openPitchBuilder('opponent')"
          >
            Edit Opponent Guess Analysis on 2D Pitch
          </button>

          <label>Tactical Notes:</label>
          <textarea v-model.trim="tacticDraft.notes" rows="2"></textarea>

          <label>Status:</label>
          <select v-model="tacticDraft.status">
            <option value="READY">READY</option>
            <option value="DRAFT">DRAFT</option>
          </select>

          <div class="admin-edit-actions">
            <button class="primary" type="submit" :disabled="submitting">
              {{ submitting ? 'Updating...' : 'Save Coach Changes' }}
            </button>
            <button type="button" class="secondary" @click="cancelAdminEdit">
              Cancel
            </button>
          </div>
        </form>
      </section>

      <div class="plans-stack">
        <section class="card card-madrid">
          <div class="plans-header-row">
            <div class="card-title-with-logo">
              <ClubLogo :club="currentUser?.club || 'FC Barcelona'" :size="30" />
              <div>
                <h2>Underworking Coaches' Tactical Plans ({{ ownLineupRecords.length }})</h2>
                <p class="subtitle">
                  Showing only tactical plans submitted by coaches reporting to <strong>{{ currentUser?.email }}</strong>.
                </p>
              </div>
            </div>
            <span class="scope-pill scope-admin">UNDERWORKING STAFF</span>
          </div>

          <div v-if="success && !tacticDraft.editingId" class="alert-success">{{ success }}</div>
          <div v-if="error && !tacticDraft.editingId" class="alert-error">{{ error }}</div>

          <div class="table-toolbar">
            <span class="toolbar-hint">Click <strong>See Lineup</strong> to inspect any coach's full 2D formation pitch.</span>
            <button type="button" class="secondary" @click="refreshAll">Refresh</button>
          </div>

          <p v-if="loading" class="empty-state-msg">Loading underworking coaches' plans...</p>
          <p v-else-if="ownLineupRecords.length === 0" class="empty-state-msg">
            No tactical plans from your underworking coaches yet. Assign a coach above or have your coach submit a plan.
          </p>
          <div v-else class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Underworking Coach</th>
                  <th>Plan Title</th>
                  <th>Opponent</th>
                  <th>Formation</th>
                  <th>Secret Starting Lineup</th>
                  <th>Status</th>
                  <th>Admin Actions</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="(item, idx) in ownLineupRecords"
                  :key="item.id"
                  :class="{ 'row-editing': tacticDraft.editingId === item.id }"
                >
                  <td class="id-cell">#{{ idx + 1 }}</td>
                  <td>
                    <span class="owner-chip">
                      {{ resolveOwner(item) }}
                    </span>
                  </td>
                  <td><strong class="plan-title-text">{{ item.title }}</strong></td>
                  <td>
                    <span :class="['club-badge', clubClass(item.opponent)]">
                      <ClubLogo :club="item.opponent" :size="16" />
                      <span>{{ item.opponent }}</span>
                    </span>
                  </td>
                  <td>
                    <span class="formation-pill">{{ item.formation }}</span>
                  </td>
                  <td>
                    <div class="see-lineup-cell">
                      <button
                        type="button"
                        class="see-lineup-btn"
                        @click="viewFullLineup(item.id, 'own', idx + 1)"
                      >
                        See Lineup
                      </button>
                      <span class="lineup-count-note">
                        {{ countLineupPlayers(item.secret_lineup) }} players · 2D Pitch
                      </span>
                    </div>
                  </td>
                  <td>
                    <span :class="['badge', item.status === 'READY' ? 'badge-ready' : 'badge-draft']">
                      {{ item.status }}
                    </span>
                  </td>
                  <td class="action-cell">
                    <button type="button" class="secondary edit-row-btn" @click="startAdminEdit(item)">
                      Edit
                    </button>
                    <button type="button" class="danger" @click="deleteOwnLineup(item)">
                      Delete
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <!-- Admin Box 2: Underworking Coaches' Opponent Predicted Lineups -->
        <section class="card card-opponent-box">
          <div class="plans-header-row">
            <div class="card-title-with-logo">
              <ClubLogo :club="adminRivalClub" :size="30" />
              <div>
                <h2>Opponent Lineups · Staff Predictions ({{ opponentLineupRecords.length }})</h2>
                <p class="subtitle">
                  Opponent starting XI predictions submitted by your underworking coaches.
                </p>
              </div>
            </div>
            <span class="scope-pill scope-admin">OPPONENT XI</span>
          </div>

          <p v-if="loading" class="empty-state-msg">Loading opponent lineups...</p>
          <p v-else-if="opponentLineupRecords.length === 0" class="empty-state-msg">
            No opponent predicted lineups submitted by underworking coaches yet.
          </p>
          <div v-else class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Underworking Coach</th>
                  <th>Match Plan</th>
                  <th>Opponent Club</th>
                  <th>Formation</th>
                  <th>Opponent Predicted Lineup</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(item, idx) in opponentLineupRecords" :key="`admin-opp-${item.id}`">
                  <td class="id-cell">#{{ idx + 1 }}</td>
                  <td>
                    <span class="owner-chip">{{ resolveOwner(item) }}</span>
                  </td>
                  <td><strong class="plan-title-text">{{ item.title }}</strong></td>
                  <td>
                    <span :class="['club-badge', clubClass(item.opponent)]">
                      <ClubLogo :club="item.opponent" :size="16" />
                      <span>{{ item.opponent }}</span>
                    </span>
                  </td>
                  <td>
                    <span class="formation-pill">{{ getOpponentFormation(item) }}</span>
                  </td>
                  <td>
                    <div class="see-lineup-cell">
                      <button
                        type="button"
                        class="see-lineup-btn"
                        @click="viewFullLineup(item.id, 'opponent', idx + 1)"
                      >
                        See Lineup
                      </button>
                      <span class="lineup-count-note">
                        {{ countLineupPlayers(item.opponent_lineup_analysis) }} players · 2D Pitch
                      </span>
                    </div>
                  </td>
                  <td>
                    <button type="button" class="danger" @click="deleteOpponentLineup(item)">
                      Delete
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import ClubLogo from '../components/ClubLogo.vue';
import {
  tacticDraft,
  resetTacticDraft,
  hydrateSlotsFromLineup,
  parseLineupEntries,
  extractFormationFromAnalysis,
} from '../stores/tacticDraft';

const router = useRouter();
const currentUser = ref(null);
const underworkingCoaches = ref([]);
const coachEmailToAssign = ref('');
const assigningCoach = ref(false);
const assignMessage = ref('');
const whoami = ref({});
const records = ref([]);
const loading = ref(true);
const submitting = ref(false);
const error = ref('');
const success = ref('');

const isAdmin = computed(() => (currentUser.value?.role || '').toLowerCase() === 'admin');
const coachClub = computed(() => currentUser.value?.club || 'FC Barcelona');
const rivalClub = computed(() => (coachClub.value === 'FC Barcelona' ? 'Real Madrid' : 'FC Barcelona'));
const adminRivalClub = computed(() =>
  (currentUser.value?.club || 'FC Barcelona') === 'FC Barcelona' ? 'Real Madrid' : 'FC Barcelona'
);

const ownLineupRecords = computed(() =>
  records.value.filter(
    (item) => item.secret_lineup && item.secret_lineup.trim().length > 0
  )
);

const opponentLineupRecords = computed(() =>
  records.value.filter(
    (item) => item.opponent_lineup_analysis && item.opponent_lineup_analysis.trim().length > 0
  )
);

function countLineupPlayers(lineupStr) {
  return parseLineupEntries(lineupStr).length;
}

function getOpponentFormation(item) {
  return extractFormationFromAnalysis(item.opponent_lineup_analysis, item.formation);
}

function viewFullLineup(tacticId, tab = 'own', displayNum = 1) {
  const query = { num: String(displayNum) };
  if (tab === 'opponent') {
    query.tab = 'opponent';
  }
  router.push({ path: `/lineup/${tacticId}`, query });
}

function openPitchBuilder(mode) {
  tacticDraft.coachClub = isAdmin.value ? (tacticDraft.coachClub || 'FC Barcelona') : coachClub.value;
  tacticDraft.opponent = tacticDraft.coachClub === 'FC Barcelona' ? 'Real Madrid' : 'FC Barcelona';
  tacticDraft.builderMode = mode;
  router.push('/lineup-builder');
}

function resolveOwner(item) {
  if (item.owner_username && item.owner_email) {
    return `${item.owner_username} (${item.owner_email})`;
  }
  if (item.owner_email) return item.owner_email;
  const matched = underworkingCoaches.value.find((u) => u.id === item.owner_id);
  if (matched) {
    return matched.username ? `${matched.username} (${matched.email})` : matched.email;
  }
  return `Coach #${item.owner_id}`;
}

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

async function fetchProfileAndTelemetry() {
  const meRes = await fetch('/api/v1/auth/me', { credentials: 'include' });
  if (meRes.ok) {
    const meBody = await meRes.json();
    currentUser.value = meBody.data || meBody;
    if (!isAdmin.value && !tacticDraft.editingId) {
      tacticDraft.coachClub = currentUser.value.club || 'FC Barcelona';
      tacticDraft.opponent = tacticDraft.coachClub === 'FC Barcelona' ? 'Real Madrid' : 'FC Barcelona';
    }
  }

  if (isAdmin.value) {
    const [whoRes, coachesRes] = await Promise.all([
      fetch('/api/v1/whoami', { credentials: 'include' }),
      fetch('/api/v1/auth/admin/users', { credentials: 'include' }),
    ]);
    if (whoRes.ok) {
      const whoBody = await whoRes.json();
      whoami.value = whoBody.data || whoBody;
    }
    if (coachesRes.ok) {
      const coachesBody = await coachesRes.json();
      underworkingCoaches.value = coachesBody.data || [];
    }
  }
}

async function assignCoach() {
  assignMessage.value = '';
  assigningCoach.value = true;
  try {
    const res = await fetch('/api/v1/auth/admin/assign-coach', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({ coach_email: coachEmailToAssign.value }),
    });
    const body = await res.json();
    if (!res.ok) {
      assignMessage.value = body.detail || body.message || 'Could not assign coach.';
      return;
    }
    assignMessage.value = body.message || 'Underworking coach assigned.';
    coachEmailToAssign.value = '';
    await fetchProfileAndTelemetry();
    await fetchTactics();
  } catch {
    assignMessage.value = 'Unable to reach server.';
  } finally {
    assigningCoach.value = false;
  }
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

async function refreshAll() {
  await fetchProfileAndTelemetry();
  await fetchTactics();
}

async function createTactic() {
  error.value = '';
  success.value = '';
  const hasSecret = Boolean((tacticDraft.secret_lineup || '').trim());
  const hasOpponent = Boolean((tacticDraft.opponent_lineup_analysis || '').trim());
  if (!hasSecret && !hasOpponent) {
    error.value = `Build a ${coachClub.value} Secret Lineup or a ${rivalClub.value} Opponent Lineup before saving.`;
    return;
  }
  const resolvedTitle =
    (tacticDraft.title || '').trim() ||
    (hasSecret
      ? `${coachClub.value} ${tacticDraft.formation || '4-3-3'} Match Plan`
      : `${rivalClub.value} Opponent Analysis`);

  submitting.value = true;
  try {
    const res = await fetch('/api/v1/tactics', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        title: resolvedTitle,
        opponent: rivalClub.value,
        formation: tacticDraft.formation || '4-3-3',
        notes: tacticDraft.notes,
        secret_lineup: hasSecret ? tacticDraft.secret_lineup.trim() : null,
        opponent_lineup_analysis: hasOpponent ? tacticDraft.opponent_lineup_analysis.trim() : null,
        status: tacticDraft.status,
      }),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.detail || body.message || 'Failed to save tactic';
      return;
    }
    success.value = `${coachClub.value} tactic saved.`;
    resetTacticDraft(coachClub.value);
    await fetchTactics();
  } catch {
    error.value = 'Unable to reach server';
  } finally {
    submitting.value = false;
  }
}

function startAdminEdit(item) {
  error.value = '';
  success.value = '';
  tacticDraft.editingId = item.id;
  tacticDraft.ownerLabel = resolveOwner(item);
  tacticDraft.coachClub = item.owner_club || (item.opponent === 'Real Madrid' ? 'FC Barcelona' : 'Real Madrid');
  tacticDraft.title = item.title;
  tacticDraft.opponent = item.opponent;
  tacticDraft.formation = item.formation;
  tacticDraft.notes = item.notes || '';
  tacticDraft.secret_lineup = item.secret_lineup;
  tacticDraft.opponent_lineup_analysis = item.opponent_lineup_analysis || '';
  tacticDraft.status = item.status;
  tacticDraft.ownPlayersBySlot = hydrateSlotsFromLineup(item.formation, item.secret_lineup);
  tacticDraft.opponentPlayersBySlot = hydrateSlotsFromLineup(item.formation, item.opponent_lineup_analysis || '');
}

function cancelAdminEdit() {
  resetTacticDraft(coachClub.value);
  error.value = '';
}

async function updateCoachTactic() {
  if (!tacticDraft.editingId) return;
  error.value = '';
  success.value = '';
  submitting.value = true;
  try {
    const res = await fetch(`/api/v1/tactics/${tacticDraft.editingId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        title: tacticDraft.title,
        opponent: tacticDraft.opponent,
        formation: tacticDraft.formation,
        notes: tacticDraft.notes,
        secret_lineup: tacticDraft.secret_lineup,
        opponent_lineup_analysis: tacticDraft.opponent_lineup_analysis || '',
        status: tacticDraft.status,
      }),
    });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.detail || body.message || 'Failed to update coach tactic';
      return;
    }
    const updatedId = tacticDraft.editingId;
    resetTacticDraft(coachClub.value);
    success.value = `Underworking coach plan #${updatedId} updated by Head Manager.`;
    await fetchTactics();
  } catch {
    error.value = 'Unable to reach server';
  } finally {
    submitting.value = false;
  }
}

async function deleteOwnLineup(item) {
  error.value = '';
  if (item.opponent_lineup_analysis && item.opponent_lineup_analysis.trim()) {
    const res = await fetch(`/api/v1/tactics/${item.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({ secret_lineup: '' }),
    });
    if (res.ok) {
      await fetchTactics();
    } else {
      error.value = 'Failed to delete lineup';
    }
    return;
  }
  await deleteTactic(item.id);
}

async function deleteOpponentLineup(item) {
  error.value = '';
  if (item.secret_lineup && item.secret_lineup.trim()) {
    const res = await fetch(`/api/v1/tactics/${item.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify({
        opponent_lineup_analysis: '',
      }),
    });
    if (res.ok) {
      if (tacticDraft.editingId === item.id) {
        tacticDraft.opponent_lineup_analysis = '';
        tacticDraft.opponentPlayersBySlot = {};
      }
      await fetchTactics();
    } else {
      error.value = 'Failed to delete opponent lineup';
    }
    return;
  }
  await deleteTactic(item.id);
}

async function deleteTactic(id) {
  if (tacticDraft.editingId === id) {
    resetTacticDraft(coachClub.value);
  }
  const res = await fetch(`/api/v1/tactics/${id}`, {
    method: 'DELETE',
    credentials: 'include',
  });
  if (res.ok) {
    await fetchTactics();
  }
}

onMounted(refreshAll);
</script>
