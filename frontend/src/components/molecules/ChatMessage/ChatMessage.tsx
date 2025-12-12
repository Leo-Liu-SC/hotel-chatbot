/**
 * Chat Message Component
 * Displays a single message in the chat (user or assistant)
 */

import React from 'react';
import HotelComparison, { HotelComparisonData } from '../../organisms/HotelComparison/HotelComparison';

export interface ChatMessageProps {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  hotels?: string[];
  sources?: string[];
}

const ChatMessage: React.FC<ChatMessageProps> = ({
  role,
  content,
  timestamp,
  hotels,
  sources,
}) => {
  const isUser = role === 'user';

  // Detect error messages based on content patterns
  const isError = !isUser && (
    content.toLowerCase().includes("couldn't find") ||
    content.toLowerCase().includes("not found") ||
    content.toLowerCase().includes("not available") ||
    content.toLowerCase().includes("unable to") ||
    content.toLowerCase().includes("try again") ||
    content.toLowerCase().includes("error") ||
    content.toLowerCase().includes("failed to")
  );

  const containerStyle: React.CSSProperties = {
    display: 'flex',
    justifyContent: isUser ? 'flex-end' : 'flex-start',
    marginBottom: '16px',
    animation: 'fadeIn 0.3s ease-in',
  };

  const messageStyle: React.CSSProperties = {
    maxWidth: '70%',
    padding: '12px 16px',
    borderRadius: '12px',
    backgroundColor: isUser ? '#007bff' : isError ? '#fff3cd' : '#f8f9fa',
    color: isUser ? '#ffffff' : isError ? '#856404' : '#212529',
    boxShadow: isError ? '0 2px 4px rgba(255, 193, 7, 0.3)' : '0 1px 2px rgba(0, 0, 0, 0.1)',
    border: isError ? '1px solid #ffc107' : 'none',
  };

  const contentStyle: React.CSSProperties = {
    fontSize: '14px',
    lineHeight: '1.5',
    whiteSpace: 'pre-wrap',
    wordBreak: 'break-word',
  };

  const metaStyle: React.CSSProperties = {
    fontSize: '11px',
    marginTop: '8px',
    opacity: 0.7,
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
  };

  const hotelListStyle: React.CSSProperties = {
    marginTop: '8px',
    paddingTop: '8px',
    borderTop: '1px solid rgba(0, 0, 0, 0.1)',
  };

  const hotelItemStyle: React.CSSProperties = {
    fontSize: '12px',
    padding: '4px 8px',
    backgroundColor: 'rgba(0, 123, 255, 0.1)',
    borderRadius: '4px',
    marginTop: '4px',
    display: 'inline-block',
    marginRight: '4px',
  };

  const formatTime = (date: Date) => {
    return date.toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  // Parse markdown table into structured data
  const parseComparisonTable = (text: string): { hotels: HotelComparisonData[], textBefore: string, textAfter: string } | null => {
    // Check if content contains "## Hotel Comparison" and a markdown table
    const comparisonHeaderMatch = text.match(/## Hotel Comparison/i);
    if (!comparisonHeaderMatch) return null;

    // Extract the table portion
    const tableRegex = /\|[\s\S]*?\n\|[-|\s]+\|\n([\s\S]*?)(?:\n\n|$)/;
    const tableMatch = text.match(tableRegex);
    if (!tableMatch) return null;

    const tablePart = tableMatch[0];
    const beforeTable = text.substring(0, text.indexOf(tablePart));
    const afterTable = text.substring(text.indexOf(tablePart) + tablePart.length);

    // Parse table rows
    const lines = tablePart.trim().split('\n');
    if (lines.length < 3) return null; // Need header, separator, and at least one data row

    // Parse header row to get hotel names
    const headerRow = lines[0].split('|').map(cell => cell.trim()).filter(cell => cell);
    if (headerRow.length < 2 || headerRow[0].toLowerCase() !== 'feature') return null;

    const hotelNames = headerRow.slice(1); // Skip "Feature" column
    const hotels: HotelComparisonData[] = hotelNames.map(name => ({
      name,
      source: 'Unknown',
    }));

    // Parse data rows
    for (let i = 2; i < lines.length; i++) {
      const cells = lines[i].split('|').map(cell => cell.trim()).filter(cell => cell);
      if (cells.length < 2) continue;

      const feature = cells[0].replace(/\*\*/g, '').toLowerCase();
      const values = cells.slice(1);

      values.forEach((value, index) => {
        if (index >= hotels.length) return;

        switch (feature) {
          case 'rating':
            const ratingMatch = value.match(/(\d+\.\d+)\/5\.0/);
            if (ratingMatch && value !== 'N/A') {
              hotels[index].rating = parseFloat(ratingMatch[1]);
            }
            break;
          case 'location':
            if (value !== 'N/A') {
              hotels[index].location = value;
            }
            break;
          case 'amenities':
            if (value !== 'N/A') {
              // Parse amenities (e.g., "Pool, Gym, WiFi" or "Pool, Gym, +2 more")
              const amenitiesParts = value.split(',').map(a => a.trim());
              hotels[index].amenities = amenitiesParts;
            }
            break;
          case 'price range':
            if (value !== 'N/A') {
              hotels[index].priceRange = value;
            }
            break;
          case 'reviews':
            if (value !== 'N/A') {
              const reviewMatch = value.match(/([\d,]+)\s+reviews/);
              if (reviewMatch) {
                hotels[index].reviewCount = parseInt(reviewMatch[1].replace(/,/g, ''), 10);
              }
            }
            break;
          case 'source':
            hotels[index].source = value;
            break;
        }
      });
    }

    return { hotels, textBefore: beforeTable.trim(), textAfter: afterTable.trim() };
  };

  // Simple markdown-like formatting for assistant messages
  const formatContent = (text: string) => {
    if (isUser) return text;

    // Convert **bold** to <strong>
    let formatted = text.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    // Convert *italic* to <em>
    formatted = formatted.replace(/\*(.*?)\*/g, '<em>$1</em>');
    // Convert line breaks
    formatted = formatted.replace(/\n/g, '<br/>');

    return formatted;
  };

  // Check if content contains a comparison table
  const comparisonData = !isUser ? parseComparisonTable(content) : null;

  return (
    <div style={containerStyle}>
      <div style={messageStyle}>
        {isError && (
          <div style={{ marginBottom: '8px', fontSize: '14px', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ fontSize: '16px' }}>⚠️</span>
            <span>Notice</span>
          </div>
        )}
        {comparisonData ? (
          // Render comparison view
          <>
            {comparisonData.textBefore && (
              <div
                style={contentStyle}
                dangerouslySetInnerHTML={{ __html: formatContent(comparisonData.textBefore) }}
              />
            )}
            <HotelComparison hotels={comparisonData.hotels} />
            {comparisonData.textAfter && (
              <div
                style={contentStyle}
                dangerouslySetInnerHTML={{ __html: formatContent(comparisonData.textAfter) }}
              />
            )}
          </>
        ) : (
          // Render regular message
          <div
            style={contentStyle}
            dangerouslySetInnerHTML={{ __html: formatContent(content) }}
          />
        )}

        {!isUser && hotels && hotels.length > 0 && !comparisonData && (
          <div style={hotelListStyle}>
            <div style={{ fontSize: '12px', fontWeight: 500, marginBottom: '4px' }}>
              Hotels mentioned:
            </div>
            {hotels.map((hotel, index) => (
              <span key={index} style={hotelItemStyle}>
                {hotel}
              </span>
            ))}
          </div>
        )}

        {!isUser && sources && sources.length > 0 && (
          <div style={metaStyle}>
            <span>Sources: {sources.join(', ')}</span>
          </div>
        )}

        <div style={metaStyle}>
          <span>{formatTime(timestamp)}</span>
        </div>
      </div>

      <style>
        {`
          @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
          }
        `}
      </style>
    </div>
  );
};

export default ChatMessage;
