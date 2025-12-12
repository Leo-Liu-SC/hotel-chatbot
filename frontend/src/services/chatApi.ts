/**
 * Chat API Service
 * Handles all chat-related API calls
 */

import apiClient from './api';
import type { ChatMessageRequest, ChatMessageResponse } from '../types/api';

/**
 * Send a message to the chatbot
 * @param request Message and optional session ID
 * @returns Response from the chatbot with hotels and sources
 */
export async function sendMessage(
  request: ChatMessageRequest
): Promise<ChatMessageResponse> {
  const response = await apiClient.post<ChatMessageResponse>(
    '/api/chat/message',
    request
  );
  return response.data;
}

/**
 * Health check endpoint
 * @returns Server status
 */
export async function healthCheck(): Promise<{ status: string }> {
  const response = await apiClient.get('/health');
  return response.data;
}
