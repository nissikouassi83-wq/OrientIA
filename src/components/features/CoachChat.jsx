import { useEffect, useRef } from 'react'
import { Bot, User } from 'lucide-react'

/**
 * Fil de discussion — bulles refonte (dégradé assistant).
 */
function CoachChat({ messages, chargementEnvoi }) {
  const finRef = useRef(null)

  useEffect(() => {
    finRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, chargementEnvoi])

  return (
    <div
      className="max-h-[min(70vh,560px)] overflow-y-auto rounded-2xl border border-slate-200/90 bg-gradient-to-b from-slate-50/90 to-white p-4 sm:p-6"
      role="log"
      aria-live="polite"
      aria-relevant="additions"
    >
      {messages.length === 0 ? (
        <p className="py-10 text-center text-sm text-slate-500">
          Posez votre première question : entretien, lettre de motivation, secteur (agro, santé,
          finance…).
        </p>
      ) : null}
      <ul className="flex flex-col gap-4">
        {messages.map((msg) => {
          const estUtilisateur = msg.role === 'user'
          return (
            <li
              key={msg.id ?? `${msg.role}-${msg.created_at}`}
              className={`flex gap-3 ${estUtilisateur ? 'flex-row-reverse' : 'flex-row'}`}
            >
              <span
                className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-full shadow-sm ${
                  estUtilisateur
                    ? 'bg-brand-ink text-white'
                    : 'bg-gradient-to-br from-brand-teal to-cyan-600 text-white'
                }`}
                aria-hidden
              >
                {estUtilisateur ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
              </span>
              <div
                className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  estUtilisateur
                    ? 'bg-brand-ink text-white shadow-soft'
                    : 'border border-slate-200/80 bg-white text-slate-800 shadow-sm'
                }`}
              >
                {msg.content}
              </div>
            </li>
          )
        })}
      </ul>
      {chargementEnvoi ? (
        <p className="mt-4 text-center text-xs font-medium text-brand-accent">Le coach réfléchit…</p>
      ) : null}
      <div ref={finRef} />
    </div>
  )
}

export default CoachChat
