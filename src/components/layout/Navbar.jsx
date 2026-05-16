import { useState, useCallback } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Menu, X, Sparkles, Sun, Moon } from 'lucide-react'
import { useTheme } from '../../lib/ThemeContext'

/**
 * Navigation — fond flouté, accent orange, CTA tableau de bord.
 */
function Navbar() {
  const [menuOuvert, setMenuOuvert] = useState(false)
  const location = useLocation()
  const { dark, toggle } = useTheme()

  const fermerMenu = useCallback(() => setMenuOuvert(false), [])

  const isActiveLink = (path) => {
    if (path.startsWith('/#')) {
      return location.hash === path.substring(1)
    }
    return location.pathname === path
  }

  const getLinkClass = (path) => {
    const baseClass = "transition hover:text-brand-ink"
    const activeClass = "bg-gradient-to-r from-orange-500 to-green-500 text-white px-2 py-1 rounded"
    return isActiveLink(path) ? `${baseClass} ${activeClass}` : baseClass
  }

  const liens = [
    { href: '/#accueil', label: 'Accueil' },
    { href: '/#fonctionnalites', label: 'Fonctionnalités' },
    { href: '/#secteurs', label: 'Secteurs' },
    { href: '/cv-analysis', label: 'Analyser mon CV' },
  ]

  return (
    <header className="sticky top-0 z-50 border-b backdrop-blur-xl transition-colors duration-200" style={{ backgroundColor: 'var(--color-card)', borderColor: 'var(--color-separator)' }}>
      <nav
        className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8"
        aria-label="Navigation principale"
      >
        <Link
          to="/"
          className="group flex items-center gap-2 text-lg font-bold tracking-tight transition-colors duration-200"
          style={{ color: 'var(--color-text-primary)' }}
          onClick={fermerMenu}
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-xl text-white shadow-soft transition group-hover:scale-[1.02]" style={{ backgroundImage: 'linear-gradient(135deg, #EA580C, #0F766E)' }}>
            <Sparkles className="h-4 w-4" aria-hidden />
          </span>
          <span>
            Orient<span className="text-gradient-brand">IA</span>
          </span>
        </Link>

        <ul className="hidden items-center gap-6 pl-8 text-sm font-medium md:flex whitespace-nowrap" style={{ borderLeft: '1px solid var(--color-separator)', color: 'var(--color-text-muted)' }}>
          {liens.map(({ href, label }) => (
            <li key={href}>
              <a
                href={href}
                className={getLinkClass(href)}
              >
                {label}
              </a>
            </li>
          ))}
          <li>
            <Link
              to="/metiers-prometteurs"
              className={getLinkClass('/metiers-prometteurs')}
            >
              Métiers prometteurs
            </Link>
          </li>
          <li>
            <Link
              to="/reconversion"
              className={getLinkClass('/reconversion')}
            >
              Reconversion
            </Link>
          </li>
          <li>
            <Link
              to="/coach"
              className={getLinkClass('/coach')}
            >
              Coach IA
            </Link>
          </li>
        </ul>

        <div className="hidden items-center gap-3 md:flex whitespace-nowrap ml-auto">
          <Link
            to="/login"
            className={getLinkClass('/login')}
          >
            Connexion
          </Link>
          <Link
            to="/dashboard"
            className={getLinkClass('/dashboard')}
          >
            Tableau de bord
          </Link>
          <button
            type="button"
            onClick={toggle}
            aria-label={dark ? 'Activer le thème clair' : 'Activer le thème sombre'}
            className="rounded-xl p-2 transition-colors hover:opacity-80"
            style={{ backgroundColor: 'var(--color-card-elevated)', color: 'var(--color-text-muted)' }}
          >
            {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
        </div>

        <button
          type="button"
          aria-expanded={menuOuvert}
          aria-controls="menu-mobile"
          aria-label={menuOuvert ? 'Fermer le menu' : 'Ouvrir le menu'}
          className="rounded-xl border p-2 md:hidden transition-colors"
          style={{ borderColor: 'var(--color-separator)', backgroundColor: 'var(--color-card)', color: 'var(--color-text-primary)' }}
          onClick={() => setMenuOuvert((o) => !o)}
        >
          {menuOuvert ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </nav>

      {menuOuvert ? (
        <div
          id="menu-mobile"
          className="border-t px-4 py-4 md:hidden transition-colors"
          style={{ backgroundColor: 'var(--color-card)', borderColor: 'var(--color-separator)' }}
        >
          <ul className="flex flex-col gap-1">
            {liens.map(({ href, label }) => (
              <li key={href}>
                <a
                  href={href}
                  className="block rounded-xl px-3 py-3 text-sm font-medium transition-colors hover:opacity-80"
                  style={{ color: 'var(--color-text-primary)' }}
                  onClick={fermerMenu}
                >
                  {label}
                </a>
              </li>
            ))}
            <li>
              <Link
                to="/metiers-prometteurs"
                className="block rounded-xl px-3 py-3 text-sm font-medium transition-colors hover:opacity-80"
                style={{ color: 'var(--color-text-primary)' }}
                onClick={fermerMenu}
              >
                Métiers prometteurs
              </Link>
            </li>
            <li>
              <Link
                to="/reconversion"
                className="block rounded-xl px-3 py-3 text-sm font-medium transition-colors hover:opacity-80"
                style={{ color: 'var(--color-text-primary)' }}
                onClick={fermerMenu}
              >
                Reconversion
              </Link>
            </li>
            <li>
              <Link
                to="/coach"
                className="block rounded-xl px-3 py-3 text-sm font-medium transition-colors hover:opacity-80"
                style={{ color: 'var(--color-text-primary)' }}
                onClick={fermerMenu}
              >
                Coach IA
              </Link>
            </li>
            <li className="mt-2 pt-2" style={{ borderTop: '1px solid var(--color-separator)' }}>
              <Link
                to="/login"
                className="block rounded-xl px-3 py-3 text-sm font-medium transition-colors hover:opacity-80"
                style={{ color: 'var(--color-text-primary)' }}
                onClick={fermerMenu}
              >
                Connexion
              </Link>
            </li>
            <li>
              <Link
                to="/dashboard"
                className="block rounded-xl px-3 py-3 text-sm font-medium transition-colors hover:opacity-80"
                style={{ color: 'var(--color-text-primary)' }}
                onClick={fermerMenu}
              >
                Tableau de bord
              </Link>
            </li>
            <li>
              <button
                type="button"
                onClick={toggle}
                className="flex w-full items-center gap-2 rounded-xl px-3 py-3 text-sm font-medium transition-colors hover:opacity-80"
                style={{ color: 'var(--color-text-muted)' }}
              >
                {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
                {dark ? 'Thème clair' : 'Thème sombre'}
              </button>
            </li>
          </ul>
        </div>
      ) : null}
    </header>
  )
}

export default Navbar
