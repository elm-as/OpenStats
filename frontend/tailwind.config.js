/** @type {import('tailwindcss').Config} */

/**
 * Les échelles de couleurs héritées (red-400, surface-900, accent-500…) ne portent
 * plus de valeurs fixes : elles lisent les canaux RVB du pont
 * `src/styles/legacy-palette-bridge.css`, qui basculent avec le thème. Ainsi les
 * écrans pas encore migrés adoptent déjà l'identité v2. Les nouveaux composants
 * utilisent les classes `ui-*` ou `var(--ui-…)`, jamais ces échelles.
 */
const channel = (name, alpha) =>
  alpha === undefined ? `rgb(var(--lg-${name}) / <alpha-value>)` : `rgb(var(--lg-${name}) / ${alpha})`;

const tonalScale = family => ({
  50: channel(`${family}-main`, 0.08),
  100: channel(`${family}-main`, 0.14),
  200: channel(`${family}-main`, 0.22),
  300: channel(`${family}-bright`),
  400: channel(`${family}-bright`),
  500: channel(`${family}-main`),
  600: channel(`${family}-deep`),
  700: channel(`${family}-deep`),
  800: channel(`${family}-deep`),
  900: channel(`${family}-main`, 0.12),
});

const statusColor = family => ({
  DEFAULT: channel(`${family}-main`),
  light: channel(`${family}-main`, 0.12),
  dark: channel(`${family}-deep`),
});

const neutralSteps = ['50', '100', '200', '300', '400', '500', '600', '700', '800', '900', '950'];
const surface = Object.fromEntries(neutralSteps.map(step => [step, channel(`neutral-${step}`)]));

// Ancienne échelle « slate » inversée (texte clair en sombre) conservée telle quelle.
const slate = {
  50: channel('neutral-300', 0.08),
  100: channel('neutral-300', 0.14),
  200: channel('neutral-300', 0.22),
  300: channel('neutral-300'),
  400: channel('neutral-200'),
  500: channel('neutral-400'),
  600: channel('neutral-300'),
  700: channel('neutral-200'),
  800: channel('neutral-100'),
  900: channel('neutral-50'),
};

export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ui: {
          app: 'var(--ui-bg-app)',
          sunken: 'var(--ui-bg-sunken)',
          panel: 'var(--ui-bg-panel)',
          raised: 'var(--ui-bg-raised)',
          hover: 'var(--ui-bg-hover)',
          overlay: 'var(--ui-bg-overlay)',
          input: 'var(--ui-bg-input)',
          border: 'var(--ui-border)',
          'border-strong': 'var(--ui-border-strong)',
          accent: 'var(--ui-accent)',
          'accent-hover': 'var(--ui-accent-hover)',
          'accent-soft': 'var(--ui-accent-soft)',
          'accent-text': 'var(--ui-accent-text)',
          text: 'var(--ui-text)',
          'text-primary': 'var(--ui-text-primary)',
          secondary: 'var(--ui-text-secondary)',
          muted: 'var(--ui-text-muted)',
          faint: 'var(--ui-text-faint)',
        },
        surface: { DEFAULT: channel('neutral-900'), ...surface },
        accent: tonalScale('accent'),
        primary: tonalScale('accent'),
        secondary: tonalScale('accent'),
        success: statusColor('success'),
        warning: statusColor('warning'),
        danger: statusColor('danger'),
        info: statusColor('info'),
        blue: tonalScale('info'),
        sky: tonalScale('info'),
        cyan: tonalScale('info'),
        teal: tonalScale('info'),
        green: tonalScale('success'),
        emerald: tonalScale('success'),
        amber: tonalScale('warning'),
        yellow: tonalScale('warning'),
        orange: tonalScale('warning'),
        red: tonalScale('danger'),
        rose: tonalScale('danger'),
        slate,
      },
      fontFamily: {
        sans: ['Source Sans 3', 'Segoe UI', 'system-ui', 'sans-serif'],
        serif: ['Source Serif 4', 'Georgia', 'serif'],
        mono: ['Source Code Pro', 'Cascadia Mono', 'Consolas', 'monospace'],
        display: ['Source Sans 3', 'Segoe UI', 'system-ui', 'sans-serif'],
      },
      backgroundImage: {
        'grid-pattern':
          'linear-gradient(var(--ui-border) 1px, transparent 1px), linear-gradient(90deg, var(--ui-border) 1px, transparent 1px)',
      },
      backgroundSize: {
        'grid-40': '40px 40px',
      },
      boxShadow: {
        'studio-sm': 'var(--ui-shadow-sm)',
        'studio-md': 'var(--ui-shadow-md)',
        'studio-lg': 'var(--ui-shadow-lg)',
      },
      borderRadius: {
        '2xl': '0.5rem',
        '3xl': '0.625rem',
      },
      animation: {
        'slide-up': 'slide-up 0.16s ease-out',
        'fade-in': 'fade-in 0.16s ease-out',
      },
      keyframes: {
        'slide-up': {
          '0%': { opacity: '0', transform: 'translateY(6px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        'fade-in': {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
      },
    },
  },
  plugins: [],
};
