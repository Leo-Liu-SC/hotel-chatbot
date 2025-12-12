/**
 * Source Badge Component
 * Displays data source with icon
 */

import React from 'react';

export interface SourceBadgeProps {
  source: string;
  className?: string;
}

const SourceBadge: React.FC<SourceBadgeProps> = ({ source, className = '' }) => {
  const isSkyscanner = source.toLowerCase().includes('skyscanner');
  const isGoogle = source.toLowerCase().includes('google');

  const badgeStyle: React.CSSProperties = {
    display: 'inline-flex',
    alignItems: 'center',
    gap: '4px',
    padding: '4px 10px',
    borderRadius: '12px',
    fontSize: '12px',
    fontWeight: 500,
    backgroundColor: isSkyscanner ? '#e3f2fd' : isGoogle ? '#fff3e0' : '#f1f3f5',
    color: isSkyscanner ? '#1976d2' : isGoogle ? '#f57c00' : '#495057',
  };

  const iconStyle: React.CSSProperties = {
    fontSize: '10px',
  };

  const getIcon = () => {
    if (isSkyscanner) return '✈';
    if (isGoogle) return '🔍';
    return '📄';
  };

  return (
    <span style={badgeStyle} className={className}>
      <span style={iconStyle}>{getIcon()}</span>
      <span>{source}</span>
    </span>
  );
};

export default SourceBadge;
