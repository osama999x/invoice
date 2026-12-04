import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "POLICALÇO licenses",
  description: "Allow, stop, and set the invoice limit for each installed PC.",
};

const themeScript = `(function(){try{if(localStorage.getItem("policalco-theme")==="dark")document.documentElement.classList.add("dark")}catch(e){}})()`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="antialiased">{children}</body>
    </html>
  );
}
