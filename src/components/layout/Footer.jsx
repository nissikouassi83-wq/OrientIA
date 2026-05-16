import { Link } from 'react-router-dom'
import { Sparkles } from 'lucide-react'

/**
 * Pied de page — fond sombre, grille décorative.
 */
function Footer() {
  return (
    <footer className="relative overflow-hidden border-t border-white/10 bg-mesh-dark text-slate-300">
      <div
        className="pointer-events-none absolute inset-0 opacity-[0.07]"
        style={{
          backgroundImage:
            'linear-gradient(rgba(255,255,255,0.9) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.9) 1px, transparent 1px)',
          backgroundSize: '48px 48px',
        }}
        aria-hidden
      />
      <div className="relative mx-auto max-w-6xl px-4 py-14 pb-20 sm:px-6 lg:px-8">
        <div className="flex flex-col gap-12 lg:flex-row lg:justify-between">
          <div className="max-w-md">
            <p className="flex items-center gap-2 text-lg font-bold text-white">
              <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-brand-accent to-amber-500 text-white">
                <Sparkles className="h-4 w-4" aria-hidden />
              </span>
              Orient<span className="text-amber-400">IA</span>
            </p>
            <p className="mt-4 text-sm leading-relaxed text-slate-400">
              Le « cerveau » de votre orientation : analyse NLP de CV, matching vectoriel avec les
              métiers en base et analyse d&apos;écart de compétences — pensé pour la Côte
              d&apos;Ivoire (agro, tech, finance, santé…).
            </p>
          </div>
          <div className="flex flex-wrap gap-12 text-sm">
            <div>
              <p className="font-semibold text-white">Navigation</p>
              <ul className="mt-4 space-y-2.5 text-slate-400">
                <li>
                  <Link to="/" className="transition hover:text-amber-400">
                    Accueil
                  </Link>
                </li>
                <li>
                  <Link to="/dashboard" className="transition hover:text-amber-400">
                    Tableau de bord
                  </Link>
                </li>
                <li>
                  <Link to="/metiers-prometteurs" className="transition hover:text-amber-400">
                    Métiers prometteurs
                  </Link>
                </li>
                <li>
                  <Link to="/reconversion" className="transition hover:text-amber-400">
                    Reconversion
                  </Link>
                </li>
                <li>
                  <Link to="/coach" className="transition hover:text-amber-400">
                    Coach IA
                  </Link>
                </li>
                <li>
                  <Link to="/roadmap" className="transition hover:text-amber-400">
                    Feuille de route
                  </Link>
                </li>
                <li>
                  <Link to="/login" className="transition hover:text-amber-400">
                    Connexion
                  </Link>
                </li>
              </ul>
            </div>
            <div>
              <p className="font-semibold text-white">Légal</p>
              <ul className="mt-4 space-y-2.5 text-slate-400">
                <li>
                  <a href="/" className="transition hover:text-amber-400">
                    Mentions légales
                  </a>
                </li>
                <li>
                  <a href="/" className="transition hover:text-amber-400">
                    Politique de confidentialité
                  </a>
                </li>
              </ul>
            </div>
          </div>
        </div>
        <div className="mt-12 flex flex-col gap-2 border-t border-white/10 pt-8 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <p>© {new Date().getFullYear()} OrientIA. Tous droits réservés.</p>
          <p className="text-slate-400">
            Similarité cosinus · pgvector · NLP — orientation au service des talents ivoiriens.
          </p>
        </div>

        <div
          className="pointer-events-none absolute bottom-4 left-4 hidden items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.2em] text-white/30 sm:flex"
          aria-hidden
        >
          <Sparkles className="h-3.5 w-3.5" />
          <span>OrientIA</span>
        </div>
        <div
          className="pointer-events-none absolute bottom-4 right-4 hidden items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.2em] text-white/30 sm:flex"
          aria-hidden
        >
          <span>OrientIA</span>
          <Sparkles className="h-3.5 w-3.5" />
        </div>
      </div>
    </footer>
  )
}

export default Footer
