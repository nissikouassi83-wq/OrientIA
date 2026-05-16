import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  BarChart3,
  Briefcase,
  Calendar,
  ChevronRight,
  Compass,
  Database,
  LayoutDashboard,
  Layers,
  Loader2,
  MessageCircle,
  MessageSquare,
  RefreshCw,
  Sparkles,
  Star,
  Target,
  TrendingUp,
  Upload,
  User,
} from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import DashboardCharts from '../components/dashboard/DashboardCharts'
import api from '../lib/api'
import { getAccessToken } from '../lib/authStorage'

const ACTIONS = [
  {
    to: '/coach',
    label: 'Coach IA',
    desc: 'Conseils et simulation',
    icon: MessageCircle,
    accent: 'from-brand-teal to-cyan-600',
  },
  {
    to: '/metiers-prometteurs',
    label: 'Métiers prometteurs',
    desc: 'Tendances et filtres',
    icon: Briefcase,
    accent: 'from-brand-accent to-amber-500',
  },
  {
    to: '/reconversion',
    label: 'Reconversion',
    desc: 'Pistes personnalisées',
    icon: Compass,
    accent: 'from-slate-600 to-slate-800',
  },
]

function badgeAnalyse(status) {
  const s = (status || '').toUpperCase()
  if (s === 'COMPLETED')
    return 'border-emerald-200 bg-emerald-50 text-emerald-800'
  if (s === 'PROCESSING')
    return 'border-amber-200 bg-amber-50 text-amber-900'
  if (s === 'FAILED') return 'border-red-200 bg-red-50 text-red-800'
  return 'border-slate-200 bg-slate-50 text-slate-700'
}

function libelleAnalyse(status) {
  const s = (status || '').toUpperCase()
  if (s === 'COMPLETED') return 'Analyse terminée'
  if (s === 'PROCESSING') return 'Analyse en cours'
  if (s === 'FAILED') return 'Analyse en échec'
  if (s === 'NOT_STARTED') return 'Pas encore analysé'
  return status || '—'
}

function formatDateProfil(iso) {
  if (!iso) return '—'
  try {
    return new Date(iso).toLocaleString('fr-CI', {
      dateStyle: 'short',
      timeStyle: 'short',
    })
  } catch {
    return '—'
  }
}

/**
 * Tableau de bord — données ``/api/dashboard/stats/`` + profil ``/api/me/``.
 */
