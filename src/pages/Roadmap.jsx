import { Link } from 'react-router-dom'
import { Calendar, MessageCircle, Sparkles, Users } from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'

const autres = [
  'Espace Emploi par filière avec alertes',
  'Test d’orientation professionnelle',
  'Générateur de CV + lettre de motivation auto',
  'Catalogue formations gratuites / payantes',
  'Forum + mentorat par filière',
  'Simulateur de salaire par métier / pays',
  'Espace recruteur (offres junior)',
  'Notifications WhatsApp / SMS',
]

/**
 * Feuille de route produit — fonctionnalités prévues et priorités.
 */
function Roadmap() {
  return (
    <div className="flex min-h-screen flex-col bg-brand-surface">
      <Navbar />
      <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-12 sm:px-6 lg:px-8">
        <div className="text-center">
          <p className="text-xs font-semibold uppercase tracking-wider text-brand-accent">
            Produit
          </p>
          <h1 className="mt-2 font-display text-3xl font-bold text-brand-ink sm:text-4xl">
            Feuille de route
          </h1>
          <p className="mt-3 text-sm text-slate-600">
            Priorités de développement et modules déjà sur la plateforme ou planifiés.
          </p>
        </div>

        <section className="mt-12 rounded-3xl border border-slate-200/90 bg-white p-6 shadow-sm sm:p-8">
          <h2 className="font-display text-lg font-bold text-brand-ink">Priorités</h2>
          <ol className="mt-4 list-decimal space-y-3 pl-5 text-sm text-slate-700">
            <li>
              <strong>Phase 1 (en cours)</strong> — Opérateur « Métiers prometteurs » + module{' '}
              <Link to="/reconversion" className="text-brand-teal hover:underline">
                Reconversion intelligente
              </Link>
              .
            </li>
            <li>
              <strong>Phase 2</strong> — Coach IA (Meta Coach) enrichi : plan de reconversion pas à pas,
              analyse CV intégrée au chat.
            </li>
            <li>
              <strong>Phase 3</strong> — Coach humain : réservation visio (type Calendly), 1ère séance
              gratuite pour les inscrits.
            </li>
          </ol>
        </section>

        <section className="mt-8 grid gap-4 sm:grid-cols-2">
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <Sparkles className="h-8 w-8 text-brand-accent" aria-hidden />
            <h3 className="mt-3 font-display font-bold text-brand-ink">Tech prévue</h3>
            <ul className="mt-2 space-y-2 text-xs text-slate-600">
              <li className="flex gap-2">
                <span className="text-brand-teal">•</span>
                API agrégées : France Travail, LinkedIn Jobs, Indeed + veille manuelle mensuelle.
              </li>
              <li className="flex gap-2">
                <span className="text-brand-teal">•</span>
                Base +200 diplômes ↔ métiers, matching compétences (embeddings).
              </li>
              <li className="flex gap-2">
                <span className="text-brand-teal">•</span>
                IA reconversion + calendrier RDV coach humain.
              </li>
            </ul>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-5">
            <Users className="h-8 w-8 text-brand-teal" aria-hidden />
            <h3 className="mt-3 font-display font-bold text-brand-ink">Coach & humain</h3>
            <ul className="mt-2 space-y-2 text-xs text-slate-600">
              <li className="flex items-start gap-2">
                <MessageCircle className="mt-0.5 h-4 w-4 shrink-0 text-brand-accent" />
                Meta Coach 24/7 — page{' '}
                <Link to="/coach" className="font-semibold text-brand-teal hover:underline">
                  Coach IA
                </Link>
                .
              </li>
              <li className="flex items-start gap-2">
                <Calendar className="mt-0.5 h-4 w-4 shrink-0 text-brand-accent" />
                RDV coach secteur + plan d&apos;action 3 mois + suivi (à brancher).
              </li>
            </ul>
          </div>
        </section>

        <section className="mt-8 rounded-3xl border border-dashed border-slate-300 bg-slate-50/80 p-6">
          <h2 className="font-display text-lg font-bold text-brand-ink">Autres fonctionnalités prévues</h2>
          <ul className="mt-4 grid gap-2 sm:grid-cols-2">
            {autres.map((t) => (
              <li key={t} className="flex items-start gap-2 text-sm text-slate-600">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-brand-accent" />
                {t}
              </li>
            ))}
          </ul>
        </section>

        <p className="mt-10 text-center text-sm">
          <Link to="/" className="font-semibold text-brand-teal hover:underline">
            ← Retour à l&apos;accueil
          </Link>
        </p>
      </main>
      <Footer />
    </div>
  )
}

export default Roadmap
