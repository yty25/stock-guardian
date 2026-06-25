/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './index.html',
    './src/**/*.{js,ts,jsx,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        deep: '#020617',
        base: '#0A0F1D',
        card: '#111827',
        'card-hover': '#1A2236',
        border: '#1E293B',
        'border-glow': 'rgba(59,130,246,0.15)',
        accent: {
          DEFAULT: '#3B82F6',
          dim: '#1D4ED8',
        },
        gain: '#22C55E',
        loss: '#EF4444',
        amber: '#F59E0B',
        text: {
          DEFAULT: '#F1F5F9',
          dim: '#94A3B8',
          muted: '#64748B',
        },
        'tag-blue': 'rgba(59,130,246,0.1)',
        'tag-amber': 'rgba(245,158,11,0.1)',
        'tag-purple': 'rgba(139,92,246,0.1)',
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', 'system-ui', 'sans-serif'],
      },
      backdropBlur: {
        xs: '2px',
      },
      animation: {
        'mp-pulse': 'mp-pulse 2s ease-in-out infinite',
        'fade-in': 'fade-in 0.3s ease-out',
        'slide-up': 'slide-up 0.3s ease-out',
      },
      keyframes: {
        'mp-pulse': {
          '0%, 100%': { opacity: '1' },
          '50%': { opacity: '0.5' },
        },
        'fade-in': {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        'slide-up': {
          '0%': { opacity: '0', transform: 'translateY(8px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
      },
    },
  },
  plugins: [],
};
