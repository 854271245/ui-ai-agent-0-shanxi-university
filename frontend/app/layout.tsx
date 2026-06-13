import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Shanxi University Dongshan Life OS",
  description: "山西大学东山校区智慧生活平台",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="zh-CN">
      <body>{children}</body>
    </html>
  );
}
