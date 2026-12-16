
import { useState } from 'react'
import { sendAiMessage } from '../services/api'
import type { DiscoveredRestaurant } from '../types/restaurant'

interface Message {
  role: 'user' | 'assistant'
  text: string
}

interface AIChatProps {
  location: {
    latitude: number
    longitude: number
  } | null
  onUseLocation: () => void
}

function AIChat({ location, onUseLocation }: AIChatProps) {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      text: 'Hi! I am your RestroFind AI assistant. Ask me to find restaurants near you.',
    },
  ])
  const [results, setResults] = useState<DiscoveredRestaurant[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()

    const userMessage = message.trim()

    if (!userMessage || loading) return

    setMessages((prev) => [
      ...prev,
      { role: 'user', text: userMessage },
    ])
    setMessage('')
    setError('')
    setResults([])
    setLoading(true)

    try {
      const response = await sendAiMessage(
        userMessage,
        location?.latitude,
        location?.longitude
      )

      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: response.reply },
      ])

      setResults(response.restaurants)
    } catch (err) {
      console.error('AI chat error:', err)
      setError('Unable to contact the AI assistant. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <section
      id="ai-assistant"
      className="mx-auto max-w-5xl px-4 py-14 sm:px-6"
    >
      <div className="mb-7 text-center">
        <p className="text-sm font-semibold uppercase tracking-wider text-orange-600">
          Powered by Gemini
        </p>
        <h2 className="mt-2 text-3xl font-bold text-gray-900">
          Your AI Food Assistant
        </h2>
        <p className="mt-3 text-gray-500">
          Find nearby restaurants using natural language.
        </p>
      </div>

      <div className="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-gray-100 bg-orange-50 px-5 py-4">
          <div>
            <h3 className="font-bold text-gray-900">RestroFind AI</h3>
            <p className="text-xs text-gray-500">
              Ask me about nearby restaurants
            </p>
          </div>
          <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-semibold text-green-700">
            AI Assistant
          </span>
        </div>

        <div className="max-h-96 space-y-4 overflow-y-auto p-5">
          {messages.map((item, index) => (
            <div
              key={index}
              className={`flex ${
                item.role === 'user' ? 'justify-end' : 'justify-start'
              }`}
            >
              <div
                className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm ${
                  item.role === 'user'
                    ? 'bg-orange-600 text-white'
                    : 'bg-gray-100 text-gray-800'
                }`}
              >
                {item.text}
              </div>
            </div>
          ))}

          {loading && (
            <div className="text-sm text-gray-500">
              RestroFind AI is thinking...
            </div>
          )}

          {error && (
            <p className="text-sm text-red-600">{error}</p>
          )}
        </div>

        {!location && (
          <div className="border-t border-gray-100 bg-amber-50 px-5 py-3">
            <p className="mb-2 text-sm text-gray-700">
              Enable your location to let the AI find nearby restaurants.
            </p>
            <button
              type="button"
              onClick={onUseLocation}
              className="text-sm font-semibold text-orange-700 hover:text-orange-800"
            >
              📍 Use My Location
            </button>
          </div>
        )}

        <form
          onSubmit={handleSend}
          className="flex gap-2 border-t border-gray-100 p-4"
        >
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Find restaurants within 5 km..."
            maxLength={2000}
            className="min-w-0 flex-1 rounded-xl border border-gray-200 px-4 py-3 text-sm outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-100"
          />

          <button
            type="submit"
            disabled={loading || !message.trim()}
            className="rounded-xl bg-orange-600 px-5 py-3 font-semibold text-white transition hover:bg-orange-700 disabled:cursor-not-allowed disabled:opacity-50"
          >
            Send
          </button>
        </form>
      </div>

      {results.length > 0 && (
        <div className="mt-6">
          <h3 className="mb-4 text-lg font-bold text-gray-900">
            Restaurants found ({results.length})
          </h3>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            {results.map((restaurant) => (
              <div
                key={restaurant.osm_id}
                className="rounded-xl border border-gray-200 bg-white p-4"
              >
                <div className="flex items-start justify-between gap-3">
                  <h4 className="font-bold text-gray-900">
                    {restaurant.name}
                  </h4>
                  <span className="shrink-0 rounded-full bg-orange-50 px-2 py-1 text-xs font-semibold text-orange-700">
                    {restaurant.distance_km} km
                  </span>
                </div>

                <p className="mt-2 text-sm text-gray-500">
                  {restaurant.address || 'Address not available'}
                </p>

                <p className="mt-2 text-xs text-gray-500">
                  {restaurant.category || 'Restaurant'} · OpenStreetMap
                </p>

                <a
                  href={`https://www.openstreetmap.org/${restaurant.osm_id}`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="mt-3 inline-block text-sm font-semibold text-orange-600 hover:text-orange-700"
                >
                  View on OpenStreetMap →
                </a>
              </div>
            ))}
          </div>

          <p className="mt-4 text-center text-xs text-gray-500">
            Data © OpenStreetMap contributors
          </p>
        </div>
      )}
    </section>
  )
}

export default AIChat
