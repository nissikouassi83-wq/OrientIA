import { useState } from 'react'
import { Link, useNavigate, useLocation } from 'react-router-dom'
import { Sparkles } from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import Button from '../components/common/Button'
import Input from '../components/common/Input'
import api from '../lib/api'
import { getApiErrorMessage } from '../lib/apiError'
import { setTokens } from '../lib/authStorage'

/**
 * Connexion JWT.
 */
function Login() {
  const navigate = useNavigate()
  const location = useLocation()
  const from = location.state?.from?.pathname || '/dashboard'

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [erreur, setErreur] = useState('')
  const [chargement, setChargement] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setErreur('')
    setChargement(true)
    const emailNormalise = email.trim().toLowerCase()
    try {
      const { data } = await api.post('/api/auth/token/', {
        email: emailNormalise,
        password,
      })
      setTokens(data.access, data.refresh)
      navigate(from, { replace: true })
    } catch (err) {
      setErreur(
        getApiErrorMessage(err, 'E-mail ou mot de passe incorrect.'),
      )
    } finally {
      setChargement(false)
    }
  }

  return (
    <div className="flex min-h-screen flex-col bg-brand-surface bg-mesh-hero">
      <Navbar />
      <main className="mx-auto flex w-full max-w-md flex-1 flex-col justify-center px-4 py-12 sm:px-6">
        <div className="mb-8 text-center">
          <span className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-accent to-amber-500 text-white shadow-glow">
            <Sparkles className="h-6 w-6" aria-hidden />
          </span>
          <h1 className="mt-5 font-display text-2xl font-bold text-brand-ink sm:text-3xl">
            Connexion
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            Connectez-vous avec votre e-mail et mot de passe. Pas encore de compte ?{' '}
            <Link to="/register" className="font-semibold text-brand-accent hover:underline">
              Inscription
            </Link>
          </p>
        </div>
        <form
          onSubmit={handleSubmit}
          className="glass-panel space-y-5 border-slate-200/90 p-6 shadow-soft sm:p-8"
        >
          <Input
            id="email"
            name="email"
            type="email"
            label="E-mail"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            autoComplete="email"
          />
          <Input
            id="password"
            name="password"
            type="password"
            label="Mot de passe"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            autoComplete="current-password"
          />
          {erreur ? (
            <p className="text-sm text-red-600" role="alert">
              {erreur}
            </p>
          ) : null}
          <Button type="submit" className="w-full" disabled={chargement}>
            {chargement ? 'Connexion…' : 'Se connecter'}
          </Button>
        </form>
      </main>
      <Footer />
    </div>
  )
}

export default Login
