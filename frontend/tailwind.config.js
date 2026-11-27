/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#eef9f8',
          100: '#d4f1ee',
          500: '#0d9488',
          600: '#0f766e',
          700: '#115e59',
        },
      },
    },
  },
  plugins: [],
}
