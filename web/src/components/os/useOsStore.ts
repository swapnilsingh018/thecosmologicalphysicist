import { create } from 'zustand';
import {
  DEFAULT_WORKER_URL,
  emptyPlannerState,
  mergePlannerStates,
  type ScientistPlannerState,
  type SyncMeta,
} from '../../lib/ephemerisSync';

export interface CloudSyncCfg {
  url: string;
  token: string;
}

export interface VaultState {
  cloud_sync?: CloudSyncCfg;
  scientist_planner?: Partial<ScientistPlannerState>;
  clusters?: Array<{ id: string; name: string; agents?: Array<{ id: string; name: string; role?: string; status?: string }> }>;
  opportunities?: Array<{
    id: number;
    org: string;
    title: string;
    fit_score: number;
    source: string;
    url?: string;
    contact_email?: string;
    crm_stage?: string;
    est_value_eur?: number;
  }>;
  finance?: {
    summary?: Record<string, number>;
    projects?: Array<{ name: string; client?: string; status?: string; value_usd?: number; paid_usd?: number }>;
    monthly_projection?: Array<{ month: string; base_usd?: number; expected_usd?: number; stretch_usd?: number }>;
    five_year_projection?: Array<{ year: string | number; conservative_usd?: number; base_usd?: number; upside_usd?: number }>;
  };
  workflows?: Array<{ file: string; title: string; runs_on?: string }>;
  [key: string]: unknown;
}

const PLAN_STORAGE_KEY = 'periastra_scientist_planner_v7';
const CFG_STORAGE_KEY = 'periastra_cloud_sync_v1';

function readLs<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return fallback;
  }
}

function writeLs(key: string, val: unknown): void {
  try {
    localStorage.setItem(key, JSON.stringify(val));
  } catch {}
}

interface OsStore {
  unlocked: boolean;
  vault: VaultState | null;
  planner: ScientistPlannerState;
  cloudCfg: CloudSyncCfg | null;
  syncStatus: 'idle' | 'syncing' | 'live' | 'error' | 'offline';
  syncMessage: string;
  lastSyncedAt: number | null;
  writeSeq: number;
  dirty: boolean;

  setUnlocked: (vault: VaultState) => void;
  lock: () => void;
  setCloudCfg: (cfg: CloudSyncCfg) => void;
  mutatePlanner: (updater: (cur: ScientistPlannerState) => ScientistPlannerState, meta?: SyncMeta) => void;
  pullCloud: (force?: boolean) => Promise<void>;
  pushCloud: (next: ScientistPlannerState, meta?: SyncMeta) => Promise<void>;
}

