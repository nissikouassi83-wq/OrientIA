import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { 
  Radar, 
  RadarChart, 
  PolarGrid, 
  PolarAngleAxis, 
  PolarRadiusAxis,
  ResponsiveContainer,
  Legend,
  Tooltip
} from 'recharts'
import { 
  Target, 
  TrendingUp, 
  BookOpen, 
  Clock, 
  Star,
  ExternalLink,
  AlertCircle,
  CheckCircle2,
  BarChart3,
  Lightbulb
} from 'lucide-react'
import api from '../lib/api'

/**
 * Page de Gap Analysis Interactif - OrientIA Ultra-Performance
 * Radar Chart dynamique avec recommandations de formation affiliées
 */
function GapAnalysis() {
  const navigate = useNavigate()
  
  // États principaux
  const [selectedJob, setSelectedJob] = useState(null)
  const [radarData, setRadarData] = useState(null)
  const [jobInfo, setJobInfo] = useState(null)
  const [userSkills, setUserSkills] = useState([])
  const [matchPercentage, setMatchPercentage] = useState(0)
  const [gapAnalysis, setGapAnalysis] = useState(null)
  
  // États UI
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [activeTab, setActiveTab] = useState('radar') // radar, gaps, recommendations
  
  // États pour les recommandations
  const [trainingRecommendations, setTrainingRecommendations] = useState([])
  const [learningPath, setLearningPath] = useState(null)
  const [selectedPlatform, setSelectedPlatform] = useState('all')

  // Charger les données du radar
  const loadRadarData = useCallback(async (jobId) => {
    try {
      setLoading(true)
      setError(null)
      
      const response = await api.get(
        `/api/gap-analysis/user-skills/radar_data/?job_id=${jobId}`
      )
      
      setRadarData(response.data.radar_data)
      setJobInfo(response.data.job_info)
      setUserSkills(response.data.user_skills_count)
      setMatchPercentage(response.data.match_percentage)
      
    } catch (err) {
      setError('Erreur lors du chargement des données')
      console.error('Load radar data error:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  // Lancer l'analyse de gap
  const startGapAnalysis = useCallback(async () => {
    if (!selectedJob) return
    
    try {
      setLoading(true)
      
      const response = await api.post('/api/gap-analysis/analyze/', {
        job_id: selectedJob.id
      })
      
      setGapAnalysis(response.data)
      setActiveTab('gaps')
      
      // Charger les recommandations
      await loadTrainingRecommendations(response.data.id)
      
    } catch (err) {
      setError('Erreur lors de l\'analyse')
      console.error('Gap analysis error:', err)
    } finally {
      setLoading(false)
    }
  }, [selectedJob])

  // Charger les recommandations de formation
  const loadTrainingRecommendations = useCallback(async (analysisId) => {
    try {
      const response = await api.get(
        `/api/gap-analysis/training-recommendations/?gap_analysis_id=${analysisId}`
      )
      
      setTrainingRecommendations(response.data)
      
    } catch (err) {
      console.error('Load training recommendations error:', err)
    }
  }, [])

  // Générer un parcours d'apprentissage
  const generateLearningPath = useCallback(async () => {
    if (!gapAnalysis) return
    
    try {
      setLoading(true)
      
      const response = await api.post('/api/gap-analysis/learning-paths/generate_path/', {
        gap_analysis_id: gapAnalysis.id,
        objectives: [
          `Atteindre le niveau requis pour ${gapAnalysis.target_job.job_title}`,
          'Développer les compétences critiques manquantes',
          'Obtenir une certification reconnue'
        ]
      })
      
      setLearningPath(response.data)
      setActiveTab('recommendations')
      
    } catch (err) {
      setError('Erreur lors de la génération du parcours')
      console.error('Generate learning path error:', err)
    } finally {
      setLoading(false)
    }
  }, [gapAnalysis])

  // Préparer les données pour le Radar Chart
  const prepareRadarData = () => {
    if (!radarData) return []
    
    return radarData.map(item => ({
      category: item.category,
      user: item.user_score,
      required: item.required_score,
      fullMark: 100
    }))
  }

  // Obtenir la couleur selon le pourcentage
  const getMatchColor = (percentage) => {
    if (percentage >= 80) return 'text-green-600'
    if (percentage >= 60) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getMatchBgColor = (percentage) => {
    if (percentage >= 80) return 'bg-green-100'
    if (percentage >= 60) return 'bg-yellow-100'
    return 'bg-red-100'
  }

  // Formater les recommandations par plateforme
  const getFilteredRecommendations = () => {
    if (selectedPlatform === 'all') return trainingRecommendations
    return trainingRecommendations.filter(rec => rec.platform.toLowerCase() === selectedPlatform.toLowerCase())
  }

  // Calculer les statistiques
  const getStats = () => {
    if (!gapAnalysis) return null
    
    return {
      totalSkills: gapAnalysis.total_skills_analyzed,
      matchingSkills: gapAnalysis.matching_skills_count,
      criticalGaps: gapAnalysis.critical_gaps_count,
      completionTime: gapAnalysis.estimated_completion_time
    }
  }

  // Écran de chargement
  if (loading && !radarData) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-slate-600">Chargement de l'analyse...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 py-12">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full mb-6">
            <Target className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-slate-900 mb-4">
            Analyse d'Écart Interactif
          </h1>
          <p className="text-xl text-slate-600 max-w-3xl mx-auto">
            Comparez vos compétences avec les exigences du métier cible et recevez des recommandations de formation personnalisées
          </p>
        </div>

        {/* Sélection du métier */}
        <div className="bg-white rounded-2xl shadow-lg border border-slate-200 p-8 mb-8">
          <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center">
            <BarChart3 className="w-6 h-6 mr-3 text-blue-500" />
            Sélectionner un Métier Cible
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {['Développeur Senior', 'Data Scientist', 'Product Manager', 'UX Designer', 'DevOps Engineer', 'Business Analyst'].map((job, index) => (
              <button
                key={index}
                onClick={() => {
                  setSelectedJob({ id: index + 1, title: job })
                  loadRadarData(index + 1)
                }}
                className={`p-4 rounded-xl border-2 transition ${
                  selectedJob?.title === job
                    ? 'border-blue-500 bg-blue-50'
                    : 'border-slate-200 hover:border-blue-300 hover:bg-slate-50'
                }`}
              >
                <div className="text-left">
                  <h3 className="font-semibold text-slate-900 mb-2">{job}</h3>
                  <p className="text-sm text-slate-600">
                    {selectedJob?.title === job ? 'Sélectionné' : 'Cliquer pour analyser'}
                  </p>
                </div>
              </button>
            ))}
          </div>

          <div className="mt-6 text-center">
            <button
              onClick={() => startGapAnalysis()}
              disabled={!selectedJob || loading}
              className="px-8 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-full shadow-lg hover:shadow-xl transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? 'Analyse en cours...' : 'Lancer l\'Analyse d\'Écart'}
            </button>
          </div>
        </div>

        {/* Radar Chart */}
        {radarData && jobInfo && (
          <div className="bg-white rounded-2xl shadow-lg border border-slate-200 p-8 mb-8">
            <div className="flex items-center justify-between mb-6">
              <h2 className="text-2xl font-bold text-slate-900 flex items-center">
                <Target className="w-6 h-6 mr-3 text-purple-500" />
                Radar de Compétences
              </h2>
              <div className="text-right">
                <div className={`text-3xl font-bold ${getMatchColor(matchPercentage)}`}>
                  {Math.round(matchPercentage)}%
                </div>
                <p className="text-sm text-slate-600">Correspondance globale</p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              {/* Radar Chart */}
              <div className="h-96">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={prepareRadarData()}>
                    <PolarGrid strokeDasharray="3 3" />
                    <PolarAngleAxis type="number" domain={[0, 100]} />
                    <PolarRadiusAxis angle={90} domain={[0, 100]} />
                    <Radar
                      name="Votre niveau"
                      dataKey="user"
                      stroke="#3B82F6"
                      fill="#3B82F6"
                      fillOpacity={0.6}
                    />
                    <Radar
                      name="Niveau requis"
                      dataKey="required"
                      stroke="#EF4444"
                      fill="#EF4444"
                      fillOpacity={0.3}
                    />
                    <Tooltip />
                    <Legend />
                  </RadarChart>
                </ResponsiveContainer>
              </div>

              {/* Statistiques */}
              <div className="space-y-6">
                <div className="text-center">
                  <h3 className="text-lg font-semibold text-slate-900 mb-4">{jobInfo.job_title}</h3>
                  <div className="space-y-3">
                    <div className="flex justify-between">
                      <span className="text-slate-600">Compétences analysées</span>
                      <span className="font-semibold">{userSkills}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-600">Compétences correspondantes</span>
                      <span className="font-semibold text-green-600">
                        {gapAnalysis?.matching_skills_count || '-'}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-600">Écarts critiques</span>
                      <span className="font-semibold text-red-600">
                        {gapAnalysis?.critical_gaps_count || '-'}
                      </span>
                    </div>
                  </div>
                </div>

                {gapAnalysis && (
                  <div className="mt-6 p-4 bg-blue-50 rounded-xl">
                    <h4 className="font-semibold text-blue-900 mb-3 flex items-center">
                      <Clock className="w-4 h-4 mr-2" />
                      Temps estimé
                    </h4>
                    <p className="text-blue-800">
                      {Math.round(gapAnalysis.estimated_completion_time || 0)} mois pour atteindre le niveau requis
                    </p>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* Onglets d'analyse détaillée */}
        {gapAnalysis && (
          <div className="bg-white rounded-2xl shadow-lg border border-slate-200 p-8 mb-8">
            <div className="border-b border-slate-200 mb-6">
              <nav className="flex space-x-8">
                {[
                  { id: 'radar', label: 'Radar', icon: Target },
                  { id: 'gaps', label: 'Écarts', icon: AlertCircle },
                  { id: 'recommendations', label: 'Recommandations', icon: Lightbulb }
                ].map(tab => (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`pb-4 px-2 border-b-2 font-medium text-sm transition ${
                      activeTab === tab.id
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-slate-600 hover:text-slate-900'
                    }`}
                  >
                    <div className="flex items-center">
                      <tab.icon className="w-4 h-4 mr-2" />
                      {tab.label}
                    </div>
                  </button>
                ))}
              </nav>
            </div>

            {/* Contenu de l'onglet actif */}
            <div className="mt-6">
              {activeTab === 'gaps' && (
                <div>
                  <h3 className="text-xl font-bold text-slate-900 mb-6">Analyse Détaillée des Écarts</h3>
                  
                  {/* Écarts critiques */}
                  {gapAnalysis.analysis_data?.critical_missing_skills?.length > 0 && (
                    <div className="mb-8">
                      <h4 className="text-lg font-semibold text-red-600 mb-4 flex items-center">
                        <AlertCircle className="w-5 h-5 mr-2" />
                        Écarts Critiques
                      </h4>
                      <div className="space-y-3">
                        {gapAnalysis.analysis_data.critical_missing_skills.map((skill, index) => (
                          <div key={index} className="p-4 bg-red-50 rounded-xl border border-red-200">
                            <div className="flex justify-between items-start">
                              <div>
                                <h5 className="font-semibold text-red-900">{skill.skill}</h5>
                                <p className="text-sm text-red-700 mt-1">
                                  Requis: {skill.required_level} | Actuel: {skill.current_level}
                                </p>
                              </div>
                              <div className="text-red-600 font-bold">
                                -{skill.gap_percentage}%
                              </div>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Forces */}
                  {gapAnalysis.analysis_data?.strengths?.length > 0 && (
                    <div>
                      <h4 className="text-lg font-semibold text-green-600 mb-4 flex items-center">
                        <CheckCircle2 className="w-5 h-5 mr-2" />
                        Vos Forces
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                        {gapAnalysis.analysis_data.strengths.map((strength, index) => (
                          <div key={index} className="p-3 bg-green-50 rounded-xl border border-green-200">
                            <p className="text-green-800 font-medium">{strength}</p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {activeTab === 'recommendations' && (
                <div>
                  {/* Filtres de plateforme */}
                  <div className="mb-6">
                    <div className="flex items-center justify-between">
                      <h3 className="text-xl font-bold text-slate-900">Recommandations de Formation</h3>
                      <select
                        value={selectedPlatform}
                        onChange={(e) => setSelectedPlatform(e.target.value)}
                        className="px-4 py-2 border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                      >
                        <option value="all">Toutes les plateformes</option>
                        <option value="coursera">Coursera</option>
                        <option value="linkedin">LinkedIn Learning</option>
                        <option value="udemy">Udemy</option>
                        <option value="edx">edX</option>
                      </select>
                    </div>
                  </div>

                  {/* Bouton générer parcours */}
                  <div className="mb-6 text-center">
                    <button
                      onClick={() => generateLearningPath()}
                      disabled={loading}
                      className="px-6 py-3 bg-gradient-to-r from-purple-500 to-pink-600 text-white font-semibold rounded-full shadow-lg hover:shadow-xl transition disabled:opacity-50"
                    >
                      {loading ? 'Génération...' : 'Générer un Parcours d\'Apprentissage'}
                    </button>
                  </div>

                  {/* Liste des recommandations */}
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {getFilteredRecommendations().map((rec, index) => (
                      <div key={index} className="p-4 border border-slate-200 rounded-xl hover:border-blue-300 transition">
                        <div className="flex items-center justify-between mb-3">
                          <span className={`px-2 py-1 text-xs rounded-full ${
                            rec.platform === 'COURSERA' ? 'bg-blue-100 text-blue-800' :
                            rec.platform === 'LINKEDIN' ? 'bg-blue-100 text-blue-800' :
                            rec.platform === 'UDEMY' ? 'bg-orange-100 text-orange-800' :
                            'bg-gray-100 text-gray-800'
                          }`}>
                            {rec.platform}
                          </span>
                          <div className="flex items-center">
                            {[...Array(5)].map((_, i) => (
                              <Star
                                key={i}
                                className={`w-4 h-4 ${
                                  i < Math.floor(rec.rating) ? 'text-yellow-400 fill-current' : 'text-gray-300'
                                }`}
                              />
                            ))}
                            <span className="ml-2 text-sm text-slate-600">{rec.rating}</span>
                          </div>
                        </div>
                        
                        <h4 className="font-semibold text-slate-900 mb-2">{rec.course_title}</h4>
                        <p className="text-sm text-slate-600 mb-3">{rec.duration_hours}h</p>
                        
                        <div className="flex items-center justify-between mb-3">
                          <span className={`font-bold ${
                            rec.is_free ? 'text-green-600' : 'text-slate-900'
                          }`}>
                            {rec.is_free ? 'GRATUIT' : `${rec.price}€`}
                          </span>
                          {rec.certificate_offered && (
                            <span className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full">
                              Certificat
                            </span>
                          )}
                        </div>
                        
                        <div className="flex items-center justify-between">
                          <div className="flex items-center text-sm text-slate-600">
                            <TrendingUp className="w-4 h-4 mr-1 text-green-500" />
                            {Math.round(rec.match_score)}% match
                          </div>
                          <a
                            href={rec.get_affiliate_url || rec.course_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="inline-flex items-center text-blue-600 hover:text-blue-700 text-sm font-medium"
                          >
                            <ExternalLink className="w-4 h-4 mr-1" />
                            Voir
                          </a>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* Parcours d'apprentissage */}
        {learningPath && (
          <div className="bg-white rounded-2xl shadow-lg border border-slate-200 p-8">
            <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center">
              <BookOpen className="w-6 h-6 mr-3 text-green-500" />
              Votre Parcours d'Apprentissage Personnalisé
            </h2>
            
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
              <div>
                <h3 className="text-lg font-semibold text-slate-900 mb-4">Détails du parcours</h3>
                <div className="space-y-3">
                  <div className="flex justify-between">
                    <span className="text-slate-600">Durée totale</span>
                    <span className="font-semibold">{learningPath.total_duration_hours}h</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-600">Temps estimé</span>
                    <span className="font-semibold">{Math.round(learningPath.estimated_completion_months)} mois</span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-slate-600">Progression</span>
                    <span className="font-semibold">{Math.round(learningPath.progress_percentage)}%</span>
                  </div>
                </div>
              </div>
              
              <div>
                <h3 className="text-lg font-semibold text-slate-900 mb-4">Objectifs d'apprentissage</h3>
                <ul className="space-y-2">
                  {learningPath.learning_objectives?.map((objective, index) => (
                    <li key={index} className="flex items-start">
                      <CheckCircle2 className="w-4 h-4 text-green-500 mr-2 mt-0.5" />
                      <span className="text-slate-700">{objective}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>
            
            {/* Progression */}
            <div className="mt-6">
              <div className="flex items-center justify-between mb-2">
                <span className="text-sm text-slate-600">Progression actuelle</span>
                <span className="text-sm font-semibold">{Math.round(learningPath.progress_percentage)}%</span>
              </div>
              <div className="w-full bg-slate-200 rounded-full h-3">
                <div 
                  className="bg-gradient-to-r from-green-500 to-blue-600 h-3 rounded-full transition-all duration-300"
                  style={{ width: `${learningPath.progress_percentage}%` }}
                ></div>
              </div>
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="text-center mt-8 space-y-4">
          <button
            onClick={() => navigate('/dashboard')}
            className="px-8 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-full shadow-lg hover:shadow-xl transition"
          >
            Retour au Tableau de Bord
          </button>
          
          <div className="flex justify-center gap-4">
            <button
              onClick={() => navigate('/interview')}
              className="px-6 py-2 text-blue-600 hover:text-blue-700 transition"
            >
              Simuler un Entretien
            </button>
            <button
              onClick={() => navigate('/psychometric')}
              className="px-6 py-2 text-purple-600 hover:text-purple-700 transition"
            >
              Voir mon Profil RIASEC+
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default GapAnalysis
