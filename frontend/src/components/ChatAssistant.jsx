import { useState } from 'react';

export default function ChatAssistant({ messages, onSend, isLoading }) {
  const [message, setMessage] = useState('');

  function handleSubmit(event) {
    event.preventDefault();
    if (!message.trim()) {
      return;
    }
    onSend(message.trim());
    setMessage('');
  }

  return (
    <section className="panel chat-panel">
      <div className="panel-header">
        <div>
          <h2 className="assistant-title">AI Assistant</h2>
          <p className="assistant-subtitle">Log Interaction details here via chat</p>
        </div>
      </div>

      <div className="chat-hint">
        Log interaction details here (e.g., "Met Dr. Smith, discussed Product-X efficacy, positive sentiment, shared brochure") or ask for help.
      </div>

      <div className="chat-stream">
        {messages.map((entry, index) => (
          <article
            key={`${entry.role}-${index}`}
            className={`message-bubble ${entry.role} ${
              entry.role === 'assistant' && entry.toolUsed === 'LogInteractionTool' ? 'success' : ''
            }`}
          >
            <p>
              {entry.role === 'assistant' && entry.toolUsed === 'LogInteractionTool' ? 'Interaction logged successfully. ' : ''}
              {entry.content}
            </p>
          </article>
        ))}
        {isLoading ? <div className="message-bubble assistant loading">Working on it...</div> : null}
      </div>

      <form className="chat-compose" onSubmit={handleSubmit}>
        <textarea
          rows="2"
          value={message}
          onChange={(event) => setMessage(event.target.value)}
          placeholder="Describe Interaction..."
        />
        <button className="primary-button ai-log-button" type="submit" disabled={isLoading}>
          AI Log
        </button>
      </form>
    </section>
  );
}
