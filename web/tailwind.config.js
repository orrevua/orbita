/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Todas as cores vêm das CSS variables de src/shared/ui/tokens.css.
        cream: 'var(--cream)',
        card: 'var(--card)',
        line: 'var(--line)',
        ink: { DEFAULT: 'var(--ink)', 2: 'var(--ink-2)', 3: 'var(--ink-3)' },
        muted: { DEFAULT: 'var(--muted)', 2: 'var(--muted-2)' },
        primary: { DEFAULT: 'var(--red)', soft: 'var(--red-soft)', tint: 'var(--red-tint)' },
        coral: 'var(--coral)',
        peach: 'var(--peach)',
        olive: { DEFAULT: 'var(--olive)', bg: 'var(--olive-bg)' },
        green: 'var(--green)',
        lilac: { DEFAULT: 'var(--lilac)', 2: 'var(--lilac-2)', bg: 'var(--lilac-bg)' },
      },
      fontFamily: {
        title: 'var(--font-title)',
        body: 'var(--font-body)',
      },
      borderRadius: {
        sm: 'var(--radius-sm)',
        DEFAULT: 'var(--radius-md)',
        md: 'var(--radius-md)',
        lg: 'var(--radius-lg)',
        xl: 'var(--radius-xl)',
        pill: 'var(--radius-pill)',
      },
      boxShadow: { card: 'var(--shadow-card)' },
      maxWidth: { app: '28rem' },
    },
  },
  plugins: [],
}
