import { useState, useEffect, useCallback, useRef } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  FileText, Brain, TrendingUp, Lightbulb, ArrowRight, CheckCircle2,
  AlertCircle, FileUp, Loader2, RefreshCw, Sparkles, User, BarChart3,
  BookOpen, Target, Clock, Star, ChevronRight, Upload
} from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import api from '../lib/api'
import { getAccessToken } from '../lib/authStorage'

const TABS = [
  { id: 'profil',  label: 'Profil',          icon: User },
  { id: 'skills',  label: 'Compétences',      icon: Brain },
  { id: 'reco',    label: 'Recommandations',  icon: Star },
  { id: 'marche',  label: 'Marché',           icon: TrendingUp },
]

const SKILL_COLORS = [
  'from-orange-500 to-amber-400',
  'from-teal-500 to-cyan-400',
  'from-violet-500 to-purple-400',
  'from-blue-500 to-indigo-400',
  'from-emerald-500 to-green-400',
  'from-rose-500 to-pink-400',
]

function CVAnalysis() {
  const navigate = useNavigate()
  const token = getAccessToken()
  const pollRef = useRef(null)

  const [cvFile, setCvFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [uploadProgress, setUploadProgress] = useState(0)
  const [polling, setPolling] = useState(false)
  const [pollCount, setPollCount] = useState(0)

  // Données réelles
  const [profile, setProfile] = useState(null)
  const [skills, setSkills] = useState([])
  const [recommendations, setRecommendations] = useState([])
  const [marketData, setMarketData] = useState(null)
  const [trending, setTrending] = useState([])

  const [activeTab, setActiveTab] = useState('profil')
  const [analysisStatus, setAnalysisStatus] = useState(null) // null | PROCESSING | COMPLETED | FAILED

  // Charger les données une fois l'analyse terminée
  const loadResults = useCallback(async () => {
    try {
      const [profileRes, skillsRes, recoRes, trendRes] = await Promise.allSettled([
        api.get('/api/profiles/'),
        api.get('/api/skills/'),
        api.get('/api/recommendations/'),
        api.get('/api/careers/trending/'),
      ])
      if (profileRes.status === 'fulfilled') {
        const p = profileRes.value.data?.results?.[0] || profileRes.value.data
        setProfile(p)
      }
      if (skillsRes.status === 'fulfilled') {
        setSkills(skillsRes.value.data?.results || skillsRes.value.data || [])
      }
      if (recoRes.status === 'fulfilled') {
        setRecommendations(recoRes.value.data?.results || recoRes.value.data || [])
      }
      if (trendRes.status === 'fulfilled') {
        setTrending(trendRes.value.data?.results || trendRes.value.data || [])
      }
    } catch {
      // partiel OK
    }
  }, [])

  // Polling du statut d'analyse via /api/profiles/
  const startPolling = useCallback(() => {
    setPolling(true)
    setPollCount(0)

    const poll = async () => {
      try {
        const { data } = await api.get('/api/profiles/')
        const p = data?.results?.[0] || data
        const status = p?.analysis_status
        setProfile(p)
        setAnalysisStatus(status)

        if (status === 'COMPLETED') {
          clearInterval(pollRef.current)
          setPolling(false)
          await loadResults()
        } else if (status === 'FAILED') {
          clearInterval(pollRef.current)
          setPolling(false)
          setError(p?.analysis_error || 'Analyse échouée.')
        } else {
          setPollCount((c) => c + 1)
        }
      } catch {
        clearInterval(pollRef.current)
        setPolling(false)
        setError('Impossible de vérifier le statut de l\'analyse.')
      }
    }

    pollRef.current = setInterval(poll, 2500)
    poll()
  }, [loadResults])

  useEffect(() => () => clearInterval(pollRef.current), [])

  // Charger le profil existant au montage si déjà connecté
  useEffect(() => {
    if (!token) return
    api.get('/api/profiles/').then(({ data }) => {
      const p = data?.results?.[0] || data
      const status = p?.analysis_status
      if (status === 'COMPLETED') {
        setAnalysisStatus('COMPLETED')
        setProfile(p)
        loadResults()
      } else if (status === 'PROCESSING') {
        setAnalysisStatus('PROCESSING')
        setProfile(p)
        startPolling()
      }
    }).catch(() => {})
  }, [token, loadResults, startPolling])

  const handleFileChange = (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    const ok = ['application/pdf', 'application/msword',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document']
    if (!ok.includes(file.type)) { setError('Format non supporté. Utilisez PDF, DOC ou DOCX.'); return }
    if (file.size > 10 * 1024 * 1024) { setError('Fichier trop volumineux (max 10 Mo).'); return }
    setCvFile(file)
    setError(null)
  }

  const handleUpload = async (e) => {
    e.preventDefault()
    if (!cvFile) return
    if (!token) { setError('Connectez-vous pour analyser votre CV.'); return }
    setLoading(true)
    setError(null)
    setUploadProgress(0)
    try {
      const fd = new FormData()
      fd.append('cv', cvFile)
      await api.post('/api/profile/upload-cv/', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (ev) => setUploadProgress(Math.round((ev.loaded * 100) / ev.total)),
      })
      setAnalysisStatus('PROCESSING')
      setCvFile(null)
      startPolling()
    } catch {
      setError("Échec de l'upload. Vérifiez le format et la connexion à l'API.")
    } finally {
      setLoading(false)
      setUploadProgress(0)
    }
  }

  const reset = () => {
    clearInterval(pollRef.current)
    setAnalysisStatus(null)
    setProfile(null)
    setSkills([])
    setRecommendations([])
    setMarketData(null)
    setTrending([])
    setCvFile(null)
    setError(null)
    setPolling(false)
  }

  const prepScore = profile?.preparation_score ?? null
  const bio = profile?.biography || null

  // ─── RENDER ───────────────────────────────────────────────────────────────

  return (
    <div className="flex min-h-screen flex-col bg-[#F4F6FB]">
      <Navbar />

      <main className="flex-1">
        {/* ── HERO ──────────────────────────────────────────────────────── */}
        <div className="bg-[#0B1020] px-4 py-12 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-6xl">
            <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <span className="inline-block rounded-full border border-orange-400/30 bg-orange-500/10 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-orange-300">
                  Analyse de CV
                </span>
                <h1 className="mt-3 font-display text-3xl font-extrabold text-white sm:text-4xl">
                  Votre CV, radiographié par l&apos;IA
                </h1>
                <p className="mt-2 text-sm text-slate-400">
                  Uploadez votre CV et obtenez en quelques secondes vos compétences extraites, votre score d&apos;employabilité et vos meilleures pistes.
                </p>
              </div>
              {analysisStatus === 'COMPLETED' && (
                <button
                  onClick={reset}
                  className="inline-flex shrink-0 items-center gap-2 rounded-full border border-white/15 bg-white/5 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-white/10"
                >
                  <Upload className="h-4 w-4" />
                  Nouveau CV
                </button>
              )}
            </div>
          </div>
        </div>

        <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">

          {/* ── UPLOAD ZONE ───────────────────────────────────────────────── */}
          {!analysisStatus && (
            <div className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
              <div className="grid lg:grid-cols-2">
                {/* Left — form */}
                <div className="p-8 sm:p-10">
                  <h2 className="font-display text-2xl font-bold text-[#0B1020]">
                    Uploadez votre CV
                  </h2>
                  <p className="mt-2 text-sm text-slate-500">
                    PDF recommandé · DOC / DOCX supporté · Max 10 Mo
                  </p>

                  {!token && (
                    <div className="mt-5 rounded-2xl border border-amber-200 bg-amber-50 px-5 py-4">
                      <p className="text-sm text-amber-800">
                        <Link to="/login" className="font-bold text-orange-600 underline underline-offset-2">
                          Connectez-vous
                        </Link>{' '}
                        pour analyser et sauvegarder votre profil.
                      </p>
                    </div>
                  )}

                  <form className="mt-7 space-y-5" onSubmit={handleUpload}>
                    <label
                      htmlFor="cv-file"
                      className="group flex cursor-pointer flex-col items-center gap-4 rounded-2xl border-2 border-dashed border-slate-200 bg-slate-50 px-6 py-10 text-center transition hover:border-orange-400/50 hover:bg-orange-50/30"
                    >
                      <span className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-orange-500 to-amber-400 text-white shadow-lg transition group-hover:scale-105">
                        <FileUp className="h-8 w-8" />
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-[#0B1020]">
                          {cvFile ? cvFile.name : 'Glisser-déposer ou parcourir'}
                        </p>
                        <p className="mt-1 text-xs text-slate-400">PDF, DOC, DOCX</p>
                      </div>
                      <span className="inline-flex items-center rounded-full bg-[#0B1020] px-6 py-2 text-sm font-bold text-white">
                        Choisir un fichier
                      </span>
                    </label>

                    <input id="cv-file" type="file" accept=".pdf,.doc,.docx" onChange={handleFileChange} className="hidden" />

                    {loading && uploadProgress > 0 && (
                      <div>
                        <div className="flex justify-between text-xs text-slate-500 mb-1.5">
                          <span>Upload en cours…</span>
                          <span>{uploadProgress}%</span>
                        </div>
                        <div className="h-2 overflow-hidden rounded-full bg-slate-200">
                          <div
                            className="h-full rounded-full bg-gradient-to-r from-orange-500 to-amber-400 transition-all"
                            style={{ width: `${uploadProgress}%` }}
                          />
                        </div>
                      </div>
                    )}

                    {error && (
                      <div className="flex items-center gap-2 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                        <AlertCircle className="h-4 w-4 shrink-0" />
                        {error}
                      </div>
                    )}

                    <button
                      type="submit"
                      disabled={!cvFile || loading}
                      className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-gradient-to-r from-orange-500 to-amber-500 py-3.5 text-sm font-bold text-white shadow-[0_4px_20px_rgba(234,88,12,0.35)] transition hover:from-orange-600 hover:to-amber-600 disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      {loading ? <><Loader2 className="h-4 w-4 animate-spin" /> Envoi…</> : 'Lancer l\'analyse'}
                    </button>
                  </form>
                </div>

                {/* Right — how it works */}
                <div className="flex flex-col justify-center gap-6 bg-[#0B1020] p-8 sm:p-10">
                  <p className="text-xs font-semibold uppercase tracking-widest text-orange-300">
                    Comment ça marche
                  </p>
                  {[
                    { n: '01', t: 'Upload du CV', d: 'Votre fichier est envoyé de manière sécurisée.' },
                    { n: '02', t: 'Extraction NLP', d: 'Le moteur identifie compétences, diplômes et expériences.' },
                    { n: '03', t: 'Matching IA', d: 'Votre profil est comparé aux fiches métiers par similarité.' },
                    { n: '04', t: 'Résultats', d: 'Score, compétences et recommandations personnalisées.' },
                  ].map(({ n, t, d }) => (
                    <div key={n} className="flex gap-4">
                      <span className="font-display text-2xl font-extrabold text-white/20 w-8 shrink-0">{n}</span>
                      <div>
                        <p className="text-sm font-bold text-white">{t}</p>
                        <p className="mt-0.5 text-xs text-slate-500">{d}</p>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* ── PROCESSING ────────────────────────────────────────────────── */}
          {analysisStatus === 'PROCESSING' && (
            <div className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-sm">
              <div className="flex flex-col items-center px-8 py-20 text-center">
                <div className="relative flex h-24 w-24 items-center justify-center">
                  <div className="absolute inset-0 animate-ping rounded-full bg-orange-500/20" />
                  <div className="absolute inset-2 animate-pulse rounded-full bg-orange-500/30" />
                  <Brain className="relative h-10 w-10 text-orange-500" />
                </div>
                <h2 className="mt-8 font-display text-2xl font-bold text-[#0B1020]">
                  Analyse en cours…
                </h2>
                <p className="mt-3 max-w-sm text-sm text-slate-500">
                  Le moteur NLP extrait vos compétences et calcule votre profil d&apos;employabilité. Cela prend environ 10–20 secondes.
                </p>
                <div className="mt-8 w-full max-w-xs">
                  <div className="h-1.5 overflow-hidden rounded-full bg-slate-100">
                    <div className="h-full animate-pulse rounded-full bg-gradient-to-r from-orange-500 to-amber-400" style={{ width: `${Math.min(95, 20 + pollCount * 8)}%` }} />
                  </div>
                  <p className="mt-2 text-xs text-slate-400">Vérification en cours…</p>
                </div>
              </div>
            </div>
          )}

          {/* ── RESULTS ───────────────────────────────────────────────────── */}
          {analysisStatus === 'COMPLETED' && (
            <div className="space-y-6">

              {/* Score banner */}
              <div className="overflow-hidden rounded-3xl bg-gradient-to-r from-[#0B1020] via-[#151B2E] to-[#0B1020] p-8">
                <div className="flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
                  <div className="flex items-center gap-5">
                    <span className="flex h-16 w-16 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-orange-500 to-amber-400 text-white shadow-lg">
                      <Sparkles className="h-8 w-8" />
                    </span>
                    <div>
                      <p className="text-xs font-semibold uppercase tracking-widest text-orange-300">
                        Analyse terminée
                      </p>
                      <h2 className="mt-1 font-display text-2xl font-extrabold text-white">
                        Votre profil est prêt
                      </h2>
                      {bio && (
                        <p className="mt-1 max-w-lg text-sm text-slate-400 line-clamp-2">{bio}</p>
                      )}
                    </div>
                  </div>
                  {prepScore != null && (
                    <div className="flex shrink-0 flex-col items-center">
                      <div className="relative h-24 w-24">
                        <svg className="-rotate-90" viewBox="0 0 36 36" aria-hidden>
                          <path d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="currentColor" strokeWidth="3" className="text-white/10" />
                          <path d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" fill="none" stroke="url(#cvGrad)" strokeWidth="3" strokeLinecap="round"
                            strokeDasharray={`${Math.min(100, prepScore)} ${100 - Math.min(100, prepScore)}`} />
                          <defs>
                            <linearGradient id="cvGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                              <stop offset="0%" stopColor="#ea580c" />
                              <stop offset="100%" stopColor="#f59e0b" />
                            </linearGradient>
                          </defs>
                        </svg>
                        <span className="absolute inset-0 flex items-center justify-center font-display text-xl font-extrabold text-white">
                          {Math.round(prepScore)}
                        </span>
                      </div>
                      <p className="mt-1 text-xs text-slate-500">Score préparation</p>
                    </div>
                  )}
                </div>
              </div>

              {/* Tabs */}
              <div className="flex overflow-x-auto rounded-2xl border border-slate-200 bg-white p-1.5 shadow-sm gap-1">
                {TABS.map(({ id, label, icon: Icon }) => (
                  <button
                    key={id}
                    onClick={() => setActiveTab(id)}
                    className={`flex flex-1 items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold whitespace-nowrap transition ${
                      activeTab === id
                        ? 'bg-gradient-to-r from-orange-500 to-amber-500 text-white shadow-sm'
                        : 'text-slate-600 hover:bg-slate-50'
                    }`}
                  >
                    <Icon className="h-4 w-4" />
                    {label}
                  </button>
                ))}
              </div>

              {/* ── Tab: Profil ── */}
              {activeTab === 'profil' && (
                <div className="grid gap-5 sm:grid-cols-2">
                  {/* Biographie */}
                  <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm sm:col-span-2">
                    <div className="flex items-center gap-3">
                      <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-orange-500 to-amber-400 text-white">
                        <User className="h-5 w-5" />
                      </span>
                      <h3 className="font-display text-lg font-bold text-[#0B1020]">Biographie extraite</h3>
                    </div>
                    <p className="mt-4 text-sm leading-relaxed text-slate-600">
                      {bio || 'Aucune biographie extraite.'}
                    </p>
                  </div>

                  {/* Score */}
                  {prepScore != null && (
                    <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm">
                      <h3 className="font-display text-lg font-bold text-[#0B1020]">Score de préparation</h3>
                      <div className="mt-4 flex items-baseline gap-1">
                        <span className="font-display text-5xl font-extrabold text-[#0B1020]">{Math.round(prepScore)}</span>
                        <span className="text-xl text-slate-400">/100</span>
                      </div>
                      <div className="mt-4 h-2.5 overflow-hidden rounded-full bg-slate-100">
                        <div
                          className="h-full rounded-full bg-gradient-to-r from-orange-500 to-amber-400"
                          style={{ width: `${Math.min(100, prepScore)}%` }}
                        />
                      </div>
                      <p className="mt-3 text-xs text-slate-500">
                        Indice de qualité et de complétude du CV analysé par le moteur NLP.
                      </p>
                    </div>
                  )}

                  {/* Compétences count */}
                  <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm">
                    <h3 className="font-display text-lg font-bold text-[#0B1020]">Compétences détectées</h3>
                    <p className="mt-4 font-display text-5xl font-extrabold text-[#0B1020]">{skills.length}</p>
                    <p className="mt-2 text-xs text-slate-500">compétences extraites et indexées dans votre profil</p>
                    <button
                      onClick={() => setActiveTab('skills')}
                      className="mt-4 inline-flex items-center gap-1 text-sm font-bold text-teal-600 hover:text-teal-700 transition"
                    >
                      Voir les compétences <ChevronRight className="h-4 w-4" />
                    </button>
                  </div>

                  {/* Prochaines étapes */}
                  <div className="rounded-3xl border border-slate-200 bg-[#0B1020] p-7 shadow-sm sm:col-span-2">
                    <h3 className="font-display text-lg font-bold text-white">Prochaines étapes recommandées</h3>
                    <div className="mt-5 grid gap-3 sm:grid-cols-3">
                      {[
                        { to: '/gap-analysis', label: 'Gap Analysis', desc: 'Comparer avec un métier cible', icon: Target, color: 'from-teal-500 to-cyan-400' },
                        { to: '/psychometric', label: 'Test RIASEC', desc: 'Affiner votre profil de personnalité', icon: Brain, color: 'from-violet-500 to-purple-400' },
                        { to: '/reconversion', label: 'Reconversion', desc: 'Identifier vos pistes de carrière', icon: ArrowRight, color: 'from-orange-500 to-amber-400' },
                      ].map(({ to, label, desc, icon: Icon, color }) => (
                        <Link
                          key={to}
                          to={to}
                          className="flex items-center gap-3 rounded-2xl border border-white/10 bg-white/5 p-4 transition hover:bg-white/10"
                        >
                          <span className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br ${color} text-white`}>
                            <Icon className="h-5 w-5" />
                          </span>
                          <div>
                            <p className="text-sm font-bold text-white">{label}</p>
                            <p className="text-xs text-slate-500">{desc}</p>
                          </div>
                        </Link>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {/* ── Tab: Compétences ── */}
              {activeTab === 'skills' && (
                <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm">
                  <div className="flex items-center justify-between gap-4">
                    <h3 className="font-display text-xl font-bold text-[#0B1020]">
                      Compétences extraites
                    </h3>
                    <span className="rounded-full bg-orange-100 px-3 py-1 text-xs font-bold text-orange-700">
                      {skills.length} détectées
                    </span>
                  </div>

                  {skills.length === 0 ? (
                    <div className="mt-8 rounded-2xl border border-dashed border-slate-200 bg-slate-50 px-6 py-12 text-center">
                      <Brain className="mx-auto h-10 w-10 text-slate-300" />
                      <p className="mt-3 text-sm text-slate-500">Aucune compétence extraite — réessayez avec un CV plus détaillé.</p>
                    </div>
                  ) : (
                    <ul className="mt-6 grid gap-3 sm:grid-cols-2">
                      {skills.map((skill, i) => (
                        <li
                          key={skill.id}
                          className="flex items-center gap-4 rounded-2xl border border-slate-100 bg-slate-50/50 p-4"
                        >
                          <span className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br ${SKILL_COLORS[i % SKILL_COLORS.length]} text-white text-xs font-bold shadow`}>
                            {skill.name.charAt(0).toUpperCase()}
                          </span>
                          <div className="min-w-0 flex-1">
                            <p className="text-sm font-semibold text-[#0B1020] truncate">{skill.name}</p>
                            <p className="text-xs text-slate-400">Compétence indexée</p>
                          </div>
                          <CheckCircle2 className="h-4 w-4 shrink-0 text-teal-500" />
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              )}

              {/* ── Tab: Recommandations ── */}
              {activeTab === 'reco' && (
                <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm">
                  <h3 className="font-display text-xl font-bold text-[#0B1020]">Recommandations métiers</h3>
                  <p className="mt-1 text-sm text-slate-500">
                    Postes les plus proches de votre profil, classés par score de matching.
                  </p>

                  {recommendations.length === 0 ? (
                    <div className="mt-8 rounded-2xl border border-dashed border-slate-200 bg-slate-50 px-6 py-12 text-center">
                      <Star className="mx-auto h-10 w-10 text-slate-300" />
                      <p className="mt-3 text-sm font-semibold text-slate-600">Aucune recommandation pour l&apos;instant</p>
                      <p className="mt-1 text-xs text-slate-400">
                        La base de données ne contient pas encore d&apos;offres d&apos;emploi. Les recommandations apparaîtront dès que des métiers seront ajoutés.
                      </p>
                      <Link
                        to="/metiers-prometteurs"
                        className="mt-5 inline-flex items-center gap-1.5 rounded-full bg-[#0B1020] px-5 py-2.5 text-sm font-bold text-white"
                      >
                        Explorer les métiers <ArrowRight className="h-4 w-4" />
                      </Link>
                    </div>
                  ) : (
                    <ul className="mt-6 space-y-4">
                      {recommendations.map((r, i) => (
                        <li key={r.id} className="flex items-center gap-5 rounded-2xl border border-slate-100 p-5">
                          <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-orange-500 to-amber-400 text-sm font-extrabold text-white shadow">
                            {i + 1}
                          </span>
                          <div className="flex-1 min-w-0">
                            <p className="text-sm font-bold text-[#0B1020] truncate">{r.job_title}</p>
                            <p className="text-xs text-slate-500 truncate">{r.job_company}</p>
                          </div>
                          <span className="shrink-0 rounded-full bg-teal-100 px-3 py-1 text-xs font-bold text-teal-700">
                            {r.matching_score}/100
                          </span>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              )}

              {/* ── Tab: Marché ── */}
              {activeTab === 'marche' && (
                <div className="space-y-5">
                  {/* Trending */}
                  <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm">
                    <h3 className="font-display text-xl font-bold text-[#0B1020]">Métiers tendance</h3>
                    {trending.length === 0 ? (
                      <div className="mt-6 rounded-2xl border border-dashed border-slate-200 bg-slate-50 px-6 py-10 text-center">
                        <TrendingUp className="mx-auto h-10 w-10 text-slate-300" />
                        <p className="mt-3 text-sm text-slate-500">Pas encore de données marché.</p>
                        <Link to="/metiers-prometteurs" className="mt-4 inline-flex items-center gap-1.5 rounded-full border border-slate-200 px-5 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50">
                          Voir les métiers <ArrowRight className="h-4 w-4" />
                        </Link>
                      </div>
                    ) : (
                      <ul className="mt-5 space-y-3">
                        {trending.slice(0, 6).map((job, i) => (
                          <li key={job.id || i} className="flex items-center justify-between gap-4 rounded-xl border border-slate-100 bg-slate-50/50 px-4 py-3">
                            <div className="min-w-0">
                              <p className="text-sm font-semibold text-[#0B1020] truncate">{job.title}</p>
                              <p className="text-xs text-slate-400 truncate">{job.sector}</p>
                            </div>
                            {job.demand_level && (
                              <span className={`shrink-0 rounded-full px-2.5 py-1 text-[10px] font-bold uppercase ${
                                job.demand_level === 'VERY_HIGH' ? 'bg-orange-100 text-orange-700' :
                                job.demand_level === 'MEDIUM' ? 'bg-amber-100 text-amber-700' :
                                'bg-slate-100 text-slate-600'
                              }`}>
                                {job.demand_level === 'VERY_HIGH' ? 'Très forte' : job.demand_level === 'MEDIUM' ? 'Moyenne' : 'Faible'}
                              </span>
                            )}
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  {/* Market salary */}
                  {marketData && (
                    <div className="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm">
                      <h3 className="font-display text-xl font-bold text-[#0B1020]">Baromètre des salaires</h3>
                      <pre className="mt-4 overflow-auto rounded-xl bg-slate-50 p-4 text-xs text-slate-600">
                        {JSON.stringify(marketData, null, 2).slice(0, 500)}…
                      </pre>
                    </div>
                  )}
                </div>
              )}

            </div>
          )}

        </div>
      </main>

      <Footer />
    </div>
  )
}

export default CVAnalysis
