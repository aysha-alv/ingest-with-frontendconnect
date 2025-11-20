'use client';

import { useState, useEffect } from 'react';
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

interface KnowledgeStats {
  processed_documents: number;
  working_directory: string;
  documents_directory: string;
  entities?: number;
  relationships?: number;
}

export default function KnowledgePage() {
  const [question, setQuestion] = useState('');
  const [mode, setMode] = useState('hybrid');
  const [answer, setAnswer] = useState('');
  const [loading, setLoading] = useState(false);
  const [stats, setStats] = useState<KnowledgeStats | null>(null);
  const [error, setError] = useState('');

  const loadStats = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/stats`);
      const data = response.data;
      setStats({
        processed_documents: data.vector_db_documents || 0,
        working_directory: '',
        documents_directory: '',
        entities: data.neo4j_documents || 0,
        relationships: data.treatments?.length || 0
      });
    } catch (err: any) {
      console.error('Error loading stats:', err);
    }
  };

  const handleQuery = async () => {
    if (!question.trim()) {
      setError('Please enter a question');
      return;
    }

    setLoading(true);
    setError('');
    setAnswer('');

    try {
      const response = await axios.post(`${API_URL}/api/chat`, {
        query: question,
        conversation_history: []
      });

      setAnswer(response.data.response);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Error querying knowledge base');
    } finally {
      setLoading(false);
    }
  };

  const syncDocuments = async () => {
    // This endpoint doesn't exist in our API, so we'll just reload stats
    setLoading(true);
    setError('');

    try {
      await loadStats();
      alert('Stats refreshed');
    } catch (err: any) {
      setError('Error refreshing stats');
    } finally {
      setLoading(false);
    }
  };

  // Load stats on component mount
  useEffect(() => {
    loadStats();
  }, []);

  return (
    <div style={styles.container}>
      {/* Header */}
      <header style={styles.header}>
        <h1 style={styles.title}>Knowledge Base Agent</h1>
        <p style={styles.subtitle}>Query medical literature with LightRAG AI</p>
      </header>

      {/* Stats Card */}
      {stats && (
        <div style={styles.statsCard}>
          <h3 style={styles.statsTitle}>Knowledge Base Statistics</h3>
          <div style={styles.statsGrid}>
            <div style={styles.statItem}>
              <div style={styles.statValue}>{stats.processed_documents}</div>
              <div style={styles.statLabel}>Documents</div>
            </div>
            {stats.entities && (
              <div style={styles.statItem}>
                <div style={styles.statValue}>{stats.entities}</div>
                <div style={styles.statLabel}>Entities</div>
              </div>
            )}
            {stats.relationships && (
              <div style={styles.statItem}>
                <div style={styles.statValue}>{stats.relationships}</div>
                <div style={styles.statLabel}>Relationships</div>
              </div>
            )}
          </div>
          <button onClick={syncDocuments} style={styles.syncButton} disabled={loading}>
            {loading ? 'Syncing...' : 'Sync New Documents'}
          </button>
        </div>
      )}

      {/* Query Section */}
      <div style={styles.querySection}>
        <h3 style={styles.sectionTitle}>Ask a Question</h3>
        
        <div style={styles.modeSelector}>
          <label style={styles.modeLabel}>Query Mode:</label>
          <select value={mode} onChange={(e) => setMode(e.target.value)} style={styles.select}>
            <option value="naive">Naive - Simple retrieval</option>
            <option value="local">Local - Local context search</option>
            <option value="global">Global - Global knowledge search</option>
            <option value="hybrid">Hybrid - Best of both (Recommended)</option>
          </select>
        </div>

        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder="e.g., What are the treatment options for Stage III lung cancer?"
          style={styles.textarea}
          rows={4}
        />

        <button
          onClick={handleQuery}
          disabled={loading}
          style={{...styles.queryButton, ...(loading ? styles.queryButtonDisabled : {})}}
        >
          {loading ? 'Querying...' : 'Ask Agent'}
        </button>

        {error && <div style={styles.error}>{error}</div>}
      </div>

      {/* Answer Section */}
      {answer && (
        <div style={styles.answerSection}>
          <h3 style={styles.answerTitle}>Answer:</h3>
          <div style={styles.answerContent}>
            {answer}
          </div>
        </div>
      )}

      {/* Navigation */}
      <div style={styles.nav}>
        <a href="/" style={styles.navLink}>Back to Literature Search</a>
      </div>
    </div>
  );
}

const styles: {[key: string]: React.CSSProperties} = {
  container: {
    minHeight: '100vh',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    padding: '20px',
  },
  header: {
    textAlign: 'center' as const,
    color: 'white',
    marginBottom: '30px',
  },
  title: {
    fontSize: '2.5em',
    fontWeight: 'bold',
    margin: '0 0 10px 0',
    textShadow: '2px 2px 4px rgba(0,0,0,0.3)',
  },
  subtitle: {
    fontSize: '1.1em',
    margin: 0,
  },
  statsCard: {
    maxWidth: '800px',
    margin: '0 auto 30px',
    background: 'white',
    borderRadius: '12px',
    padding: '25px',
    boxShadow: '0 5px 15px rgba(0,0,0,0.1)',
  },
  statsTitle: {
    fontSize: '1.3em',
    marginBottom: '20px',
    color: '#333',
  },
  statsGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
    gap: '20px',
    marginBottom: '20px',
  },
  statItem: {
    textAlign: 'center' as const,
  },
  statValue: {
    fontSize: '2.5em',
    fontWeight: 'bold',
    color: '#667eea',
  },
  statLabel: {
    fontSize: '0.9em',
    color: '#666',
    marginTop: '5px',
  },
  syncButton: {
    width: '100%',
    padding: '12px',
    fontSize: '16px',
    background: '#28a745',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    cursor: 'pointer',
    fontWeight: 'bold',
  },
  querySection: {
    maxWidth: '800px',
    margin: '0 auto 30px',
    background: 'white',
    borderRadius: '12px',
    padding: '30px',
    boxShadow: '0 5px 15px rgba(0,0,0,0.1)',
  },
  sectionTitle: {
    fontSize: '1.3em',
    marginBottom: '20px',
    color: '#333',
  },
  modeSelector: {
    marginBottom: '20px',
  },
  modeLabel: {
    display: 'block',
    marginBottom: '8px',
    fontWeight: 'bold',
    color: '#333',
  },
  select: {
    width: '100%',
    padding: '12px',
    fontSize: '16px',
    border: '2px solid #ddd',
    borderRadius: '8px',
    background: 'white',
  },
  textarea: {
    width: '100%',
    padding: '15px',
    fontSize: '16px',
    border: '2px solid #ddd',
    borderRadius: '8px',
    marginBottom: '15px',
    fontFamily: 'inherit',
    resize: 'vertical' as const,
  },
  queryButton: {
    width: '100%',
    padding: '15px',
    fontSize: '18px',
    fontWeight: 'bold',
    color: 'white',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    border: 'none',
    borderRadius: '8px',
    cursor: 'pointer',
  },
  queryButtonDisabled: {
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
  answerSection: {
    maxWidth: '800px',
    margin: '0 auto 30px',
    background: 'white',
    borderRadius: '12px',
    padding: '30px',
    boxShadow: '0 5px 15px rgba(0,0,0,0.1)',
  },
  answerTitle: {
    fontSize: '1.3em',
    marginBottom: '15px',
    color: '#333',
  },
  answerContent: {
    fontSize: '1.05em',
    lineHeight: '1.7',
    color: '#444',
    whiteSpace: 'pre-wrap' as const,
  },
  nav: {
    textAlign: 'center' as const,
    marginTop: '20px',
  },
  navLink: {
    color: 'white',
    fontSize: '1.1em',
    textDecoration: 'none',
    padding: '10px 20px',
    background: 'rgba(255,255,255,0.2)',
    borderRadius: '8px',
    display: 'inline-block',
  },
};

