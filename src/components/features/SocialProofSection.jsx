import { Building2, HeartPulse, HardHat, LineChart, Megaphone, Sprout } from 'lucide-react'

const secteurs = [
  { label: 'Tech & numérique', detail: 'Développement, data, cybersécurité, produit', icon: Building2, color: 'text-teal-400', bg: 'bg-teal-500/10' },
  { label: 'Finance & assurance', detail: 'Banque, audit, contrôle de gestion, microfinance', icon: LineChart, color: 'text-amber-400', bg: 'bg-amber-500/10' },
  { label: 'Santé & pharma', detail: 'Santé publique, laboratoire, hôpitaux', icon: HeartPulse, color: 'text-rose-400', bg: 'bg-rose-500/10' },
  { label: 'Agro & agro-industrie', detail: 'Cacao, anacarde, qualité, supply chain', icon: Sprout, color: 'text-emerald-400', bg: 'bg-emerald-500/10' },
  { label: 'Marketing & com.', detail: 'Digital, marques, médias, événementiel', icon: Megaphone, color: 'text-violet-400', bg: 'bg-violet-500/10' },
  { label: 'BTP & infrastructure', detail: 'Génie civil, travaux, maintenance industrielle', icon: HardHat, color: 'text-orange-400', bg: 'bg-orange-500/10' },
]

const temoignages = [
  {
    texte: 'OrientIA m\'a aidé à identifier que mes compétences en gestion de projet étaient transférables vers la tech. En 3 mois, j\'avais un nouveau poste.',
    nom: 'Kouamé A.',
    role: 'Chef de projet digital, Abidjan',
    initiale: 'K',
  },
  {
    texte: 'Le Coach IA m\'a préparé à mes entretiens. Les questions étaient précises et les conseils vraiment adaptés au marché ivoirien.',
    nom: 'Mariame D.',
    role: 'Étudiante en Master Finance',
    initiale: 'M',
  },
  {
    texte: 'J\'ai découvert des métiers que je ne connaissais pas. Le Gap Analysis m\'a montré exactement quelles formations faire.',
    nom: 'Serge O.',
    role: 'Reconversion vers la Data Science',
    initiale: 'S',
  },
]

function SocialProofSection() {
  return (
    <>
      {/* SECTEURS */}
      <section className="bg-white py-20 sm:py-28" aria-labelledby="titre-secteurs">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">

          <div className="mx-auto max-w-2xl text-center">
            <span className="inline-block rounded-full border border-teal-200 bg-teal-50 px-4 py-1 text-xs font-semibold uppercase tracking-widest text-teal-600">
              Secteurs
            </span>
            <h2 id="titre-secteurs" className="mt-5 font-display text-4xl font-extrabold tracking-tight text-[#0B1020] sm:text-5xl">
              Multi-secteurs, ancré en Côte d&apos;Ivoire
            </h2>
            <p className="mt-5 text-base leading-relaxed text-slate-500">
              Des fiches métiers et compétences couvrant tous les secteurs clés du marché ivoirien et africain — pour que le matching soit pertinent pour votre parcours.
            </p>
          </div>

          <ul className="mt-14 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {secteurs.map(({ label, detail, icon: Icon, color, bg }) => (
              <li
                key={label}
                className="group flex items-center gap-4 rounded-2xl border border-slate-100 p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-lg"
              >
                <span className={`flex h-12 w-12 shrink-0 items-center justify-center rounded-xl ${bg}`}>
                  <Icon className={`h-6 w-6 ${color}`} aria-hidden />
                </span>
                <div>
                  <p className="font-semibold text-[#0B1020]">{label}</p>
                  <p className="mt-0.5 text-xs text-slate-500">{detail}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </section>

      {/* TÉMOIGNAGES */}
      <section className="bg-[#F4F6FB] py-20 sm:py-24">
        <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
          <div className="mx-auto max-w-xl text-center">
            <h2 className="font-display text-3xl font-extrabold tracking-tight text-[#0B1020] sm:text-4xl">
              Ils ont trouvé leur voie
            </h2>
            <p className="mt-4 text-sm text-slate-500 sm:text-base">
              Des professionnels et étudiants qui ont utilisé OrientIA pour transformer leur carrière.
            </p>
          </div>

          <ul className="mt-12 grid gap-5 sm:grid-cols-3">
            {temoignages.map(({ texte, nom, role, initiale }) => (
              <li
                key={nom}
                className="flex flex-col justify-between rounded-3xl border border-slate-200/80 bg-white p-7 shadow-sm"
              >
                {/* Stars */}
                <div className="flex gap-1">
                  {[...Array(5)].map((_, i) => (
                    <svg key={i} className="h-4 w-4 fill-amber-400 text-amber-400" viewBox="0 0 20 20" aria-hidden>
                      <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                    </svg>
                  ))}
                </div>

                <p className="mt-4 flex-1 text-sm leading-relaxed text-slate-600">&ldquo;{texte}&rdquo;</p>

                <div className="mt-6 flex items-center gap-3">
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-orange-400 to-amber-400 text-sm font-bold text-white">
                    {initiale}
                  </span>
                  <div>
                    <p className="text-sm font-bold text-[#0B1020]">{nom}</p>
                    <p className="text-xs text-slate-500">{role}</p>
                  </div>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </section>
    </>
  )
}

export default SocialProofSection
