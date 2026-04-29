/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        'cyber': {
          red: '#ff003c',
          blue: '#00f0ff',
          green: '#00ff41',
          bg: '#0a0a0f',
          surface: '#12121a',
          card: '#1a1a24'
        }
      },
      fontFamily: {
        'mono': ['"JetBrains Mono"', 'Menlo', 'monospace'],
        'sans': ['Inter', 'system-ui', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
