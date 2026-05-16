import type { Config } from 'tailwindcss'

export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#fdfcfb',
          100: '#f7f4f0',
          200: '#ece5db',
          300: '#e1d6c6',
          400: '#d6c7b1',
          500: '#004a32', // Bench Dark Green
          600: '#003d29',
          700: '#002f1f',
          800: '#002116',
          900: '#00130d',
        },
        sage: {
          50: '#f8f9f8',
          100: '#f1f3f1',
          200: '#e3e7e3',
          300: '#d5dbd5',
          400: '#c7cfc7',
          500: '#b9c3b9',
          600: '#949c94',
          700: '#6f756f',
          800: '#4a4e4a',
          900: '#252725',
        },
        cream: '#fbfaf8',
      },
      fontFamily: {
        serif: ['"Crimson Pro"', 'serif'],
        sans: ['Inter', 'sans-serif'],
      },
    },
  },
  },
  plugins: [
    require('@tailwindcss/typography'),
  ],
} satisfies Config
