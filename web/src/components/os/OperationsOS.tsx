import { useEffect, useState, type SyntheticEvent } from 'react';
import { Lock, RefreshCw, Settings, ShieldCheck, LogOut, Mail, Layers, DollarSign, Clock } from 'lucide-react';
import { fetchAndDecryptVault } from '../../lib/cryptoVault';
import { DEFAULT_WORKER_URL } from '../../lib/ephemerisSync';
import { useOsStore, type VaultState } from './useOsStore';
import EphemerisPanel from './EphemerisPanel';
import AurumFinancePanel from './AurumFinancePanel';

type OsTab = 'ephemeris' | 'aurum' | 'pipeline' | 'fleet';

export default function OperationsOS() {
  const { unlocked, vault, cloudCfg, syncStatus, syncMessage, lastSyncedAt, setUnlocked, lock, setCloudCfg, pullCloud } =
    useOsStore();

  const [passphrase, setPassphrase] = useState('');
  const [unlocking, setUnlocking] = useState(false);
  const [authError, setAuthError] = useState('');
  const [tab, setTab] = useState<OsTab>('ephemeris');
  const [showSyncModal, setShowSyncModal] = useState(false);
  const [urlInput, setUrlInput] = useState(DEFAULT_WORKER_URL);
  const [tokInput, setTokInput] = useState('');

  // Cross-device foreground & Mobile Safari BFCache instant refresh
  useEffect(() => {
    if (!unlocked) return;
    const onVisible = () => {
      if (document.visibilityState === 'visible') void pullCloud(true);
    };
    const onPageShow = () => void pullCloud(true);
    const onOnline = () => void pullCloud(true);
    const onFocus = () => void pullCloud(false);

    document.addEventListener('visibilitychange', onVisible);
    window.addEventListener('pageshow', onPageShow);
    window.addEventListener('online', onOnline);
    window.addEventListener('focus', onFocus);
    const timer = window.setInterval(() => {
      if (document.visibilityState === 'visible') void pullCloud(false);
    }, 20_000);

    return () => {
      document.removeEventListener('visibilitychange', onVisible);
      window.removeEventListener('pageshow', onPageShow);
      window.removeEventListener('online', onOnline);
      window.removeEventListener('focus', onFocus);
      window.clearInterval(timer);
    };
  }, [unlocked, pullCloud]);

  const handleUnlock = async (e: SyntheticEvent<HTMLFormElement>) => {
    e.preventDefault();
    setUnlocking(true);
    setAuthError('');
    try {
      const decrypted = await fetchAndDecryptVault<VaultState>('/assets/private/skilltree_os.bin', passphrase);
      setUnlocked(decrypted);
      setPassphrase('');
    } catch (err) {
      setAuthError(err instanceof Error ? err.message : 'Unable to decrypt vault.');
    } finally {
      setUnlocking(false);
    }
  };

  if (!unlocked) {
    return (
      <div className="mx-auto max-w-md py-12">
        <div className="surface-card p-7 space-y-5">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[var(--gold-soft)] text-[var(--gold)]">
              <Lock className="h-5 w-5" />
            </div>
            <div>
              <h1 className="font-serif-editorial text-2xl font-semibold">Operations Console</h1>
              <p className="text-xs text-[var(--ink-3)]">Private owner workspace · Local WebCrypto decryption</p>
            </div>
          </div>

          <form onSubmit={handleUnlock} className="space-y-4">
            <div>
              <label htmlFor="os-passphrase" className="block text-xs font-mono-tech uppercase text-[var(--ink-3)] mb-1.5">
                Passphrase
              </label>
              <input
                id="os-passphrase"
                type="password"
                value={passphrase}
                onChange={(e) => setPassphrase(e.target.value)}
                required
                minLength={8}
                autoComplete="current-password"
                placeholder="Enter vault passphrase"
                className="w-full rounded-xl border border-[var(--line)] bg-[var(--bg)] px-3.5 py-2.5 text-sm text-[var(--ink)] focus:border-[var(--line-strong)] focus:outline-none"
              />
            </div>

            {authError && <p className="text-xs font-mono-tech text-[var(--rose)]">{authError}</p>}

            <button type="submit" disabled={unlocking} className="btn-gold w-full">
              {unlocking ? 'Decrypting locally...' : 'Open Console'}
            </button>
          </form>
        </div>
      </div>
    );
  }

  const syncTimeStr = lastSyncedAt
    ? new Date(lastSyncedAt).toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
    : '';
  const opps = vault?.opportunities || [];
  const clusters = vault?.clusters || [];

  return (
    <div className="space-y-6">
      {/* Top Executive Command Bar */}
      <header className="surface-card p-4 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-3">
          <ShieldCheck className="h-5 w-5 text-[var(--emerald)]" />
          <div>
            <h1 className="font-serif-editorial text-2xl font-semibold leading-none">Periastra Operations OS</h1>
            <p className="text-xs font-mono-tech text-[var(--ink-3)] mt-1">
              React 19 · CRDT Cross-Device Sync · {syncStatus === 'live' ? `Cloud Live · ${syncTimeStr} ✓` : syncMessage || 'Ready'}
            </p>
          </div>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => void pullCloud(true)}
            className="btn-ghost !py-1.5 !px-3 !text-xs font-mono-tech cursor-pointer"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${syncStatus === 'syncing' ? 'animate-spin text-[var(--gold)]' : ''}`} />
            Sync Now
          </button>
          <button
            type="button"
            onClick={() => {
              setUrlInput(cloudCfg?.url || DEFAULT_WORKER_URL);
              setTokInput(cloudCfg?.token || '');
              setShowSyncModal(true);
            }}
            className="btn-ghost !py-1.5 !px-3 !text-xs font-mono-tech cursor-pointer"
          >
            <Settings className="h-3.5 w-3.5" />
            {cloudCfg ? 'Gateway' : 'Connect Sync'}
          </button>
          <button
            type="button"
            onClick={lock}
            className="btn-ghost !py-1.5 !px-3 !text-xs font-mono-tech text-[var(--ink-3)] hover:text-[var(--rose)] cursor-pointer"
          >
            <LogOut className="h-3.5 w-3.5" />
            Lock
          </button>
        </div>
      </header>

      {/* Pillar Tabs */}
      <nav className="flex flex-wrap gap-2" aria-label="Operations Pillars">
        {(
          [
            ['ephemeris', '00 · Ephemeris Hours', Clock],
            ['aurum', '01 · Aurum Treasury', DollarSign],
            ['pipeline', `03 · Parallax Deals (${opps.length})`, Mail],
            ['fleet', `06 · Agent Fleet (${clusters.length})`, Layers],
          ] as const
        ).map(([id, label, Icon]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-mono-tech transition cursor-pointer ${
              tab === id
                ? 'bg-[var(--gold)] text-[#110f0d] font-semibold'
                : 'border border-[var(--line)] bg-[var(--bg-card)] text-[var(--ink-2)] hover:border-[var(--line-strong)]'
            }`}
          >
            <Icon className="h-3.5 w-3.5" />
            {label}
          </button>
        ))}
      </nav>

      {tab === 'ephemeris' && <EphemerisPanel />}
      {tab === 'aurum' && <AurumFinancePanel />}

      {tab === 'pipeline' && (
        <section className="surface-card p-5 space-y-4">
          <h2 className="font-serif-editorial text-2xl font-semibold">Scored Advisory &amp; Freelance Pipeline</h2>
          <div className="space-y-2.5">
            {opps.slice(0, 25).map((o) => {
              const mailHref = o.contact_email
                ? `https://mail.google.com/mail/?view=cm&fs=1&to=${encodeURIComponent(o.contact_email)}&su=${encodeURIComponent(`Technical note — ${o.title}`)}`
                : undefined;
              return (
                <div key={o.id} className="rounded-xl border border-[var(--line)] p-4 flex flex-wrap items-center justify-between gap-3">
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center gap-2 font-mono-tech text-xs">
                      <span className="text-[var(--gold)] font-bold">[{o.fit_score}/100]</span>
                      <span className="text-[var(--ink)] font-semibold">{o.org}</span>
                      <span className="text-[var(--ink-3)]">· {o.source}</span>
                    </div>
                    <p className="text-sm text-[var(--ink-2)] mt-0.5">{o.title}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    {mailHref && (
                      <a href={mailHref} target="_blank" rel="noreferrer" className="btn-gold !py-1.5 !px-3 !text-xs">
                        Compose Gmail ↗
                      </a>
                    )}
                    {o.url && (
                      <a href={o.url} target="_blank" rel="noreferrer" className="btn-ghost !py-1.5 !px-3 !text-xs">
                        Role ↗
                      </a>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </section>
      )}

      {tab === 'fleet' && (
        <section className="grid gap-4 md:grid-cols-2">
          {clusters.map((c) => (
            <div key={c.id} className="surface-card p-5 space-y-2.5">
              <div className="flex items-center justify-between">
                <h2 className="font-serif-editorial text-xl font-semibold">{c.name}</h2>
                <span className="pill-badge">{c.agents?.length ?? 0} agents</span>
              </div>
              <div className="space-y-1.5">
                {(c.agents || []).map((a) => (
                  <div key={a.id} className="flex items-center justify-between text-xs border-t border-[var(--line)] pt-1.5">
                    <span className="text-[var(--ink-2)]">{a.name}</span>
                    <span className="font-mono-tech text-[11px] text-[var(--emerald)]">{a.status ?? 'active'}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </section>
      )}

      {showSyncModal && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4"
          onClick={() => setShowSyncModal(false)}
        >
          <form
            onClick={(e) => e.stopPropagation()}
            onSubmit={(e) => {
              e.preventDefault();
              setCloudCfg({ url: urlInput, token: tokInput });
              setShowSyncModal(false);
            }}
            className="surface-card w-full max-w-md p-6 space-y-4 bg-[var(--bg-elev)]"
          >
            <h2 className="font-serif-editorial text-2xl font-semibold">Cloud Sync Gateway</h2>
            <div>
              <label className="block text-xs font-mono-tech text-[var(--ink-3)] mb-1">Worker URL</label>
              <input
                type="url"
                value={urlInput}
                onChange={(e) => setUrlInput(e.target.value)}
                required
                className="w-full rounded-lg border border-[var(--line)] bg-[var(--bg)] px-3 py-2 text-xs font-mono-tech"
              />
            </div>
            <div>
              <label className="block text-xs font-mono-tech text-[var(--ink-3)] mb-1">OS Sync Token</label>
              <input
                type="password"
                value={tokInput}
                onChange={(e) => setTokInput(e.target.value)}
                required
                className="w-full rounded-lg border border-[var(--line)] bg-[var(--bg)] px-3 py-2 text-xs font-mono-tech"
              />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" onClick={() => setShowSyncModal(false)} className="btn-ghost !text-xs">Cancel</button>
              <button type="submit" className="btn-gold !text-xs">Save &amp; Sync</button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
