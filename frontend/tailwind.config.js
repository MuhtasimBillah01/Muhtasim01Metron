/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkBg: "#0f1115",
        darkCard: "rgba(25, 28, 36, 0.6)",
        accentPrimary: "#3b82f6", // Blue
        accentSecondary: "#10b981", // Emerald/Green
        accentError: "#ef4444", // Red
      },
      backdropBlur: {
        'md': '10px',
      }
    },
  },
  plugins: [],
}
