import './globals.css'
import type { Metadata } from 'next'

export const metadata: Metadata = {
  title: 'OmniAI',
  description: 'Multi-model chatbot platform',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="h-full">
      <body className="h-full overflow-hidden antialiased text-text-primary">
        {children}
      </body>
    </html>
  )
}
