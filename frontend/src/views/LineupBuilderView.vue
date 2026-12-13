<template>
  <div class="pitch-page">
    <div class="pitch-header-toprow">
      <div class="card-title-with-logo">
        <ClubLogo :club="activeClubName" :size="40" />
        <div>
          <h2>
            {{
              isOpponentAnalysis
                ? `Opponent Lineup Slots Mentioned (Your Guess) Analysis · ${activeClubName}`
                : `${activeClubName} Secret Starting Lineup Builder`
            }}
          </h2>
          <p class="subtitle pitch-header-sub">
            <template v-if="isOpponentAnalysis">
              Analyzing predicted <strong>{{ activeClubName }}</strong> XI — saving writes exclusively to
              <strong>Opponent Lineup Slots Mentioned (Your Guess) Analysis</strong>.
            </template>
            <template v-else>
              <strong>{{ activeClubName }}</strong> Coach Mode — only <strong>{{ activeClubName }}</strong> lineups can be saved to your <strong>Secret Starting Lineup</strong>.
            </template>
          </p>
        </div>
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

    <div class="pitch-controls pitch-controls-bar">
      <div class="mode-toggle-group">
        <button
          type="button"
          :class="['mode-tab-btn', !isOpponentAnalysis ? 'mode-tab-active' : '']"
          @click="switchBuilderMode('own')"
        >
          My {{ ownClubName }} Lineup
        </button>
        <button
          type="button"
          :class="['mode-tab-btn', isOpponentAnalysis ? 'mode-tab-active-opp' : '']"
          @click="switchBuilderMode('opponent')"
        >
          {{ rivalClubName }} Guess Analysis
        </button>
      </div>

      <div class="pitch-inline-inputs">
        <label class="inline-control inline-control-title">
          <span>Match Plan Title</span>
          <input
            v-model.trim="tacticDraft.title"
            :placeholder="isOpponentAnalysis ? `${rivalClubName} Scout Report` : `${ownClubName} Match Plan`"
          />
        </label>

        <label class="inline-control">
          <span>Formation</span>
          <input
            v-model.trim="localFormation"
            placeholder="4-3-3"
            @change="syncFormation"
          />
        </label>
      </div>
    </div>

    <div v-if="saveError" class="alert-error">{{ saveError }}</div>

    <div
      :class="['analysis-rule-banner', isOpponentAnalysis ? 'analysis-banner-opp' : 'analysis-banner-own']"
    >
      <template v-if="isOpponentAnalysis">
        OPPONENT ANALYSIS MODE ({{ rivalClubName }}): Clicking Save stores these predicted slots into
        <strong>Opponent Lineup Slots Mentioned (Your Guess) Analysis</strong>.
      </template>
      <template v-else>
        CLUB STARTING XI MODE ({{ ownClubName }}): Locked to {{ ownClubName }} kit. Switch to
        <strong>{{ rivalClubName }} Guess Analysis</strong> above to analyze the rival XI.
      </template>
    </div>

    <div class="stadium-2d-board" @click="closeEditor">
      <div class="formation-corner">
        <div class="formation-corner-header">
          <ClubLogo :club="activeClubName" :size="28" />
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
              <button
                type="button"
                class="jersey-btn"
                :title="`Click to set ${slot.pos} player`"
                @click.stop="openEditor(slot.key)"
              >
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
              </button>

              <div v-if="activeSlotKey === slot.key" class="inline-name-box" @click.stop>
                <span class="box-pos-tag">{{ slot.pos }}</span>
                <input
                  ref="slotInputRef"
                  v-model.trim="editingName"
                  type="text"
                  :placeholder="`Enter ${slot.pos} name`"
                  @keyup.enter="saveSlotName(slot.key)"
                  @keyup.esc="closeEditor"
                />
                <button type="button" class="box-ok-btn" @click="saveSlotName(slot.key)">OK</button>
              </div>

              <button
                v-else
                type="button"
                class="pos-text-trigger"
                @click.stop="openEditor(slot.key)"
              >
                <span class="pos-white-text">{{ slot.pos }}</span>
                <span v-if="activeSlotsMap[slot.key]" class="assigned-player-pill">
                  {{ activeSlotsMap[slot.key] }}
                </span>
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="pitch-footer-bar">
      <div class="pitch-footer-left">
        <button type="button" class="secondary" @click="autoFillPreset">
          Auto-Fill {{ activeClubName }} XI
        </button>
        <button type="button" class="secondary" @click="clearAllPlayers">
          Clear All
        </button>
      </div>
      <div class="pitch-footer-right">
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
        <button type="button" class="secondary" @click="applyToDraftOnly">
          Apply to Form Only
        </button>
        <button type="button" class="primary apply-btn" :disabled="savingLineup" @click="saveLineupDirectly">
          {{
            savingLineup
              ? 'Saving Lineup...'
              : isOpponentAnalysis
                ? `Save ${rivalClubName} Opponent Lineup (${assignedCount}/11)`
                : `Save ${ownClubName} Secret Lineup (${assignedCount}/11)`
          }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, nextTick } from 'vue';
