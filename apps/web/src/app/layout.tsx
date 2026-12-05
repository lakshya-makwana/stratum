import type { Metadata } from "next";
import { Geist } from "next/font/google";
import { cookies } from "next/headers";
import { Providers } from "@/components/providers";
import "@/styles/globals.css";

const geist = Geist({ subsets: ["latin"], variable: "--font-geist" });
export const metadata: Metadata = {
  title: "Stratum · Decision intelligence", description: "Understand the business. Simulate decisions. Optimise outcomes.",
};

export default async function RootLayout({ children }: { children: React.ReactNode }) {
  const saved = (await cookies()).get("stratum_theme")?.value;
  const theme = saved === "dark" || saved === "light" ? saved : "system";
  return <html lang="en" data-theme={theme} className={geist.variable}>
    <body><Providers>{children}</Providers></body>
  </html>;
}

