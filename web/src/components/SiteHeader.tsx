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

export default function SiteHeader({ currentPath, transparent = false }: SiteHeaderProps) {
  const isCurrent = (href: string) =>
    currentPath === href || (href !== '/' && currentPath.startsWith(`${href}/`));

  return (
    <header
      className="site-header"
      {...(transparent ? { 'data-transparent': '' } : {})}
    >
      <div className="wrap">
        <a className="site-name" href="/" data-astro-prefetch>
          Swapnil Kumar Singh
        </a>

        <button
          className="menu-toggle"
          type="button"
          aria-expanded="false"
          aria-controls="site-nav"
        >
          <i aria-hidden="true" />
          <span>Menu</span>
        </button>

        <nav className="site-nav" id="site-nav" aria-label="Main">
          <ul>
            {NAV_LINKS.map((item) => (
              <li key={item.href}>
                <a
                  href={item.href}
                  data-astro-prefetch
                  aria-current={isCurrent(item.href) ? 'page' : undefined}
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
              <a className="btn btn-primary nav-cta" href="/contact" data-astro-prefetch>
                Contact
              </a>
            </li>
          </ul>
        </nav>
      </div>
    </header>
  );
}
