import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "PornGuard AI — Personal protection space", description: "A private, local-first workspace for user-managed protection settings and selected-image checks.", robots: { index: false, follow: false } };
export default function RootLayout({children}:{children:React.ReactNode}) { return <html lang="en"><body>{children}</body></html>; }
