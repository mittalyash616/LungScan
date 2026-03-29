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
        'medical-blue': '#0ea5e9',
        'medical-dark': '#0f172a',
      },
    },
  },
  plugins: [],
}
