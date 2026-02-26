/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        bgDark: '#050816',
        cardDark: '#0f172a',
        accentGreen: '#22c55e',
        accentRed: '#ef4444',
      },
      animation: {
        'pulse-slow': 'pulse 2s ease-in-out infinite',
        'ping-slow': 'ping 1.5s cubic-bezier(0, 0, 0.2, 1) infinite',
      },
    },
  },
  plugins: [],
};