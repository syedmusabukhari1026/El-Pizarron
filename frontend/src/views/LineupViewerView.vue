<template>
  <div class="pitch-page lineup-viewer-page">
    <div v-if="loading" class="viewer-state-box">
      Loading 2D tactical lineup sheet...
    </div>

    <div v-else-if="error" class="viewer-state-box">
      <div class="alert-error">{{ error }}</div>
      <button type="button" class="clasico-back-btn" @click="router.push('/tactics')">
        <span class="back-btn-icon" aria-hidden="true">
          <svg viewBox="0 0 20 20" width="16" height="16" fill="none">
            <path
              d="M12.5 4.5L7 10L12.5 15.5"
              stroke="currentColor"
              stroke-width="2.3"
              stroke-linecap="round"
              stroke-linejoin="round"
            />
          </svg>
        </span>
        <span class="back-btn-text">Back to Tactical Board</span>
      </button>
    </div>

    <template v-else-if="tactic">
      <div class="pitch-topbar viewer-topbar">
        <div class="viewer-title-block">
          <div class="viewer-club-row">
            <ClubLogo :club="activeClubName" :size="40" />
            <div>
              <h2>{{ tactic.title }}</h2>
              <p class="subtitle viewer-meta-line">
                <span><strong>Club:</strong> {{ activeClubName }}</span>
                <span class="meta-sep">·</span>
                <span><strong>Opponent:</strong> {{ tactic.opponent }}</span>
                <span class="meta-sep">·</span>
                <span><strong>Formation:</strong> {{ activeFormation }}</span>
                <span class="meta-sep">·</span>
                <span :class="['badge', tactic.status === 'READY' ? 'badge-ready' : 'badge-draft']">
                  {{ tactic.status }}
                </span>
              </p>
            </div>
          </div>
        </div>

        <div class="pitch-controls">
          <div v-if="tactic.opponent_lineup_analysis" class="mode-toggle-group">
            <button
              type="button"
              :class="['mode-tab-btn', activeTab === 'own' ? 'mode-tab-active' : '']"
              @click="activeTab = 'own'"
            >
              Secret Starting XI ({{ ownClubName }})
            </button>
            <button
              type="button"
              :class="['mode-tab-btn', activeTab === 'opponent' ? 'mode-tab-active-opp' : '']"
              @click="activeTab = 'opponent'"
            >
              Opponent Guess XI ({{ tactic.opponent }})
            </button>
          </div>
          <button type="button" class="clasico-back-btn" @click="router.push('/tactics')">
            <span class="back-btn-icon" aria-hidden="true">
              <svg viewBox="0 0 20 20" width="16" height="16" fill="none">
                <path
                  d="M12.5 4.5L7 10L12.5 15.5"
                  stroke="currentColor"
                  stroke-width="2.3"
                  stroke-linecap="round"
                  stroke-linejoin="round"
                />
              </svg>
            </span>
            <span class="back-btn-text">Back to Tactical Board</span>
          </button>
        </div>
      </div>

      <div
        :class="['analysis-rule-banner', activeTab === 'opponent' ? 'analysis-banner-opp' : 'analysis-banner-own']"
      >
        <template v-if="activeTab === 'opponent'">
          <strong>OPPONENT GUESS ANALYSIS:</strong> Predicted {{ tactic.opponent }} XI saved for match plan #{{ displayNum }}.
        </template>
        <template v-else>
          <strong>SECRET STARTING LINEUP:</strong> Encrypted {{ ownClubName }} Starting XI decrypted from PostgreSQL for match plan #{{ displayNum }}.
        </template>
      </div>

      <div class="stadium-2d-board viewer-pitch-board">
        <div class="formation-corner">
          <div class="formation-corner-header">
            <ClubLogo :club="activeClubName" :size="30" />
            <div>
              <div class="formation-corner-code">{{ pitchData.code }}</div>
              <div class="formation-corner-sub">{{ pitchData.subtitle }} · {{ activeClubName.toUpperCase() }}</div>
            </div>
          </div>
        </div>

        <div class="pitch-2d-field">
          <div class="halfway-line"></div>
          <div class="center-circle"></div>
          <div class="box-top"></div>
          <div class="box-top-six"></div>
          <div class="arc-top"></div>
          <div class="box-bottom"></div>
          <div class="box-bottom-six"></div>
          <div class="penalty-spot-bottom"></div>
          <div class="arc-bottom"></div>

          <div class="pitch-2d-rows">
            <div
              v-for="(row, rIdx) in pitchData.lines"
              :key="rIdx"
              class="pitch-2d-row"
            >
              <div
                v-for="slot in row"
                :key="slot.key"
                class="slot-2d-item"
                :class="{ 'slot-lift': slot.lift }"
              >
                <div class="jersey-static">
                  <svg viewBox="0 0 64 58" class="jersey-svg" aria-hidden="true">
                    <template v-if="slot.pos === 'GK'">
                      <path
                        d="M18 6 L26 2 L38 2 L46 6 L60 16 L53 26 L46 21 L46 54 L18 54 L18 21 L11 26 L4 16 Z"
                        fill="#e5e7eb"
                        stroke="#374151"
                        stroke-width="2"
                      />
                      <path d="M18 21 L11 26 L4 16 L18 6 Z" fill="#cbd5e1" />
                      <path d="M46 21 L53 26 L60 16 L46 6 Z" fill="#cbd5e1" />
                      <path d="M25 3 Q32 10 39 3" fill="none" stroke="#1f2937" stroke-width="2.2" />
                    </template>
                    <template v-else-if="kitTheme === 'barca'">
                      <path
                        d="M18 6 L26 2 L38 2 L46 6 L60 16 L53 26 L46 21 L46 54 L18 54 L18 21 L11 26 L4 16 Z"
                        fill="#004d98"
                        stroke="#091326"
                        stroke-width="2"
                      />
                      <rect x="23" y="4" width="6" height="49" fill="#a50044" />
                      <rect x="35" y="4" width="6" height="49" fill="#a50044" />
                      <path d="M25 3 Q32 10 39 3" fill="none" stroke="#febe10" stroke-width="2.2" />
                    </template>
                    <template v-else>
                      <path
                        d="M18 6 L26 2 L38 2 L46 6 L60 16 L53 26 L46 21 L46 54 L18 54 L18 21 L11 26 L4 16 Z"
                        fill="#ffffff"
                        stroke="#1e293b"
                        stroke-width="2"
                      />
                      <path d="M18 6 L26 2 M46 6 L38 2" stroke="#febe10" stroke-width="2.5" />
                      <path d="M25 3 Q32 10 39 3" fill="none" stroke="#00529f" stroke-width="2.2" />
                    </template>
                  </svg>
                </div>

                <div class="viewer-slot-caption">
                  <span class="pos-white-text">{{ slot.pos }}</span>
                  <span v-if="slotsMap[slot.key]" class="assigned-player-pill viewer-player-pill">
                    {{ slotsMap[slot.key] }}
                  </span>
                  <span v-else class="viewer-empty-slot">Unassigned</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="viewer-roster-panel">
        <div class="viewer-roster-header">
          <div>
            <h3>Matchday Sheet Summary</h3>
            <p class="subtitle">
              <strong>Tactical Notes:</strong> {{ tactic.notes || 'No tactical notes attached.' }}
            </p>
          </div>
          <span v-if="tactic.owner_email" class="scope-pill scope-user">
            Coach: {{ tactic.owner_email }}
          </span>
        </div>

        <div class="roster-chips-grid">
          <div v-for="(entry, idx) in parsedEntries" :key="idx" class="roster-chip">
            <span class="roster-chip-pos">{{ entry.pos }}</span>
            <span class="roster-chip-name">{{ entry.name }}</span>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import ClubLogo from '../components/ClubLogo.vue';
