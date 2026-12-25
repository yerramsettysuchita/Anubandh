import type { Metadata, Viewport } from "next";
import {
  Bricolage_Grotesque,
  Inter,
  Noto_Sans_Devanagari,
  Noto_Sans_Kannada,
  Noto_Sans_Malayalam,
  Noto_Sans_Tamil,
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

const tamil = Noto_Sans_Tamil({
  subsets: ["tamil"],
  variable: "--font-noto-tamil",
  preload: false,
});
const kannada = Noto_Sans_Kannada({
  subsets: ["kannada"],
  variable: "--font-noto-kannada",
  preload: false,
});
const malayalam = Noto_Sans_Malayalam({
  subsets: ["malayalam"],
  variable: "--font-noto-malayalam",
  preload: false,
});

export const viewport: Viewport = { themeColor: "#fcf3e3" };

export const metadata: Metadata = {
  title: "Anubandh",
  description:
    "Helping families talk across generations. For families whose grandparents and grandchildren no longer share a language.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const fonts = [bricolage, inter, telugu, devanagari, tamil, kannada, malayalam]
    .map((font) => font.variable)
    .join(" ");
  return (
    <html lang="en" className={fonts}>
      <body>{children}</body>
    </html>
  );
}
