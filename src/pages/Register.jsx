import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { UserPlus } from 'lucide-react'
import Navbar from '../components/layout/Navbar'
import Footer from '../components/layout/Footer'
import Button from '../components/common/Button'
import Input from '../components/common/Input'
import api from '../lib/api'
import { getApiErrorMessage } from '../lib/apiError'
import { setTokens } from '../lib/authStorage'

/**
 * Inscription puis connexion automatique.
 */
function Register() {
  const navigate = useNavigate()
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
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
      await api.post('/api/auth/register/', {
        first_name: firstName.trim(),
        last_name: lastName.trim(),
        email: emailNormalise,
        password,
      })
      const { data } = await api.post('/api/auth/token/', {
        email: emailNormalise,
        password,
      })
      setTokens(data.access, data.refresh)
      navigate('/dashboard', { replace: true })
    } catch (err) {
      setErreur(
        getApiErrorMessage(
          err,
          'Impossible de créer le compte. Vérifiez les champs ou réessayez plus tard.',
        ),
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
          <span className="inline-flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-teal to-cyan-600 text-white shadow-soft">
            <UserPlus className="h-6 w-6" aria-hidden />
          </span>
          <h1 className="mt-5 font-display text-2xl font-bold text-brand-ink sm:text-3xl">
            Créer un compte
          </h1>
          <p className="mt-2 text-sm text-slate-600">
            Déjà inscrit ?{' '}
            <Link to="/login" className="font-semibold text-brand-accent hover:underline">
              Connexion
            </Link>
          </p>
        </div>
        <form
          onSubmit={handleSubmit}
          className="glass-panel space-y-5 border-slate-200/90 p-6 shadow-soft sm:p-8"
        >
          <Input
            id="reg-lastname"
            type="text"
            label="Nom"
            value={lastName}
            onChange={(e) => setLastName(e.target.value)}
            required
            autoComplete="family-name"
          />
          <Input
            id="reg-firstname"
            type="text"
            label="Prénom"
            value={firstName}
            onChange={(e) => setFirstName(e.target.value)}
            required
            autoComplete="given-name"
          />
          <Input
            id="reg-email"
            type="email"
            label="E-mail"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
            autoComplete="email"
          />
          <Input
            id="reg-password"
            type="password"
            label="Mot de passe (min. 8 caractères)"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            minLength={8}
            autoComplete="new-password"
          />
          {erreur ? (
            <p className="text-sm text-red-600" role="alert">
              {erreur}
            </p>
          ) : null}
          <Button type="submit" className="w-full" disabled={chargement}>
            {chargement ? 'Création…' : "S'inscrire"}
          </Button>
        </form>
      </main>
      <Footer />
    </div>
  )
}

export default Register
