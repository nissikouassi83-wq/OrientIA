import { Link } from 'react-router-dom'
import { BrainCircuit, FileSearch, GitCompare, MapPinned, MessageCircle, TrendingUp } from 'lucide-react'

const features = [
  {
    title: 'Analyse NLP du CV',
    description: 'Extraction automatique des compétences, diplômes et expériences depuis PDF ou DOCX via un moteur NLP avancé.',
    icon: FileSearch,
    gradient: 'from-orange-500 to-amber-400',
    bg: 'from-orange-50 to-amber-50/40',
    span: 'lg:col-span-2',
  },
  {
    title: 'Matching vectoriel IA',
    description: 'Score de correspondance 0-100 calculé par similarité cosinus entre votre profil et les fiches métiers.',
    icon: GitCompare,
    gradient: 'from-teal-500 to-cyan-400',
    bg: 'from-teal-50 to-cyan-50/40',
    span: '',
  },
  {
    title: 'Coach IA 24/7',
    description: 'Assistant conversationnel intelligent pour simuler des entretiens, conseiller sur la carrière et répondre à vos questions.',
    icon: BrainCircuit,
    gradient: 'from-violet-500 to-purple-400',
    bg: 'from-violet-50 to-purple-50/40',
    span: '',
    link: '/coach',
    linkLabel: 'Ouvrir le coach →',
  },
  {
    title: 'Gap Analysis',
    description: 'Radar chart interactif comparant vos compétences actuelles aux exigences du métier cible, avec recommandations de formations.',
    icon: TrendingUp,
    gradient: 'from-blue-500 to-indigo-400',
    bg: 'from-blue-50 to-indigo-50/40',
    span: '',
  },
  {
    title: 'Cartographie métiers CI',
    description: 'Base de métiers couvrant l\'agriculture, la tech, la finance, la santé et le BTP — alignée sur le marché ivoirien et africain.',
    icon: MapPinned,
    gradient: 'from-emerald-500 to-green-400',
    bg: 'from-emerald-50 to-green-50/40',
    span: 'lg:col-span-2',
    link: '/metiers-prometteurs',
    linkLabel: 'Explorer les métiers →',
  },
  {
    title: 'Évaluation psychométrique',
    description: 'Test RIASEC adaptatif pour identifier votre personnalité professionnelle et affiner les recommandations de carrière.',
    icon: MessageCircle,
    gradient: 'from-rose-500 to-pink-400',
    bg: 'from-rose-50 to-pink-50/40',
    span: '',
  },
]

function FeaturesSection() {
  return (
    <section id="fonctionnalites" className="bg-white py-20 sm:py-28">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">

        {/* Header */}
        <div className="mx-auto max-w-2xl text-center">
          <span className="inline-block rounded-full border border-orange-200 bg-orange-50 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-orange-600">
            Fonctionnalités
          </span>
          <h2 className="mt-5 font-display text-4xl font-extrabold tracking-tight text-[#0B1020] sm:text-5xl">
            Tout ce dont vous avez besoin
          </h2>
          <p className="mt-5 text-base leading-relaxed text-slate-500 sm:text-lg">
            Une plateforme complète qui combine IA, données marché et coaching personnalisé pour accélérer votre parcours professionnel.
          </p>
        </div>

        {/* Bento grid */}
        <div className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {features.map((item) => {
            const Icon = item.icon
            return (
              <article
                key={item.title}
                className={`group relative overflow-hidden rounded-3xl border border-slate-100 bg-gradient-to-br ${item.bg} p-7 shadow-sm transition duration-300 hover:-translate-y-1 hover:shadow-xl ${item.span}`}
              >
                {/* Icon */}
                <span className={`inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br ${item.gradient} text-white shadow-lg`}>
                  <Icon className="h-6 w-6" aria-hidden />
                </span>

                {/* Content */}
                <h3 className="mt-5 font-display text-xl font-bold text-[#0B1020]">{item.title}</h3>
                <p className="mt-2.5 text-sm leading-relaxed text-slate-500">{item.description}</p>

                {item.link && (
                  <Link
                    to={item.link}
                    className="mt-5 inline-flex items-center gap-1 text-sm font-bold text-teal-600 transition hover:gap-2 hover:text-teal-700"
                  >
                    {item.linkLabel}
                  </Link>
                )}

                {/* Decorative corner */}
                <div className={`pointer-events-none absolute -right-6 -top-6 h-24 w-24 rounded-full bg-gradient-to-br ${item.gradient} opacity-10 blur-2xl transition group-hover:opacity-20`} aria-hidden />
              </article>
            )
          })}
        </div>
      </div>
    </section>
  )
}

export default FeaturesSection
