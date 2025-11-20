'use client';

import { useState } from 'react';
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

interface SearchResult {
  doc_id: string;
  cancer_type: string;
  section: string;
  content: string;
  relevance_score: number;
}

export default function Home() {
  const [query, setQuery] = useState('');
  const [cancerType, setCancerType] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSearch = async () => {
    if (!query.trim()) {
      setError('Please enter a search term');
      return;
    }

    setLoading(true);
    setError('');
    setResults([]);

    try {
      const response = await axios.post(`${API_URL}/api/search`, {
        query,
        cancer_type: cancerType || null,
        limit: 20
      });

      setResults(response.data.results || []);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'An error occurred while searching');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      {/* Header */}
      <header style={styles.header}>
        <h1 style={styles.title}>exueed.com</h1>
        <p style={styles.subtitle}>Medical Literature Search Platform</p>
      </header>

      {/* Search Section */}
      <div style={styles.searchSection}>
        <div style={styles.searchInputGroup}>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="Enter search terms (e.g., lung cancer immunotherapy)"
            style={styles.searchInput}
          />
          <select
            value={cancerType}
            onChange={(e) => setCancerType(e.target.value)}
            style={styles.select}
            disabled={loading}
          >
            <option value="">All Cancer Types</option>
            <option value="prostate">Prostate</option>
            <option value="gyn">Gynecological</option>
            <option value="gi">GI</option>
            <option value="gu">GU</option>
            <option value="handn">Head & Neck</option>
            <option value="sarcoma">Sarcoma</option>
            <option value="benign">Benign</option>
            <option value="radiationoncology">Radiation Oncology</option>
          </select>
        </div>

        <button
          onClick={handleSearch}
          disabled={loading}
          style={{...styles.searchButton, ...(loading ? styles.searchButtonDisabled : {})}}
        >
          {loading ? 'Searching...' : 'Search'}
        </button>

        {error && <div style={styles.error}>{error}</div>}
      </div>

      {/* Results Section */}
      {results.length > 0 && (
        <div style={styles.resultsSection}>
          <h2 style={styles.resultsTitle}>
            Found {results.length} results for "{query}"
          </h2>

          {results.map((result, idx) => (
            <div key={idx} style={styles.resultCard}>
              <div style={styles.resultHeader}>
                <h3 style={styles.resultDocId}>{result.doc_id}</h3>
                <span style={styles.relevanceScore}>
                  {(result.relevance_score * 100).toFixed(1)}% match
                </span>
              </div>
              <div style={styles.resultMeta}>
                <span style={styles.cancerTypeBadge}>{result.cancer_type || 'N/A'}</span>
                <span style={styles.sectionBadge}>{result.section}</span>
              </div>
              <p style={styles.resultContent}>{result.content}</p>
            </div>
          ))}
        </div>
      )}

      {/* Help Section */}
      <details style={styles.helpSection}>
        <summary style={styles.helpTitle}>Search Tips</summary>
        <div style={styles.helpContent}>
          <h4>Effective Search Strategies:</h4>
          <ul>
            <li>Use specific terms: "EGFR mutation lung cancer" instead of just "cancer"</li>
            <li>Combine concepts: "immunotherapy AND melanoma"</li>
            <li>Use medical terms: Use MeSH terms when possible</li>
            <li>Include treatment types: "chemotherapy", "radiation therapy"</li>
          </ul>
          <h4>Example Searches:</h4>
          <ul>
            <li>checkpoint inhibitors metastatic melanoma</li>
            <li>BRCA1 mutation breast cancer treatment</li>
            <li>diabetes type 2 lifestyle intervention</li>
          </ul>
        </div>
      </details>

      {/* Footer */}
      <footer style={styles.footer}>
        <p>© 2025 exueed.com - Medical Literature Search Platform</p>
        <div style={styles.navLinks}>
          <a href="/agent" style={styles.navLink}>Evidence Search Agent</a>
          <a href="/knowledge" style={styles.navLink}>Knowledge Base</a>
        </div>
      </footer>
    </div>
  );
}

