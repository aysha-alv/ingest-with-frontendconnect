# Frontend Integration Guide for exueed.com

This guide shows how to connect your exueed.com frontend to the vector database API.

## API Base URL

Set this in your frontend environment:

```bash
# Environment variable (matches production pattern)
API_URL=https://exueed-api-794803318556.us-central1.run.app
# Or your deployed API URL
```

## Tab 1: Search Tab (Semantic Search)

**Endpoint:** `POST /api/search`

**Frontend Component Example:**

```typescript
'use client';

import { useState } from 'react';
import axios from 'axios';

const API_URL = process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

interface SearchResult {
  doc_id: string;
  cancer_type: string;
  section: string;
  content: string;
  relevance_score: number;
}

export default function SearchTab() {
  const [query, setQuery] = useState('');
  const [cancerType, setCancerType] = useState('');
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!query.trim()) return;

    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/api/search`, {
        query,
        cancer_type: cancerType || null,
        limit: 20
      });

      setResults(response.data.results);
    } catch (err: any) {
      console.error('Search error:', err);
      alert('Search failed: ' + (err.response?.data?.detail || 'Unknown error'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Semantic Search</h1>
      
      <div>
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search documents..."
          onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
        />
        
        <select
          value={cancerType}
          onChange={(e) => setCancerType(e.target.value)}
        >
          <option value="">All Cancer Types</option>
          <option value="prostate">Prostate</option>
          <option value="gyn">Gynecological</option>
          <option value="gi">GI</option>
          {/* Add more cancer types */}
        </select>
        
        <button onClick={handleSearch} disabled={loading}>
          {loading ? 'Searching...' : 'Search'}
        </button>
      </div>

      {results.length > 0 && (
        <div>
          <h2>Found {results.length} results</h2>
          {results.map((result, idx) => (
            <div key={idx} style={{ border: '1px solid #ddd', padding: '15px', margin: '10px 0' }}>
              <h3>Document: {result.doc_id}</h3>
              <p><strong>Cancer Type:</strong> {result.cancer_type}</p>
              <p><strong>Section:</strong> {result.section}</p>
              <p><strong>Relevance:</strong> {(result.relevance_score * 100).toFixed(1)}%</p>
              <p>{result.content}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

## Tab 2: Agent/Chatbot Tab

**Endpoint:** `POST /api/chat`

**Frontend Component Example:**

```typescript
'use client';

import { useState } from 'react';
import axios from 'axios';

const API_URL = process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

interface Message {
  role: 'user' | 'assistant';
  content: string;
}

interface ChatResponse {
  response: string;
  sources: Array<{
    doc_id: string;
    cancer_type: string;
    section: string;
    score: number;
  }>;
  confidence: number;
}

export default function AgentTab() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sources, setSources] = useState<ChatResponse['sources']>([]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage: Message = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      // Build conversation history
      const conversation_history = messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      const response = await axios.post<ChatResponse>(`${API_URL}/api/chat`, {
        query: input,
        conversation_history
      });

      const aiMessage: Message = { role: 'assistant', content: response.data.response };
      setMessages(prev => [...prev, aiMessage]);
      setSources(response.data.sources);

      console.log('Confidence:', response.data.confidence);
    } catch (err: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Error: ' + (err.response?.data?.detail || 'Failed to get response')
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Oncology Assistant</h1>
      
      <div style={{ border: '1px solid #ddd', padding: '20px', minHeight: '400px', maxHeight: '600px', overflowY: 'auto' }}>
        {messages.length === 0 && (
          <div>
            <p>Ask questions about oncology clinical trials.</p>
            <p><strong>Examples:</strong></p>
            <ul>
              <li>What are treatment options for prostate cancer?</li>
              <li>What is the efficacy of radiation therapy for stage III lung cancer?</li>
            </ul>
          </div>
        )}
        
        {messages.map((msg, idx) => (
          <div key={idx} style={{ marginBottom: '15px' }}>
            <strong>{msg.role === 'user' ? 'You' : 'Assistant'}:</strong>
            <p>{msg.content}</p>
          </div>
        ))}
        
        {loading && <p>Thinking...</p>}
      </div>

      <div>
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && !loading && handleSend()}
          placeholder="Ask a question..."
          disabled={loading}
        />
        <button onClick={handleSend} disabled={loading || !input.trim()}>
          Send
        </button>
      </div>

      {sources.length > 0 && (
        <div style={{ marginTop: '20px' }}>
          <h3>Sources:</h3>
          {sources.map((source, idx) => (
            <div key={idx} style={{ fontSize: '0.9em', color: '#666' }}>
              {source.doc_id} ({source.cancer_type}) - Score: {(source.score * 100).toFixed(1)}%
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

## Tab 3: Patient Comparison Tab

**Endpoint:** `POST /api/patient-comparison`

**Frontend Component Example:**

```typescript
'use client';

import { useState } from 'react';
import axios from 'axios';

const API_URL = process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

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

  const handleCompare = async () => {
    setLoading(true);
    try {
      const response = await axios.post<PatientComparisonResponse>(
        `${API_URL}/api/patient-comparison`,
        {
          age: age || null,
          cancer_type: cancerType || null,
          treatment_modality: treatmentModality || null
        }
      );

      setResults(response.data);
    } catch (err: any) {
      console.error('Comparison error:', err);
      alert('Comparison failed: ' + (err.response?.data?.detail || 'Unknown error'));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Patient Comparison</h1>
      
      <div style={{ border: '1px solid #ddd', padding: '20px', marginBottom: '20px' }}>
        <h3>Patient Profile</h3>
        
        <div>
          <label>Age: </label>
          <input
            type="number"
            value={age || ''}
            onChange={(e) => setAge(e.target.value ? parseInt(e.target.value) : null)}
            placeholder="e.g., 70"
          />
        </div>
        
        <div>
          <label>Cancer Type: </label>
          <select
            value={cancerType}
            onChange={(e) => setCancerType(e.target.value)}
          >
            <option value="">Select...</option>
            <option value="prostate">Prostate</option>
            <option value="gyn">Gynecological</option>
            <option value="gi">GI</option>
            <option value="gu">GU</option>
            <option value="handn">Head & Neck</option>
            <option value="sarcoma">Sarcoma</option>
          </select>
        </div>
        
        <div>
          <label>Treatment Modality: </label>
          <input
            type="text"
            value={treatmentModality}
            onChange={(e) => setTreatmentModality(e.target.value)}
            placeholder="e.g., radiation therapy, chemotherapy"
          />
        </div>
        
        <button onClick={handleCompare} disabled={loading}>
          {loading ? 'Finding matches...' : 'Find Matching Documents'}
        </button>
      </div>

      {results && (
        <div>
          <h2>Matching Documents ({results.matching_documents.length})</h2>
          
          {results.treatment_options.length > 0 && (
            <div style={{ marginBottom: '20px' }}>
              <h3>Treatment Options:</h3>
              <ul>
                {results.treatment_options.map((option, idx) => (
                  <li key={idx}>
                    {option.treatment} ({option.document_count} documents)
                  </li>
                ))}
              </ul>
            </div>
          )}

          {results.matching_documents.map((doc, idx) => (
            <div key={idx} style={{ border: '1px solid #ddd', padding: '15px', margin: '10px 0' }}>
              <h3>{doc.doc_id}</h3>
              <p><strong>Cancer Type:</strong> {doc.cancer_type}</p>
              <p><strong>Age Range:</strong> {doc.age_range}</p>
              <p><strong>Treatment:</strong> {doc.treatment_modality}</p>
              <p><strong>Section:</strong> {doc.section}</p>
              <p><strong>Match Score:</strong> {(doc.score * 100).toFixed(1)}%</p>
              <p>{doc.content}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
```

## API Response Formats

### Search Response
```json
{
  "results": [
    {
      "doc_id": "doi_10.1016_j.radonc.2017.10.029",
      "cancer_type": "prostate",
      "section": "methods",
      "content": "The study included...",
      "relevance_score": 0.85
    }
  ],
  "total": 1
}
```

### Chat Response
```json
{
  "response": "Based on the clinical trials...",
  "sources": [
    {
      "doc_id": "doi_10.1016_j.radonc.2017.10.029",
      "cancer_type": "prostate",
      "section": "results",
      "score": 0.82
    }
  ],
  "confidence": 0.75
}
```

### Patient Comparison Response
```json
{
  "matching_documents": [
    {
      "doc_id": "doi_10.1016_j.radonc.2017.10.029",
      "cancer_type": "prostate",
      "age_range": "70-80",
      "treatment_modality": "radiation therapy",
      "section": "results",
      "content": "Patients showed...",
      "score": 0.88
    }
  ],
  "patient_characteristics": {
    "age_ranges": ["70-80"],
    "cancer_types": ["prostate"],
    "treatment_modalities": ["radiation therapy"]
  },
  "treatment_options": [
    {
      "treatment": "radiation therapy",
      "document_count": 15
    }
  ],
  "outcomes": []
}
```

## Error Handling

All endpoints return errors in this format:

```json
{
  "detail": "Error message here"
}
```

Handle errors in your frontend:

```typescript
try {
  const response = await axios.post(`${API_URL}/api/chat`, { query });
  // Handle success
} catch (err: any) {
  if (err.response) {
    // Server responded with error
    console.error('API Error:', err.response.data.detail);
    alert(err.response.data.detail);
  } else {
    // Network error
    console.error('Network Error:', err.message);
    alert('Network error. Please check your connection.');
  }
}
```

## Testing

Test endpoints against your deployed API:

```bash
# Test search
curl -X POST https://exueed-api-794803318556.us-central1.run.app/api/search \
  -H "Content-Type: application/json" \
  -d '{"query": "prostate cancer treatment", "limit": 5}'

# Test chat
curl -X POST https://exueed-api-794803318556.us-central1.run.app/api/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What are treatment options for prostate cancer?", "conversation_history": []}'

# Test patient comparison
curl -X POST https://exueed-api-794803318556.us-central1.run.app/api/patient-comparison \
  -H "Content-Type: application/json" \
  -d '{"age": 70, "cancer_type": "prostate"}'
```

## Deployment

The API is configured for production use. Make sure:
1. CORS is configured in `api_service.py` to allow requests from `https://exueed.com`
2. Frontend uses the production API URL: `https://exueed-api-794803318556.us-central1.run.app`
3. Environment variables are set in your deployment platform (Cloud Run, etc.)

