import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Loader2, Sparkles } from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import Button from '../components/common/Button'
import api from '../lib/api'

/**
 * Module Reconversion intelligente — 2 champs + résultats API.
 */
function Reconversion() {
  const [filiere, setFiliere] = useState('')
  const [skills, setSkills] = useState('')
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState('')
  const [result, setResult] = useState(null)

  const submit = async (e) => {
    e.preventDefault()
    setErr('')
    setResult(null)
    if (!filiere.trim()) {
      setErr('Indiquez au minimum votre filière ou diplôme actuel.')
      return
    }
    setLoading(true)
    try {
      const { data } = await api.post('/api/reconversion/analyze/', {
        current_field: filiere.trim(),
        skills: skills.trim(),
      })
      setResult(data)
    } catch {
      setErr("Analyse impossible. Vérifiez la connexion à l'API.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-brand-surface bg-mesh-hero">
      <Navbar />
      <main className="mx-auto w-full max-w-4xl flex-1 px-4 py-10 sm:px-6 lg:px-8">
        <nav className="text-xs text-slate-500">
          <Link to="/" className="hover:text-brand-teal">
            Accueil
          </Link>
          <span className="mx-2">/</span>
          <span className="text-slate-700">Reconversion intelligente</span>
        </nav>

        <div className="mt-6">
          <p className="text-xs font-semibold uppercase tracking-wider text-brand-accent">
            Phase 1 — Matching filières & compétences
          </p>
          <h1 className="mt-2 font-display text-3xl font-bold text-brand-ink sm:text-4xl">
            Reconversion intelligente
          </h1>
          <p className="mt-3 text-sm text-slate-600 sm:text-base">
            Indiquez votre filière actuelle et vos compétences : nous proposons des pistes de
            reconversion en moins de 6 mois avec un pourcentage de compatibilité, les compétences à
            acquérir et des exemples d&apos;offres accessibles.
          </p>
        </div>

        <form
          onSubmit={submit}
          className="glass-panel mt-8 space-y-5 border-slate-200/90 p-6 shadow-soft sm:p-8"
        >
          <div>
            <label htmlFor="filiere" className="mb-1.5 block text-sm font-medium text-slate-700">
              Ma filière / diplôme actuel
            </label>
            <input
              id="filiere"
              value={filiere}
              onChange={(e) => setFiliere(e.target.value)}
              placeholder="Ex. : Sociologie, Licence éco-gestion, BTS SIO…"
              className="w-full rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm focus:border-brand-accent focus:outline-none focus:ring-2 focus:ring-brand-accent/25"
            />
          </div>
          <div>
            <label htmlFor="skills" className="mb-1.5 block text-sm font-medium text-slate-700">
              Mes compétences (séparées par des virgules ou texte libre)
            </label>
            <textarea
              id="skills"
              rows={4}
              value={skills}
              onChange={(e) => setSkills(e.target.value)}
              placeholder="Ex. : Rédaction, analyse qualitative, Excel, animation d’ateliers…"
              className="w-full resize-y rounded-xl border border-slate-200 bg-white px-4 py-3 text-sm focus:border-brand-accent focus:outline-none focus:ring-2 focus:ring-brand-accent/25"
            />
          </div>
          {err ? (
            <p className="text-sm text-red-600" role="alert">
              {err}
            </p>
          ) : null}
          <Button type="submit" disabled={loading} className="w-full sm:w-auto">
            {loading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                Analyse…
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" aria-hidden />
                Obtenir mes pistes
              </>
            )}
          </Button>
        </form>

        {result?.suggestions?.length ? (
          <div className="mt-10 space-y-5">
            <h2 className="font-display text-xl font-bold text-brand-ink">Pistes de reconversion</h2>
            <ul className="space-y-4">
              {result.suggestions.map((s) => (
                <li
                  key={s.target_field}
                  className="rounded-3xl border border-slate-200/90 bg-white p-6 shadow-sm"
                >
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <h3 className="font-display text-lg font-bold text-brand-ink">{s.target_field}</h3>
                    <span className="rounded-full bg-brand-tealSoft px-3 py-1 text-sm font-bold text-brand-teal">
                      {s.compatibility_pct}% compatible
                    </span>
                  </div>
                  <p className="mt-1 text-xs text-slate-500">
                    Horizon : {s.horizon_months} — compétences à renforcer pour viser ces rôles.
                  </p>
                  <div className="mt-4 grid gap-4 sm:grid-cols-2">
                    <div>
                      <p className="text-xs font-semibold uppercase text-slate-500">
                        Compétences manquantes
                      </p>
                      <ul className="mt-2 list-inside list-disc text-sm text-slate-700">
                        {(s.missing_skills || []).map((m) => (
                          <li key={m}>{m}</li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <p className="text-xs font-semibold uppercase text-slate-500">
                        Formations courtes (exemples)
                      </p>
                      <ul className="mt-2 space-y-1 text-sm">
                        {(s.formation_short || []).map((f) => (
                          <li key={f.title}>
                            <a href={f.url} className="text-brand-teal hover:underline">
                              {f.title}
                            </a>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                  <div className="mt-4 border-t border-slate-100 pt-4">
                    <p className="text-xs font-semibold uppercase text-slate-500">
                      Exemples de postes accessibles
                    </p>
                    <p className="mt-2 text-sm text-slate-700">{(s.sample_jobs || []).join(' · ')}</p>
                  </div>
                </li>
              ))}
            </ul>
            {result.note ? <p className="text-xs text-slate-500">{result.note}</p> : null}
          </div>
        ) : null}

        <p className="mt-10 text-center text-sm">
          <Link
            to="/metiers-prometteurs"
            className="inline-flex items-center gap-1 font-semibold text-brand-teal hover:underline"
          >
            Voir les métiers prometteurs du moment
            <ArrowRight className="h-4 w-4" aria-hidden />
          </Link>
        </p>
      </main>
      <Footer />
    </div>
  )
}

export default Reconversion
