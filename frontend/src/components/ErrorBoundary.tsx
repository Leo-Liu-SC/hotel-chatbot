/**
 * Error Boundary Component
 * Catches React errors and displays a friendly fallback UI
 * User Story 4: Handle Information Unavailability
 */

import React, { Component, ReactNode } from 'react';

interface ErrorBoundaryProps {
  children: ReactNode;
}

interface ErrorBoundaryState {
  hasError: boolean;
  error: Error | null;
  errorInfo: React.ErrorInfo | null;
}

class ErrorBoundary extends Component<ErrorBoundaryProps, ErrorBoundaryState> {
  constructor(props: ErrorBoundaryProps) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null,
    };
  }

  static getDerivedStateFromError(_error: Error): Partial<ErrorBoundaryState> {
    // Update state so the next render will show the fallback UI
    return { hasError: true };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo): void {
    // Log error details for debugging
    console.error('ErrorBoundary caught an error:', error, errorInfo);
    this.setState({
      error,
      errorInfo,
    });
  }

  handleRefresh = (): void => {
    // Reset error state and reload
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null,
    });
    window.location.reload();
  };

  handleReset = (): void => {
    // Just reset the error state without reloading
    this.setState({
      hasError: false,
      error: null,
      errorInfo: null,
    });
  };

  render(): ReactNode {
    if (this.state.hasError) {
      const containerStyle: React.CSSProperties = {
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '400px',
        padding: '40px 20px',
        backgroundColor: '#fff3cd',
        border: '1px solid #ffc107',
        borderRadius: '8px',
        margin: '20px',
      };

      const iconStyle: React.CSSProperties = {
        fontSize: '64px',
        marginBottom: '16px',
      };

      const titleStyle: React.CSSProperties = {
        fontSize: '24px',
        fontWeight: 600,
        color: '#856404',
        marginBottom: '12px',
      };

      const messageStyle: React.CSSProperties = {
        fontSize: '16px',
        color: '#856404',
        marginBottom: '24px',
        textAlign: 'center',
        maxWidth: '600px',
      };

      const buttonContainerStyle: React.CSSProperties = {
        display: 'flex',
        gap: '12px',
      };

      const buttonStyle: React.CSSProperties = {
        padding: '12px 24px',
        fontSize: '14px',
        fontWeight: 500,
        color: '#ffffff',
        backgroundColor: '#007bff',
        border: 'none',
        borderRadius: '6px',
        cursor: 'pointer',
        transition: 'background-color 0.2s',
      };

      const secondaryButtonStyle: React.CSSProperties = {
        ...buttonStyle,
        backgroundColor: '#6c757d',
      };

      const detailsStyle: React.CSSProperties = {
        marginTop: '24px',
        padding: '16px',
        backgroundColor: 'rgba(255, 255, 255, 0.5)',
        borderRadius: '4px',
        fontSize: '12px',
        color: '#6c757d',
        maxWidth: '600px',
        textAlign: 'left',
        fontFamily: 'monospace',
        whiteSpace: 'pre-wrap',
        wordBreak: 'break-word',
      };

      return (
        <div style={containerStyle}>
          <div style={iconStyle}>⚠️</div>
          <h1 style={titleStyle}>Oops! Something went wrong</h1>
          <p style={messageStyle}>
            We encountered an unexpected error. Please try refreshing the page or starting a new conversation.
          </p>
          <div style={buttonContainerStyle}>
            <button
              style={buttonStyle}
              onClick={this.handleRefresh}
              onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#0056b3')}
              onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = '#007bff')}
            >
              Refresh Page
            </button>
            <button
              style={secondaryButtonStyle}
              onClick={this.handleReset}
              onMouseEnter={(e) => (e.currentTarget.style.backgroundColor = '#545b62')}
              onMouseLeave={(e) => (e.currentTarget.style.backgroundColor = '#6c757d')}
            >
              Try Again
            </button>
          </div>
          {import.meta.env.MODE === 'development' && this.state.error && (
            <details style={detailsStyle}>
              <summary style={{ cursor: 'pointer', fontWeight: 600, marginBottom: '8px' }}>
                Error Details (Development Only)
              </summary>
              <div>
                <strong>Error:</strong> {this.state.error.toString()}
              </div>
              {this.state.errorInfo && (
                <div style={{ marginTop: '8px' }}>
                  <strong>Component Stack:</strong>
                  {this.state.errorInfo.componentStack}
                </div>
              )}
            </details>
          )}
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
