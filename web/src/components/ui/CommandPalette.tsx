import { useEffect, useMemo, useState } from 'react';
import { Search, X, ArrowRight } from 'lucide-react';

export interface SearchItem {
  title: string;
  subtitle: string;
  href: string;
  category: string;
}

export default function CommandPalette({ items }: { items: SearchItem[] }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');

  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setOpen((v) => !v);
      } else if (e.key === 'Escape') {
        setOpen(false);
      }
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items.slice(0, 12);
    return items
      .filter(
        (it) =>
          it.title.toLowerCase().includes(q) ||
          it.subtitle.toLowerCase().includes(q) ||
          it.category.toLowerCase().includes(q)
      )
      .slice(0, 14);
  }, [items, query]);

  return (
    <>
      <button
        type="button"
        onClick={() => setOpen(true)}
        aria-label="Search site, papers, and 44 solvers (Command K)"
        className="flex items-center gap-2 rounded-lg border border-[var(--line)] bg-[var(--bg-card)] px-2.5 py-1.5 text-xs text-[var(--ink-2)] hover:border-[var(--line-strong)] hover:text-[var(--ink)] transition-colors cursor-pointer"
      >
        <Search className="h-3.5 w-3.5 text-[var(--gold)]" />
        <span className="hidden sm:inline">Search</span>
        <kbd className="rounded bg-[var(--bg)] px-1.5 py-0.5 font-mono-tech text-[10px] text-[var(--ink-3)] border border-[var(--line)]">
          ⌘K
        </kbd>
      </button>

      {open && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-black/75 backdrop-blur-sm p-4 pt-[12vh]"
          onClick={() => setOpen(false)}
        >
          <div
            className="w-full max-w-xl overflow-hidden rounded-2xl border border-[var(--line-strong)] bg-[var(--bg-elev)] shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-3 border-b border-[var(--line)] px-4 py-3">
              <Search className="h-4 w-4 text-[var(--gold)] shrink-0" />
              <input
                type="text"
                autoFocus
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search 44 solvers, publications, projects, research notes..."
                className="w-full bg-transparent text-sm text-[var(--ink)] placeholder:text-[var(--ink-3)] focus:outline-none"
              />
              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label="Close search"
                className="rounded-md p-1 text-[var(--ink-3)] hover:text-[var(--ink)] cursor-pointer"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="max-h-[58vh] overflow-y-auto divide-y divide-[var(--line)]">
              {filtered.length === 0 ? (
                <div className="p-8 text-center text-sm text-[var(--ink-3)]">
                  No matches for &ldquo;{query}&rdquo;.
                </div>
              ) : (
                filtered.map((it, idx) => (
                  <a
                    key={`${it.href}-${idx}`}
                    href={it.href}
                    onClick={() => setOpen(false)}
                    className="flex items-center justify-between gap-4 px-4 py-3 hover:bg-[var(--gold-soft)] transition-colors"
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-2">
                        <span className="rounded border border-[var(--line)] px-1.5 py-0.5 font-mono-tech text-[10px] uppercase text-[var(--gold)]">
                          {it.category}
                        </span>
                        <span className="truncate text-sm font-medium text-[var(--ink)]">{it.title}</span>
                      </div>
                      <p className="mt-0.5 truncate text-xs text-[var(--ink-3)]">{it.subtitle}</p>
                    </div>
                    <ArrowRight className="h-3.5 w-3.5 shrink-0 text-[var(--ink-3)]" />
                  </a>
                ))
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
