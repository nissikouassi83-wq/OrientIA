import {
  Bar,
  BarChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

const ACCENT = '#ea580c'
const TEAL = '#0f766e'
const MUTED = '#94a3b8'

function trunc(str, max) {
  if (!str) return ''
  return str.length > max ? `${str.slice(0, max - 1)}…` : str
}

const tooltipStyle = {
  backgroundColor: 'rgba(255,255,255,0.96)',
  border: '1px solid rgba(148, 163, 184, 0.35)',
  borderRadius: '12px',
  fontSize: '12px',
}

/**
 * Graphiques Recharts pour le tableau de bord (secteurs, marché, radar scores).
 */
function DashboardCharts({ stats, className = '' }) {
  const sectors = (stats?.top_sectors || []).map((s) => ({
    name: trunc(s.sector, 14),
    score: Number(s.best_matching_score) || 0,
    full: s.sector,
  }))

  const skills = (stats?.top_market_skills || []).map((r) => ({
    name: trunc(r.skill, 24),
    demande: r.demand_count || 0,
    full: r.skill,
  }))

  const emp = stats?.employability_score != null ? Number(stats.employability_score) : null
  const prep = stats?.preparation_score != null ? Number(stats.preparation_score) : null
  const avg = stats?.avg_recommendation_score != null ? Number(stats.avg_recommendation_score) : null

  const radarRows = [
    { subject: 'Employabilité', value: Math.min(100, Math.max(0, emp ?? 0)), fullMark: 100 },
    { subject: 'Préparation CV', value: Math.min(100, Math.max(0, prep ?? 0)), fullMark: 100 },
    { subject: 'Moy. recommandations', value: Math.min(100, Math.max(0, avg ?? 0)), fullMark: 100 },
  ]

  const hasSectorsChart = sectors.length > 0
  const hasSkillsChart = skills.length > 0

  return (
    <section
      className={`rounded-3xl border border-slate-200/90 bg-white/95 p-5 shadow-sm sm:p-6 ${className}`}
      aria-labelledby="dashboard-charts-title"
    >
      <h2
        id="dashboard-charts-title"
        className="font-display text-lg font-bold text-brand-ink sm:text-xl"
      >
        Graphiques
      </h2>
      <p className="mt-1 text-sm text-slate-600">
        Visualisation de vos scores, secteurs compatibles et de la demande de compétences sur le
        marché.
      </p>

      <div className="mt-6 grid gap-6 lg:grid-cols-12">
        {/* Radar */}
        <div className="rounded-2xl border border-slate-100 bg-gradient-to-b from-slate-50/80 to-white p-4 lg:col-span-4">
          <h3 className="text-sm font-semibold text-brand-ink">Profil (0–100)</h3>
          <p className="mt-0.5 text-xs text-slate-500">Synthèse multi-indicateurs</p>
          <div className="mt-2 h-[260px] w-full min-h-[220px]">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart cx="50%" cy="50%" outerRadius="72%" data={radarRows}>
                <PolarGrid stroke="#e2e8f0" />
                <PolarAngleAxis dataKey="subject" tick={{ fontSize: 10, fill: '#475569' }} />
                <PolarRadiusAxis angle={45} domain={[0, 100]} tick={{ fontSize: 9 }} />
                <Radar
                  name="Score"
                  dataKey="value"
                  stroke={ACCENT}
                  fill={ACCENT}
                  fillOpacity={0.35}
                  strokeWidth={2}
                />
                <Tooltip
                  contentStyle={tooltipStyle}
                  formatter={(value) => [`${value}`, 'Score']}
                  labelFormatter={(_, payload) => payload?.[0]?.payload?.subject ?? ''}
                />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Secteurs — barres */}
        <div className="rounded-2xl border border-slate-100 bg-gradient-to-b from-slate-50/80 to-white p-4 lg:col-span-4">
          <h3 className="text-sm font-semibold text-brand-ink">Secteurs — matching</h3>
          <p className="mt-0.5 text-xs text-slate-500">Score par secteur (top 3)</p>
          <div className="mt-2 h-[260px] w-full min-h-[220px]">
            {hasSectorsChart ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={sectors} margin={{ top: 8, right: 8, left: 0, bottom: 28 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                  <XAxis
                    dataKey="name"
                    tick={{ fontSize: 10, fill: MUTED }}
                    interval={0}
                    angle={-18}
                    textAnchor="end"
                    height={48}
                  />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 10, fill: MUTED }} width={32} />
                  <Tooltip
                    contentStyle={tooltipStyle}
                    formatter={(value) => [`${value}`, 'Score']}
                    labelFormatter={(_, items) => items?.[0]?.payload?.full ?? ''}
                  />
                  <Bar dataKey="score" name="Score" fill={TEAL} radius={[6, 6, 0, 0]} maxBarSize={48} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="flex h-full items-center justify-center text-center text-sm text-slate-500">
                Aucun secteur à afficher pour l&apos;instant.
              </div>
            )}
          </div>
        </div>

        {/* Référentiel — mini bar pour métiers / secteurs globaux */}
        <div className="rounded-2xl border border-slate-100 bg-gradient-to-b from-orange-50/40 to-white p-4 lg:col-span-4">
          <h3 className="text-sm font-semibold text-brand-ink">Référentiel</h3>
          <p className="mt-0.5 text-xs text-slate-500">Métiers en base vs secteurs couverts</p>
          <div className="mt-2 h-[260px] w-full min-h-[220px]">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={[
                  {
                    libelle: 'Métiers',
                    valeur: stats?.total_jobs_in_database ?? 0,
                  },
                  {
                    libelle: 'Secteurs',
                    valeur: stats?.unique_sectors_in_jobs ?? 0,
                  },
                  {
                    libelle: 'Reco. perso',
                    valeur: stats?.recommendations_count ?? 0,
                  },
                  {
                    libelle: 'Skills CV',
                    valeur: stats?.profile_skills_count ?? 0,
                  },
                ]}
                margin={{ top: 8, right: 8, left: 8, bottom: 8 }}
              >
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
                <XAxis dataKey="libelle" tick={{ fontSize: 11, fill: MUTED }} />
                <YAxis tick={{ fontSize: 10, fill: MUTED }} width={28} allowDecimals={false} />
                <Tooltip contentStyle={tooltipStyle} formatter={(v) => [v, 'Valeur']} />
                <Bar dataKey="valeur" fill={ACCENT} radius={[6, 6, 0, 0]} name="Quantité" maxBarSize={56} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Compétences marché — barres horizontales */}
      <div className="mt-6 rounded-2xl border border-slate-100 bg-gradient-to-b from-slate-50/80 to-white p-4">
        <h3 className="text-sm font-semibold text-brand-ink">Compétences les plus demandées</h3>
        <p className="mt-0.5 text-xs text-slate-500">Nombre de mentions dans les fiches métiers</p>
        <div
          className="mt-3 w-full"
          style={{ height: `${Math.max(220, 36 + skills.length * 42)}px` }}
        >
          {hasSkillsChart ? (
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                layout="vertical"
                data={skills}
                margin={{ top: 4, right: 16, left: 4, bottom: 4 }}
              >
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#e2e8f0" />
                <XAxis type="number" tick={{ fontSize: 10, fill: MUTED }} allowDecimals={false} />
                <YAxis
                  type="category"
                  dataKey="name"
                  width={118}
                  tick={{ fontSize: 10, fill: '#475569' }}
                />
                <Tooltip
                  contentStyle={tooltipStyle}
                  formatter={(v) => [v, 'Mentions']}
                  labelFormatter={(_, items) => items?.[0]?.payload?.full ?? ''}
                />
                <Bar
                  dataKey="demande"
                  name="Mentions"
                  fill={ACCENT}
                  radius={[0, 6, 6, 0]}
                  barSize={18}
                />
              </BarChart>
            </ResponsiveContainer>
          ) : (
            <div className="flex h-[200px] items-center justify-center text-sm text-slate-500">
              Pas encore de données agrégées sur le marché.
            </div>
          )}
        </div>
      </div>
    </section>
  )
}

export default DashboardCharts
