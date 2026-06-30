/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#0E1116",        // near-black base
        panel: "#161B22",      // card surfaces
        line: "#272E38",       // hairline borders
        glow: "#F4B860",       // signature amber accent
        glow2: "#E8915A",      // secondary warm accent (gradients)
        mint: "#6FCF97",       // positive/strong-match green
        coral: "#E8694B",      // gap/missing red-orange
        ash: "#9AA4B2",        // muted text
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'Inter'", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      backgroundImage: {
        "glow-radial": "radial-gradient(circle at 20% 0%, rgba(244,184,96,0.12), transparent 55%)",
      },
    },
  },
  plugins: [],
};
