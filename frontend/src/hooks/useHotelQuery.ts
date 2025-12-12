/**
 * useHotelQuery Hook
 * Manages chat state and API interactions
 */

import { useState, useCallback } from 'react';
import { sendMessage } from '../services/chatApi';
import type { Message } from '../types/api';

interface UseHotelQueryResult {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  sessionId: string | null;
  sendQuery: (message: string) => Promise<void>;
  clearMessages: () => void;
}

export function useHotelQuery(): UseHotelQueryResult {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);

  const sendQuery = useCallback(
    async (message: string) => {
      if (!message.trim()) {
        return;
      }

      // Add user message immediately
      const userMessage: Message = {
        role: 'user',
        content: message,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);
      setError(null);

      try {
        // eslint-disable-next-line no-console
        console.log('[useHotelQuery] Sending message:', message);
        // eslint-disable-next-line no-console
        console.log('[useHotelQuery] Current session ID:', sessionId);

        const response = await sendMessage({
          message: message.trim(),
          session_id: sessionId || undefined,
        });

        // eslint-disable-next-line no-console
        console.log('[useHotelQuery] Received response:', response);

        // Store session ID for subsequent requests
        if (response.session_id) {
          setSessionId(response.session_id);
        }

        // Add assistant message
        const assistantMessage: Message = {
          role: 'assistant',
          content: response.response,
          timestamp: new Date(),
          hotels: response.hotels,
          sources: response.sources,
        };

        setMessages((prev) => [...prev, assistantMessage]);
      } catch (err: unknown) {
        console.error('[useHotelQuery] Error:', err);

        // Extract error message
        let errorMessage = 'Failed to send message. Please try again.';

        if (err && typeof err === 'object' && 'response' in err) {
          const axiosError = err as { response?: { data?: { error?: string; message?: string } }; message?: string };
          errorMessage =
            axiosError.response?.data?.error ||
            axiosError.response?.data?.message ||
            axiosError.message ||
            errorMessage;
        } else if (err instanceof Error) {
          errorMessage = err.message;
        }

        setError(errorMessage);

        // Add error message to chat
        const errorMsg: Message = {
          role: 'assistant',
          content: `Error: ${errorMessage}`,
          timestamp: new Date(),
        };

        setMessages((prev) => [...prev, errorMsg]);
      } finally {
        setIsLoading(false);
      }
    },
    [sessionId]
  );

  const clearMessages = useCallback(() => {
    setMessages([]);
    setSessionId(null);
    setError(null);
  }, []);

  return {
    messages,
    isLoading,
    error,
    sessionId,
    sendQuery,
    clearMessages,
  };
}

export default useHotelQuery;
