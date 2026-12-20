import { useMemo, useState } from 'react';
import { Copy, Check, ExternalLink, Search } from 'lucide-react';
import type { Publication } from '../../lib/content';

interface Props {
  articles: Publication[];
  preprints: Publication[];
  proceedings: Publication[];
}

function formatAuthors(authors: string[]): string {
  return authors.map((a) => (a === 'me' ? 'S. K. Singh' : a)).join(', ');
}

function buildBibtex(pub: Publication): string {
  const key = pub.id.replace(/[^a-zA-Z0-9_-]/g, '');
  const authors = pub.authors.map((a) => (a === 'me' ? 'Singh, Swapnil Kumar' : a)).join(' and ');
  return [
    `@article{${key},`,
    `  author = {${authors}},`,
    `  title = {${pub.title}},`,
    pub.venue ? `  journal = {${pub.venue}},` : '',
    pub.volume ? `  volume = {${pub.volume}},` : '',
    pub.pages ? `  pages = {${pub.pages}},` : '',
    `  year = {${pub.year}},`,
    pub.doi ? `  doi = {${pub.doi}},` : '',
    pub.arxiv ? `  eprint = {${pub.arxiv}},` : '',
    `}`,
  ]
    .filter(Boolean)
    .join('\n');
}

export default function PublicationsExplorer({ articles, preprints, proceedings }: Props) {
  const [query, setQuery] = useState('');
  const [tab, setTab] = useState<'all' | 'articles' | 'preprints' | 'proceedings'>('all');
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const combined = useMemo(() => {
    const tagged = [
      ...articles.map((p) => ({ ...p, kind: 'Peer-Reviewed' as const, group: 'articles' as const })),
      ...preprints.map((p) => ({ ...p, kind: 'Preprint' as const, group: 'preprints' as const })),
      ...proceedings.map((p) => ({ ...p, kind: 'Proceeding' as const, group: 'proceedings' as const })),
    ];
    const q = query.trim().toLowerCase();
    return tagged.filter((p) => {
      if (tab !== 'all' && p.group !== tab) return false;
      if (!q) return true;
      return (
        p.title.toLowerCase().includes(q) ||
        (p.venue || '').toLowerCase().includes(q) ||
        String(p.year).includes(q) ||
        formatAuthors(p.authors).toLowerCase().includes(q)
      );
    });
  }, [articles, preprints, proceedings, query, tab]);

  const copyBib = async (pub: Publication) => {
    try {
      await navigator.clipboard.writeText(buildBibtex(pub));
      setCopiedId(pub.id);
      setTimeout(() => setCopiedId(null), 1800);
    } catch {}
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row gap-3 items-stretch sm:items-center justify-between">
        <div className="relative flex-1 max-w-md">
          <Search className="h-4 w-4 text-[var(--ink-3)] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter by title, journal, coauthor, or year..."
            className="w-full rounded-xl border border-[var(--line)] bg-[var(--bg-card)] pl-9 pr-3 py-2 text-sm text-[var(--ink)] placeholder:text-[var(--ink-3)] focus:border-[var(--line-strong)] focus:outline-none"
          />
        </div>

        <div className="flex flex-wrap gap-1.5">
          {(
            [
              ['all', `All (${articles.length + preprints.length + proceedings.length})`],
              ['articles', `Journal (${articles.length})`],
              ['preprints', `Preprints (${preprints.length})`],
              ['proceedings', `Proceedings (${proceedings.length})`],
            ] as const
          ).map(([id, lbl]) => (
            <button
              key={id}
              type="button"
              onClick={() => setTab(id)}
              className={`rounded-lg px-3 py-1.5 text-xs font-mono-tech transition-colors cursor-pointer ${
                tab === id
                  ? 'bg-[var(--gold)] text-[#110f0d] font-semibold'
                  : 'border border-[var(--line)] text-[var(--ink-2)] hover:border-[var(--line-strong)]'
              }`}
            >
              {lbl}
            </button>
          ))}
        </div>
      </div>

      <div className="space-y-3">
        {combined.map((pub) => (
          <article key={pub.id} className="surface-card p-5 space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex items-center gap-2">
                <span className="pill-badge">{pub.kind}</span>
                <span className="font-mono-tech text-xs text-[var(--ink-3)]">
                  {pub.venue ? `${pub.venue}${pub.volume ? ` ${pub.volume}` : ''}${pub.pages ? `, ${pub.pages}` : ''}` : 'arXiv Preprint'} · {pub.year}
                </span>
              </div>
              <button
                type="button"
                onClick={() => copyBib(pub)}
                className="inline-flex items-center gap-1.5 rounded-md border border-[var(--line)] px-2.5 py-1 font-mono-tech text-[11px] text-[var(--ink-2)] hover:border-[var(--line-strong)] hover:text-[var(--gold)] cursor-pointer"
              >
                {copiedId === pub.id ? <Check className="h-3 w-3 text-[var(--emerald)]" /> : <Copy className="h-3 w-3" />}
                {copiedId === pub.id ? 'Copied BibTeX' : 'BibTeX'}
              </button>
            </div>

            <h3 className="font-serif-editorial text-xl font-semibold text-[var(--ink)] leading-snug">
              {pub.title}
            </h3>

            <p className="text-sm text-[var(--ink-2)]">{formatAuthors(pub.authors)}</p>

            <div className="flex flex-wrap items-center gap-3 pt-1 text-xs font-mono-tech">
              {pub.doi && (
                <a
                  href={`https://doi.org/${pub.doi}`}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-[var(--gold)] hover:underline"
                >
                  DOI: {pub.doi} <ExternalLink className="h-3 w-3" />
                </a>
              )}
              {pub.arxiv && (
                <a
                  href={`https://arxiv.org/abs/${pub.arxiv}`}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-[var(--cyan)] hover:underline"
                >
                  arXiv:{pub.arxiv} <ExternalLink className="h-3 w-3" />
                </a>
              )}
              {pub.project && (
                <a href={`/projects/${pub.project}`} className="text-[var(--emerald)] hover:underline">
                  Project Dossier →
                </a>
              )}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
