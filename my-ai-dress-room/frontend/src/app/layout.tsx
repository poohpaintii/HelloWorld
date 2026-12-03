import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "MY AI DRESS ROOM",
  description: "Your Personal AI Virtual Dressing Room",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="th">
      <body className="min-h-screen antialiased">{children}</body>
    </html>
  );
}
