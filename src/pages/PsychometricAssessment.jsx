import { useState, useEffect, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { 
  Brain, 
  Clock, 
  Target, 
  CheckCircle, 
  AlertCircle,
  Zap,
  TrendingUp,
  Award,
  BarChart3
} from 'lucide-react'
import api from '../lib/api'

/**
 * Page d'Évaluation Psychométrique Adaptative (RIASEC+)
 * Test de personnalité professionnelle avec IA adaptative
 */
function PsychometricAssessment() {
  const navigate = useNavigate()
  
  // États de l'évaluation
  const [assessmentState, setAssessmentState] = useState('intro') // intro, loading, question, completed
  const [sessionId, setSessionId] = useState('')
  const [currentQuestion, setCurrentQuestion] = useState(null)
  const [questionNumber, setQuestionNumber] = useState(0)
  const [estimatedRemaining, setEstimatedRemaining] = useState(20)
  const [responses, setResponses] = useState([])
  const [startTime, setStartTime] = useState(null)
  const [questionStartTime, setQuestionStartTime] = useState(null)
  
  // États du profil
  const [psychometricProfile, setPsychometricProfile] = useState(null)
  const [assessmentResults, setAssessmentResults] = useState(null)
  
  // États UI
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [selectedAnswer, setSelectedAnswer] = useState(null)
  const [timeLeft, setTimeLeft] = useState(0)

  // Initialisation de l'évaluation
  const startAssessment = useCallback(async (assessmentType = 'full') => {
    try {
      setLoading(true)
      setError(null)
      
      const response = await api.post('/api/psychometric/sessions/', {
        assessment_type: assessmentType,
        user_preferences: {
          language: 'fr',
          difficulty_preference: 'adaptive'
        }
      })
      
      setSessionId(response.data.session_id)
      setAssessmentState('question')
      setStartTime(Date.now())
      
      // Charger la première question
      await loadNextQuestion(response.data.session_id)
      
    } catch (err) {
      setError('Erreur lors du démarrage de l\'évaluation')
      console.error('Start assessment error:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  // Charger la question suivante
  const loadNextQuestion = useCallback(async (sid) => {
    try {
      setLoading(true)
      setError(null)
      setSelectedAnswer(null)
      setQuestionStartTime(Date.now())
      
      const response = await api.get(
        `/api/psychometric/questions/adaptive_next/?session_id=${sid}`
      )
      
      if (response.data.completed) {
        setAssessmentState('completed')
        setPsychometricProfile(response.data.profile)
        await generateDetailedResults(response.data.profile)
      } else {
        setCurrentQuestion(response.data.question)
        setQuestionNumber(response.data.question_number)
        setEstimatedRemaining(response.data.estimated_remaining)
        setAssessmentState('question')
      }
      
    } catch (err) {
      setError('Erreur lors du chargement de la question')
      console.error('Load question error:', err)
    } finally {
      setLoading(false)
    }
  }, [])

  // Soumettre une réponse
  const submitResponse = useCallback(async (answer) => {
    if (!currentQuestion || !sessionId) return
    
    try {
      setLoading(true)
      
      const responseTime = (Date.now() - questionStartTime) / 1000
      
      await api.post('/api/psychometric/responses/', {
        session_id: sessionId,
        question: currentQuestion.id,
        response_value: answer,
        response_time: responseTime
      })
      
      // Ajouter la réponse locale
      setResponses(prev => [...prev, {
        question_id: currentQuestion.id,
        response_value: answer,
        response_time: responseTime,
        dimension: currentQuestion.dimension
      }])
      
      // Charger la question suivante
      await loadNextQuestion(sessionId)
      
    } catch (err) {
      setError('Erreur lors de la soumission de la réponse')
      console.error('Submit response error:', err)
    } finally {
      setLoading(false)
    }
  }, [currentQuestion, sessionId, questionStartTime, loadNextQuestion])

  // Générer les résultats détaillés
  const generateDetailedResults = useCallback(async (profile) => {
    try {
      const response = await api.get('/api/psychometric/profiles/my_profile/')
      setAssessmentResults(response.data)
    } catch (err) {
      console.error('Generate results error:', err)
    }
  }, [])

  // Timer pour la question actuelle
  useEffect(() => {
    if (questionStartTime && assessmentState === 'question') {
      const timer = setInterval(() => {
        setTimeLeft(Math.floor((Date.now() - questionStartTime) / 1000))
      }, 1000)
      
      return () => clearInterval(timer)
    }
  }, [questionStartTime, assessmentState])

  // Calculer la progression
  const progress = Math.min(100, (questionNumber / (questionNumber + estimatedRemaining)) * 100)

  // Obtenir la couleur de la dimension
  const getDimensionColor = (dimension) => {
    const colors = {
      'R': 'bg-blue-500',
      'I': 'bg-purple-500',
      'A': 'bg-pink-500',
      'S': 'bg-green-500',
      'E': 'bg-orange-500',
      'C': 'bg-gray-500'
    }
    return colors[dimension] || 'bg-gray-400'
  }

  // Obtenir le nom de la dimension
  const getDimensionName = (dimension) => {
    const names = {
      'R': 'Réaliste',
      'I': 'Investigatif',
      'A': 'Artistique',
      'S': 'Social',
      'E': 'Entrepreneur',
      'C': 'Conventionnel'
    }
    return names[dimension] || dimension
  }

  // Écran d'introduction
  if (assessmentState === 'intro') {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 py-12">
        <div className="max-w-4xl mx-auto px-4">
          <div className="text-center mb-12">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-blue-500 to-purple-600 rounded-full mb-6">
              <Brain className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-slate-900 mb-4">
              Évaluation Psychométrique Adaptative
            </h1>
            <p className="text-xl text-slate-600 mb-8 max-w-2xl mx-auto">
              Découvrez votre profil de personnalité professionnelle avec notre test RIASEC+ adapté par IA
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
            <div className="bg-white rounded-2xl p-6 shadow-lg border border-slate-200">
              <div className="flex items-center mb-4">
                <Zap className="w-6 h-6 text-yellow-500 mr-3" />
                <h3 className="text-lg font-semibold text-slate-900">Ultra-Rapide</h3>
              </div>
              <p className="text-slate-600">
                Notre IA adapte les questions en temps réel pour réduire votre temps à moins de 5 minutes
              </p>
            </div>
            
            <div className="bg-white rounded-2xl p-6 shadow-lg border border-slate-200">
              <div className="flex items-center mb-4">
                <Target className="w-6 h-6 text-blue-500 mr-3" />
                <h3 className="text-lg font-semibold text-slate-900">Haute Précision</h3>
              </div>
              <p className="text-slate-600">
                Algorithme avancé qui analyse vos réponses pour un profil personnalisé précis
              </p>
            </div>
            
            <div className="bg-white rounded-2xl p-6 shadow-lg border border-slate-200">
              <div className="flex items-center mb-4">
                <Award className="w-6 h-6 text-green-500 mr-3" />
                <h3 className="text-lg font-semibold text-slate-900">Recommandations</h3>
              </div>
              <p className="text-slate-600">
                Suggestions de carrière personnalisées basées sur votre profil unique
              </p>
            </div>
          </div>

          <div className="text-center">
            <div className="space-y-4">
              <button
                onClick={() => startAssessment('full')}
                disabled={loading}
                className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-full shadow-lg hover:shadow-xl transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Chargement...' : 'Commencer l\'Évaluation Complète'}
              </button>
              
              <div className="flex justify-center gap-4 text-sm">
                <button
                  onClick={() => startAssessment('quick')}
                  disabled={loading}
                  className="px-6 py-2 text-blue-600 hover:text-blue-700 transition disabled:opacity-50"
                >
                  Évaluation Rapide (10 min)
                </button>
                <button
                  onClick={() => startAssessment('focused')}
                  disabled={loading}
                  className="px-6 py-2 text-purple-600 hover:text-purple-700 transition disabled:opacity-50"
                >
                  Évaluation Focalisée (5 min)
                </button>
              </div>
            </div>
          </div>

          <div className="mt-12 text-center">
            <p className="text-sm text-slate-500">
              Basé sur le modèle RIASEC (Holland) avec améliorations par IA
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Écran de chargement
  if (assessmentState === 'loading' || loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-slate-600">Chargement de la question adaptative...</p>
        </div>
      </div>
    )
  }

  // Écran de question
  if (assessmentState === 'question' && currentQuestion) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50 py-12">
        <div className="max-w-4xl mx-auto px-4">
          {/* Header avec progression */}
          <div className="mb-8">
            <div className="flex items-center justify-between mb-4">
              <div className="flex items-center space-x-4">
                <div className={`px-3 py-1 rounded-full text-white text-sm font-medium ${getDimensionColor(currentQuestion.dimension)}`}>
                  {getDimensionName(currentQuestion.dimension)}
                </div>
                <div className="flex items-center text-slate-600">
                  <Clock className="w-4 h-4 mr-2" />
                  <span className="text-sm">{timeLeft}s</span>
                </div>
              </div>
              <div className="text-sm text-slate-600">
                Question {questionNumber} • ~{estimatedRemaining} restantes
              </div>
            </div>
            
            {/* Barre de progression */}
            <div className="w-full bg-slate-200 rounded-full h-2">
              <div 
                className="bg-gradient-to-r from-blue-500 to-purple-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${progress}%` }}
              ></div>
            </div>
          </div>

          {/* Carte de question */}
          <div className="bg-white rounded-2xl shadow-lg border border-slate-200 p-8">
            <div className="mb-8">
              <h2 className="text-2xl font-bold text-slate-900 mb-6">
                {currentQuestion.question_text}
              </h2>
              
              {/* Indicateur de difficulté */}
              <div className="flex items-center text-sm text-slate-600 mb-6">
                <span className="mr-2">Difficulté:</span>
                <div className="flex space-x-1">
                  {[...Array(5)].map((_, i) => (
                    <div
                      key={i}
                      className={`w-2 h-2 rounded-full ${
                        i < currentQuestion.difficulty_level 
                          ? 'bg-blue-500' 
                          : 'bg-slate-300'
                      }`}
                    ></div>
                  ))}
                </div>
              </div>
            </div>

            {/* Options de réponse */}
            <div className="space-y-3">
              {[1, 2, 3, 4, 5].map((value) => (
                <button
                  key={value}
                  onClick={() => setSelectedAnswer(value)}
                  disabled={loading}
                  className={`w-full p-4 rounded-xl border-2 text-left transition ${
                    selectedAnswer === value
                      ? 'border-blue-500 bg-blue-50 text-blue-700'
                      : 'border-slate-200 hover:border-slate-300 hover:bg-slate-50 text-slate-700'
                  } disabled:opacity-50 disabled:cursor-not-allowed`}
                >
                  <div className="flex items-center">
                    <div className={`w-8 h-8 rounded-full border-2 flex items-center justify-center mr-4 ${
                      selectedAnswer === value
                        ? 'border-blue-500 bg-blue-500 text-white'
                        : 'border-slate-300 text-slate-500'
                    }`}>
                      {value}
                    </div>
                    <span className="font-medium">
                      {getResponseLabel(value)}
                    </span>
                  </div>
                </button>
              ))}
            </div>

            {/* Bouton de soumission */}
            <div className="mt-8 flex justify-center">
              <button
                onClick={() => submitResponse(selectedAnswer)}
                disabled={!selectedAnswer || loading}
                className="px-8 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-full shadow-lg hover:shadow-xl transition disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? 'Soumission...' : 'Question Suivante'}
              </button>
            </div>
          </div>

          {/* Info adaptative */}
          <div className="mt-6 text-center">
            <p className="text-sm text-slate-500">
              <TrendingUp className="inline w-4 h-4 mr-1" />
              L\'IA adapte les questions suivantes basées sur vos réponses
            </p>
          </div>
        </div>
      </div>
    )
  }

  // Écran de résultats
  if (assessmentState === 'completed' && psychometricProfile && assessmentResults) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-green-50 via-white to-blue-50 py-12">
        <div className="max-w-6xl mx-auto px-4">
          <div className="text-center mb-12">
            <div className="inline-flex items-center justify-center w-16 h-16 bg-gradient-to-br from-green-500 to-blue-600 rounded-full mb-6">
              <CheckCircle className="w-8 h-8 text-white" />
            </div>
            <h1 className="text-4xl font-bold text-slate-900 mb-4">
              Évaluation Complétée !
            </h1>
            <p className="text-xl text-slate-600">
              Votre profil RIASEC+ a été généré avec {Math.round(psychometricProfile.confidence_rating * 100)}% de confiance
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-12">
            {/* Scores RIASEC */}
            <div className="bg-white rounded-2xl p-8 shadow-lg border border-slate-200">
              <h2 className="text-2xl font-bold text-slate-900 mb-6 flex items-center">
                <BarChart3 className="w-6 h-6 mr-3 text-blue-500" />
                Scores RIASEC+
              </h2>
              
              <div className="space-y-4">
                {psychometricProfile.top_dimensions.map((dim, index) => (
                  <div key={dim.dimension} className="flex items-center justify-between">
                    <div className="flex items-center">
                      <div className={`w-4 h-4 rounded-full mr-3 ${getDimensionColor(dim.dimension)}`}></div>
                      <span className="font-medium text-slate-700">{dim.name}</span>
                      {index === 0 && (
                        <span className="ml-2 px-2 py-1 bg-yellow-100 text-yellow-800 text-xs rounded-full">
                          Principal
                        </span>
                      )}
                    </div>
                    <div className="flex items-center">
                      <div className="w-32 bg-slate-200 rounded-full h-3 mr-3">
                        <div 
                          className={`h-3 rounded-full ${getDimensionColor(dim.dimension)}`}
                          style={{ width: `${dim.score}%` }}
                        ></div>
                      </div>
                      <span className="font-bold text-slate-900">{Math.round(dim.score)}%</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Analyse du profil */}
            <div className="bg-white rounded-2xl p-8 shadow-lg border border-slate-200">
              <h2 className="text-2xl font-bold text-slate-900 mb-6">
                Analyse de Votre Profil
              </h2>
              
              {assessmentResults.analysis && (
                <div className="space-y-6">
                  <div>
                    <h3 className="font-semibold text-slate-900 mb-3">Traits Dominants</h3>
                    <div className="space-y-2">
                      {assessmentResults.analysis.dominant_traits?.map((trait, index) => (
                        <div key={index} className="flex items-start">
                          <div className={`w-3 h-3 rounded-full mt-1 mr-3 ${getDimensionColor(trait.dimension)}`}></div>
                          <div>
                            <p className="font-medium text-slate-900">{trait.name}</p>
                            <p className="text-sm text-slate-600">{trait.description}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div>
                    <h3 className="font-semibold text-slate-900 mb-3">Forces Principales</h3>
                    <ul className="space-y-2">
                      {assessmentResults.analysis.strengths?.map((strength, index) => (
                        <li key={index} className="flex items-center text-slate-700">
                          <CheckCircle className="w-4 h-4 text-green-500 mr-2" />
                          {strength}
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div>
                    <h3 className="font-semibold text-slate-900 mb-3">Préférences de Travail</h3>
                    <div className="flex flex-wrap gap-2">
                      {assessmentResults.analysis.work_preferences?.map((pref, index) => (
                        <span key={index} className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                          {pref}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Recommandations de carrière */}
          <div className="bg-white rounded-2xl p-8 shadow-lg border border-slate-200 mb-8">
            <h2 className="text-2xl font-bold text-slate-900 mb-6">
              Recommandations de Carrière
            </h2>
            
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {assessmentResults.career_suggestions?.map((career, index) => (
                <div key={index} className="p-4 border border-slate-200 rounded-xl hover:border-blue-300 transition">
                  <h3 className="font-semibold text-slate-900 mb-2">{career}</h3>
                  <p className="text-sm text-slate-600">
                    Correspond parfaitement à votre profil RIASEC+
                  </p>
                </div>
              ))}
            </div>
          </div>

          {/* Actions suivantes */}
          <div className="text-center space-y-4">
            <button
              onClick={() => navigate('/dashboard')}
              className="px-8 py-3 bg-gradient-to-r from-blue-500 to-purple-600 text-white font-semibold rounded-full shadow-lg hover:shadow-xl transition"
            >
              Voir Mon Tableau de Bord
            </button>
            
            <div className="flex justify-center gap-4">
              <button
                onClick={() => navigate('/coach')}
                className="px-6 py-2 text-blue-600 hover:text-blue-700 transition"
              >
                Consulter le Coach IA
              </button>
              <button
                onClick={() => startAssessment('focused')}
                className="px-6 py-2 text-purple-600 hover:text-purple-700 transition"
              >
                Refaire le Test
              </button>
            </div>
          </div>
        </div>
      </div>
    )
  }

  // Écran d'erreur
  if (error) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-red-50 via-white to-orange-50 flex items-center justify-center">
        <div className="text-center">
          <AlertCircle className="w-16 h-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-slate-900 mb-2">Erreur</h2>
          <p className="text-slate-600 mb-6">{error}</p>
          <button
            onClick={() => setAssessmentState('intro')}
            className="px-6 py-2 bg-red-500 text-white rounded-full hover:bg-red-600 transition"
          >
            Retour au début
          </button>
        </div>
      </div>
    )
  }

  return null
}

// Fonction helper pour les labels de réponse
function getResponseLabel(value) {
  const labels = {
    1: 'Pas du tout d\'accord',
    2: 'Plutôt pas d\'accord',
    3: 'Neutre',
    4: 'Plutôt d\'accord',
    5: 'Totalement d\'accord'
  }
  return labels[value] || value
}

export default PsychometricAssessment
