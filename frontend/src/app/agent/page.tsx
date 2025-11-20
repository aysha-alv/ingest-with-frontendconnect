'use client';

import { useState } from 'react';
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || process.env.API_URL || 'https://exueed-api-794803318556.us-central1.run.app';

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
  const [error, setError] = useState('');

  const handleSend = async () => {
    if (!input.trim()) {
      setError('Please enter a question');
      return;
    }

    const userMessage: Message = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    const currentInput = input;
    setInput('');
    setLoading(true);
    setError('');

    try {
      // Build conversation history
      const conversation_history = messages.map(msg => ({
        role: msg.role,
        content: msg.content
      }));

      const response = await axios.post(`${API_URL}/api/chat`, {
        query: currentInput,
        conversation_history: conversation_history
      });

      const aiMessage: Message = { role: 'assistant', content: response.data.response || 'No response received' };
      setMessages(prev => [...prev, aiMessage]);
      if (response.data.sources) {
        setSources(response.data.sources.map((r: any) => ({
          doc_id: r.doc_id || 'unknown',
          cancer_type: r.cancer_type || 'N/A',
          section: r.section || 'N/A',
          score: r.score || 0
        })));
      }

      console.log('Confidence:', response.data.confidence);
    } catch (err: any) {
      const errorMessage: Message = {
        role: 'assistant',
        content: 'I apologize, but I encountered an error. Please try again.'
      };
      setMessages(prev => [...prev, errorMessage]);
      setError(err.response?.data?.detail || 'Failed to get response');
      console.error('Chat error:', err);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([]);
    setSources([]);
    setError('');
  };

  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h1 style={styles.title}>Oncology Assistant</h1>
        <p style={styles.subtitle}>Ask questions about clinical trials and treatment options</p>
      </header>

      <div style={styles.mainContent}>
        {/* Controls */}
        <div style={styles.controls}>
          <button onClick={clearChat} style={styles.clearButton}>Clear Chat</button>
        </div>

        {/* Chat Messages */}
        <div style={styles.chatContainer}>
          {messages.length === 0 && (
            <div style={styles.welcomeMessage}>
              <h3>Welcome to the Oncology Assistant</h3>
              <p>Ask questions about medical literature in your knowledge base.</p>
              <p><strong>Example questions:</strong></p>
              <ul>
                <li>What are the treatment options for Stage III prostate cancer?</li>
                <li>What is the efficacy of radiation therapy for elderly patients?</li>
                <li>What are the side effects of chemotherapy in prostate cancer treatment?</li>
              </ul>
            </div>
          )}
          
          {messages.map((msg, idx) => (
            <div
              key={idx}
              style={{
                ...styles.message,
                ...(msg.role === 'user' ? styles.userMessage : styles.aiMessage)
              }}
            >
              <div style={styles.messageLabel}>
                {msg.role === 'user' ? 'You' : 'AI Assistant'}
              </div>
              <div style={styles.messageContent}>{msg.content}</div>
            </div>
          ))}
          
          {loading && (
            <div style={styles.message}>
              <div style={styles.messageLabel}>AI Assistant</div>
              <div style={styles.messageContent}>Searching knowledge base...</div>
            </div>
          )}
        </div>

        {/* Input Area */}
        <div style={styles.inputContainer}>
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && !loading && handleSend()}
            placeholder="Ask a question about oncology clinical trials..."
            style={styles.input}
            disabled={loading}
          />
          <button
            onClick={handleSend}
            disabled={loading || !input.trim()}
            style={{...styles.sendButton, ...(loading ? styles.sendButtonDisabled : {})}}
          >
            {loading ? 'Sending...' : 'Send'}
          </button>
        </div>

        {error && <div style={styles.error}>{error}</div>}

        {/* Sources */}
        {sources.length > 0 && (
          <div style={styles.sourcesSection}>
            <h3 style={styles.sourcesTitle}>Source Documents</h3>
            {sources.map((source, idx) => (
              <div key={idx} style={styles.sourceCard}>
                <div style={styles.sourceHeader}>
                  <span style={styles.sourceDocId}>{source.doc_id}</span>
                  <span style={styles.sourceScore}>
                    {(source.score * 100).toFixed(1)}% match
                  </span>
                </div>
                <div style={styles.sourceMeta}>
                  <span style={styles.sourceBadge}>{source.cancer_type}</span>
                  <span style={styles.sourceBadge}>{source.section}</span>
                </div>
              </div>
            ))}
          </div>
        )}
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
  mainContent: {
    maxWidth: '1000px',
    margin: '0 auto',
  },
  controls: {
    background: 'white',
    borderRadius: '12px',
    padding: '20px',
    marginBottom: '20px',
    display: 'flex',
    justifyContent: 'flex-end',
  },
  clearButton: {
    padding: '10px 20px',
    fontSize: '16px',
    background: '#dc3545',
    color: 'white',
    border: 'none',
    borderRadius: '8px',
    cursor: 'pointer',
  },
  chatContainer: {
    background: 'white',
    borderRadius: '12px',
    padding: '20px',
    marginBottom: '20px',
    minHeight: '400px',
    maxHeight: '600px',
    overflowY: 'auto' as const,
  },
  welcomeMessage: {
    color: '#666',
    textAlign: 'center' as const,
    padding: '40px',
  },
  message: {
    marginBottom: '20px',
    padding: '15px',
    borderRadius: '8px',
  },
  userMessage: {
    background: '#e3f2fd',
    marginLeft: '60px',
  },
  aiMessage: {
    background: '#f5f5f5',
    marginRight: '60px',
  },
  messageLabel: {
    fontWeight: 'bold',
    marginBottom: '8px',
    color: '#333',
  },
  messageContent: {
    whiteSpace: 'pre-wrap' as const,
    lineHeight: '1.6',
    color: '#444',
  },
  inputContainer: {
    background: 'white',
    borderRadius: '12px',
    padding: '20px',
    display: 'flex',
    gap: '10px',
    marginBottom: '20px',
  },
  input: {
    flex: 1,
    padding: '15px',
    fontSize: '16px',
    border: '2px solid #ddd',
    borderRadius: '8px',
    outline: 'none',
  },
  sendButton: {
    padding: '15px 30px',
    fontSize: '16px',
    fontWeight: 'bold',
    color: 'white',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    border: 'none',
    borderRadius: '8px',
    cursor: 'pointer',
  },
  sendButtonDisabled: {
    opacity: 0.6,
    cursor: 'not-allowed',
  },
  error: {
    background: '#fee',
    borderRadius: '12px',
    padding: '15px',
    marginBottom: '20px',
    color: '#c33',
    border: '1px solid #fcc',
  },
  sourcesSection: {
    background: 'white',
    borderRadius: '12px',
    padding: '20px',
    marginBottom: '20px',
  },
  sourcesTitle: {
    fontSize: '1.3em',
    marginBottom: '15px',
    color: '#333',
  },
  sourceCard: {
    marginBottom: '15px',
    border: '1px solid #ddd',
    borderRadius: '8px',
    padding: '15px',
  },
  sourceHeader: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '10px',
  },
  sourceDocId: {
    fontWeight: 'bold',
    color: '#667eea',
    fontSize: '1.05em',
  },
  sourceScore: {
    background: '#667eea',
    color: 'white',
    padding: '3px 10px',
    borderRadius: '12px',
    fontSize: '0.85em',
  },
  sourceMeta: {
    display: 'flex',
    gap: '10px',
  },
  sourceBadge: {
    background: '#e3f2fd',
    color: '#1976d2',
    padding: '3px 10px',
    borderRadius: '12px',
    fontSize: '0.85em',
  },
};

