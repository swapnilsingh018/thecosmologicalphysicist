import { Fragment, useCallback, useEffect, useMemo, useRef, useState } from 'react';
import ErrorBoundary from './ErrorBoundary';

interface SearchEntry {
  group: string;
  title: string;
  sub?: string;
  tag?: string;
  href?: string;
  keywords?: string;
  actionId?: 'theme' | 'inspect' | 'print';
}

interface CommandPaletteProps {
  searchIndex: string;
}

function resolveHref(href: string): string {
  if (/^https?:\/\//i.test(href) || href.startsWith('mailto:') || href.startsWith('#') || href.startsWith('/')) {
    return href;
  }
  return `/${href}`;
}

function scoreEntry(it: SearchEntry, tokens: string[]): number {
  if (!tokens.length) return 1;
  const hay = `${it.title} ${it.sub ?? ''} ${it.tag ?? ''} ${it.keywords ?? ''}`.toLowerCase();
  const titleLow = it.title.toLowerCase();
  let score = 0;
  for (const tok of tokens) {
    const idx = hay.indexOf(tok);
    if (idx === -1) return 0;
    score += titleLow.includes(tok) ? 4 : 1;
    if (idx === 0) score += 2;
  }
  return score;
}

const QUICK_ACTIONS: SearchEntry[] = [
  {
    group: 'Quick actions',
    title: 'Scope a Sprint / Project Brief',
    sub: 'Open 1-click engagement templates (CoolOps, PNN, RLVR, Guard, CFD Audit)',
    tag: 'Hire',
    href: '/services#architecture-matrix',
  },
  {
    group: 'Quick actions',
    title: 'Toggle light / dark theme',
    sub: 'Switch between matte obsidian and warm paper theme',
    tag: 'Action',
    actionId: 'theme',
  },
  {
    group: 'Quick actions',
    title: 'Toggle Physics Inspect Mode',
    sub: 'Live FPS, viewport, and interactive canvas telemetry HUD',
    tag: 'Shift+I',
    actionId: 'inspect',
  },
  {
    group: 'Quick actions',
    title: 'Print / Save Executive Capabilities Brief (PDF)',
    sub: 'Open clean print-formatted briefing view',
    tag: 'PDF',
    actionId: 'print',
  },
];

