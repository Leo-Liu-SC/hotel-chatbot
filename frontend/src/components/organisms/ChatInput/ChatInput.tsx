/**
 * Chat Input Component
 * Text input with send button and character limit
 */

import React, { useState } from 'react';
import Input from '../../atoms/Input/Input';
import Button from '../../atoms/Button/Button';

export interface ChatInputProps {
  onSend: (message: string) => void;
  disabled?: boolean;
  placeholder?: string;
  maxLength?: number;
  className?: string;
}

const ChatInput: React.FC<ChatInputProps> = ({
  onSend,
  disabled = false,
  placeholder = 'Type your message...',
  maxLength = 500,
  className = '',
}) => {
  const [message, setMessage] = useState('');

  const handleSend = () => {
    const trimmed = message.trim();
    if (trimmed && !disabled) {
      onSend(trimmed);
      setMessage('');
    }
  };

  const handleKeyDown = (event: React.KeyboardEvent<HTMLInputElement>) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      handleSend();
    }
  };

  const containerStyle: React.CSSProperties = {
    display: 'flex',
    gap: '12px',
    padding: '16px',
    backgroundColor: '#ffffff',
    borderRadius: '8px',
    border: '1px solid #dee2e6',
    alignItems: 'flex-start',
  };

  const inputWrapperStyle: React.CSSProperties = {
    flex: 1,
  };

  return (
    <div style={containerStyle} className={className}>
      <div style={inputWrapperStyle}>
        <Input
          value={message}
          onChange={setMessage}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          maxLength={maxLength}
          disabled={disabled}
          showCharCount={true}
        />
      </div>
      <Button
        onClick={handleSend}
        disabled={disabled || !message.trim()}
        variant="primary"
      >
        Send
      </Button>
    </div>
  );
};

export default ChatInput;
