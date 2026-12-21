import { useCallback, useEffect, useState } from 'react';
import ErrorBoundary from './ErrorBoundary';

interface SiteHeaderProps {
  currentPath: string;
  transparent?: boolean;
}

const NAV_LINKS = [
  { href: '/research', label: 'Research' },
  { href: '/lab', label: 'Periastra Labs' },
  { href: '/studio', label: 'Studio' },
  { href: '/workbench', label: 'Workbench' },
  { href: '/about', label: 'About' },
];

function applyDocumentTheme(next: 'dark' | 'light') {
  if (typeof document === 'undefined') return;
  document.documentElement.dataset.theme = next;
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', next === 'light' ? '#f9f5ec' : '#000000');
  document.querySelectorAll<HTMLIFrameElement>('.lab-frame iframe, iframe[data-theme-sync]').forEach((frame) => {
    try {
      const doc = frame.contentDocument;
      if (doc?.documentElement) doc.documentElement.dataset.theme = next;
    } catch {
      // Cross-origin iframe
    }
  });
  window.dispatchEvent(new CustomEvent('themechange', { detail: next }));
  try {
    localStorage.setItem('theme', next);
  } catch {
    // Storage unavailable
  }
}

function SiteHeaderInner({ currentPath, transparent = false }: SiteHeaderProps) {
  const [menuOpen, setMenuOpen] = useState(false);
  const [isSolid, setIsSolid] = useState(!transparent);
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');

  const isCurrent = (href: string) =>
    currentPath === href || (href !== '/' && currentPath.startsWith(`${href}/`));

  // Sync initial theme from <html data-theme> set before paint
  useEffect(() => {
    const initial = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
    setTheme(initial);
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute('content', initial === 'light' ? '#f9f5ec' : '#000000');
  }, []);

  // Scroll-aware transparent-to-solid header transition on landing page
  useEffect(() => {
    if (!transparent) {
      setIsSolid(true);
      return;
    }
    const onScroll = () => setIsSolid(window.scrollY > 32);
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    return () => window.removeEventListener('scroll', onScroll);
  }, [transparent]);

  // Body scroll lock & Escape / desktop resize cleanup for mobile menu
  useEffect(() => {
    document.body.classList.toggle('nav-open', menuOpen);
    if (!menuOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setMenuOpen(false);
    };
    const mq = window.matchMedia('(min-width: 1081px)');
    const onMq = (e: MediaQueryListEvent) => {
      if (e.matches) setMenuOpen(false);
    };
    document.addEventListener('keydown', onKey);
    mq.addEventListener('change', onMq);
    return () => {
      document.removeEventListener('keydown', onKey);
      mq.removeEventListener('change', onMq);
      document.body.classList.remove('nav-open');
    };
  }, [menuOpen]);

  // Keep state synced if theme is toggled via Command Palette
  useEffect(() => {
    const onThemeChange = (ev: Event) => {
      const detail = (ev as CustomEvent<string>).detail;
      if (detail === 'light' || detail === 'dark') setTheme(detail);
    };
    window.addEventListener('themechange', onThemeChange);
    return () => window.removeEventListener('themechange', onThemeChange);
  }, []);

  const handleToggleTheme = useCallback(() => {
    const cur = document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
    const next: 'dark' | 'light' = cur === 'light' ? 'dark' : 'light';
    setTheme(next);
    applyDocumentTheme(next);
  }, []);

  const handleOpenCmdk = useCallback(() => {
    setMenuOpen(false);
    window.dispatchEvent(new CustomEvent('periastra:open-cmdk'));
  }, []);

  const headerClass = [
    'site-header',
    isSolid && transparent ? 'is-solid' : '',
    menuOpen ? 'is-open' : '',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <header
      className={headerClass}
      data-react-managed="true"
      {...(transparent ? { 'data-transparent': '' } : {})}
    >
      <div className="wrap">
        <a className="site-name" href="/" data-astro-prefetch>
          Swapnil Kumar Singh
        </a>

        <button
          className="menu-toggle"
          type="button"
          aria-expanded={menuOpen}
          aria-controls="site-nav"
          onClick={() => setMenuOpen((prev) => !prev)}
        >
          <i aria-hidden="true" />
          <span>{menuOpen ? 'Close' : 'Menu'}</span>
        </button>

        <nav className="site-nav" id="site-nav" aria-label="Main">
          <ul>
            {NAV_LINKS.map((item) => (
              <li key={item.href}>
                <a
                  href={item.href}
                  data-astro-prefetch
                  aria-current={isCurrent(item.href) ? 'page' : undefined}
                  onClick={() => setMenuOpen(false)}
                >
                  {item.label}
                </a>
              </li>
            ))}

            <li className="cmd-trigger-item nav-util-start">
              <button
                className="cmd-trigger"
                type="button"
                data-open-cmdk
                aria-label="Search site, papers, and solvers (Command K)"
                onClick={handleOpenCmdk}
              >
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <circle cx="11" cy="11" r="7" />
                  <path d="M20 20l-3.5-3.5" />
                </svg>
                <kbd>⌘K</kbd>
              </button>
            </li>

            <li className="theme-item">
              <button
                className="theme-toggle"
                type="button"
                data-theme-toggle
                aria-label="Switch between light and dark theme"
                aria-pressed={theme === 'light'}
                onClick={handleToggleTheme}
              >
                <svg className="sun" viewBox="0 0 16 16" aria-hidden="true">
                  <circle cx="8" cy="8" r="3" />
                  <path d="M8 1v1.6M8 13.4V15M1 8h1.6M13.4 8H15M3 3l1.1 1.1M11.9 11.9 13 13M3 13l1.1-1.1M11.9 4.1 13 3" />
                </svg>
                <svg className="moon" viewBox="0 0 16 16" aria-hidden="true">
                  <path d="M13.5 9.6A5.6 5.6 0 0 1 6.4 2.5a5.6 5.6 0 1 0 7.1 7.1z" />
                </svg>
              </button>
            </li>

            <li className="nav-cta-item">
              <a
                className="btn btn-primary nav-cta"
                href="/contact"
                data-astro-prefetch
                onClick={() => setMenuOpen(false)}
              >
                Contact
              </a>
            </li>
          </ul>
        </nav>
      </div>
    </header>
  );
}

export default function SiteHeader(props: SiteHeaderProps) {
  return (
    <ErrorBoundary>
      <SiteHeaderInner {...props} />
    </ErrorBoundary>
  );
}
