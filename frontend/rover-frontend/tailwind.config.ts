import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // SCADA / mission-control dark palette
        base: {
          900: "#0a0e17",
          850: "#0d1320",
          800: "#111827",
          750: "#161f30",
          700: "#1c2638",
          600: "#26324a",
        },
        accent: {
          DEFAULT: "#38bdf8",
          cyan: "#22d3ee",
          green: "#34d399",
          amber: "#fbbf24",
          red: "#f87171",
          violet: "#a78bfa",
        },
        line: "#223049",
      },
      fontFamily: {
        sans: ["ui-sans-serif", "system-ui", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["ui-monospace", "SFMono-Regular", "Menlo", "monospace"],
      },
      boxShadow: {
        glow: "0 0 0 1px rgba(56,189,248,0.25), 0 0 24px rgba(56,189,248,0.12)",
        card: "0 1px 0 rgba(255,255,255,0.03), 0 12px 30px rgba(0,0,0,0.35)",
      },
      keyframes: {
        pulseSoft: {
          "0%,100%": { opacity: "1" },
          "50%": { opacity: "0.4" },
        },
        sweep: {
          "0%": { transform: "rotate(0deg)" },
          "100%": { transform: "rotate(360deg)" },
        },
      },
      animation: {
        pulseSoft: "pulseSoft 1.8s ease-in-out infinite",
        sweep: "sweep 4s linear infinite",
      },
    },
  },
  plugins: [],
};

export default config;
