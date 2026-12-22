import { useEffect, useRef, useState } from 'react'
import { sendMessage } from './api'
import type { ChatMessage, ChatState, Flight, Ticket } from './types'

const WELCOME =
  'Welcome to Skyline Booking. I can find flights and book them for you. What is your full name?'

const formatInr = (amount: number) => `INR ${amount.toLocaleString('en-IN')}`

const formatMinutes = (minutes: number) =>
  `${Math.floor(minutes / 60)}h ${String(minutes % 60).padStart(2, '0')}m`

function FlightList({ flights }: { flights: Flight[] }) {
  return (
    <ol className="flight-list">
      {flights.map((flight, index) => (
        <li key={`${flight.flight_number}-${index}`} className="flight-card">
          <div className="flight-head">
            <span className="flight-index">{index + 1}</span>
            <strong>{flight.airline}</strong>
            <span className="flight-number">{flight.flight_number}</span>
          </div>
          <div className="flight-route">
            {flight.source} → {flight.destination}
          </div>
          <dl className="meta-grid">
            <div>
              <dt>Departs</dt>
              <dd>{flight.departure_time}</dd>
            </div>
            <div>
              <dt>Total travel</dt>
              <dd>{formatMinutes(flight.travel_minutes)}</dd>
            </div>
            <div>
              <dt>Stops</dt>
              <dd>{flight.stops === 0 ? 'Non-stop' : `1 via ${flight.via}`}</dd>
            </div>
            <div>
              <dt>Fare</dt>
              <dd>{formatInr(flight.fare_inr)}</dd>
            </div>
          </dl>
        </li>
      ))}
    </ol>
  )
}

function TicketCard({ ticket }: { ticket: Ticket }) {
  return (
    <div className="ticket">
      <div className="ticket-pnr">
        <span>PNR</span>
        <strong>{ticket.pnr}</strong>
      </div>
      <dl className="meta-grid ticket-details">
        <div>
          <dt>Passenger</dt>
          <dd>{ticket.name}</dd>
        </div>
        {ticket.passport && (
          <div>
            <dt>Passport</dt>
            <dd>{ticket.passport}</dd>
          </div>
        )}
        <div>
          <dt>Airline</dt>
          <dd>
            {ticket.airline} {ticket.flight_number}
          </dd>
        </div>
        <div>
          <dt>Route</dt>
          <dd>
            {ticket.source} → {ticket.destination}
          </dd>
        </div>
        <div>
          <dt>Date and time</dt>
          <dd>
            {ticket.travel_date}, {ticket.departure_time}
          </dd>
        </div>
        <div>
          <dt>Total travel time</dt>
          <dd>
            {ticket.total_travel_time} ({ticket.stops})
          </dd>
        </div>
        <div>
          <dt>Fare paid</dt>
          <dd>{formatInr(ticket.fare_inr)}</dd>
        </div>
      </dl>
    </div>
  )
}

export default function App() {
  const [state, setState] = useState<ChatState>({ step: 'name' })
  const [messages, setMessages] = useState<ChatMessage[]>([{ from: 'bot', text: WELCOME }])
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const logRef = useRef<HTMLElement>(null)

  useEffect(() => {
    logRef.current?.scrollTo({ top: logRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages, busy])

  async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const text = input.trim()
    if (!text || busy) return

    setMessages((previous) => [...previous, { from: 'user', text }])
    setInput('')
    setBusy(true)
    try {
      const result = await sendMessage(state, text)
      setState(result.state)
      if (result.model_error) {
        // The model failed: keep the user's text in the box so they can send it again.
        setInput(text)
      }
      setMessages((previous) => [
        ...previous,
        {
          from: 'bot',
          text: result.reply,
          flights: result.flights,
          qr: result.qr,
          ticket: result.ticket,
        },
      ])
    } catch (error) {
      // Network or server failure: restore the text so nothing the user typed is lost.
      setInput(text)
      const detail = error instanceof Error ? error.message : 'unknown error'
      setMessages((previous) => [
        ...previous,
        { from: 'bot', text: `Something went wrong: ${detail}. Your text is still in the box, so you can send it again.` },
      ])
    } finally {
      setBusy(false)
    }
  }

  const finished = state.step === 'done'

  return (
    <main className="page">
      <header className="masthead">
        <h1>Skyline Booking</h1>
        <p>Sample flights. No real payment is taken.</p>
      </header>

      <section className="chat" ref={logRef} aria-live="polite">
        {messages.map((message, index) => (
          <article key={index} className={`bubble ${message.from}`}>
            <p className="bubble-text">{message.text}</p>
            {message.flights && message.flights.length > 0 && <FlightList flights={message.flights} />}
            {message.qr && (
              <figure className="qr">
                <img src={message.qr} alt="Sample payment QR code" width={220} height={220} />
                <figcaption>Sample QR for testing only</figcaption>
              </figure>
            )}
            {message.ticket && <TicketCard ticket={message.ticket} />}
          </article>
        ))}
        {busy && <p className="typing">Checking...</p>}
      </section>

      <form className="composer" onSubmit={handleSubmit}>
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder={finished ? 'Booking complete. Refresh to start again.' : 'Type your reply'}
          disabled={busy || finished}
          aria-label="Your reply"
          autoFocus
        />
        <button type="submit" disabled={busy || finished || !input.trim()}>
          Send
        </button>
      </form>
    </main>
  )
}
