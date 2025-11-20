'use client';

import { useState } from 'react';
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

interface PatientComparisonResponse {
  matching_documents: Array<{
    doc_id: string;
    cancer_type: string;
    age_range: string;
    treatment_modality: string;
    section: string;
    content: string;
    score: number;
  }>;
  patient_characteristics: {
    age_ranges: string[];
    cancer_types: string[];
    treatment_modalities: string[];
  };
  treatment_options: Array<{
    treatment: string;
    document_count: number;
  }>;
  outcomes: Array<{
    doc_id: string;
    summary: string;
  }>;
}

export default function PatientComparisonTab() {
  const [age, setAge] = useState<number | null>(null);
  const [cancerType, setCancerType] = useState('');
  const [treatmentModality, setTreatmentModality] = useState('');
  const [results, setResults] = useState<PatientComparisonResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleCompare = async () => {
    setLoading(true);
    setError('');
    setResults(null);

    try {
      const response = await axios.post(
        `${API_URL}/api/patient/match`,
        {
          age: age || null,
          cancer_type: cancerType || null,
          treatment_modality: treatmentModality || null
        }
      );

      setResults(response.data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Comparison failed. Please try again.');
      console.error('Comparison error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h1 style={styles.title}>Patient Comparison</h1>
        <p style={styles.subtitle}>Find matching clinical trials based on patient characteristics</p>
      </header>

      <div style={styles.profileSection}>
        <h3 style={styles.sectionTitle}>Patient Profile</h3>
        
        <div style={styles.formGroup}>
          <label style={styles.label}>Age:</label>
          <input
            type="number"
            value={age || ''}
            onChange={(e) => setAge(e.target.value ? parseInt(e.target.value) : null)}
            placeholder="e.g., 70"
            style={styles.input}
            min="0"
            max="120"
          />
        </div>
        
        <div style={styles.formGroup}>
          <label style={styles.label}>Cancer Type:</label>
          <select
            value={cancerType}
            onChange={(e) => setCancerType(e.target.value)}
            style={styles.select}
          >
            <option value="">Select cancer type...</option>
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
        
        <div style={styles.formGroup}>
          <label style={styles.label}>Treatment Modality:</label>
          <input
            type="text"
            value={treatmentModality}
            onChange={(e) => setTreatmentModality(e.target.value)}
            placeholder="e.g., radiation therapy, chemotherapy, immunotherapy"
            style={styles.input}
          />
        </div>
        
        <button
          onClick={handleCompare}
          disabled={loading}
          style={{...styles.compareButton, ...(loading ? styles.buttonDisabled : {})}}
        >
          {loading ? 'Finding matches...' : 'Find Matching Documents'}
        </button>

        {error && <div style={styles.error}>{error}</div>}
      </div>

      {results && (
        <div style={styles.resultsSection}>
          <h2 style={styles.resultsTitle}>
            Found {results.matching_documents.length} matching document{results.matching_documents.length !== 1 ? 's' : ''}
          </h2>
          
          {results.treatment_options.length > 0 && (
            <div style={styles.treatmentSection}>
              <h3 style={styles.sectionTitle}>Treatment Options</h3>
              <div style={styles.treatmentGrid}>
                {results.treatment_options.map((option, idx) => (
                  <div key={idx} style={styles.treatmentCard}>
                    <div style={styles.treatmentName}>{option.treatment}</div>
                    <div style={styles.treatmentCount}>{option.document_count} documents</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {results.matching_documents.map((doc, idx) => (
            <div key={idx} style={styles.resultCard}>
              <div style={styles.resultHeader}>
                <h3 style={styles.resultDocId}>{doc.doc_id}</h3>
                <span style={styles.matchScore}>
                  {(doc.score * 100).toFixed(1)}% match
                </span>
              </div>
              
              <div style={styles.resultMeta}>
                <span style={styles.badge}>{doc.cancer_type}</span>
                {doc.age_range && <span style={styles.badge}>Age: {doc.age_range}</span>}
                {doc.treatment_modality && <span style={styles.badge}>{doc.treatment_modality}</span>}
                <span style={styles.badge}>{doc.section}</span>
              </div>
              
              <p style={styles.resultContent}>{doc.content}</p>
            </div>
          ))}

          {results.matching_documents.length === 0 && (
            <div style={styles.noResults}>
              <p>No matching documents found. Try adjusting your search criteria.</p>
            </div>
          )}
        </div>
      )}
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
  profileSection: {
    maxWidth: '800px',
    margin: '0 auto 30px',
    background: 'white',
    borderRadius: '12px',
    padding: '30px',
    boxShadow: '0 10px 30px rgba(0,0,0,0.2)',
  },
  sectionTitle: {
    fontSize: '1.3em',
    marginBottom: '20px',
    color: '#333',
  },
  formGroup: {
    marginBottom: '20px',
  },
  label: {
    display: 'block',
    marginBottom: '8px',
    fontWeight: 'bold',
    color: '#333',
  },
  input: {
    width: '100%',
    padding: '12px',
    fontSize: '16px',
    border: '2px solid #ddd',
    borderRadius: '8px',
    outline: 'none',
  },
  select: {
    width: '100%',
    padding: '12px',
    fontSize: '16px',
    border: '2px solid #ddd',
    borderRadius: '8px',
    background: 'white',
    cursor: 'pointer',
  },
  compareButton: {
    width: '100%',
    padding: '15px',
    fontSize: '18px',
    fontWeight: 'bold',
    color: 'white',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    border: 'none',
    borderRadius: '8px',
    cursor: 'pointer',
    marginTop: '10px',
  },
  buttonDisabled: {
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
    margin: '0 auto',
  },
  resultsTitle: {
    color: 'white',
    fontSize: '1.8em',
    marginBottom: '20px',
    textAlign: 'center' as const,
  },
  treatmentSection: {
    background: 'white',
    borderRadius: '12px',
    padding: '25px',
    marginBottom: '20px',
    boxShadow: '0 5px 15px rgba(0,0,0,0.1)',
  },
  treatmentGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
    gap: '15px',
  },
  treatmentCard: {
    border: '2px solid #667eea',
    borderRadius: '8px',
    padding: '15px',
    textAlign: 'center' as const,
  },
  treatmentName: {
    fontSize: '1.1em',
    fontWeight: 'bold',
    color: '#667eea',
    marginBottom: '8px',
  },
  treatmentCount: {
    fontSize: '0.9em',
    color: '#666',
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
  matchScore: {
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
    flexWrap: 'wrap' as const,
  },
  badge: {
    background: '#e3f2fd',
    color: '#1976d2',
    padding: '5px 12px',
    borderRadius: '20px',
    fontSize: '0.9em',
    fontWeight: 'bold',
  },
  resultContent: {
    color: '#666',
    lineHeight: '1.6',
    margin: 0,
  },
  noResults: {
    background: 'white',
    borderRadius: '12px',
    padding: '40px',
    textAlign: 'center' as const,
    color: '#666',
  },
};