export const useOsStore = create<OsStore>((set, get) => ({
  unlocked: false,
  vault: null,
  planner: emptyPlannerState(),
  cloudCfg: null,
  syncStatus: 'idle',
  syncMessage: '',
  lastSyncedAt: null,
  writeSeq: 0,
  dirty: false,

  setUnlocked: (vault) => {
    const storedCfg = readLs<CloudSyncCfg | null>(CFG_STORAGE_KEY, null);
    const cfg =
      storedCfg?.url && storedCfg?.token
        ? storedCfg
        : vault.cloud_sync?.url && vault.cloud_sync?.token
          ? vault.cloud_sync
          : null;
    const localPlan = readLs<Partial<ScientistPlannerState> | null>(PLAN_STORAGE_KEY, null);
    const initialPlan = mergePlannerStates(vault.scientist_planner || {}, localPlan || {});
    writeLs(PLAN_STORAGE_KEY, initialPlan);
    set({
      unlocked: true,
      vault,
      planner: initialPlan,
      cloudCfg: cfg,
      syncStatus: cfg ? 'syncing' : 'idle',
    });
    if (cfg) {
      void get().pullCloud(true);
    }
  },

  lock: () => set({ unlocked: false, vault: null }),

  setCloudCfg: (cfg) => {
    const clean = { url: cfg.url.trim().replace(/\/+$/, '') || DEFAULT_WORKER_URL, token: cfg.token.trim() };
    writeLs(CFG_STORAGE_KEY, clean);
    set({ cloudCfg: clean });
    void get().pullCloud(true);
  },

  mutatePlanner: (updater, meta = {}) => {
    const cur = get().planner;
    const next = updater(structuredClone(cur));
    const seq = get().writeSeq + 1;
    writeLs(PLAN_STORAGE_KEY, next);
    set({ planner: next, writeSeq: seq, dirty: true });
    void get().pushCloud(next, meta);
  },

  pullCloud: async (force = false) => {
    let cfg = get().cloudCfg;
    if (!cfg) return;
    const lastAt = get().lastSyncedAt;
    if (!force && lastAt && Date.now() - lastAt < 3000) return;

    const startSeq = get().writeSeq;
    const wasDirty = get().dirty;
    set({ syncStatus: 'syncing', syncMessage: 'Syncing...' });

    const doFetch = async (c: CloudSyncCfg) =>
      fetch(`${c.url.replace(/\/+$/, '')}/api/ephemeris?_t=${Date.now()}`, {
        headers: { Authorization: `Bearer ${c.token}` },
        cache: 'no-store',
      });

    try {
      let res = await doFetch(cfg);
      if (res.status === 401 && get().vault?.cloud_sync?.token && get().vault?.cloud_sync?.token !== cfg.token) {
        cfg = get().vault!.cloud_sync!;
        writeLs(CFG_STORAGE_KEY, cfg);
        set({ cloudCfg: cfg });
        res = await doFetch(cfg);
      }
      if (!res.ok) {
        set({ syncStatus: 'error', syncMessage: `Sync err ${res.status}` });
        return;
      }
      const data = (await res.json()) as { ok?: boolean; scientist_planner?: Partial<ScientistPlannerState> };
      if (!data?.ok || !data.scientist_planner) return;

      const remote = data.scientist_planner;
      const local = get().planner;
      if (wasDirty || get().writeSeq !== startSeq) {
        const merged = mergePlannerStates(remote, local);
        writeLs(PLAN_STORAGE_KEY, merged);
        set({ planner: merged, syncStatus: 'live', syncMessage: 'Merged & synced', lastSyncedAt: Date.now() });
        if (JSON.stringify(merged.token_completions) !== JSON.stringify(remote.token_completions || {})) {
          void get().pushCloud(merged, {});
        } else {
          set({ dirty: false });
        }
      } else {
        const cleanRemote = mergePlannerStates(emptyPlannerState(), remote);
        writeLs(PLAN_STORAGE_KEY, cleanRemote);
        set({
          planner: cleanRemote,
          dirty: false,
          syncStatus: 'live',
          syncMessage: 'Cloud Live',
          lastSyncedAt: Date.now(),
        });
      }
    } catch {
      set({ syncStatus: 'offline', syncMessage: 'Offline (local)' });
    }
  },

  pushCloud: async (next, meta = {}) => {
    let cfg = get().cloudCfg;
    if (!cfg) {
      set({ syncStatus: 'idle', syncMessage: 'Connect Sync to push to Cloud' });
      return;
    }
    const seqAtStart = get().writeSeq;
    set({ syncStatus: 'syncing', syncMessage: 'Saving...' });

    const bodyStr = JSON.stringify({
      scientist_planner: next,
      changed_day: meta.changed_day || '',
      changed_track: meta.changed_track || '',
      changed_at: meta.changed_at || Date.now(),
      deleted_ids: meta.deleted_ids || [],
    });

    const doPost = async (c: CloudSyncCfg) =>
      fetch(`${c.url.replace(/\/+$/, '')}/api/ephemeris`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${c.token}` },
        body: bodyStr,
        keepalive: bodyStr.length < 55_000,
      });

    try {
      let res = await doPost(cfg);
      if (res.status === 401 && get().vault?.cloud_sync?.token && get().vault?.cloud_sync?.token !== cfg.token) {
        cfg = get().vault!.cloud_sync!;
        writeLs(CFG_STORAGE_KEY, cfg);
        set({ cloudCfg: cfg });
        res = await doPost(cfg);
      }
      if (!res.ok) {
        set({ syncStatus: 'error', syncMessage: `Sync err ${res.status}` });
        return;
      }
      const out = (await res.json().catch(() => null)) as { ok?: boolean; scientist_planner?: ScientistPlannerState } | null;
      if (get().writeSeq === seqAtStart) {
        const merged = out?.scientist_planner ? mergePlannerStates(emptyPlannerState(), out.scientist_planner) : next;
        writeLs(PLAN_STORAGE_KEY, merged);
        set({
          planner: merged,
          dirty: false,
          syncStatus: 'live',
          syncMessage: 'Synced to Cloud, Mobile & Telegram',
          lastSyncedAt: Date.now(),
        });
      }
    } catch {
      set({ syncStatus: 'offline', syncMessage: 'Offline (saved locally)' });
    }
  },
}));
