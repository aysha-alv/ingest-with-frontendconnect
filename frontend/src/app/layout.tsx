export const metadata = {
  title: 'exueed.com - Medical Literature Search',
  description: 'Search PubMed, ClinicalTrials.gov, and JAMA Network for medical literature',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body style={{ margin: 0, padding: 0, fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif' }}>
        <nav style={{ padding: '15px 20px', background: 'rgba(102, 126, 234, 0.1)', borderBottom: '1px solid #ddd', marginBottom: '20px' }}>
          <div style={{ maxWidth: '1200px', margin: '0 auto', display: 'flex', gap: '20px', alignItems: 'center' }}>
            <a href="/" style={{ fontSize: '1.2em', fontWeight: 'bold', color: '#667eea', textDecoration: 'none' }}>exueed.com</a>
            <a href="/search" style={{ color: '#333', textDecoration: 'none', padding: '5px 10px', borderRadius: '5px' }}>Search</a>
            <a href="/agent" style={{ color: '#333', textDecoration: 'none', padding: '5px 10px', borderRadius: '5px' }}>Agent</a>
            <a href="/patient-comparison" style={{ color: '#333', textDecoration: 'none', padding: '5px 10px', borderRadius: '5px' }}>Compare</a>
          </div>
        </nav>
        {children}
      </body>
    </html>
  )
}

