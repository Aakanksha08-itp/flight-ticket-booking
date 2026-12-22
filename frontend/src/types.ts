// Shapes returned by POST /api/chat.
export type ChatState = Record<string, unknown>

export interface Flight {
  airline: string
  flight_number: string
  source: string
  destination: string
  departure_time: string
  stops: number
  via: string | null
  travel_minutes: number
  fare_inr: number
}

export interface Ticket {
  pnr: string
  name: string
  passport: string | null
  airline: string
  flight_number: string
  source: string
  destination: string
  travel_date: string
  departure_time: string
  total_travel_time: string
  stops: string
  fare_inr: number
}

export interface ChatResponse {
  state: ChatState
  reply: string
  flights?: Flight[] | null
  qr?: string | null
  ticket?: Ticket | null
  model_error?: boolean
}

export interface ChatMessage {
  from: 'bot' | 'user'
  text: string
  flights?: Flight[] | null
  qr?: string | null
  ticket?: Ticket | null
}
