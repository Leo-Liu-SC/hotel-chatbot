/**
 * Input Component
 * Text input with character limit display
 */

import React from 'react';

export interface InputProps {
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  maxLength?: number;
  disabled?: boolean;
  showCharCount?: boolean;
  onKeyDown?: (event: React.KeyboardEvent<HTMLInputElement>) => void;
  className?: string;
}

const Input: React.FC<InputProps> = ({
  value,
  onChange,
  placeholder = '',
  maxLength = 500,
  disabled = false,
  showCharCount = false,
  onKeyDown,
  className = '',
}) => {
  const containerStyle: React.CSSProperties = {
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
    width: '100%',
  };

  const inputStyle: React.CSSProperties = {
    padding: '10px 12px',
    border: '1px solid #dee2e6',
    borderRadius: '6px',
    fontSize: '14px',
    outline: 'none',
    transition: 'border-color 0.2s',
    width: '100%',
    boxSizing: 'border-box',
  };

  const charCountStyle: React.CSSProperties = {
    fontSize: '12px',
    color: value.length > maxLength * 0.9 ? '#dc3545' : '#6c757d',
    textAlign: 'right',
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = e.target.value;
    if (newValue.length <= maxLength) {
      onChange(newValue);
    }
  };

  return (
    <div style={containerStyle} className={className}>
      <input
        type="text"
        value={value}
        onChange={handleChange}
        onKeyDown={onKeyDown}
        placeholder={placeholder}
        disabled={disabled}
        style={inputStyle}
        maxLength={maxLength}
      />
      {showCharCount && (
        <div style={charCountStyle}>
          {value.length} / {maxLength}
        </div>
      )}
    </div>
  );
};

export default Input;
