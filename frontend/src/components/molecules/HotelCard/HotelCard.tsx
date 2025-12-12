/**
 * Hotel Card Component
 * Displays hotel information with source badge
 */

import React from 'react';
import SourceBadge from '../SourceBadge/SourceBadge';

export interface HotelCardProps {
  name: string;
  source: string;
  description?: string;
  rating?: number;
  location?: string;
  priceRange?: string;
  amenities?: string[];
}

const HotelCard: React.FC<HotelCardProps> = ({
  name,
  source,
  description,
  rating,
  location,
  priceRange,
  amenities
}) => {
  const cardStyle: React.CSSProperties = {
    padding: '16px',
    backgroundColor: '#ffffff',
    border: '1px solid #dee2e6',
    borderRadius: '8px',
    marginBottom: '12px',
    boxShadow: '0 2px 4px rgba(0, 0, 0, 0.05)',
    transition: 'box-shadow 0.2s',
  };

  const headerStyle: React.CSSProperties = {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: '8px',
  };

  const nameStyle: React.CSSProperties = {
    fontSize: '16px',
    fontWeight: 600,
    color: '#212529',
    margin: 0,
  };

  const descriptionStyle: React.CSSProperties = {
    fontSize: '14px',
    color: '#6c757d',
    lineHeight: '1.5',
    marginTop: '8px',
  };

  const fieldStyle: React.CSSProperties = {
    fontSize: '13px',
    marginTop: '6px',
    color: '#495057',
  };

  const naStyle: React.CSSProperties = {
    color: '#adb5bd',
    fontStyle: 'italic',
    cursor: 'help',
  };

  const renderField = (label: string, value: string | number | undefined) => {
    if (value === undefined || value === null) {
      return (
        <div style={fieldStyle}>
          <strong>{label}:</strong>{' '}
          <span style={naStyle} title="Information not available from source">
            N/A
          </span>
        </div>
      );
    }
    return (
      <div style={fieldStyle}>
        <strong>{label}:</strong> {value}
      </div>
    );
  };

  return (
    <div style={cardStyle}>
      <div style={headerStyle}>
        <h3 style={nameStyle}>{name}</h3>
        <SourceBadge source={source} />
      </div>
      {description && <div style={descriptionStyle}>{description}</div>}
      {rating !== undefined && renderField('Rating', `${rating}/5.0`)}
      {location !== undefined && renderField('Location', location)}
      {priceRange !== undefined && renderField('Price Range', priceRange)}
      {amenities !== undefined && renderField('Amenities', amenities.join(', '))}
      {(rating === undefined || location === undefined || priceRange === undefined) && (
        <div style={{ fontSize: '11px', color: '#868e96', marginTop: '8px', fontStyle: 'italic' }}>
          Some information may be unavailable from the current source
        </div>
      )}
    </div>
  );
};

export default HotelCard;