import {
  buildPitchData,
  hydrateSlotsFromLineup,
  parseLineupEntries,
  extractFormationFromAnalysis,
} from '../stores/tacticDraft';

const route = useRoute();
const router = useRouter();

const tactic = ref(null);
const loading = ref(true);
const error = ref('');
const activeTab = ref(route.query.tab === 'opponent' ? 'opponent' : 'own');
const displayNum = computed(() => route.query.num || 1);

const ownClubName = computed(() => {
  if (!tactic.value) return 'FC Barcelona';
  if (tactic.value.owner_club) return tactic.value.owner_club;
  return tactic.value.opponent === 'Real Madrid' ? 'FC Barcelona' : 'Real Madrid';
});

const activeClubName = computed(() => {
  if (!tactic.value) return 'FC Barcelona';
  return activeTab.value === 'opponent' ? tactic.value.opponent : ownClubName.value;
});

const kitTheme = computed(() => {
  const name = (activeClubName.value || '').toLowerCase();
  return name.includes('barca') || name.includes('barcelona') ? 'barca' : 'madrid';
});

const activeLineupString = computed(() => {
  if (!tactic.value) return '';
  return activeTab.value === 'opponent'
    ? (tactic.value.opponent_lineup_analysis || '')
    : (tactic.value.secret_lineup || '');
});

const activeFormation = computed(() => {
  if (!tactic.value) return '4-3-3';
  if (activeTab.value === 'opponent') {
    return extractFormationFromAnalysis(tactic.value.opponent_lineup_analysis, tactic.value.formation);
  }
  return tactic.value.formation || '4-3-3';
});

const pitchData = computed(() => buildPitchData(activeFormation.value));
const slotsMap = computed(() => hydrateSlotsFromLineup(activeFormation.value, activeLineupString.value));
const parsedEntries = computed(() => parseLineupEntries(activeLineupString.value));

async function loadTactic() {
  loading.value = true;
  error.value = '';
  try {
    const res = await fetch(`/api/v1/tactics/${route.params.id}`, { credentials: 'include' });
    const body = await res.json();
    if (!res.ok) {
      error.value = body.detail || body.message || 'Unable to load tactical lineup.';
      return;
    }
    tactic.value = body.data || body;
    if (route.query.tab === 'opponent' && tactic.value.opponent_lineup_analysis) {
      activeTab.value = 'opponent';
    } else {
      activeTab.value = 'own';
    }
  } catch {
    error.value = 'Unable to reach server.';
  } finally {
    loading.value = false;
  }
}

onMounted(loadTactic);
watch(() => route.params.id, loadTactic);
</script>
