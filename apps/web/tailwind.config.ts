import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        agent: {
          active: "#22c55e",
          idle: "#6b7280",
          waiting: "#eab308",
          error: "#ef4444",
          paused: "#3b82f6",
          completed: "#8b5cf6",
        },
        dashboard: {
          bg: "#0f172a",
          card: "#1e293b",
          border: "#334155",
          text: "#e2e8f0",
          muted: "#94a3b8",
        },
      },
    },
  },
  plugins: [],
} satisfies Config;
