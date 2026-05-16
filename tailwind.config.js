/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        sans: ['Roboto', 'system-ui', 'Segoe UI', 'sans-serif'],
        display: ['Roboto', 'system-ui', 'sans-serif'],
      },
      colors: {
        // Couleurs fixes de la marque
        accent: '#EA580C',
        teal: '#0F766E',
        success: '#22C55E',
        warning: '#EA580C',
        error: '#EF4444',
        // Couleurs thémées (CSS variables — changent en dark/light)
        bg: 'var(--color-bg)',
        'bg-2': 'var(--color-bg-2)',
        'bg-3': 'var(--color-bg-3)',
        card: 'var(--color-card)',
        'card-elevated': 'var(--color-card-elevated)',
        'text-primary': 'var(--color-text-primary)',
        'text-secondary': 'var(--color-text-secondary)',
        'text-muted': 'var(--color-text-muted)',
        separator: 'var(--color-separator)',
        // Compatibilité rétrograde avec les classes brand existantes
        brand: {
          ink: '#0B1020',
          inkSoft: '#151B2E',
          muted: '#94A3B8',
          line: 'rgba(148, 163, 184, 0.35)',
          surface: '#F4F6FB',
          card: '#FFFFFF',
          accent: '#EA580C',
          accentSoft: '#FFF7ED',
          teal: '#0F766E',
          tealSoft: '#CCFBF1',
        },
      },
      borderRadius: {
        card: '16px',
        btn: '22px',
      },
      backgroundImage: {
        'gradient-brand': 'linear-gradient(135deg, #EA580C, #0F766E)',
        'gradient-dark': 'linear-gradient(135deg, #0B1020, #101729, #1A2540)',
        'gradient-light': 'linear-gradient(135deg, #F4F6FB, #EEF2FF, #E0F2FE)',
        'mesh-hero':
          'radial-gradient(ellipse 90% 60% at 50% -30%, rgba(234, 88, 12, 0.18), transparent 55%), radial-gradient(ellipse 60% 45% at 100% 0%, rgba(15, 118, 110, 0.12), transparent 50%), radial-gradient(ellipse 50% 40% at 0% 20%, rgba(59, 130, 246, 0.08), transparent 45%)',
        'mesh-dark':
          'radial-gradient(ellipse 80% 50% at 50% -20%, rgba(234, 88, 12, 0.25), transparent 55%), linear-gradient(180deg, #0B1020 0%, #121A30 100%)',
        'card-shine':
          'linear-gradient(135deg, rgba(255,255,255,0.9) 0%, rgba(255,255,255,0.65) 100%)',
      },
      boxShadow: {
        soft: '0 12px 40px -18px rgba(11, 16, 32, 0.35)',
        glow: '0 0 0 1px rgba(255,255,255,0.08), 0 24px 60px -20px rgba(234, 88, 12, 0.25)',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0)' },
          '50%': { transform: 'translateY(-6px)' },
        },
        shimmer: {
          '100%': { transform: 'translateX(100%)' },
        },
      },
      animation: {
        float: 'float 5s ease-in-out infinite',
        shimmer: 'shimmer 1.5s infinite',
      },
    },
  },
  plugins: [],
}
