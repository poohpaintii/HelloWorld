import type { Config } from "tailwindcss";
export default {
  content: ["./src/**/*.{ts,tsx}"],
  theme: { extend: { colors: { blush: "#f7e8e4", ink: "#2b2326", rose: "#c46b6b" } } },
  plugins: [],
} satisfies Config;
