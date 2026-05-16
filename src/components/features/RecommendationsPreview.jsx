import { Link } from 'react-router-dom'
import { ArrowRight, BarChart3, Brain, Sparkles, Target } from 'lucide-react'

const steps = [
  {
    num: '01',
    icon: Brain,
    title: 'Uploadez votre CV',
    desc: 'Le moteur NLP extrait vos compétences, diplômes et expériences en quelques secondes.',
    color: 'from-orange-500 to-amber-400',
  },
  {
    num: '02',
    icon: Target,
    title: 'Matching IA',
    desc: 'Votre profil est comparé à des centaines de métiers par similarité vectorielle.',
    color: 'from-teal-500 to-cyan-400',
  },
  {
    num: '03',
    icon: BarChart3,
    title: 'Plan d\'action',
    desc: 'Recevez vos recommandations personnalisées et les formations pour combler vos gaps.',
    color: 'from-violet-500 to-purple-400',
  },
]

function RecommendationsPreview() {
  return (
    <section className="bg-white py-20 sm:py-28" aria-labelledby="titre-comment">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">

        {/* How it works */}
        <div className="mx-auto max-w-2xl text-center">
          <span className="inline-block rounded-full border border-violet-200 bg-violet-50 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-violet-600">
            Comment ça marche
          </span>
          <h2 id="titre-comment" className="mt-5 font-display text-4xl font-extrabold tracking-tight text-[#0B1020] sm:text-5xl">
            3 étapes vers votre carrière idéale
          </h2>
        </div>

        <div className="mt-14 grid gap-6 sm:grid-cols-3">
          {steps.map(({ num, icon: Icon, title, desc, color }) => (
            <div key={num} className="relative rounded-3xl border border-slate-100 bg-[#F4F6FB] p-8">
              {/* Number */}
              <span className="font-display text-5xl font-extrabold text-slate-100">{num}</span>

              {/* Icon */}
              <span className={`mt-2 inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br ${color} text-white shadow-lg`}>
                <Icon className="h-6 w-6" aria-hidden />
              </span>

              <h3 className="mt-5 font-display text-xl font-bold text-[#0B1020]">{title}</h3>
              <p className="mt-2.5 text-sm leading-relaxed text-slate-500">{desc}</p>
            </div>
          ))}
        </div>

        {/* CTA Banner */}
        <div className="mt-10 overflow-hidden rounded-3xl bg-gradient-to-r from-[#0B1020] via-[#151B2E] to-[#0B1020] p-10 shadow-2xl">
          <div className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full bg-orange-500/20 blur-3xl" aria-hidden />

          <div className="relative flex flex-col items-center gap-8 text-center lg:flex-row lg:justify-between lg:text-left">
            <div className="flex items-start gap-5">
              <span className="flex h-14 w-14 shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-orange-500 to-amber-400 text-white shadow-glow">
                <Sparkles className="h-7 w-7" aria-hidden />
              </span>
              <div>
                <h3 className="font-display text-2xl font-extrabold text-white sm:text-3xl">
                  Prêt à trouver votre voie ?
                </h3>
                <p className="mt-2 max-w-lg text-sm leading-relaxed text-slate-400">
                  Créez votre compte gratuitement, uploadez votre CV et recevez vos premières recommandations en moins de 2 minutes.
                </p>
              </div>
            </div>

            <div className="flex shrink-0 flex-col gap-3 sm:flex-row">
              <Link
                to="/register"
                className="inline-flex items-center justify-center gap-2 rounded-full bg-gradient-to-r from-orange-500 to-amber-500 px-7 py-3 text-sm font-bold text-white shadow-[0_4px_20px_rgba(234,88,12,0.4)] transition hover:from-orange-600 hover:to-amber-600"
              >
                S&apos;inscrire gratuitement
                <ArrowRight className="h-4 w-4" aria-hidden />
              </Link>
              <Link
                to="/dashboard"
                className="inline-flex items-center justify-center gap-2 rounded-full border border-white/15 bg-white/5 px-7 py-3 text-sm font-semibold text-white transition hover:bg-white/10"
              >
                Voir le dashboard
              </Link>
            </div>
          </div>
        </div>

      </div>
    </section>
  )
}

export default RecommendationsPreview