import { useRouter } from 'vue-router';
import ClubLogo from '../components/ClubLogo.vue';
import { tacticDraft, resetTacticDraft, buildPitchData } from '../stores/tacticDraft';

const router = useRouter();
const isOpponentAnalysis = computed(() => tacticDraft.builderMode === 'opponent');
const ownClubName = computed(() => tacticDraft.coachClub || 'FC Barcelona');
const rivalClubName = computed(() => (ownClubName.value === 'FC Barcelona' ? 'Real Madrid' : 'FC Barcelona'));
const activeClubName = computed(() => (isOpponentAnalysis.value ? rivalClubName.value : ownClubName.value));
const kitTheme = computed(() => (activeClubName.value === 'FC Barcelona' ? 'barca' : 'madrid'));

const localFormation = ref(
  isOpponentAnalysis.value
    ? (tacticDraft.opponentFormation || tacticDraft.formation || '4-3-3')
    : (tacticDraft.formation || '4-3-3')
);

const activeSlotsMap = computed(() =>
  isOpponentAnalysis.value ? tacticDraft.opponentPlayersBySlot : tacticDraft.ownPlayersBySlot
);

const activeSlotKey = ref(null);
const editingName = ref('');
const slotInputRef = ref(null);
const savingLineup = ref(false);
const saveError = ref('');

const pitchData = computed(() => buildPitchData(localFormation.value));

const assignedCount = computed(() => {
  const flatKeys = new Set(pitchData.value.lines.flat().map((s) => s.key));
  return Object.entries(activeSlotsMap.value).filter(
    ([k, v]) => flatKeys.has(k) && v && v.trim()
  ).length;
});

function switchBuilderMode(mode) {
  if (activeSlotKey.value) {
    saveSlotName(activeSlotKey.value);
  }
  tacticDraft.builderMode = mode;
  localFormation.value =
    mode === 'opponent'
      ? (tacticDraft.opponentFormation || tacticDraft.formation || '4-3-3')
      : (tacticDraft.formation || '4-3-3');
}

function syncFormation() {
  const val = localFormation.value || '4-3-3';
  if (isOpponentAnalysis.value) {
    tacticDraft.opponentFormation = val;
  } else {
    tacticDraft.formation = val;
  }
}

async function openEditor(slotKey) {
  activeSlotKey.value = slotKey;
  editingName.value = activeSlotsMap.value[slotKey] || '';
  await nextTick();
  const el = Array.isArray(slotInputRef.value) ? slotInputRef.value[0] : slotInputRef.value;
  if (el) {
    el.focus();
    el.select();
  }
}

function closeEditor() {
  if (activeSlotKey.value && editingName.value) {
    activeSlotsMap.value[activeSlotKey.value] = editingName.value;
  }
  activeSlotKey.value = null;
  editingName.value = '';
}

function saveSlotName(slotKey) {
  if (editingName.value) {
    activeSlotsMap.value[slotKey] = editingName.value;
  } else {
    delete activeSlotsMap.value[slotKey];
  }
  activeSlotKey.value = null;
  editingName.value = '';
}

function clearAllPlayers() {
  if (isOpponentAnalysis.value) {
    tacticDraft.opponentPlayersBySlot = {};
  } else {
    tacticDraft.ownPlayersBySlot = {};
  }
  activeSlotKey.value = null;
  editingName.value = '';
}

