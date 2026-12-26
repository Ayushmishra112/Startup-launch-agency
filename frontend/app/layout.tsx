import type { Metadata } from "next";
import { Overpass } from "next/font/google";
import type { ReactNode } from "react";

import "./globals.css";

const overpass = Overpass({
  variable: "--font-overpass",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Launch Office — AI Startup Agency",
  description: "Watch an autonomous startup consulting team turn an idea into a launch plan.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en" className={overpass.variable}>
      <body>{children}</body>
    </html>
  );
}
