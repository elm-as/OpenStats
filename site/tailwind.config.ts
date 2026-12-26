import type { Config } from 'tailwindcss';

/**
 * Mêmes couleurs que l'application (thème clair de `frontend/src/styles/tokens.css`) :
 * papier, encre, et un seul bleu réservé à la commande.
 * `serie-a` et `serie-b` sont celles des graphiques, lisibles par les daltoniens.
 */
const config: Config = {
  content: ['./src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        papier: '#fcfbf8',
        creux: '#f4f2ed',
        cadre: '#e9e6df',
        panneau: '#ffffff',
        trait: '#dcd7cc',
        encre: { DEFAULT: '#1b1f24', 2: '#4a525d', 3: '#5f6772' },
        accent: { DEFAULT: '#2c49b8', fonce: '#22399a', doux: '#e3e8fa' },
        'serie-a': '#0072b2',
        'serie-b': '#c97f00',
      },
      fontFamily: {
        sans: ['IBM Plex Sans', 'Segoe UI', 'system-ui', 'sans-serif'],
        mono: ['IBM Plex Mono', 'Consolas', 'monospace'],
      },
    },
  },
  plugins: [],
};

export default config;
