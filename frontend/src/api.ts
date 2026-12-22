import type { ChatResponse, ChatState } from './types'

// Sends the conversation state and the user's message to the backend.
export async function sendMessage(state: ChatState, message: string): Promise<ChatResponse> {
  const response = await fetch('/api/chat', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ state, message }),
  })
  if (!response.ok) {
    throw new Error(`Server returned ${response.status}`)
  }
  return (await response.json()) as ChatResponse
}
