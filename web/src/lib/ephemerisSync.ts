/**
 * Non-destructive per-day, per-track CRDT merge & cross-device sync engine.
 * Exact TypeScript mirror of `tools/periastra_cron_worker.js` and `tools/periastra_scientist_bot.py`.
 */

export interface ProductivityEntry {
  id: string;
  date: string;
  hours: number;
  output: string;
  category: string;
  _updated_at?: number;
}

export interface MeetingItem {
  id: string;
  date: string;
  time: string;
  title: string;
  participant?: string;
  location?: string;
  done: boolean;
  _updated_at?: number;
}

export interface PriorityItem {
  id: string;
  title: string;
  due?: string;
  track?: string;
  done: boolean;
  completed_on?: string;
  _updated_at?: number;
}

export interface ScientistPlannerState {
  meetings: MeetingItem[];
  time_blocks: Record<string, unknown>[];
  weekly_timetable: Record<string, Record<string, unknown>[]>;
  priorities: PriorityItem[];
  focus_notes: Record<string, string>;
  token_completions: Record<string, Record<string, number>>;
  track_updated_at: Record<string, Record<string, number>>;
  deleted_ids: string[];
  productivity_log: ProductivityEntry[];
  notes: string;
  updated_at?: string;
}

export interface SyncMeta {
  changed_day?: string;
  changed_track?: string;
  changed_at?: number;
  deleted_ids?: string[];
}

export const DEFAULT_WORKER_URL = 'https://periastra-exact-cron.periastra-swapnil.workers.dev';

export const TRACK_SPECS = [
  { id: 'principia', name: 'Principia', sub: 'Physics Foundations & Exam Prep', dailyTarget: 6.0, wkTarget: 36.0, color: '#ebb568' },
  { id: 'horizon', name: 'Horizon', sub: 'Astrophysics & Cosmology Research', dailyTarget: 2.5, wkTarget: 15.0, color: '#a78bfa' },
  { id: 'vanguard', name: 'Vanguard', sub: 'Frontier Tech & Engineering', dailyTarget: 1.0, wkTarget: 7.0, color: '#67c4f0' },
  { id: 'night_desk', name: 'Night Desk', sub: 'AI Evaluation & Client Mandates', dailyTarget: 5.0, wkTarget: 28.0, color: '#54ba91' },
] as const;

export function emptyPlannerState(): ScientistPlannerState {
  return {
    meetings: [],
    time_blocks: [],
    weekly_timetable: { Mon: [], Tue: [], Wed: [], Thu: [], Fri: [], Sat: [], Sun: [] },
    priorities: [],
    focus_notes: {},
    token_completions: {},
    track_updated_at: {},
    deleted_ids: [],
    productivity_log: [],
    notes: '',
  };
}

export function romeDateIso(offsetDays = 0): string {
  const base = new Date(Date.now() + offsetDays * 86_400_000);
  const parts = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'Europe/Rome',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).formatToParts(base);
  const get = (t: string) => parts.find((p) => p.type === t)?.value ?? '00';
  return `${get('year')}-${get('month')}-${get('day')}`;
}

function mergeById<T extends { id?: string; _updated_at?: number }>(
  existingList: T[],
  incomingList: T[],
  deletedSet: Set<string>,
  keyFn: (it: T) => string,
  cap: number
): T[] {
  const map = new Map<string, T>();
  const order: string[] = [];
  const add = (it: T, isInc: boolean) => {
    if (!it || typeof it !== 'object') return;
    const id = String(it.id || keyFn(it)).trim();
    if (!id || deletedSet.has(id)) return;
    if (!map.has(id)) {
      map.set(id, it);
      order.push(id);
      return;
    }
    const prev = map.get(id)!;
    const prevTs = Number(prev._updated_at || 0);
    const curTs = Number(it._updated_at || 0);
    if ((isInc && curTs >= prevTs) || (!isInc && curTs > prevTs)) {
      map.set(id, { ...prev, ...it });
    }
  };
  for (const it of existingList || []) add(it, false);
  for (const it of incomingList || []) add(it, true);
  return order.map((id) => map.get(id)!).slice(-cap);
}