function Dashboard() {
  const [me, setMe] = useState(null)
  const [stats, setStats] = useState(null)
  const [chargement, setChargement] = useState(true)
  const [erreur, setErreur] = useState('')
  const token = getAccessToken()

  const charger = useCallback(async () => {
    if (!token) return
    setChargement(true)
    setErreur('')
    try {
      const [meRes, statsRes] = await Promise.all([
        api.get('/api/me/').catch(() => ({ data: null })),
        api.get('/api/dashboard/stats/'),
      ])
      setMe(meRes.data)
      setStats(statsRes.data)
    } catch {
      setErreur('Impossible de charger les statistiques (API ou jeton).')
      setStats(null)
    } finally {
      setChargement(false)
    }
  }, [token])

  useEffect(() => {
    if (!token) {
      setChargement(false)
      return
    }
    charger()
  }, [token, charger])

  const prenom =
    me?.first_name?.trim() ||
    (me?.email ? me.email.split('@')[0] : null) ||
    null

  const scoreEmp = stats?.employability_score
  const scorePrep = stats?.preparation_score
  const maxDemande =
    stats?.top_market_skills?.length > 0
      ? Math.max(...stats.top_market_skills.map((r) => r.demand_count || 0), 1)
      : 1

  if (!token) {
    return (
      <div className="flex min-h-screen flex-col bg-mesh-hero">
        <Navbar />
        <main className="mx-auto flex w-full max-w-lg flex-1 flex-col justify-center px-4 py-16 sm:px-6">
          <div className="glass-panel relative overflow-hidden border-slate-200/90 p-8 text-center shadow-soft">
            <div
              className="pointer-events-none absolute -right-8 -top-8 h-32 w-32 rounded-full bg-brand-accent/15 blur-2xl"
              aria-hidden
            />
            <Sparkles className="relative mx-auto h-10 w-10 text-brand-accent" aria-hidden />
            <h1 className="relative mt-4 font-display text-2xl font-bold text-brand-ink">
              Tableau de bord
            </h1>
            <p className="relative mt-2 text-sm text-slate-600">
              Connectez-vous pour voir votre employabilité, vos secteurs compatibles et les
              compétences les plus demandées.
            </p>
            <Link
              to="/login"
              className="btn-primary-gradient relative mt-6 inline-flex w-full justify-center sm:w-auto"
            >
              Se connecter
            </Link>
            <p className="relative mt-4 text-xs text-slate-500">
              Pas de compte ?{' '}
              <Link to="/register" className="font-semibold text-brand-teal hover:underline">
                S&apos;inscrire
              </Link>
            </p>
          </div>
        </main>
        <Footer />
      </div>
    )
  }

  return (
    <div className="flex min-h-screen flex-col bg-brand-surface bg-mesh-hero">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
        {/* En-tête */}
        <div className="relative overflow-hidden rounded-3xl border border-slate-200/80 bg-gradient-to-br from-white via-white to-orange-50/40 p-6 shadow-soft sm:p-8">
          <div
            className="pointer-events-none absolute -right-16 top-0 h-40 w-40 rounded-full bg-brand-teal/10 blur-3xl"
            aria-hidden
          />
          <div className="relative flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
            <div className="flex gap-4">
              <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-accent to-amber-500 text-white shadow-glow">
                <LayoutDashboard className="h-7 w-7" aria-hidden />
              </span>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-brand-accent">
                  Espace personnel
                </p>
                <h1 className="mt-1 font-display text-2xl font-bold tracking-tight text-brand-ink sm:text-3xl">
                  {prenom ? (
                    <>
                      Bonjour, <span className="text-gradient-brand">{prenom}</span>
                    </>
                  ) : (
                    'Tableau de bord'
                  )}
                </h1>
                <p className="mt-2 max-w-xl text-sm text-slate-600">
                  Suivez votre score, vos pistes métiers et la demande sur le marché — tout est mis
                  à jour après analyse de votre CV.
                </p>
              </div>
            </div>
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
              <Link
                to="/#analyse-cv"
                className="inline-flex items-center justify-center gap-2 rounded-full bg-brand-ink px-5 py-2.5 text-sm font-semibold text-white shadow-soft transition hover:bg-brand-inkSoft"
              >
                <Upload className="h-4 w-4" aria-hidden />
                Mettre à jour mon CV
              </Link>
              <button
                type="button"
                onClick={charger}
                disabled={chargement}
                className="inline-flex items-center justify-center gap-2 rounded-full border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-slate-700 shadow-sm transition hover:border-brand-accent/30 disabled:opacity-50"
              >
                <RefreshCw className={`h-4 w-4 ${chargement ? 'animate-spin' : ''}`} aria-hidden />
                Actualiser
              </button>
            </div>
          </div>
        </div>

        {/* Actions rapides + chiffres clés */}
        {!chargement && stats && !erreur ? (
          <>
            <ul className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              {ACTIONS.map(({ to, label, desc, icon: Icon, accent }) => (
                <li key={to}>
                  <Link
                    to={to}
                    className="group flex h-full items-center gap-3 rounded-2xl border border-slate-200/90 bg-white/90 p-4 shadow-sm transition hover:-translate-y-0.5 hover:border-brand-accent/25 hover:shadow-soft"
                  >
                    <span
                      className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br ${accent} text-white shadow-sm`}
                    >
                      <Icon className="h-5 w-5" aria-hidden />
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="text-sm font-bold text-brand-ink">{label}</p>
                      <p className="text-xs text-slate-500">{desc}</p>
                    </div>
                    <ChevronRight className="h-4 w-4 shrink-0 text-slate-400 transition group-hover:translate-x-0.5 group-hover:text-brand-accent" />
                  </Link>
                </li>
              ))}
            </ul>

            <section className="mt-10" aria-labelledby="stats-kpi-title">
              <h2
                id="stats-kpi-title"
                className="font-display text-lg font-bold text-brand-ink sm:text-xl"
              >
                Statistiques &amp; données
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                Indicateurs agrégés à partir du référentiel métiers, de vos recommandations et de
                votre activité.
              </p>
              <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7">
                <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
                  <div className="flex items-center gap-2 text-slate-500">
                    <Database className="h-4 w-4 shrink-0 text-brand-teal" aria-hidden />
                    <span className="text-[11px] font-semibold uppercase tracking-wide">
                      Référentiel
                    </span>
                  </div>
                  <p className="mt-2 font-display text-2xl font-bold tabular-nums text-brand-ink">
                    {stats.total_jobs_in_database ?? '—'}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">Métiers en base</p>
                </div>
                <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
                  <div className="flex items-center gap-2 text-slate-500">
                    <Target className="h-4 w-4 shrink-0 text-brand-accent" aria-hidden />
                    <span className="text-[11px] font-semibold uppercase tracking-wide">
                      Marché
                    </span>
                  </div>
                  <p className="mt-2 font-display text-2xl font-bold tabular-nums text-brand-ink">
                    {stats.unique_sectors_in_jobs ?? '—'}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">Secteurs (offres)</p>
                </div>
                <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
                  <div className="flex items-center gap-2 text-slate-500">
                    <Star className="h-4 w-4 shrink-0 text-amber-500" aria-hidden />
                    <span className="text-[11px] font-semibold uppercase tracking-wide">
                      Personnalisé
                    </span>
                  </div>
                  <p className="mt-2 font-display text-2xl font-bold tabular-nums text-brand-ink">
                    {stats.recommendations_count ?? '—'}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">Recommandations</p>
                </div>
                <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
                  <div className="flex items-center gap-2 text-slate-500">
                    <Layers className="h-4 w-4 shrink-0 text-violet-600" aria-hidden />
                    <span className="text-[11px] font-semibold uppercase tracking-wide">CV</span>
                  </div>
                  <p className="mt-2 font-display text-2xl font-bold tabular-nums text-brand-ink">
                    {stats.profile_skills_count ?? '—'}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">Compétences extraites</p>
                </div>
                <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
                  <div className="flex items-center gap-2 text-slate-500">
                    <MessageSquare className="h-4 w-4 shrink-0 text-cyan-600" aria-hidden />
                    <span className="text-[11px] font-semibold uppercase tracking-wide">
                      Coach
                    </span>
                  </div>
                  <p className="mt-2 font-display text-2xl font-bold tabular-nums text-brand-ink">
                    {stats.coach_messages_count ?? '—'}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">Messages échangés</p>
                </div>
                <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm">
                  <div className="flex items-center gap-2 text-slate-500">
                    <TrendingUp className="h-4 w-4 shrink-0 text-emerald-600" aria-hidden />
                    <span className="text-[11px] font-semibold uppercase tracking-wide">
                      Moyenne
                    </span>
                  </div>
                  <p className="mt-2 font-display text-2xl font-bold tabular-nums text-brand-ink">
                    {stats.avg_recommendation_score != null
                      ? stats.avg_recommendation_score
                      : '—'}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">Score reco. (moy.)</p>
                </div>
                <div className="rounded-2xl border border-slate-200/90 bg-white p-4 shadow-sm sm:col-span-2 lg:col-span-1 xl:col-span-1">
                  <div className="flex items-center gap-2 text-slate-500">
                    <Calendar className="h-4 w-4 shrink-0 text-slate-400" aria-hidden />
                    <span className="text-[11px] font-semibold uppercase tracking-wide">
                      Activité
                    </span>
                  </div>
                  <p className="mt-2 text-sm font-semibold leading-snug text-brand-ink">
                    {formatDateProfil(stats.profile_updated_at)}
                  </p>
                  <p className="mt-1 text-xs text-slate-500">Dernière maj. profil</p>
                </div>
              </div>

              {stats.top_recommendation ? (
                <div className="mt-5 rounded-2xl border border-brand-teal/25 bg-gradient-to-r from-teal-50/90 to-white p-5 shadow-sm">
                  <p className="text-xs font-semibold uppercase tracking-wide text-brand-teal">
                    Meilleure correspondance
                  </p>
                  <div className="mt-2 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
                    <div>
                      <p className="font-display text-lg font-bold text-brand-ink">
                        {stats.top_recommendation.job_title}
                      </p>
                      <p className="mt-1 text-sm text-slate-600">
                        {stats.top_recommendation.company}
                        {stats.top_recommendation.sector ? (
                          <span className="text-slate-400">
                            {' '}
                            · {stats.top_recommendation.sector}
                          </span>
                        ) : null}
                      </p>
                    </div>
                    <span className="inline-flex shrink-0 items-center rounded-full bg-brand-teal px-4 py-2 text-sm font-bold text-white shadow-sm">
                      Score {stats.top_recommendation.matching_score}/100
                    </span>
                  </div>
                </div>
              ) : null}

              <div className="mt-4 flex flex-wrap gap-4 text-xs text-slate-500">
                <span>
                  CV enregistré :{' '}
                  <strong className="text-brand-ink">
                    {stats.has_cv_file ? 'oui' : 'non'}
                  </strong>
                </span>
                <span>
                  Embedding profil :{' '}
                  <strong className="text-brand-ink">
                    {stats.has_cv_embedding ? 'oui' : 'non'}
                  </strong>
                </span>
              </div>
            </section>
          </>
        ) : null}

        {chargement ? (
          <div className="mt-10 flex flex-col items-center justify-center gap-4 rounded-3xl border border-dashed border-slate-300/80 bg-white/70 py-24 text-slate-500">
            <Loader2 className="h-10 w-10 animate-spin text-brand-accent" aria-hidden />
            <p className="text-sm font-medium">Chargement de vos indicateurs…</p>
          </div>
        ) : null}

        {erreur && !chargement ? (
          <div className="mt-8 flex flex-col gap-4 rounded-2xl border border-red-200 bg-red-50/90 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
            <p className="text-sm text-red-800">{erreur}</p>
            <button
              type="button"
              onClick={charger}
              className="inline-flex shrink-0 items-center justify-center gap-2 rounded-full bg-red-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-red-700"
            >
              <RefreshCw className="h-4 w-4" aria-hidden />
              Réessayer
            </button>
          </div>
        ) : null}

        {!chargement && stats && !erreur ? (
          <>
            {!stats.has_cv_embedding ? (
              <div className="mt-8 flex flex-col gap-3 rounded-2xl border border-amber-200/90 bg-gradient-to-r from-amber-50 to-orange-50/80 px-5 py-4 sm:flex-row sm:items-center sm:justify-between">
                <p className="text-sm text-amber-950">
                  <strong className="font-semibold">Matching incomplet.</strong> Uploadez un CV pour
                  activer les recommandations vectorielles et enrichir ce tableau de bord.
                </p>
                <Link
                  to="/#analyse-cv"
                  className="inline-flex shrink-0 items-center gap-1 text-sm font-semibold text-brand-accent hover:underline"
                >
                  Envoyer mon CV
                  <ChevronRight className="h-4 w-4" />
                </Link>
              </div>
            ) : null}

            <DashboardCharts stats={stats} className="mt-8" />

            <div className="mt-8 grid gap-5 lg:grid-cols-12">
              {/* Carte employabilité — large */}
              <div className="relative overflow-hidden rounded-3xl border border-slate-200/90 bg-gradient-to-br from-white to-orange-50/50 p-6 shadow-soft lg:col-span-5">
                <div
                  className="pointer-events-none absolute -bottom-10 -right-10 h-40 w-40 rounded-full bg-brand-accent/10 blur-3xl"
                  aria-hidden
                />
                <div className="relative flex flex-col gap-6 sm:flex-row sm:items-start sm:justify-between">
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-brand-accent to-amber-500 text-white shadow-glow">
                        <TrendingUp className="h-5 w-5" aria-hidden />
                      </span>
                      <div>
                        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                          Employabilité
                        </p>
                        {stats.analysis_status ? (
                          <span
                            className={`mt-1 inline-block rounded-full border px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide ${badgeAnalyse(stats.analysis_status)}`}
                          >
                            {libelleAnalyse(stats.analysis_status)}
                          </span>
                        ) : null}
                      </div>
                    </div>
                    <div className="mt-6 flex items-baseline gap-1">
                      <span className="font-display text-5xl font-bold tabular-nums text-brand-ink">
                        {scoreEmp != null ? scoreEmp : '—'}
                      </span>
                      {scoreEmp != null ? (
                        <span className="text-xl font-semibold text-slate-400">/100</span>
                      ) : null}
                    </div>
                    <p className="mt-3 max-w-sm text-xs leading-relaxed text-slate-600">
                      Indice combiné : préparation du CV et adéquation avec vos dernières
                      recommandations métiers.
                    </p>
                  </div>
                  {scoreEmp != null ? (
                    <div className="relative h-28 w-28 shrink-0">
                      <svg className="-rotate-90 transform" viewBox="0 0 36 36" aria-hidden>
                        <path
                          d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                          fill="none"
                          stroke="currentColor"
                          strokeWidth="3"
                          className="text-slate-200"
                        />
                        <path
                          d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                          fill="none"
                          stroke="url(#dashGrad)"
                          strokeWidth="3"
                          strokeDasharray={`${Math.min(100, Math.max(0, scoreEmp))} ${100 - Math.min(100, Math.max(0, scoreEmp))}`}
                          strokeLinecap="round"
                        />
                        <defs>
                          <linearGradient id="dashGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                            <stop offset="0%" stopColor="#ea580c" />
                            <stop offset="100%" stopColor="#f59e0b" />
                          </linearGradient>
                        </defs>
                      </svg>
                      <span className="absolute inset-0 flex items-center justify-center font-display text-lg font-bold text-brand-ink">
                        {scoreEmp}%
                      </span>
                    </div>
                  ) : null}
                </div>
                {scorePrep != null ? (
                  <div className="relative mt-6 border-t border-slate-200/80 pt-4">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-500">Préparation (CV)</span>
                      <span className="font-semibold text-brand-ink">{scorePrep} / 100</span>
                    </div>
                    <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-200/80">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-brand-teal to-cyan-500 transition-all"
                        style={{ width: `${Math.min(100, Math.max(0, Number(scorePrep)))}%` }}
                      />
                    </div>
                  </div>
                ) : null}
              </div>

              {/* Top secteurs */}
              <div className="rounded-3xl border border-slate-200/90 bg-white p-6 shadow-sm lg:col-span-4">
                <div className="flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 text-brand-ink">
                    <Briefcase className="h-5 w-5 text-brand-teal" aria-hidden />
                    <h2 className="font-display text-lg font-bold">Secteurs pour vous</h2>
                  </div>
                </div>
                <p className="mt-1 text-xs text-slate-500">
                  Alignement avec votre profil (top 3).
                </p>
                <ul className="mt-5 space-y-3">
                  {(stats.top_sectors || []).length ? (
                    stats.top_sectors.map((s, i) => (
                      <li
                        key={`${s.sector}-${s.job_title}-${i}`}
                        className="group relative overflow-hidden rounded-2xl border border-slate-100 bg-gradient-to-br from-slate-50/90 to-white px-4 py-3 transition hover:border-brand-teal/30 hover:shadow-sm"
                      >
                        <div className="flex items-start gap-3">
                          <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-brand-tealSoft text-sm font-bold text-brand-teal">
                            {i + 1}
                          </span>
                          <div className="min-w-0 flex-1">
                            <p className="text-sm font-semibold text-brand-ink">{s.sector}</p>
                            <p className="text-xs text-slate-500">{s.job_title}</p>
                            <p className="mt-1.5 inline-flex rounded-full bg-brand-accentSoft px-2 py-0.5 text-[11px] font-semibold text-brand-accent">
                              Score {s.best_matching_score?.toFixed?.(1) ?? s.best_matching_score}
                            </p>
                          </div>
                        </div>
                      </li>
                    ))
                  ) : (
                    <li className="rounded-xl border border-dashed border-slate-200 bg-slate-50/50 px-4 py-6 text-center text-sm text-slate-500">
                      Aucune donnée —{' '}
                      <Link to="/" className="font-semibold text-brand-teal hover:underline">
                        analysez votre CV
                      </Link>
                      .
                    </li>
                  )}
                </ul>
              </div>

              {/* Compétences marché */}
              <div className="rounded-3xl border border-slate-200/90 bg-white p-6 shadow-sm lg:col-span-3">
                <div className="flex items-center gap-2 text-brand-ink">
                  <BarChart3 className="h-5 w-5 text-brand-accent" aria-hidden />
                  <h2 className="font-display text-lg font-bold">Marché (CI)</h2>
                </div>
                <p className="mt-1 text-xs text-slate-500">
                  Compétences les plus citées dans les offres en base.
                </p>
                <ol className="mt-5 space-y-3">
                  {(stats.top_market_skills || []).length ? (
                    stats.top_market_skills.map((row, i) => {
                      const pct = Math.round(
                        ((row.demand_count || 0) / maxDemande) * 100,
                      )
                      return (
                        <li key={row.skill} className="rounded-xl border border-slate-100 bg-slate-50/50 p-3">
                          <div className="flex items-center justify-between gap-2 text-sm">
                            <span className="font-medium text-brand-ink">
                              <span className="mr-1.5 text-slate-400">{i + 1}.</span>
                              {row.skill}
                            </span>
                            <span className="shrink-0 text-xs font-semibold tabular-nums text-slate-500">
                              ×{row.demand_count}
                            </span>
                          </div>
                          <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-slate-200/80">
                            <div
                              className="h-full rounded-full bg-gradient-to-r from-brand-accent/90 to-amber-400"
                              style={{ width: `${pct}%` }}
                            />
                          </div>
                        </li>
                      )
                    })
                  ) : (
                    <li className="text-sm text-slate-500">Pas encore de données agrégées.</li>
                  )}
                </ol>
              </div>
            </div>

            <p className="mt-8 text-center text-xs text-slate-400">
              Données issues de{' '}
              <code className="rounded bg-slate-200/50 px-1 py-0.5">/api/dashboard/stats/</code>
            </p>
          </>
        ) : null}
      </main>
      <Footer />
    </div>
  )
}

export default Dashboard
