import { ArrowRight, Brain, CheckCircle2, Star, Users, Zap } from 'lucide-react'
import { Link } from 'react-router-dom'

const stats = [
  { value: '10+', label: 'Modules IA' },
  { value: '100%', label: 'Gratuit' },
  { value: 'CI', label: 'Ancré ici' },
]

function HeroSection() {
  return (
    <section
      id="accueil"
      className="relative overflow-hidden bg-[#0B1020] text-white"
    >
      {/* Mesh gradient blobs */}
      <div className="pointer-events-none absolute -left-40 -top-40 h-[600px] w-[600px] rounded-full bg-orange-600/20 blur-[120px]" aria-hidden />
      <div className="pointer-events-none absolute -right-40 bottom-0 h-[500px] w-[500px] rounded-full bg-teal-500/15 blur-[100px]" aria-hidden />
      <div className="pointer-events-none absolute left-1/2 top-1/3 h-64 w-64 -translate-x-1/2 rounded-full bg-amber-500/10 blur-[80px]" aria-hidden />

      <div className="relative mx-auto max-w-6xl px-4 pb-20 pt-20 sm:px-6 sm:pt-24 lg:px-8 lg:pb-28 lg:pt-32">
        <div className="flex flex-col items-center gap-16 lg:flex-row lg:items-center lg:gap-12">

          {/* LEFT — copy */}
          <div className="w-full text-center lg:w-[55%] lg:text-left">
            {/* Badge */}
            <span className="inline-flex items-center gap-2 rounded-full border border-orange-400/30 bg-orange-500/10 px-4 py-1.5 text-xs font-semibold uppercase tracking-widest text-orange-300">
              <Zap className="h-3 w-3" />
              Plateforme IA · Côte d&apos;Ivoire
            </span>

            {/* Headline */}
            <h1 className="mt-7 font-display text-5xl font-extrabold leading-[1.05] tracking-tight sm:text-6xl lg:text-[4rem]">
              Trouvez votre{' '}
              <span className="relative inline-block">
                <span className="bg-gradient-to-r from-orange-400 via-amber-300 to-orange-500 bg-clip-text text-transparent">
                  métier idéal
                </span>
                <span className="absolute -bottom-1 left-0 h-[3px] w-full rounded-full bg-gradient-to-r from-orange-400 to-amber-400 opacity-60" />
              </span>
              <br />
              avec l&apos;IA
            </h1>

            <p className="mt-6 max-w-lg text-base leading-relaxed text-slate-400 sm:text-lg lg:max-w-none">
              Analysez votre CV, découvrez les métiers qui vous correspondent, combler vos lacunes de compétences — le tout guidé par une IA conçue pour le marché africain.
            </p>

            {/* CTAs */}
            <div className="mt-9 flex flex-col items-center gap-4 sm:flex-row sm:justify-center lg:justify-start">
              <Link
                to="/register"
                className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-gradient-to-r from-orange-500 to-amber-500 px-8 py-3.5 text-sm font-bold text-white shadow-[0_4px_24px_rgba(234,88,12,0.4)] transition hover:from-orange-600 hover:to-amber-600 hover:shadow-[0_4px_32px_rgba(234,88,12,0.55)] sm:w-auto"
              >
                Commencer gratuitement
                <ArrowRight className="h-4 w-4 shrink-0" aria-hidden />
              </Link>
              <a
                href="#fonctionnalites"
                className="inline-flex w-full items-center justify-center gap-2 rounded-full border border-white/15 bg-white/5 px-8 py-3.5 text-sm font-semibold text-white backdrop-blur transition hover:bg-white/10 sm:w-auto"
              >
                Voir les fonctionnalités
              </a>
            </div>

            {/* Checklist */}
            <ul className="mt-8 space-y-2.5 text-sm text-slate-400">
              {[
                'Analyse NLP du CV en quelques secondes',
                'Matching vectoriel avec 100+ métiers',
                'Coach IA disponible 24h/24',
              ].map((t) => (
                <li key={t} className="flex items-center gap-2.5">
                  <CheckCircle2 className="h-4 w-4 shrink-0 text-teal-400" aria-hidden />
                  {t}
                </li>
              ))}
            </ul>

            {/* Mini stats */}
            <div className="mt-10 flex items-center gap-6 border-t border-white/10 pt-8 sm:gap-10">
              {stats.map(({ value, label }) => (
                <div key={label}>
                  <p className="font-display text-2xl font-extrabold text-white sm:text-3xl">{value}</p>
                  <p className="mt-0.5 text-xs text-slate-500">{label}</p>
                </div>
              ))}
              <div className="ml-auto flex -space-x-2">
                {[...Array(4)].map((_, i) => (
                  <div
                    key={i}
                    className="flex h-8 w-8 items-center justify-center rounded-full border-2 border-[#0B1020] bg-gradient-to-br from-orange-400 to-teal-400 text-[10px] font-bold text-white shadow"
                  >
                    {['AB', 'KO', 'DM', '+'][i]}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* RIGHT — floating card */}
          <div className="relative w-full lg:w-[45%]">
            {/* Main card */}
            <div className="relative z-10 overflow-hidden rounded-3xl border border-white/10 bg-white/[0.05] p-7 shadow-2xl backdrop-blur-md">
              {/* Card header */}
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-orange-500 to-amber-400 shadow-lg">
                    <Brain className="h-5 w-5 text-white" aria-hidden />
                  </span>
                  <div>
                    <p className="text-sm font-bold text-white">OrientIA</p>
                    <p className="text-xs text-slate-500">Analyse en cours…</p>
                  </div>
                </div>
                <span className="flex items-center gap-1.5 rounded-full bg-teal-500/20 px-3 py-1 text-xs font-semibold text-teal-300">
                  <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-teal-400" />
                  Live
                </span>
              </div>

              {/* Progress bars */}
              <div className="mt-6 space-y-4">
                {[
                  { label: 'Compétences détectées', pct: 87, color: 'from-orange-500 to-amber-400' },
                  { label: 'Score matching métiers', pct: 73, color: 'from-teal-500 to-cyan-400' },
                  { label: 'Préparation CV', pct: 91, color: 'from-violet-500 to-purple-400' },
                ].map(({ label, pct, color }) => (
                  <div key={label}>
                    <div className="flex justify-between text-xs text-slate-400">
                      <span>{label}</span>
                      <span className="font-semibold text-white">{pct}%</span>
                    </div>
                    <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-white/10">
                      <div
                        className={`h-full rounded-full bg-gradient-to-r ${color}`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              {/* Divider */}
              <div className="my-5 border-t border-white/10" />

              {/* Top métiers */}
              <p className="text-xs font-semibold uppercase tracking-widest text-slate-500">
                Métiers recommandés
              </p>
              <ul className="mt-3 space-y-2">
                {[
                  { title: 'Data Analyst', score: 94, color: 'bg-orange-500' },
                  { title: 'Chef de projet IT', score: 88, color: 'bg-teal-500' },
                  { title: 'Business Developer', score: 81, color: 'bg-violet-500' },
                ].map(({ title, score, color }) => (
                  <li
                    key={title}
                    className="flex items-center justify-between rounded-xl bg-white/5 px-4 py-2.5"
                  >
                    <div className="flex items-center gap-2.5">
                      <span className={`h-2 w-2 rounded-full ${color}`} />
                      <span className="text-sm font-medium text-white">{title}</span>
                    </div>
                    <span className="flex items-center gap-1 text-xs font-bold text-amber-300">
                      <Star className="h-3 w-3 fill-amber-300 text-amber-300" aria-hidden />
                      {score}
                    </span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Floating badge bottom-left */}
            <div className="absolute -bottom-4 -left-4 z-20 flex items-center gap-2.5 rounded-2xl border border-white/10 bg-[#151B2E] px-4 py-3 shadow-xl">
              <Users className="h-5 w-5 text-teal-400" aria-hidden />
              <div>
                <p className="text-xs font-bold text-white">Communauté active</p>
                <p className="text-[10px] text-slate-500">Côte d&apos;Ivoire &amp; diaspora</p>
              </div>
            </div>

            {/* Glow */}
            <div className="absolute -right-10 top-10 h-64 w-64 rounded-full bg-orange-500/20 blur-3xl" aria-hidden />
          </div>

        </div>
      </div>

      {/* Bottom wave */}
      <div className="absolute bottom-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-white/10 to-transparent" />
    </section>
  )
}

export default HeroSection
