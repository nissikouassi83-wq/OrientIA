import { forwardRef } from 'react'

/**
 * Bouton — variantes alignées à la refonte (dégradé accent, contour encre, fantôme).
 */
const variants = {
  primary:
    'bg-slate-800 text-white shadow-lg hover:bg-slate-900 hover:shadow-xl focus-visible:ring-slate-500',
  secondary:
    'bg-slate-700 text-white shadow-lg hover:bg-slate-800 hover:shadow-xl focus-visible:ring-slate-500',
  outline:
    'border border-slate-300 bg-white/85 text-slate-700 shadow-sm backdrop-blur hover:border-slate-400 hover:bg-slate-50 hover:shadow-md focus-visible:ring-slate-500',
  ghost:
    'bg-transparent text-slate-700 hover:bg-slate-50 hover:shadow-sm active:bg-slate-100 focus-visible:ring-slate-500',
}

const sizes = {
  sm: 'px-4 py-2 text-sm rounded-full',
  md: 'px-6 py-3 text-sm rounded-full',
  lg: 'px-8 py-3.5 text-base rounded-full',
}

const Button = forwardRef(function Button(
  {
    children,
    variant = 'primary',
    size = 'md',
    className = '',
    type = 'button',
    href,
    ...props
  },
  ref,
) {
  const base =
    'inline-flex items-center justify-center gap-2 font-semibold transition will-change-transform focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50'

  const classes = `${base} ${variants[variant]} ${sizes[size]} ${className}`

  if (href) {
    return (
      <a ref={ref} href={href} className={classes} {...props}>
        {children}
      </a>
    )
  }

  return (
    <button ref={ref} type={type} className={classes} {...props}>
      {children}
    </button>
  )
})

export default Button
