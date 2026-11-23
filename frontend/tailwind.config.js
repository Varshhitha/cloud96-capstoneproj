/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        app: {
          bg: '#FFFFFF',
          subtle: '#F7F8FA',
          border: '#E5E7EB',
          'border-subtle': '#F2F4F7',
          text: '#202938',
          muted: '#667085',
          light: '#98A2B3',
        },
        brand: {
          DEFAULT: '#3569B8',
          hover: '#2A5599',
          active: '#1E4078',
          light: '#EBF1FA',
          subtle: '#F4F7FC',
        },
        success: {
          DEFAULT: '#027A48',
          light: '#ECFDF3',
          border: '#A6F4C5',
        },
        warning: {
          DEFAULT: '#B54708',
          light: '#FFFAEB',
          border: '#FEDF89',
        },
        danger: {
          DEFAULT: '#B42318',
          light: '#FEF3F2',
          border: '#FECDCA',
        },
      },
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'Menlo', 'monospace'],
      },
      boxShadow: {
        'subtle': '0 1px 2px 0 rgba(16, 24, 40, 0.05)',
        'modal': '0 8px 30px rgba(0, 0, 0, 0.12)',
      }
    },
  },
  plugins: [],
}
