import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Briefcase,
  Filter,
  Globe,
  GraduationCap,
  Home,
  Loader2,
  Search,
  Wifi,
} from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import api from '../lib/api'

const DEMAND_CLASS = {
  LOW: 'bg-slate-100 text-slate-700 ring-slate-200',
  MEDIUM: 'bg-amber-50 text-amber-900 ring-amber-200',
  VERY_HIGH: 'bg-orange-50 text-orange-900 ring-orange-200',
}

const EVO_LABEL = {
  GROWTH: 'En croissance',
  STABLE: 'Stable',
  DECLINE: 'En baisse',
}

function formatSalary(row) {
  const n = row.salary_junior
  if (row.salary_currency === 'EUR') {
    return `${n.toLocaleString('fr-FR')} € / mois (junior)`
  }
  return `${n.toLocaleString('fr-FR')} F CFA / mois (junior)`
}

/**
 * Opérateur « Métiers prometteurs » — filtres + liste (API).
 */
function CareersPromising() {
  const [data, setData] = useState(null)
  const [err, setErr] = useState('')
  const [loading, setLoading] = useState(true)
  const [country, setCountry] = useState('ALL')
  const [educationLevel, setEducationLevel] = useState('')
  const [remote, setRemote] = useState('')
  const [qInput, setQInput] = useState('')
  const [qActive, setQActive] = useState('')

  const load = useCallback(async () => {
    setLoading(true)
    setErr('')
    try {
      const params = {}
      if (country && country !== 'ALL') params.country = country
      if (educationLevel) params.education_level = educationLevel
      if (remote === 'true' || remote === 'false') params.remote = remote
      if (qActive.trim()) params.q = qActive.trim()
      const { data: payload } = await api.get('/api/careers/trending/', { params })
      setData(payload)
    } catch {
      setErr('Impossible de charger les métiers. Vérifiez que l’API Django est démarrée.')
      setData(null)
    } finally {
      setLoading(false)
    }
  }, [country, educationLevel, remote, qActive])

  useEffect(() => {
    load()
  }, [load])

  const afficherMetiersDuMoment = () => {
    setCountry('ALL')
    setEducationLevel('')
    setRemote('')
    setQInput('')
    setQActive('')
  }

  const demandLabels = data?.filter_options?.demand_labels || {}
  const countries = data?.filter_options?.countries || [
    { code: 'CI', label: "Côte d'Ivoire" },
    { code: 'FR', label: 'France' },
  ]
  const levels = data?.filter_options?.education_levels || ['Bac', 'Bac+2', 'Bac+3', 'Bac+5']

  return (
    <div className="flex min-h-screen flex-col bg-brand-surface bg-mesh-hero">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-10 sm:px-6 lg:px-8">
        <nav className="text-xs text-slate-500">
          <Link to="/" className="hover:text-brand-teal">
            Accueil
          </Link>
          <span className="mx-2">/</span>
          <span className="text-slate-700">Métiers prometteurs</span>
        </nav>

        <div className="mt-6 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-brand-accent">
              Phase 1 — Base « Métiers tendance »
            </p>
            <h1 className="mt-1 font-display text-3xl font-bold text-brand-ink sm:text-4xl">
              Métiers prometteurs
            </h1>
            <p className="mt-2 max-w-2xl text-sm text-slate-600 sm:text-base">
              Recherche avec filtres (pays, niveau d&apos;études, télétravail). Indicateurs : demande,
              salaire junior, évolution à 5 ans, compétences clés — tags « Recrutement massif » pour
              les filons du moment.
            </p>
            {data?.updated_month ? (
              <p className="mt-2 text-xs text-slate-500">
                Dernière mise à jour référence : <strong>{data.updated_month}</strong> —{' '}
                {data.source_note}
              </p>
            ) : null}
          </div>
          <Link
            to="/reconversion"
            className="inline-flex items-center justify-center rounded-full border border-slate-200 bg-white px-4 py-2.5 text-sm font-semibold text-brand-ink shadow-sm hover:border-brand-accent/40"
          >
            Reconversion intelligente →
          </Link>
        </div>

        <div className="mt-8 rounded-3xl border border-slate-200/90 bg-white/90 p-4 shadow-soft backdrop-blur sm:p-6">
          <div className="flex flex-wrap items-center gap-2 text-sm font-semibold text-brand-ink">
            <Filter className="h-4 w-4 text-brand-accent" aria-hidden />
            Filtres
          </div>
          <div className="mt-3">
            <button
              type="button"
              onClick={afficherMetiersDuMoment}
              className="rounded-full bg-brand-ink px-4 py-2 text-xs font-semibold text-white transition hover:bg-brand-inkSoft sm:text-sm"
            >
              Voir les métiers du moment
            </button>
          </div>
          <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <label className="block text-xs font-medium text-slate-600">
              <span className="mb-1 flex items-center gap-1">
                <Globe className="h-3.5 w-3.5" aria-hidden /> Pays
              </span>
              <select
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm"
              >
                {countries.map((c) => (
                  <option key={c.code} value={c.code}>
                    {c.label}
                  </option>
                ))}
              </select>
            </label>
            <label className="block text-xs font-medium text-slate-600">
              <span className="mb-1 flex items-center gap-1">
                <GraduationCap className="h-3.5 w-3.5" aria-hidden /> Niveau d&apos;études
              </span>
              <select
                value={educationLevel}
                onChange={(e) => setEducationLevel(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm"
              >
                <option value="">Tous</option>
                {levels.map((lv) => (
                  <option key={lv} value={lv}>
                    {lv}
                  </option>
                ))}
              </select>
            </label>
            <label className="block text-xs font-medium text-slate-600">
              <span className="mb-1 flex items-center gap-1">
                <Home className="h-3.5 w-3.5" aria-hidden /> Télétravail
              </span>
              <select
                value={remote}
                onChange={(e) => setRemote(e.target.value)}
                className="mt-1 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm"
              >
                <option value="">Indifférent</option>
                <option value="true">Oui</option>
                <option value="false">Non</option>
              </select>
            </label>
            <label className="block text-xs font-medium text-slate-600 sm:col-span-2 lg:col-span-1">
              <span className="mb-1 flex items-center gap-1">
                <Search className="h-3.5 w-3.5" aria-hidden /> Recherche
              </span>
              <div className="mt-1 flex gap-2">
                <input
                  type="search"
                  value={qInput}
                  onChange={(e) => setQInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault()
                      setQActive(qInput)
                    }
                  }}
                  placeholder="Métier, secteur, compétence…"
                  className="w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm"
                />
                <button
                  type="button"
                  onClick={() => setQActive(qInput)}
                  className="rounded-xl bg-brand-ink px-4 py-2.5 text-sm font-semibold text-white"
                >
                  OK
                </button>
              </div>
            </label>
          </div>
        </div>

        {err ? (
          <p className="mt-6 rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
            {err}
          </p>
        ) : null}

        {loading ? (
          <div className="mt-10 flex justify-center py-16 text-slate-500">
            <Loader2 className="h-10 w-10 animate-spin text-brand-accent" aria-hidden />
          </div>
        ) : (
          <ul className="mt-10 grid gap-5">
            {(data?.results || []).map((row) => (
              <li
                key={row.id}
                className="rounded-3xl border border-slate-200/90 bg-white p-6 shadow-sm transition hover:shadow-soft"
              >
                <div className="flex flex-wrap items-start justify-between gap-4">
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="font-display text-xl font-bold text-brand-ink">{row.title}</h2>
                      {row.mass_recruitment ? (
                        <span className="rounded-full bg-gradient-to-r from-orange-500 to-amber-500 px-2.5 py-0.5 text-xs font-bold text-white">
                          Recrutement massif
                        </span>
                      ) : null}
                    </div>
                    <p className="mt-1 text-sm text-slate-500">
                      {row.sector} · {row.country} · {row.education_level}
                      {row.remote ? (
                        <span className="ml-2 inline-flex items-center gap-1 text-brand-teal">
                          <Wifi className="h-3.5 w-3.5" aria-hidden />
                          Télétravail possible
                        </span>
                      ) : (
                        <span className="ml-2 text-slate-400">Présentiel</span>
                      )}
                    </p>
                  </div>
                  <span
                    className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ring-1 ${DEMAND_CLASS[row.demand_level] || DEMAND_CLASS.MEDIUM}`}
                  >
                    Demande : {demandLabels[row.demand_level] || row.demand_level}
                  </span>
                </div>

                <dl className="mt-4 grid gap-3 text-sm sm:grid-cols-2">
                  <div className="rounded-xl bg-slate-50 px-3 py-2">
                    <dt className="text-xs text-slate-500">Salaire junior (pays)</dt>
                    <dd className="font-semibold text-brand-ink">{formatSalary(row)}</dd>
                  </div>
                  <div className="rounded-xl bg-slate-50 px-3 py-2">
                    <dt className="text-xs text-slate-500">Évolution sur 5 ans</dt>
                    <dd className="font-semibold text-brand-ink">
                      {EVO_LABEL[row.evolution_5y] || row.evolution_5y}
                    </dd>
                  </div>
                </dl>

                <div className="mt-4">
                  <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                    Compétences clés
                  </p>
                  <ul className="mt-2 flex flex-wrap gap-2">
                    {(row.key_skills || []).map((s) => (
                      <li
                        key={s}
                        className="rounded-lg bg-brand-accentSoft px-2.5 py-1 text-xs font-medium text-brand-ink ring-1 ring-orange-100"
                      >
                        {s}
                      </li>
                    ))}
                  </ul>
                </div>
              </li>
            ))}
          </ul>
        )}

        {!loading && data?.count === 0 ? (
          <p className="mt-10 text-center text-sm text-slate-500">
            Aucun métier ne correspond à ces filtres. Essayez « Tous » pour le niveau ou élargissez
            le pays.
          </p>
        ) : null}

        <p className="mt-10 flex items-center gap-2 text-xs text-slate-500">
          <Briefcase className="h-4 w-4 shrink-0" aria-hidden />
          Intégrations prévues : France Travail, LinkedIn Jobs, Indeed + consolidation mensuelle.
        </p>
      </main>
      <Footer />
    </div>
  )
}

export default CareersPromising
