import type { Metadata } from "next";
import {
  Bricolage_Grotesque,
  Inter,
  Noto_Sans_Devanagari,
  Noto_Sans_Telugu,
} from "next/font/google";
import "./globals.css";

const bricolage = Bricolage_Grotesque({ subsets: ["latin"], variable: "--font-bricolage" });
const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
// Indic fonts load only on pages that show that script.
const telugu = Noto_Sans_Telugu({
  subsets: ["telugu"],
  variable: "--font-noto-telugu",
  preload: false,
});
const devanagari = Noto_Sans_Devanagari({
  subsets: ["devanagari"],
  variable: "--font-noto-devanagari",
  preload: false,
});

export const metadata: Metadata = {
  title: "Anubandh",
  description: "Helping families talk across generations.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const fonts = [bricolage, inter, telugu, devanagari].map((font) => font.variable).join(" ");
  return (
    <html lang="en" className={fonts}>
      <body>{children}</body>
    </html>
  );
}
