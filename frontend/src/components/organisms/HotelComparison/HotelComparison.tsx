/**
 * Hotel Comparison Component
 * Displays a responsive comparison table for 2-3 hotels
 * User Story 2: Hotel Comparison
 */

import React from 'react';

export interface HotelComparisonData {
  name: string;
  rating?: number;
  location?: string;
  amenities?: string[];
  priceRange?: string;
  reviewCount?: number;
  source: string;
}

export interface HotelComparisonProps {
  hotels: HotelComparisonData[];
}

const HotelComparison: React.FC<HotelComparisonProps> = ({ hotels }) => {
  if (!hotels || hotels.length === 0) {
    return null;
  }

  // Container styles
  const containerStyle: React.CSSProperties = {
    width: '100%',
    overflowX: 'auto',
    marginTop: '16px',
    marginBottom: '16px',
  };

  const tableStyle: React.CSSProperties = {
    width: '100%',
    borderCollapse: 'collapse',
    backgroundColor: '#ffffff',
    boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)',
    borderRadius: '8px',
    overflow: 'hidden',
    minWidth: '500px',
  };

  const thStyle: React.CSSProperties = {
    padding: '12px 16px',
    textAlign: 'left',
    backgroundColor: '#f8f9fa',
    fontWeight: 600,
    fontSize: '13px',
    borderBottom: '2px solid #dee2e6',
    color: '#495057',
  };

  const tdStyle: React.CSSProperties = {
    padding: '12px 16px',
    borderBottom: '1px solid #dee2e6',
    fontSize: '13px',
    color: '#212529',
  };

  const featureLabelStyle: React.CSSProperties = {
    fontWeight: 600,
    color: '#495057',
  };

  const ratingStyle = (rating?: number): React.CSSProperties => ({
    display: 'inline-flex',
    alignItems: 'center',
    gap: '4px',
    color: rating && rating >= 4.0 ? '#28a745' : rating && rating >= 3.0 ? '#ffc107' : '#6c757d',
    fontWeight: 500,
  });

  const amenityListStyle: React.CSSProperties = {
    display: 'flex',
    flexWrap: 'wrap',
    gap: '4px',
  };

  const amenityBadgeStyle: React.CSSProperties = {
    padding: '2px 8px',
    backgroundColor: '#e9ecef',
    borderRadius: '4px',
    fontSize: '11px',
    color: '#495057',
  };

  const sourceStyle: React.CSSProperties = {
    fontSize: '11px',
    color: '#6c757d',
    fontStyle: 'italic',
  };

  const renderRating = (rating?: number) => {
    if (!rating) {
      return <span style={{ color: '#6c757d' }}>N/A</span>;
    }
    return (
      <span style={ratingStyle(rating)}>
        ⭐ {rating.toFixed(1)}/5.0
      </span>
    );
  };

  const renderLocation = (location?: string) => {
    if (!location) {
      return <span style={{ color: '#6c757d' }}>N/A</span>;
    }
    return <span>{location}</span>;
  };

  const renderAmenities = (amenities?: string[]) => {
    if (!amenities || amenities.length === 0) {
      return <span style={{ color: '#6c757d' }}>N/A</span>;
    }

    // Show first 3 amenities as badges
    const displayAmenities = amenities.slice(0, 3);
    const remaining = amenities.length - 3;

    return (
      <div style={amenityListStyle}>
        {displayAmenities.map((amenity, index) => (
          <span key={index} style={amenityBadgeStyle}>
            {amenity}
          </span>
        ))}
        {remaining > 0 && (
          <span style={amenityBadgeStyle}>+{remaining} more</span>
        )}
      </div>
    );
  };

  const renderPriceRange = (priceRange?: string) => {
    if (!priceRange) {
      return <span style={{ color: '#6c757d' }}>N/A</span>;
    }
    return <span>{priceRange}</span>;
  };

  const renderReviewCount = (reviewCount?: number) => {
    if (!reviewCount) {
      return <span style={{ color: '#6c757d' }}>N/A</span>;
    }
    return <span>{reviewCount.toLocaleString()} reviews</span>;
  };

  return (
    <div style={containerStyle}>
      <table style={tableStyle}>
        <thead>
          <tr>
            <th style={thStyle}>Feature</th>
            {hotels.map((hotel, index) => (
              <th key={index} style={thStyle}>
                {hotel.name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {/* Rating Row */}
          <tr>
            <td style={{ ...tdStyle, ...featureLabelStyle }}>Rating</td>
            {hotels.map((hotel, index) => (
              <td key={index} style={tdStyle}>
                {renderRating(hotel.rating)}
              </td>
            ))}
          </tr>

          {/* Location Row */}
          <tr>
            <td style={{ ...tdStyle, ...featureLabelStyle }}>Location</td>
            {hotels.map((hotel, index) => (
              <td key={index} style={tdStyle}>
                {renderLocation(hotel.location)}
              </td>
            ))}
          </tr>

          {/* Amenities Row */}
          <tr>
            <td style={{ ...tdStyle, ...featureLabelStyle }}>Amenities</td>
            {hotels.map((hotel, index) => (
              <td key={index} style={tdStyle}>
                {renderAmenities(hotel.amenities)}
              </td>
            ))}
          </tr>

          {/* Price Range Row */}
          <tr>
            <td style={{ ...tdStyle, ...featureLabelStyle }}>Price Range</td>
            {hotels.map((hotel, index) => (
              <td key={index} style={tdStyle}>
                {renderPriceRange(hotel.priceRange)}
              </td>
            ))}
          </tr>

          {/* Review Count Row */}
          <tr>
            <td style={{ ...tdStyle, ...featureLabelStyle }}>Reviews</td>
            {hotels.map((hotel, index) => (
              <td key={index} style={tdStyle}>
                {renderReviewCount(hotel.reviewCount)}
              </td>
            ))}
          </tr>

          {/* Source Row */}
          <tr>
            <td style={{ ...tdStyle, ...featureLabelStyle }}>Source</td>
            {hotels.map((hotel, index) => (
              <td key={index} style={tdStyle}>
                <span style={sourceStyle}>{hotel.source}</span>
              </td>
            ))}
          </tr>
        </tbody>
      </table>
    </div>
  );
};

export default HotelComparison;