function CommandPaletteInner({ searchIndex }: CommandPaletteProps) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');
  const [activeIdx, setActiveIdx] = useState(0);
  const [entries, setEntries] = useState<SearchEntry[] | null>(null);
  const [solverCount, setSolverCount] = useState(44);
  const [inspectOn, setInspectOn] = useState(false);
  const [inspectStats, setInspectStats] = useState({ fps: 60, vp: '', info: '' });

  const inputRef = useRef<HTMLInputElement | null>(null);
  const listRef = useRef<HTMLUListElement | null>(null);

  const loadIndex = useCallback(async () => {
    if (entries !== null) return;
    try {
      const resp = await fetch(searchIndex);
      if (resp.ok) {
        const data = (await resp.json()) as { items?: SearchEntry[] } | SearchEntry[];
        const raw = Array.isArray(data) ? data : Array.isArray(data?.items) ? data.items : [];
        const wbN = raw.filter((it) => typeof it?.href === 'string' && it.href.startsWith('workbench/')).length + 4;
        if (wbN > 4) setSolverCount(wbN);
        setEntries([...raw, ...QUICK_ACTIONS]);
        return;
      }
    } catch {
      // Fall back to quick actions if offline
    }
    setEntries([...QUICK_ACTIONS]);
  }, [entries, searchIndex]);

  const openPalette = useCallback(() => {
    setOpen(true);
    setQuery('');
    setActiveIdx(0);
    void loadIndex();
  }, [loadIndex]);

  const closePalette = useCallback(() => {
    setOpen(false);
  }, []);

  const runAction = useCallback(
    (actionId: SearchEntry['actionId']) => {
      closePalette();
      if (actionId === 'theme') {
        document.querySelector<HTMLButtonElement>('[data-theme-toggle]')?.click();
      } else if (actionId === 'inspect') {
        setInspectOn((prev) => !prev);
      } else if (actionId === 'print') {
        window.setTimeout(() => window.print(), 120);
      }
    },
    [closePalette]
  );

  // Sync body scroll lock and focus input when opened
  useEffect(() => {
    document.body.classList.toggle('nav-open', open);
    if (open) {
      const raf = requestAnimationFrame(() => inputRef.current?.focus());
      return () => cancelAnimationFrame(raf);
    }
    return undefined;
  }, [open]);

  // Listen to custom event from SiteHeader + legacy [data-open-cmdk] / [data-toggle-inspect] buttons + keyboard shortcuts
  useEffect(() => {
    const onOpenEv = () => openPalette();
    window.addEventListener('periastra:open-cmdk', onOpenEv);

    const onDocClick = (e: MouseEvent) => {
      const target = e.target as HTMLElement | null;
      if (!target) return;
      if (target.closest('[data-toggle-inspect]')) {
        setInspectOn((prev) => !prev);
      } else if (target.closest('[data-open-cmdk]') && !target.closest('[data-react-managed="true"]')) {
        openPalette();
      }
    };
    document.addEventListener('click', onDocClick);

    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      const tag = target?.tagName || '';
      const typing = tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || Boolean(target?.isContentEditable);

      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setOpen((prev) => {
          if (!prev) {
            setQuery('');
            setActiveIdx(0);
            void loadIndex();
          }
          return !prev;
        });
        return;
      }
      if (!typing && e.key === '/' && !open) {
        e.preventDefault();
        openPalette();
        return;
      }
      if (!typing && e.shiftKey && e.key.toLowerCase() === 'i' && !open) {
        e.preventDefault();
        setInspectOn((prev) => !prev);
      }
    };
    document.addEventListener('keydown', onKeyDown);

    return () => {
      window.removeEventListener('periastra:open-cmdk', onOpenEv);
      document.removeEventListener('click', onDocClick);
      document.removeEventListener('keydown', onKeyDown);
    };
  }, [loadIndex, open, openPalette]);

  // Inspect Mode telemetry rAF loop (only runs when explicitly toggled via Shift+I)
  useEffect(() => {
    document.body.classList.toggle('inspect-mode', inspectOn);
    if (!inspectOn) return undefined;
    let rafId = 0;
    let frames = 0;
    let lastT = performance.now();

    const tick = (now: number) => {
      frames += 1;
      if (now - lastT >= 500) {
        const fps = Math.round((frames * 1000) / (now - lastT));
        const canvases = document.querySelectorAll('canvas').length;
        const svgs = document.querySelectorAll('main svg').length;
        const theme = document.documentElement.dataset.theme || 'dark';
        const maxScroll = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        const pct = Math.round((window.scrollY / maxScroll) * 100);
        setInspectStats({
          fps,
          vp: `${window.innerWidth}×${window.innerHeight}`,
          info: `Theme: ${theme} · Canvases: ${canvases} · Figures: ${svgs} · Scroll: ${pct}%`,
        });
        frames = 0;
        lastT = now;
      }
      rafId = requestAnimationFrame(tick);
    };
    rafId = requestAnimationFrame(tick);
    return () => {
      cancelAnimationFrame(rafId);
      document.body.classList.remove('inspect-mode');
    };
  }, [inspectOn]);

  const filtered = useMemo(() => {
    const pool = entries ?? QUICK_ACTIONS;
    const tokens = query.trim().toLowerCase().split(/\s+/).filter(Boolean);
    const scored = tokens.length
      ? pool
          .map((it) => ({ it, s: scoreEntry(it, tokens) }))
          .filter((x) => x.s > 0)
          .sort((a, b) => b.s - a.s)
          .slice(0, 24)
      : [
          ...pool.filter((it) => it.group === 'Periastra Labs' && it.tag === 'Flagship').slice(0, 4),
          ...pool.filter((it) => it.group === 'Core Pages').slice(0, 5),
          ...QUICK_ACTIONS,
        ].map((it) => ({ it, s: 1 }));

    const grouped = new Map<string, SearchEntry[]>();
    for (const { it } of scored) {
      const g = it.group || '';
      const arr = grouped.get(g) ?? [];
      arr.push(it);
      grouped.set(g, arr);
    }
    const flat: SearchEntry[] = [];
    grouped.forEach((arr) => flat.push(...arr));
    return flat;
  }, [entries, query]);

  useEffect(() => {
    setActiveIdx(0);
  }, [query]);

  // Keyboard navigation while palette is open
  useEffect(() => {
    if (!open) return undefined;
    const onNavKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        e.preventDefault();
        closePalette();
      } else if (e.key === 'ArrowDown' && filtered.length) {
        e.preventDefault();
        setActiveIdx((prev) => (prev + 1) % filtered.length);
      } else if (e.key === 'ArrowUp' && filtered.length) {
        e.preventDefault();
        setActiveIdx((prev) => (prev - 1 + filtered.length) % filtered.length);
      } else if (e.key === 'Enter' && filtered.length) {
        e.preventDefault();
        const sel = filtered[activeIdx];
        if (!sel) return;
        if (sel.actionId) {
          runAction(sel.actionId);
        } else if (sel.href) {
          closePalette();
          window.location.href = resolveHref(sel.href);
        }
      }
    };
    document.addEventListener('keydown', onNavKey);
    return () => document.removeEventListener('keydown', onNavKey);
  }, [activeIdx, closePalette, filtered, open, runAction]);

  // Keep active row scrolled into view
  useEffect(() => {
    if (!open || !listRef.current) return;
    const activeEl = listRef.current.querySelector<HTMLElement>('[aria-selected="true"]');
    activeEl?.scrollIntoView({ block: 'nearest' });
  }, [activeIdx, open]);

  const placeholder = entries
    ? `Search ${entries.length - QUICK_ACTIONS.length} entries, ${solverCount} solvers, CoolOps, PNN, RLVR, Guard, arXiv…`
    : 'Search 44 solvers, CoolOps, PNN, RLVR, Guard, scope sprints, 33 papers, arXiv…';

  let lastGroup = '';

  return (
    <>
      {inspectOn && (
        <aside className="inspect-hud" aria-label="Physics telemetry overlay">
          <div>
            <strong>INSPECT MODE</strong> · <span>{inspectStats.fps} fps</span> · <span>{inspectStats.vp}</span>
            <button type="button" onClick={() => setInspectOn(false)}>
              Off
            </button>
          </div>
          <div>{inspectStats.info}</div>
        </aside>
      )}

      {open && (
        <div
          className="cmdk-backdrop"
          onClick={(e) => {
            if (e.target === e.currentTarget) closePalette();
          }}
        >
          <div className="cmdk-dialog" role="dialog" aria-modal="true" aria-label="Search site, publications, solvers and actions">
            <div className="cmdk-head">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <circle cx="11" cy="11" r="7" />
                <path d="M20 20l-3.5-3.5" />
              </svg>
              <input
                ref={inputRef}
                className="cmdk-input"
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder={placeholder}
                autoComplete="off"
                spellCheck={false}
              />
              <button className="cmdk-esc" type="button" onClick={closePalette}>
                ESC
              </button>
            </div>

            <ul ref={listRef} className="cmdk-list" role="listbox">
              {filtered.length === 0 ? (
                <li className="cmdk-empty">
                  No matches for &ldquo;{query}&rdquo;. Try &ldquo;CoolOps&rdquo;, &ldquo;PNN&rdquo;, &ldquo;RLVR&rdquo;, &ldquo;Guard&rdquo;, &ldquo;scope&rdquo;, &ldquo;thermal&rdquo;, or &ldquo;arXiv&rdquo;.
                </li>
              ) : (
                filtered.map((it, idx) => {
                  const showGroup = Boolean(it.group && it.group !== lastGroup);
                  if (showGroup) lastGroup = it.group;
                  const selected = idx === activeIdx;
                  const itemKey = `${it.group}-${it.title}-${idx}`;

                  return (
                    <Fragment key={itemKey}>
                      {showGroup && <li className="cmdk-group-lbl">{it.group}</li>}
                      <li>
                        {it.href ? (
                          <a
                            className="cmdk-item"
                            role="option"
                            aria-selected={selected}
                            href={resolveHref(it.href)}
                            onMouseEnter={() => setActiveIdx(idx)}
                            onClick={closePalette}
                          >
                            <span className="cmdk-item-main">
                              <span className="cmdk-item-title">{it.title}</span>
                              {it.sub && <span className="cmdk-item-sub">{it.sub}</span>}
                            </span>
                            {it.tag && <span className="cmdk-item-tag">{it.tag}</span>}
                          </a>
                        ) : (
                          <div
                            className="cmdk-item"
                            role="option"
                            aria-selected={selected}
                            onMouseEnter={() => setActiveIdx(idx)}
                            onClick={() => runAction(it.actionId)}
                          >
                            <span className="cmdk-item-main">
                              <span className="cmdk-item-title">{it.title}</span>
                              {it.sub && <span className="cmdk-item-sub">{it.sub}</span>}
                            </span>
                            {it.tag && <span className="cmdk-item-tag">{it.tag}</span>}
                          </div>
                        )}
                      </li>
                    </Fragment>
                  );
                })
              )}
            </ul>

            <div className="cmdk-foot">
              <span>
                <kbd>↑</kbd>
                <kbd>↓</kbd> navigate · <kbd>↵</kbd> open · <kbd>ESC</kbd> close
              </span>
              <span>
                Press <kbd>Shift</kbd>+<kbd>I</kbd> for Inspect Mode
              </span>
            </div>
          </div>
        </div>
      )}
    </>
  );
}

export default function CommandPalette(props: CommandPaletteProps) {
  return (
    <ErrorBoundary>
      <CommandPaletteInner {...props} />
    </ErrorBoundary>
  );
}
