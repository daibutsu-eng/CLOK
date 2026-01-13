/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        './app/**/*.{js,ts,jsx,tsx,mdx}',
        './components/**/*.{js,ts,jsx,tsx,mdx}',
    ],
    theme: {
        extend: {
            colors: {
                // Calm dark mode colors
                background: '#0f1419',
                surface: '#1a1f26',
                'surface-hover': '#242a33',
                border: '#2f3640',
                // Status colors (matte)
                'status-green': '#4ade80',
                'status-yellow': '#fbbf24',
                'status-red': '#f87171',
                // Accents
                accent: '#2eb440ff',
                'accent-gold': '#d4a574',
            },
        },
    },
    plugins: [],
};
