/**
 * Chat Window Component
 * Displays message history with auto-scroll
 */

import React, { useEffect, useRef } from 'react';
import ChatMessage from '../../molecules/ChatMessage/ChatMessage';
import LoadingSpinner from '../../atoms/LoadingSpinner/LoadingSpinner';
import type { Message } from '../../../types/api';

export interface ChatWindowProps {
  messages: Message[];
  isLoading?: boolean;
  className?: string;
}

const ChatWindow: React.FC<ChatWindowProps> = ({
  messages,
  isLoading = false,
  className = '',
}) => {
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  const containerStyle: React.CSSProperties = {
    flex: 1,
    overflowY: 'auto',
    padding: '20px',
    backgroundColor: '#ffffff',
    borderRadius: '8px',
    border: '1px solid #dee2e6',
    display: 'flex',
    flexDirection: 'column',
  };

  const emptyStateStyle: React.CSSProperties = {
    flex: 1,
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'center',
    alignItems: 'center',
    color: '#6c757d',
    textAlign: 'center',
    padding: '40px 20px',
  };

  const emptyIconStyle: React.CSSProperties = {
    fontSize: '48px',
    marginBottom: '16px',
  };

  const emptyTitleStyle: React.CSSProperties = {
    fontSize: '20px',
    fontWeight: 600,
    marginBottom: '8px',
    color: '#495057',
  };

  const emptyDescStyle: React.CSSProperties = {
    fontSize: '14px',
    maxWidth: '400px',
  };

  return (
    <div style={containerStyle} className={className}>
      {messages.length === 0 ? (
        <div style={emptyStateStyle}>
          <div style={emptyIconStyle}>💬</div>
          <div style={emptyTitleStyle}>Start a conversation</div>
          <div style={emptyDescStyle}>
            Ask about hotels, compare options, or get information about amenities and
            locations.
          </div>
        </div>
      ) : (
        <>
          {messages.map((message, index) => (
            <ChatMessage
              key={index}
              role={message.role}
              content={message.content}
              timestamp={message.timestamp}
              hotels={message.hotels}
              sources={message.sources}
            />
          ))}
        </>
      )}

      {isLoading && (
        <div style={{ display: 'flex', justifyContent: 'flex-start' }}>
          <div
            style={{
              backgroundColor: '#f8f9fa',
              borderRadius: '12px',
              padding: '8px 16px',
            }}
          >
            <LoadingSpinner size="small" />
          </div>
        </div>
      )}

      <div ref={messagesEndRef} />
    </div>
  );
};

export default ChatWindow;
