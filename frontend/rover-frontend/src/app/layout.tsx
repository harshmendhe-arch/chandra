import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/Sidebar";

export const metadata: Metadata = {
  title: "SELENE · Rover Mission Control",
  description:
    "Planetary rover mission control: terrain analysis, landing-site selection, DFSAR radar/ice detection, path planning and SCADA telemetry.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen antialiased">
        <Sidebar />
        <div className="lg:pl-64">{children}</div>
      </body>
    </html>
  );
}
