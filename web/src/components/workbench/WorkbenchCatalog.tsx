import { useMemo, useState } from 'react';
import { Search, Sparkles, Cpu } from 'lucide-react';
import { ALL_SOLVERS, type SolverDomain } from '../../lib/workbenchCatalog';

const DOMAIN_TABS: Array<{ id: 'all' | SolverDomain; label: string }> = [
  { id: 'all', label: `All (${ALL_SOLVERS.length})` },
  { id: 'thermal', label: 'Thermal & CHT' },
  { id: 'cfd', label: 'CFD & Mechanics' },
  { id: 'sciml', label: 'SciML & UQ' },
  { id: 'astro', label: 'Astro & Cosmology' },
  { id: 'quantum-mhd', label: 'Quantum & MHD' },
];

export default function WorkbenchCatalog() {
  const [query, setQuery] = useState('');
  const [domain, setDomain] = useState<'all' | SolverDomain>('all');

  const items = useMemo(() => {
    const q = query.trim().toLowerCase();
    return ALL_SOLVERS.filter((s) => {
      if (domain !== 'all' && s.domain !== domain) return false;
      if (!q) return true;
      return (
        s.title.toLowerCase().includes(q) ||
        s.summary.toLowerCase().includes(q) ||
        s.equation.toLowerCase().includes(q) ||
        s.domainLabel.toLowerCase().includes(q)
      );
    });
  }, [query, domain]);

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row gap-3 items-stretch md:items-center justify-between">
        <div className="relative flex-1 max-w-md">
          <Search className="h-4 w-4 text-[var(--ink-3)] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter 44 solvers by physics, equation, or keyword..."
            className="w-full rounded-xl border border-[var(--line)] bg-[var(--bg-card)] pl-9 pr-3 py-2 text-sm text-[var(--ink)] placeholder:text-[var(--ink-3)] focus:border-[var(--line-strong)] focus:outline-none"
          />
        </div>

        <div className="flex flex-wrap gap-1.5">
          {DOMAIN_TABS.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setDomain(t.id)}
              className={`rounded-lg px-3 py-1.5 font-mono-tech text-xs transition cursor-pointer ${
                domain === t.id
                  ? 'bg-[var(--gold)] text-[#110f0d] font-semibold'
                  : 'border border-[var(--line)] text-[var(--ink-2)] hover:border-[var(--line-strong)]'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {items.map((s) => {
          const href = s.href ?? `/workbench/${s.slug}`;
          return (
            <a key={s.slug} href={href} className="surface-card p-5 flex flex-col justify-between gap-3 group">
              <div className="space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono-tech text-[10px] uppercase tracking-wider text-[var(--gold)]">
                    {s.domainLabel}
                  </span>
                  {s.nativeKernel ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-[var(--emerald)]/15 px-2 py-0.5 font-mono-tech text-[10px] text-[var(--emerald)]">
                      <Cpu className="h-2.5 w-2.5" /> TS Float64
                    </span>
                  ) : s.flagship ? (
                    <span className="inline-flex items-center gap-1 rounded-full bg-[var(--gold-soft)] px-2 py-0.5 font-mono-tech text-[10px] text-[var(--gold)]">
                      <Sparkles className="h-2.5 w-2.5" /> Flagship
                    </span>
                  ) : null}
                </div>

                <h2 className="font-serif-editorial text-xl font-semibold text-[var(--ink)] group-hover:text-[var(--gold)] transition-colors leading-snug">
                  {s.title}
                </h2>
                <p className="text-xs text-[var(--ink-2)] leading-relaxed">{s.summary}</p>
              </div>

              <div className="pt-2.5 border-t border-[var(--line)] font-mono-tech text-[11px] text-[var(--cyan)] truncate">
                {s.equation}
              </div>
            </a>
          );
        })}
      </div>
    </div>
  );
}
