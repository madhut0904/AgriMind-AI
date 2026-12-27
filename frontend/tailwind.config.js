/** @type {import('tailwindcss').Config} */
export default { content: ['./index.html', './src/**/*.{ts,tsx}'], theme: { extend: { colors: { forest: { 950: '#0d2d24', 900: '#123b2d', 800: '#1c4b39', 700: '#286549' }, lime: { 300: '#d6f398', 400: '#c5eb74', 500: '#a8d658' }, canvas: '#f7f8f3', ink: '#202a24', muted: '#758079' }, fontFamily: { sans: ['DM Sans', 'sans-serif'], display: ['Manrope', 'sans-serif'] }, boxShadow: { card: '0 12px 38px rgba(19, 55, 39, 0.055)' } } }, plugins: [] }