// Styles
const styles: {[key: string]: React.CSSProperties} = {
  container: {
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    padding: '20px',
  },
  header: {
    textAlign: 'center' as const,
    color: 'white',
    marginBottom: '40px',
  },
  title: {
    fontSize: '3em',
    fontWeight: 'bold',
    margin: '0 0 10px 0',
    textShadow: '2px 2px 4px rgba(0,0,0,0.3)',
  },
  subtitle: {
    fontSize: '1.2em',
    margin: 0,
  },
  searchSection: {
    maxWidth: '800px',
    margin: '0 auto 40px',
    background: 'white',
    borderRadius: '12px',
    padding: '30px',
    boxShadow: '0 10px 30px rgba(0,0,0,0.2)',
  },
  searchInputGroup: {
    display: 'flex',
    gap: '10px',
    marginBottom: '20px',
  },
  searchInput: {
    flex: 1,
    padding: '15px',
    fontSize: '16px',
    border: '2px solid #ddd',
    borderRadius: '8px',
    outline: 'none',
  },
  select: {
    padding: '15px',
    fontSize: '16px',
    border: '2px solid #ddd',
    borderRadius: '8px',
    background: 'white',
    cursor: 'pointer',
  },
  sourceSection: {
    marginBottom: '20px',
  },
  sourceLabel: {
    display: 'block',
    marginBottom: '10px',
    fontWeight: 'bold',
    color: '#333',
  },
  checkboxGroup: {
    display: 'flex',
    gap: '20px',
    flexWrap: 'wrap' as const,
  },
  checkboxLabel: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    cursor: 'pointer',
  },
  checkbox: {
    width: '18px',
    height: '18px',
    cursor: 'pointer',
  },
  searchButton: {
    width: '100%',
    padding: '15px',
    fontSize: '18px',
    fontWeight: 'bold',
    color: 'white',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    border: 'none',
    borderRadius: '8px',
    cursor: 'pointer',
    transition: 'transform 0.2s',
  },
  searchButtonDisabled: {
    opacity: 0.6,
    cursor: 'not-allowed',
  },
  error: {
    marginTop: '15px',
    padding: '15px',
    background: '#fee',
    color: '#c33',
    borderRadius: '8px',
    border: '1px solid #fcc',
  },
  resultsSection: {
    maxWidth: '1000px',
    margin: '0 auto 40px',
  },
  resultsTitle: {
    color: 'white',
    fontSize: '1.8em',
    marginBottom: '20px',
    textAlign: 'center' as const,
  },
  resultCard: {
    background: 'white',
    borderRadius: '12px',
    padding: '25px',
    marginBottom: '20px',
    boxShadow: '0 5px 15px rgba(0,0,0,0.1)',
  },
  resultHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '15px',
  },
  resultDocId: {
    fontSize: '1.2em',
    color: '#333',
    margin: 0,
  },
  relevanceScore: {
    background: '#667eea',
    color: 'white',
    padding: '5px 15px',
    borderRadius: '20px',
    fontSize: '0.9em',
    fontWeight: 'bold',
  },
  resultMeta: {
    display: 'flex',
    gap: '10px',
    marginBottom: '15px',
  },
  cancerTypeBadge: {
    background: '#e3f2fd',
    color: '#1976d2',
    padding: '5px 12px',
    borderRadius: '20px',
    fontSize: '0.9em',
    fontWeight: 'bold',
  },
  sectionBadge: {
    background: '#f3e5f5',
    color: '#7b1fa2',
    padding: '5px 12px',
    borderRadius: '20px',
    fontSize: '0.9em',
  },
  resultContent: {
    color: '#666',
    lineHeight: '1.6',
    margin: 0,
  },
  helpSection: {
    maxWidth: '800px',
    margin: '0 auto 40px',
    background: 'white',
    borderRadius: '12px',
    padding: '20px',
    boxShadow: '0 5px 15px rgba(0,0,0,0.1)',
  },
  helpTitle: {
    fontSize: '1.3em',
    fontWeight: 'bold',
    cursor: 'pointer',
    color: '#333',
  },
  helpContent: {
    marginTop: '15px',
    color: '#555',
    lineHeight: '1.6',
  },
  footer: {
    textAlign: 'center' as const,
    color: 'white',
    padding: '20px',
  },
  navLinks: {
    marginTop: '15px',
  },
  navLink: {
    color: 'white',
    textDecoration: 'none',
    padding: '10px 20px',
    background: 'rgba(255,255,255,0.2)',
    borderRadius: '8px',
    display: 'inline-block',
    margin: '0 10px',
    fontWeight: 'bold',
  },
};

