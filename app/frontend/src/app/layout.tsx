import './globals.css'

export const metadata = {
  title: 'AI Compiler - Antigravity',
  description: 'Natural Language to Executable Software Configuration',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
