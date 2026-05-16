import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom'
import { useEffect } from 'react'
import { ThemeProvider } from './lib/ThemeContext'
import Home from './pages/Home'
import Dashboard from './pages/Dashboard'
import Coach from './pages/Coach'
import Login from './pages/Login'
import Register from './pages/Register'
import CareersPromising from './pages/CareersPromising'
import Reconversion from './pages/Reconversion'
import Roadmap from './pages/Roadmap'
import CVAnalysis from './pages/CVAnalysis'
import PsychometricAssessment from './pages/PsychometricAssessment'
import GapAnalysis from './pages/GapAnalysis'

function ScrollToHash() {
  const location = useLocation()

  useEffect(() => {
    if (!location.hash) return
    const id = location.hash.replace('#', '')
    if (!id) return

    let cancelled = false
    let tries = 0
    let timer = null

    const tryScroll = () => {
      if (cancelled) return
      const el = document.getElementById(id)
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' })
        return
      }

      tries += 1
      if (tries >= 30) return // ~1.5s max
      timer = window.setTimeout(tryScroll, 50)
    }

    timer = window.setTimeout(tryScroll, 0)

    return () => {
      cancelled = true
      if (timer) window.clearTimeout(timer)
    }
  }, [location.pathname, location.hash])

  return null
}

function App() {
  return (
    <ThemeProvider>
    <BrowserRouter>
      <ScrollToHash />
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/coach" element={<Coach />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/metiers-prometteurs" element={<CareersPromising />} />
        <Route path="/reconversion" element={<Reconversion />} />
        <Route path="/roadmap" element={<Roadmap />} />
        <Route path="/cv-analysis" element={<CVAnalysis />} />
        <Route path="/psychometric" element={<PsychometricAssessment />} />
        <Route path="/gap-analysis" element={<GapAnalysis />} />
      </Routes>
    </BrowserRouter>
    </ThemeProvider>
  )
}

export default App