function autoFillPreset() {
  const barcaNames = ['Raphinha', 'Lewandowski', 'Yamal', 'Pedri', 'De Jong', 'Olmo', 'Balde', 'Cubarsi', 'Araujo', 'Kounde', 'Ter Stegen'];
  const madridNames = ['Vinicius Jr', 'Mbappe', 'Rodrygo', 'Bellingham', 'Tchouameni', 'Valverde', 'Mendy', 'Rudiger', 'Militao', 'Carvajal', 'Courtois'];
  const pool = kitTheme.value === 'barca' ? barcaNames : madridNames;

  const flatSlots = pitchData.value.lines.flat();
  const updated = {};
  flatSlots.forEach((slot, idx) => {
    updated[slot.key] = pool[idx % pool.length];
  });
  if (isOpponentAnalysis.value) {
    tacticDraft.opponentPlayersBySlot = updated;
  } else {
    tacticDraft.ownPlayersBySlot = updated;
  }
  activeSlotKey.value = null;
}

function collectOrderedLineup() {
  if (activeSlotKey.value) {
    saveSlotName(activeSlotKey.value);
  }
  syncFormation();

  return pitchData.value.lines
    .flat()
    .map((slot) => {
      const name = (activeSlotsMap.value[slot.key] || '').trim();
      return name ? `${slot.pos}: ${name}` : null;
    })
    .filter(Boolean);
}

function applyToDraftOnly() {
  saveError.value = '';
  const ordered = collectOrderedLineup();
  if (ordered.length > 0) {
    if (isOpponentAnalysis.value) {
      tacticDraft.opponent_lineup_analysis = `[${rivalClubName.value} Guess · ${pitchData.value.code}] ${ordered.join(' | ')}`;
    } else {
      tacticDraft.secret_lineup = ordered.join(' | ');
      tacticDraft.opponent = rivalClubName.value;
    }
  }
  router.push('/tactics');
}

async function saveLineupDirectly() {
  saveError.value = '';
  const ordered = collectOrderedLineup();
  if (ordered.length === 0) {
    saveError.value = `Add at least one player on the 2D pitch (or click Auto-Fill ${activeClubName.value} XI) before saving.`;
    return;
  }

  if (isOpponentAnalysis.value) {
    tacticDraft.opponent_lineup_analysis = `[${rivalClubName.value} Guess · ${pitchData.value.code}] ${ordered.join(' | ')}`;
  } else {
    tacticDraft.secret_lineup = ordered.join(' | ');
    tacticDraft.opponent = rivalClubName.value;
  }

  const resolvedTitle =
    (tacticDraft.title || '').trim() ||
    (isOpponentAnalysis.value
      ? `${rivalClubName.value} ${pitchData.value.code} Opponent Analysis`
      : `${ownClubName.value} ${pitchData.value.code} Match Plan`);

  savingLineup.value = true;
  try {
    const isEditingExisting = Boolean(tacticDraft.editingId);
    const url = isEditingExisting ? `/api/v1/tactics/${tacticDraft.editingId}` : '/api/v1/tactics';
    const method = isEditingExisting ? 'PUT' : 'POST';

    const payload = {
      title: resolvedTitle,
      opponent: rivalClubName.value,
      formation: tacticDraft.formation || pitchData.value.code || '4-3-3',
      notes: tacticDraft.notes || null,
      secret_lineup: (tacticDraft.secret_lineup || '').trim() || null,
      opponent_lineup_analysis: (tacticDraft.opponent_lineup_analysis || '').trim() || null,
      status: tacticDraft.status || 'READY',
    };

    const res = await fetch(url, {
      method,
      headers: { 'Content-Type': 'application/json' },
      credentials: 'include',
      body: JSON.stringify(payload),
    });
    const body = await res.json();
    if (!res.ok) {
      saveError.value = body.detail || body.message || 'Could not save lineup to database.';
      return;
    }

    resetTacticDraft(ownClubName.value);
    router.push('/tactics');
  } catch {
    saveError.value = 'Unable to reach server while saving lineup.';
  } finally {
    savingLineup.value = false;
  }
}
</script>
