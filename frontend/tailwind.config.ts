import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#f4f4f0",
        ink: "#171717",
        muted: "#5c5c57",
        line: "#dad9d2",
        panel: "rgba(255, 255, 255, 0.72)",
      },
      fontFamily: {
        sans: ['"Manrope"', '"SF Pro Display"', '"Segoe UI"', "sans-serif"],
      },
      boxShadow: {
        soft: "0 22px 60px rgba(17, 24, 39, 0.08)",
      },
      borderRadius: {
        xl2: "1.75rem",
      },
    },
  },
  plugins: [],
} satisfies Config;

