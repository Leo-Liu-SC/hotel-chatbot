/**
 * Chat Page Component
 * Main page for the hotel chatbot interface
 */

import React from 'react';
import ChatWindow from '../components/organisms/ChatWindow/ChatWindow';
import ChatInput from '../components/organisms/ChatInput/ChatInput';
import Button from '../components/atoms/Button/Button';
import useHotelQuery from '../hooks/useHotelQuery';

const ChatPage: React.FC = () => {
  const { messages, isLoading, error, sendQuery, clearMessages } = useHotelQuery();

  const handleSend = async (message: string) => {
    await sendQuery(message);
  };

  const pageStyle: React.CSSProperties = {
    display: 'flex',
    flexDirection: 'column',
    height: '100vh',
    backgroundColor: '#f8f9fa',
  };

  const headerStyle: React.CSSProperties = {
    padding: '16px 24px',
    backgroundColor: '#007bff',
    color: '#ffffff',
    boxShadow: '0 2px 4px rgba(0, 0, 0, 0.1)',
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  };

  const titleStyle: React.CSSProperties = {
    margin: 0,
    fontSize: '20px',
    fontWeight: 600,
  };

  const subtitleStyle: React.CSSProperties = {
    margin: 0,
    fontSize: '13px',
    opacity: 0.9,
    marginTop: '2px',
  };

  const contentStyle: React.CSSProperties = {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    padding: '20px',
    gap: '16px',
    maxWidth: '1200px',
    width: '100%',
    margin: '0 auto',
    boxSizing: 'border-box',
  };

  const errorBannerStyle: React.CSSProperties = {
    padding: '12px 16px',
    backgroundColor: '#f8d7da',
    color: '#721c24',
    borderRadius: '6px',
    fontSize: '14px',
    border: '1px solid #f5c6cb',
  };

  return (
    <div style={pageStyle}>
      {/* Header */}
      <header style={headerStyle}>
        <div>
          <h1 style={titleStyle}>Hotel Information Chatbot</h1>
          <p style={subtitleStyle}>
            Ask about hotels, compare options, or get recommendations
          </p>
        </div>
        {messages.length > 0 && (
          <Button onClick={clearMessages} variant="secondary">
            Clear Chat
          </Button>
        )}
      </header>

      {/* Main Content */}
      <div style={contentStyle}>
        {/* Error Banner */}
        {error && (
          <div style={errorBannerStyle}>
            <strong>Error:</strong> {error}
          </div>
        )}

        {/* Chat Window */}
        <ChatWindow messages={messages} isLoading={isLoading} />

        {/* Chat Input */}
        <ChatInput
          onSend={handleSend}
          disabled={isLoading}
          placeholder="Ask me about hotels... (e.g., 'Tell me about Hilton Tokyo')"
          maxLength={500}
        />
      </div>
    </div>
  );
};

export default ChatPage;
