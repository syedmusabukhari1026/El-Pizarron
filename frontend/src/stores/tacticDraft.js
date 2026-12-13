import { reactive } from 'vue';

const PRESET_FORMATIONS = {
  '4-3-3': {
    subtitle: 'FLAT',
    rows: [
      [
        { pos: 'LW', lift: false },
        { pos: 'ST', lift: true },
        { pos: 'RW', lift: false },
      ],
      [
        { pos: 'LCM', lift: true },
        { pos: 'CM', lift: false },
        { pos: 'RCM', lift: true },
      ],
      [
        { pos: 'LB', lift: true },
        { pos: 'LCB', lift: false },
        { pos: 'RCB', lift: false },
        { pos: 'RB', lift: true },
      ],
    ],
  },
  '4-2-3-1': {
    subtitle: 'WIDE',
    rows: [
      [{ pos: 'ST', lift: false }],
      [
        { pos: 'LAM', lift: false },
        { pos: 'CAM', lift: false },
        { pos: 'RAM', lift: false },
      ],
      [
        { pos: 'LDM', lift: false },
        { pos: 'RDM', lift: false },
      ],
      [
        { pos: 'LB', lift: true },
        { pos: 'LCB', lift: false },
        { pos: 'RCB', lift: false },
        { pos: 'RB', lift: true },
      ],
    ],
  },
  '4-4-2': {
    subtitle: 'FLAT',
    rows: [
      [
        { pos: 'LS', lift: false },
        { pos: 'RS', lift: false },
      ],
      [
        { pos: 'LM', lift: true },
        { pos: 'LCM', lift: false },
        { pos: 'RCM', lift: false },
        { pos: 'RM', lift: true },
      ],
      [
        { pos: 'LB', lift: true },
        { pos: 'LCB', lift: false },
        { pos: 'RCB', lift: false },
        { pos: 'RB', lift: true },
      ],
    ],
  },
  '3-4-3': {
    subtitle: 'FLAT',
    rows: [
      [
        { pos: 'LW', lift: false },
        { pos: 'ST', lift: true },
        { pos: 'RW', lift: false },
      ],
      [
        { pos: 'LM', lift: true },
        { pos: 'LCM', lift: false },
        { pos: 'RCM', lift: false },
        { pos: 'RM', lift: true },
      ],
      [
        { pos: 'LCB', lift: false },
        { pos: 'CB', lift: false },
        { pos: 'RCB', lift: false },
      ],
    ],
  },
  '3-5-2': {
    subtitle: 'ATTACK',
    rows: [
      [
        { pos: 'LS', lift: false },
        { pos: 'RS', lift: false },
      ],
      [{ pos: 'CAM', lift: false }],
      [
        { pos: 'LM', lift: true },
        { pos: 'LCM', lift: false },
        { pos: 'RCM', lift: false },
        { pos: 'RM', lift: true },
      ],
      [
        { pos: 'LCB', lift: false },
        { pos: 'CB', lift: false },
        { pos: 'RCB', lift: false },
      ],
    ],
  },
  '4-1-2-1-2': {
    subtitle: 'NARROW',
    rows: [
      [
        { pos: 'LS', lift: false },
        { pos: 'RS', lift: false },
      ],
      [{ pos: 'CAM', lift: false }],
      [
        { pos: 'LCM', lift: false },
        { pos: 'RCM', lift: false },
      ],
      [{ pos: 'CDM', lift: false }],
      [
        { pos: 'LB', lift: true },
        { pos: 'LCB', lift: false },
        { pos: 'RCB', lift: false },
        { pos: 'RB', lift: true },
      ],
    ],
  },
  '5-3-2': {
    subtitle: 'HOLDING',
    rows: [
      [
        { pos: 'LS', lift: false },
        { pos: 'RS', lift: false },
      ],
      [
        { pos: 'LCM', lift: true },
        { pos: 'CM', lift: false },
        { pos: 'RCM', lift: true },
      ],
      [
        { pos: 'LWB', lift: true },
        { pos: 'LCB', lift: false },
        { pos: 'CB', lift: false },
        { pos: 'RCB', lift: false },
        { pos: 'RWB', lift: true },
      ],
    ],
  },
};

function genericLineLabels(count, lineIndex, totalLines) {
  if (lineIndex === totalLines - 1) {
    if (count === 3) return [{ pos: 'LCB', lift: false }, { pos: 'CB', lift: false }, { pos: 'RCB', lift: false }];
    if (count === 4) return [{ pos: 'LB', lift: true }, { pos: 'LCB', lift: false }, { pos: 'RCB', lift: false }, { pos: 'RB', lift: true }];
    if (count === 5) return [{ pos: 'LWB', lift: true }, { pos: 'LCB', lift: false }, { pos: 'CB', lift: false }, { pos: 'RCB', lift: false }, { pos: 'RWB', lift: true }];
  }
  if (lineIndex === 0) {
    if (count === 1) return [{ pos: 'ST', lift: false }];
    if (count === 2) return [{ pos: 'LS', lift: false }, { pos: 'RS', lift: false }];
    if (count === 3) return [{ pos: 'LW', lift: false }, { pos: 'ST', lift: true }, { pos: 'RW', lift: false }];
  }
  if (count === 1) return [{ pos: 'CAM', lift: false }];
  if (count === 2) return [{ pos: 'LCM', lift: false }, { pos: 'RCM', lift: false }];
  if (count === 3) return [{ pos: 'LCM', lift: true }, { pos: 'CM', lift: false }, { pos: 'RCM', lift: true }];
  if (count === 4) return [{ pos: 'LM', lift: true }, { pos: 'LCM', lift: false }, { pos: 'RCM', lift: false }, { pos: 'RM', lift: true }];
  return Array.from({ length: count }, (_, idx) => ({ pos: `MID${idx + 1}`, lift: false }));
}

