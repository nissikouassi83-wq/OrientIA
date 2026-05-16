import { useState } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircle2, FileUp, FileText, Loader2, Shield, Zap } from 'lucide-react'
import api from '../../lib/api'
import { getAccessToken } from '../../lib/authStorage'

function CVUploadForm() {
  const [nomFichier, setNomFichier] = useState('')
  const [fichier, setFichier] = useState(null)
  const [message, setMessage] = useState('')
  const [erreur, setErreur] = useState('')
  const [envoi, setEnvoi] = useState(false)
  const token = getAccessToken()

  const handleFileChange = (event) => {
    const file = event.target.files?.[0]
    setFichier(file ?? null)
    setNomFichier(file?.name ?? '')
    setMessage('')
    setErreur('')
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setErreur('')
    setMessage('')
    if (!fichier) {
      setErreur('Veuillez sélectionner un fichier PDF ou DOCX.')
      return
    }
    if (!token) {
      setErreur('Connectez-vous pour enregistrer l\'analyse sur votre profil.')
      return
    }
    setEnvoi(true)
    try {
      const fd = new FormData()
      fd.append('cv', fichier)
      await api.post('/api/profile/upload-cv/', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setMessage('CV reçu — analyse lancée ! Consultez votre tableau de bord dans quelques instants.')
      setNomFichier('')
      setFichier(null)
    } catch {
      setErreur("Envoi impossible. Vérifiez le format (PDF/DOCX) et que l'API est démarrée.")
    } finally {
      setEnvoi(false)
    }
  }

  return (
    <section id="analyse-cv" className="bg-[#0B1020] py-20 sm:py-28">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <div className="grid gap-10 lg:grid-cols-2 lg:gap-16 lg:items-center">

          {/* LEFT — copy */}
          <div>
            <span className="inline-block rounded-full border border-orange-400/30 bg-orange-500/10 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-orange-300">
              Upload CV
            </span>
            <h2 className="mt-5 font-display text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
              Votre CV,<br />
              <span className="text-transparent bg-clip-text bg-gradient-to-r from-orange-400 to-amber-300">
                analysé en 30 sec
              </span>
            </h2>
            <p className="mt-5 text-base leading-relaxed text-slate-400">
              Déposez votre CV et notre moteur NLP extrait automatiquement vos compétences, diplômes et expériences pour alimenter votre tableau de bord.
            </p>

            <ul className="mt-8 space-y-4">
              {[
                { icon: Zap, text: 'Extraction NLP en temps réel' },
                { icon: Shield, text: 'PDF et DOCX acceptés · Max 10 Mo' },
                { icon: CheckCircle2, text: 'Résultats dans votre dashboard' },
              ].map(({ icon: Icon, text }) => (
                <li key={text} className="flex items-center gap-3 text-sm text-slate-400">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-white/5">
                    <Icon className="h-4 w-4 text-teal-400" aria-hidden />
                  </span>
                  {text}
                </li>
              ))}
            </ul>
          </div>

          {/* RIGHT — upload card */}
          <div className="rounded-3xl border border-white/10 bg-white/[0.05] p-8 backdrop-blur-md">

            {!token ? (
              <div className="mb-6 rounded-2xl border border-amber-400/20 bg-amber-400/10 px-5 py-4">
                <p className="text-sm text-amber-200">
                  <Link to="/login" className="font-bold text-orange-300 underline underline-offset-2">
                    Connectez-vous
                  </Link>{' '}
                  pour envoyer votre CV et alimenter votre profil.
                </p>
              </div>
            ) : (
              <div className="mb-6 flex items-center gap-2 rounded-2xl border border-teal-400/20 bg-teal-400/10 px-5 py-3">
                <CheckCircle2 className="h-4 w-4 shrink-0 text-teal-400" aria-hidden />
                <p className="text-sm font-medium text-teal-300">Session active — prêt à analyser</p>
              </div>
            )}

            <form className="space-y-5" onSubmit={handleSubmit}>
              {/* Drop zone */}
              <label
                htmlFor="cv-upload"
                className="group flex cursor-pointer flex-col items-center gap-4 rounded-2xl border-2 border-dashed border-white/15 bg-white/5 px-6 py-10 text-center transition hover:border-orange-400/50 hover:bg-white/[0.07]"
              >
                <span className="flex h-16 w-16 items-center justify-center rounded-2xl bg-gradient-to-br from-orange-500 to-amber-400 shadow-[0_4px_20px_rgba(234,88,12,0.35)] transition group-hover:shadow-[0_4px_28px_rgba(234,88,12,0.5)]">
                  <FileUp className="h-8 w-8 text-white" aria-hidden />
                </span>
                <div>
                  <p className="text-sm font-semibold text-white">Glisser-déposer ou parcourir</p>
                  <p className="mt-1 text-xs text-slate-500">PDF recommandé · DOCX supporté · Max 10 Mo</p>
                </div>
                <span className="inline-flex items-center justify-center rounded-full bg-gradient-to-r from-orange-500 to-amber-400 px-6 py-2 text-sm font-bold text-white shadow transition group-hover:from-orange-600 group-hover:to-amber-500">
                  Choisir un fichier
                </span>
              </label>

              <input
                id="cv-upload"
                name="cv"
                type="file"
                accept=".pdf,.doc,.docx"
                onChange={handleFileChange}
                className="hidden"
              />

              {/* File name */}
              <div className="flex items-center gap-2.5 rounded-xl border border-white/10 bg-white/5 px-4 py-3">
                <FileText className="h-4 w-4 shrink-0 text-slate-500" aria-hidden />
                <span className="truncate text-sm text-slate-400">
                  {nomFichier || 'Aucun fichier sélectionné'}
                </span>
              </div>

              {erreur && (
                <p className="rounded-xl border border-red-400/20 bg-red-400/10 px-4 py-3 text-sm text-red-300" role="alert">
                  {erreur}
                </p>
              )}
              {message && (
                <p className="rounded-xl border border-teal-400/20 bg-teal-400/10 px-4 py-3 text-sm text-teal-300" role="status">
                  {message}
                </p>
              )}

              <button
                type="submit"
                disabled={envoi}
                className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-gradient-to-r from-orange-500 to-amber-500 py-3.5 text-sm font-bold text-white shadow-[0_4px_20px_rgba(234,88,12,0.4)] transition hover:from-orange-600 hover:to-amber-600 disabled:opacity-60"
              >
                {envoi ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
                    Analyse en cours…
                  </>
                ) : (
                  'Lancer l\'analyse'
                )}
              </button>
            </form>
          </div>

        </div>
      </div>
    </section>
  )
}

export default CVUploadForm
