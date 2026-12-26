import type { Metadata } from "next";
import { Alegreya, Alegreya_Sans } from "next/font/google";
import type { ReactNode } from "react";

import "./globals.css";

const serif = Alegreya({ variable: "--font-serif", subsets: ["latin"] });
const sans = Alegreya_Sans({ variable: "--font-sans-body", subsets: ["latin"], weight: ["400", "500", "700"] });

export const metadata: Metadata = {
  title: "Launch Office — AI Startup Agency",
  description: "Put a startup idea on the table and watch a council of AI agents discuss it.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en" className={`${serif.variable} ${sans.variable}`}>
      <body>{children}</body>
    </html>
  );
}