export function buildPitchData(formationInput) {
  const clean = (formationInput || '').trim().split(' ')[0] || '4-3-3';
  let subtitle = 'LINEUP';
  let outfieldRows;

  if (PRESET_FORMATIONS[clean]) {
    subtitle = PRESET_FORMATIONS[clean].subtitle;
    outfieldRows = PRESET_FORMATIONS[clean].rows;
  } else {
    const nums = clean
      .split('-')
      .map((n) => parseInt(n, 10))
      .filter((n) => Number.isFinite(n) && n > 0 && n <= 6);

    if (nums.length >= 2) {
      const topToBottom = [...nums].reverse();
      outfieldRows = topToBottom.map((count, idx) =>
        genericLineLabels(count, idx, topToBottom.length)
      );
    } else {
      subtitle = PRESET_FORMATIONS['4-3-3'].subtitle;
      outfieldRows = PRESET_FORMATIONS['4-3-3'].rows;
    }
  }

  const lines = outfieldRows.map((row, rowIdx) =>
    row.map((item, colIdx) => ({
      key: `${rowIdx}-${colIdx}-${item.pos}`,
      pos: item.pos,
      lift: item.lift,
    }))
  );

  lines.push([{ key: 'gk-0-GK', pos: 'GK', lift: false }]);
  return { code: clean.toUpperCase(), subtitle, lines };
}

export function parseLineupEntries(lineupString) {
  if (!lineupString) return [];
  const cleanLineup = lineupString.replace(/^\[[^\]]+\]\s*/, '');
  const parts = cleanLineup.split('|').map((s) => s.trim()).filter(Boolean);
  return parts.map((part, idx) => {
    const colonIdx = part.indexOf(':');
    if (colonIdx !== -1) {
      return {
        pos: part.slice(0, colonIdx).trim().toUpperCase(),
        name: part.slice(colonIdx + 1).trim(),
      };
    }
    return { pos: `P${idx + 1}`, name: part };
  }).filter((e) => e.name);
}

export function extractFormationFromAnalysis(analysisString, fallbackFormation = '4-3-3') {
  if (!analysisString) return fallbackFormation || '4-3-3';
  const match = analysisString.match(/\[[^\]]*·\s*([0-9]+(?:-[0-9]+)+)\]/);
  if (match && match[1]) return match[1];
  return fallbackFormation || '4-3-3';
}

export function hydrateSlotsFromLineup(formation, lineupString) {
  const pitch = buildPitchData(formation);
  const flatSlots = pitch.lines.flat();
  const mapped = {};
  if (!lineupString) return mapped;

  const entries = parseLineupEntries(lineupString);
  const unmatched = [];
  for (const entry of entries) {
    const match = flatSlots.find((s) => s.pos === entry.pos && !mapped[s.key]);
    if (match) {
      mapped[match.key] = entry.name;
    } else {
      unmatched.push(entry);
    }
  }
  for (const entry of unmatched) {
    const emptySlot = flatSlots.find((s) => !mapped[s.key]);
    if (emptySlot) {
      mapped[emptySlot.key] = entry.name;
    }
  }
  return mapped;
}

export const tacticDraft = reactive({
  editingId: null,
  ownerLabel: '',
  coachClub: 'FC Barcelona',
  builderMode: 'own', // 'own' = Coach's own Club XI | 'opponent' = Opponent Lineup Slots Mentioned (Your Guess) Analysis
  title: '',
  opponent: 'Real Madrid',
  formation: '4-3-3',
  opponentFormation: '4-3-3',
  notes: '',
  secret_lineup: '',
  opponent_lineup_analysis: '',
  status: 'READY',
  ownPlayersBySlot: {},
  opponentPlayersBySlot: {},
});

export function resetTacticDraft(coachClub = 'FC Barcelona') {
  const resolvedClub = coachClub || 'FC Barcelona';
  tacticDraft.editingId = null;
  tacticDraft.ownerLabel = '';
  tacticDraft.coachClub = resolvedClub;
  tacticDraft.builderMode = 'own';
  tacticDraft.title = '';
  tacticDraft.opponent = resolvedClub === 'FC Barcelona' ? 'Real Madrid' : 'FC Barcelona';
  tacticDraft.formation = '4-3-3';
  tacticDraft.opponentFormation = '4-3-3';
  tacticDraft.notes = '';
  tacticDraft.secret_lineup = '';
  tacticDraft.opponent_lineup_analysis = '';
  tacticDraft.status = 'READY';
  tacticDraft.ownPlayersBySlot = {};
  tacticDraft.opponentPlayersBySlot = {};
}
