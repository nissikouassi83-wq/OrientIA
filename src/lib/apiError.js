/**
 * Extrait un message lisible depuis une erreur Axios / DRF.
 */
export function getApiErrorMessage(error, fallback) {
  if (!error?.response) {
    return (
      "Serveur injoignable. Dans le dossier du projet, lancez l'API : npm run api (ou npm run dev:all pour le front et l'API). Vérifiez aussi VITE_API_URL dans .env si vous appelez l'API en URL absolue."
    )
  }

  const data = error.response.data
  if (typeof data === 'string' && data.trim()) return data

  if (data?.detail) {
    const d = data.detail
    return Array.isArray(d) ? d[0] : String(d)
  }

  if (data && typeof data === 'object') {
    const fieldLabels = {
      email: 'E-mail',
      password: 'Mot de passe',
      username: 'Identifiant',
      first_name: 'Prénom',
      last_name: 'Nom',
      non_field_errors: '',
    }

    for (const [key, val] of Object.entries(data)) {
      if (val == null) continue
      const text = Array.isArray(val) ? val[0] : val
      if (!text) continue
      const label = fieldLabels[key] ?? key
      return label ? `${label} : ${text}` : String(text)
    }
  }

  return fallback
}