export function mergePlannerStates(
  existingRaw: Partial<ScientistPlannerState> | null | undefined,
  incomingRaw: Partial<ScientistPlannerState> | null | undefined,
  meta: SyncMeta = {}
): ScientistPlannerState {
  const ex = { ...emptyPlannerState(), ...(existingRaw || {}) };
  const inc = { ...emptyPlannerState(), ...(incomingRaw || {}) };
  const changedDay = String(meta.changed_day || '').slice(0, 10);
  const changedTrack = String(meta.changed_track || '');
  const changedAt = Number(meta.changed_at || 0) || Date.now();

  const deletedSet = new Set<string>([
    ...(ex.deleted_ids || []).map(String),
    ...(inc.deleted_ids || []).map(String),
    ...(meta.deleted_ids || []).map(String),
  ]);

  const allDays = Array.from(
    new Set([...Object.keys(ex.token_completions || {}), ...Object.keys(inc.token_completions || {})])
  )
    .filter((k) => /^\d{4}-\d{2}-\d{2}$/.test(k))
    .sort()
    .slice(-45);

  const mergedTok: Record<string, Record<string, number>> = {};
  const mergedTs: Record<string, Record<string, number>> = {};

  for (const dayKey of allDays) {
    const exDay = ex.token_completions?.[dayKey] || {};
    const incDay = inc.token_completions?.[dayKey] || {};
    const exTsDay = ex.track_updated_at?.[dayKey] || {};
    const incTsDay = inc.track_updated_at?.[dayKey] || {};
    const tracks = new Set([...Object.keys(exDay), ...Object.keys(incDay)]);
    const outDay: Record<string, number> = {};
    const outTsDay: Record<string, number> = {};

    for (const tid of tracks) {
      const hasEx = Object.prototype.hasOwnProperty.call(exDay, tid);
      const hasInc = Object.prototype.hasOwnProperty.call(incDay, tid);
      const exVal = Math.round(Math.max(0, Math.min(18, Number(exDay[tid] || 0))) * 10) / 10;
      const incVal = Math.round(Math.max(0, Math.min(18, Number(incDay[tid] || 0))) * 10) / 10;
      const exTs = Number(exTsDay[tid] || 0);
      let incTs = Number(incTsDay[tid] || 0);
      if (changedDay && changedTrack && dayKey === changedDay && tid === changedTrack && incTs < changedAt) {
        incTs = changedAt;
      }

      if (hasInc && incTs > 0 && incTs >= exTs) {
        outDay[tid] = incVal;
        outTsDay[tid] = incTs;
      } else if (hasEx && exTs > incTs) {
        outDay[tid] = exVal;
        outTsDay[tid] = exTs;
      } else if (hasInc && !hasEx) {
        outDay[tid] = incVal;
        if (incTs > 0) outTsDay[tid] = incTs;
      } else if (hasEx && !hasInc) {
        outDay[tid] = exVal;
        if (exTs > 0) outTsDay[tid] = exTs;
      } else {
        outDay[tid] = Math.max(exVal, incVal);
        const mx = Math.max(exTs, incTs);
        if (mx > 0) outTsDay[tid] = mx;
      }
    }
    if (Object.keys(outDay).length) mergedTok[dayKey] = outDay;
    if (Object.keys(outTsDay).length) mergedTs[dayKey] = outTsDay;
  }

  return {
    ...ex,
    ...inc,
    token_completions: mergedTok,
    track_updated_at: mergedTs,
    deleted_ids: Array.from(deletedSet).slice(-150),
    productivity_log: mergeById(
      ex.productivity_log,
      inc.productivity_log,
      deletedSet,
      (it) => `${it.date}|${it.hours}|${it.output.trim()}`,
      120
    ),
    meetings: mergeById(
      ex.meetings,
      inc.meetings,
      deletedSet,
      (it) => `${it.date}|${it.time}|${it.title.trim()}`,
      80
    ),
    priorities: mergeById(
      ex.priorities,
      inc.priorities,
      deletedSet,
      (it) => `${it.track || ''}|${it.due || ''}|${it.title.trim()}`,
      40
    ),
    focus_notes: { ...(ex.focus_notes || {}), ...(inc.focus_notes || {}) },
    notes: inc.notes || ex.notes || '',
    updated_at: new Date().toISOString(),
  };
}
