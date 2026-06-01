import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      boxShadow: {
        soft: "0 18px 45px rgba(92, 124, 200, 0.15)",
        card: "0 14px 32px rgba(76, 103, 170, 0.12)"
      },
      borderRadius: {
        bubble: "2rem"
      },
      colors: {
        ink: "#22345f",
        mist: "#f6f9ff",
        skysoft: "#eaf3ff",
        lilac: "#f4efff",
        mint: "#edfff4",
        peach: "#fff7e9"
      }
    }
  },
  plugins: []
} satisfies Config;
