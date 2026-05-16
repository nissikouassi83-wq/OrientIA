import { useCallback, useEffect, useState } from 'react'
import { Link, Navigate } from 'react-router-dom'
import { Bot, Calendar, MessageCircle, Send, User, Smartphone } from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import CoachChat from '../components/features/CoachChat'
import Button from '../components/common/Button'
import api from '../lib/api'
import { clearTokens, getAccessToken } from '../lib/authStorage'

const TABS = [
  { id: 'meta', label: 'Meta Coach (IA 24/7)' },
  { id: 'humain', label: 'Coach humain' },
  { id: 'plan', label: 'Plan d’action' },
  { id: 'suivi', label: 'Suivi & rappels' },
]

/**
 * Coach — Meta Coach (chat) + jalons Coach humain / plan / WhatsApp (roadmap).
 */
function Coach() {
  const [tab, setTab] = useState('meta')
  const [messages, setMessages] = useState([])
  const [saisie, setSaisie] = useState('')
  const [chargementListe, setChargementListe] = useState(true)
  const [chargementEnvoi, setChargementEnvoi] = useState(false)
  const [erreur, setErreur] = useState('')
  const [program, setProgram] = useState(null)

  const token = getAccessToken()

  const chargerHistorique = useCallback(async () => {
    setChargementListe(true)
    setErreur('')
    try {
      const { data } = await api.get('/api/coach/messages/')
      setMessages(data)
    } catch {
      setErreur('Impossible de charger la conversation. Vérifiez le serveur et votre connexion.')
    } finally {
      setChargementListe(false)
    }
  }, [])

  const chargerProgram = useCallback(async () => {
    try {
      const { data } = await api.get('/api/coach/program/')
      setProgram(data)
    } catch {
      setProgram(null)
    }
  }, [])

  useEffect(() => {
    if (token) {
      chargerHistorique()
      chargerProgram()
    } else {
      setChargementListe(false)
    }
  }, [token, chargerHistorique, chargerProgram])

  const envoyer = async (e) => {
    e.preventDefault()
    const texte = saisie.trim()
    if (!texte || chargementEnvoi) return
    setChargementEnvoi(true)
    setErreur('')
    setSaisie('')
    try {
      const { data } = await api.post('/api/coach/messages/', { content: texte })
      setMessages((prev) => [...prev, data.user_message, data.assistant_message])
    } catch {
      setErreur("Envoi impossible. Vérifiez que vous êtes connecté et que l'API répond.")
    } finally {
      setChargementEnvoi(false)
    }
  }

  if (!token) {
    return <Navigate to="/login" replace state={{ from: { pathname: '/coach' } }} />
  }

  return (
    <div className="flex min-h-screen flex-col bg-brand-surface bg-mesh-hero">
      <Navbar />
      <main className="mx-auto w-full max-w-3xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
        <div className="rounded-3xl border border-slate-200/90 bg-white/90 p-6 shadow-soft backdrop-blur sm:p-8">
          <div className="flex flex-col gap-4 border-b border-slate-200/80 pb-6 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-start gap-3">
              <span className="flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-teal to-cyan-600 text-white shadow-soft">
                <MessageCircle className="h-6 w-6" aria-hidden />
              </span>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-brand-accent">
                  Phase 2 &amp; 3 — feuille de route
                </p>
                <h1 className="font-display text-2xl font-bold text-brand-ink sm:text-3xl">
                  Coach reconversion
                </h1>
                <p className="mt-1 text-sm text-slate-600">
                  <strong>Meta Coach</strong> : chat 24/7 (API actuelle). Coach humain, plan
                  personnalisé sur 3 mois et rappels WhatsApp : intégrations prévues.
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => {
                clearTokens()
                window.location.href = '/login'
              }}
              className="self-start text-sm font-medium text-slate-500 underline-offset-2 transition hover:text-brand-ink hover:underline sm:self-center"
            >
              Déconnexion
            </button>
          </div>

          <div className="mt-4 flex flex-wrap gap-2 border-b border-slate-100 pb-4">
            {TABS.map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id)}
                className={`rounded-full px-3 py-1.5 text-xs font-semibold transition sm:text-sm ${
                  tab === t.id
                    ? 'bg-brand-ink text-white'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          {erreur ? (
            <p className="mt-4 rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-800">
              {erreur}
            </p>
          ) : null}

          {tab === 'meta' ? (
            <>
              <div className="mt-6 flex items-center gap-2 text-sm font-medium text-brand-teal">
                <Bot className="h-4 w-4" aria-hidden />
                Meta Coach — conversation
              </div>
              <div className="mt-3">
                {chargementListe ? (
                  <p className="text-sm font-medium text-slate-500">Chargement de la conversation…</p>
                ) : (
                  <CoachChat messages={messages} chargementEnvoi={chargementEnvoi} />
                )}
              </div>
              <form onSubmit={envoyer} className="mt-4 flex flex-col gap-3 sm:flex-row sm:items-end">
                <label htmlFor="coach-input" className="sr-only">
                  Votre message au coach
                </label>
                <textarea
                  id="coach-input"
                  rows={2}
                  value={saisie}
                  onChange={(e) => setSaisie(e.target.value)}
                  placeholder="Ex. : Plan de reconversion étape par étape depuis mon CV…"
                  className="min-h-[3rem] w-full flex-1 resize-y rounded-2xl border border-slate-200 bg-slate-50/80 px-4 py-3 text-sm text-slate-900 placeholder:text-slate-400 focus:border-brand-accent focus:outline-none focus:ring-2 focus:ring-brand-accent/25"
                  disabled={chargementEnvoi || chargementListe}
                />
                <Button
                  type="submit"
                  className="w-full shrink-0 sm:w-auto"
                  disabled={chargementEnvoi || chargementListe || !saisie.trim()}
                >
                  <Send className="h-4 w-4" aria-hidden />
                  Envoyer
                </Button>
              </form>
            </>
          ) : null}

          {tab === 'humain' ? (
            <div className="mt-6 rounded-2xl border border-dashed border-slate-300 bg-slate-50/80 p-6">
              <div className="flex items-center gap-2 font-semibold text-brand-ink">
                <User className="h-5 w-5 text-brand-accent" aria-hidden />
                Coach humain (visio 30 min)
              </div>
              <p className="mt-2 text-sm text-slate-600">
                {program?.human_coach?.description ||
                  'Prise de RDV avec un professionnel du secteur visé — calendrier type Calendly (Phase 3).'}
              </p>
              <p className="mt-3 text-sm text-brand-teal">
                {program?.human_coach?.first_session_free
                  ? '1ère séance gratuite prévue pour les comptes inscrits.'
                  : 'Offre gratuite : à activer côté produit.'}
              </p>
              <Button type="button" variant="outline" className="mt-4" disabled>
                <Calendar className="h-4 w-4" aria-hidden />
                Réserver (bientôt)
              </Button>
            </div>
          ) : null}

          {tab === 'plan' ? (
            <div className="mt-6 rounded-2xl border border-dashed border-slate-300 bg-slate-50/80 p-6">
              <p className="text-sm font-semibold text-brand-ink">Plan d’action personnalisé (3 mois)</p>
              <p className="mt-2 text-sm text-slate-600">
                {program?.action_plan?.description ||
                  'Formations à suivre, personnes à contacter, entreprises à viser — généré à partir de votre profil et du coach (à brancher).'}
              </p>
              <ul className="mt-4 list-inside list-disc text-sm text-slate-600">
                <li>Export PDF / suivi dans le tableau de bord</li>
                <li>Lien avec le module Reconversion et les métiers prometteurs</li>
              </ul>
            </div>
          ) : null}

          {tab === 'suivi' ? (
            <div className="mt-6 rounded-2xl border border-dashed border-slate-300 bg-slate-50/80 p-6">
              <div className="flex items-center gap-2 font-semibold text-brand-ink">
                <Smartphone className="h-5 w-5 text-brand-accent" aria-hidden />
                Suivi & rappels
              </div>
              <p className="mt-2 text-sm text-slate-600">
                {program?.whatsapp_reminders?.description ||
                  'Tableau de bord « Où j’en suis dans ma reconversion » avec rappels WhatsApp / SMS (intégration à prévoir).'}
              </p>
            </div>
          ) : null}
        </div>

        <p className="mt-6 text-center text-xs text-slate-500">
          <Link to="/roadmap" className="font-semibold text-brand-teal hover:underline">
            Feuille de route complète
          </Link>
          {' · '}
          <Link to="/" className="font-semibold text-brand-teal hover:underline">
            Accueil
          </Link>
        </p>
      </main>
      <Footer />
    </div>
  )
}

export default Coach
