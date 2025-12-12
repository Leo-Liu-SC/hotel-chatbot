/**
 * API Type Definitions
 * Matching OpenAPI schema from backend
 */

export interface ChatMessageRequest {
  message: string;
  session_id?: string;
}

export interface ChatMessageResponse {
  response: string;
  session_id: string;
  hotels: string[];
  sources: string[];
}

export interface ApiError {
  error: string;
  error_code?: string;
  details?: string;
  retry_after?: number;
}

export interface Message {
  role: 'user' | 'assistant';
  content: string;
  timestamp: Date;
  hotels?: string[];
  sources?: string[];
}
