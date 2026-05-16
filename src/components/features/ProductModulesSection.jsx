import { Link } from 'react-router-dom'
import { ArrowRight, Briefcase, Compass, Brain, BarChart3, FileText, Map } from 'lucide-react'

const modules = [
  {
    to: '/psychometric',
    title: 'Test psychométrique',
    desc: 'Découvrez votre profil RIASEC en répondant à des questions adaptatives. L\'IA affine les résultats en temps réel.',
    icon: Brain,
    tag: 'Nouveau',
    tagColor: 'bg-violet-100 text-violet-700',
    accent: 'group-hover:from-violet-500 group-hover:to-purple-600',
    iconBg: 'from-violet-500 to-purple-600',
  },
  {
    to: '/cv-analysis',
    title: 'Analyse de CV',
    desc: 'Uploadez votre CV et obtenez une analyse complète de vos compétences, pistes de reconversion et secteurs porteurs.',
    icon: FileText,
    tag: 'Populaire',
    tagColor: 'bg-orange-100 text-orange-700',
    accent: 'group-hover:from-orange-500 group-hover:to-amber-500',
    iconBg: 'from-orange-500 to-amber-500',
  },
  {
    to: '/gap-analysis',
    title: 'Gap Analysis',
    desc: 'Comparez votre profil au métier cible via un radar chart interactif et recevez des recommandations de formations.',
    icon: BarChart3,
    tag: 'IA',
    tagColor: 'bg-teal-100 text-teal-700',
    accent: 'group-hover:from-teal-500 group-hover:to-cyan-500',
    iconBg: 'from-teal-500 to-cyan-500',
  },
  {
    to: '/metiers-prometteurs',
    title: 'Métiers prometteurs',
    desc: 'Explorez les métiers en croissance avec filtres par pays, niveau d\'études et télétravail. Salaires et indicateurs inclus.',
    icon: Briefcase,
    tag: 'Marché',
    tagColor: 'bg-blue-100 text-blue-700',
    accent: 'group-hover:from-blue-500 group-hover:to-indigo-500',
    iconBg: 'from-blue-500 to-indigo-500',
  },
  {
    to: '/reconversion',
    title: 'Reconversion intelligente',
    desc: 'Entrez votre filière et vos compétences. L\'IA identifie les pistes de reconversion réalistes en moins de 6 mois.',
    icon: Compass,
    tag: 'Rapide',
    tagColor: 'bg-emerald-100 text-emerald-700',
    accent: 'group-hover:from-emerald-500 group-hover:to-green-500',
    iconBg: 'from-emerald-500 to-green-500',
  },
  {
    to: '/roadmap',
    title: 'Feuille de route',
    desc: 'Suivez l\'évolution du produit : modules en développement, intégrations à venir et prochaines fonctionnalités.',
    icon: Map,
    tag: 'Produit',
    tagColor: 'bg-slate-100 text-slate-600',
    accent: 'group-hover:from-slate-600 group-hover:to-slate-800',
    iconBg: 'from-slate-600 to-slate-800',
  },
]

function ProductModulesSection() {
  return (
    <section className="bg-[#0B1020] py-20 sm:py-28">
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">

        {/* Header */}
        <div className="flex flex-col gap-6 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <span className="inline-block rounded-full border border-orange-400/30 bg-orange-500/10 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-orange-300">
              Modules
            </span>
            <h2 className="mt-4 font-display text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
              Explorez la plateforme
            </h2>
            <p className="mt-4 max-w-xl text-base text-slate-400">
              Six modules interconnectés pour couvrir tout votre parcours d&apos;orientation et d&apos;évolution professionnelle.
            </p>
          </div>
          <Link
            to="/dashboard"
            className="inline-flex shrink-0 items-center gap-2 rounded-full border border-white/15 bg-white/5 px-6 py-2.5 text-sm font-semibold text-white transition hover:bg-white/10"
          >
            Voir mon dashboard
            <ArrowRight className="h-4 w-4" aria-hidden />
          </Link>
        </div>

        {/* Grid */}
        <ul className="mt-12 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {modules.map(({ to, title, desc, icon: Icon, tag, tagColor, iconBg }) => (
            <li key={to}>
              <Link
                to={to}
                className="group flex h-full flex-col rounded-3xl border border-white/8 bg-white/[0.04] p-7 backdrop-blur-sm transition duration-300 hover:-translate-y-1 hover:border-white/15 hover:bg-white/[0.07] hover:shadow-2xl"
              >
                {/* Top row */}
                <div className="flex items-start justify-between">
                  <span className={`inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br ${iconBg} text-white shadow-lg`}>
                    <Icon className="h-6 w-6" aria-hidden />
                  </span>
                  <span className={`rounded-full px-2.5 py-1 text-[10px] font-bold uppercase tracking-wider ${tagColor}`}>
                    {tag}
                  </span>
                </div>

                {/* Content */}
                <h3 className="mt-5 font-display text-lg font-bold text-white group-hover:text-orange-300 transition-colors">
                  {title}
                </h3>
                <p className="mt-2 flex-1 text-sm leading-relaxed text-slate-400">{desc}</p>

                {/* Arrow link */}
                <div className="mt-6 flex items-center gap-1.5 text-sm font-semibold text-teal-400 transition group-hover:gap-2.5 group-hover:text-teal-300">
                  Accéder
                  <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" aria-hidden />
                </div>
              </Link>
            </li>
          ))}
        </ul>
      </div>
    </section>
  )
}

export default ProductModulesSection
