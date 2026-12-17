import { useState } from 'react'

import {
  sendAiMessage,
  type AiMenuItem,
  type AiChatMessage,
  type AiRestaurant,
  type SwiggyAddress,
} from '../services/api'


interface Message {
  role: 'user' | 'assistant'
  text: string
}

interface AIChatProps {
  location: {
    latitude: number
    longitude: number
  } | null

  addresses: SwiggyAddress[]
  addressId: string
  onAddressChange: (id: string) => void

  addressLoading: boolean
  addressError: string

  onUseLocation: () => void
}

function AIChat({
  location,
  addresses,
  addressId,
  onAddressChange,
  addressLoading,
  addressError,
  onUseLocation,
}: AIChatProps) {
  const [message, setMessage] = useState('')

  const [messages, setMessages] = useState<Message[]>([
    {
      role: 'assistant',
      text: 'Hi! I am your RestroFind AI assistant. Ask me to find dishes, compare prices or discover nearby restaurants.',
    },
  ])

  const [history, setHistory] = useState<AiChatMessage[]>([])
  const [results, setResults] = useState<AiRestaurant[]>([])
  const [menuItems, setMenuItems] = useState<AiMenuItem[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  // SEND MESSAGE
    const handleSend = async (e: React.FormEvent) => {
    e.preventDefault()

    const userMessage = message.trim()

    if (!userMessage || loading) return

    setMessages((prev) => [
      ...prev,
      {
        role: 'user',
        text: userMessage,
      },
    ])

    setMessage('')
    setError('')
    setLoading(true)

    try {
      const response = await sendAiMessage(
        userMessage,
        location?.latitude,
        location?.longitude,
        addressId || undefined,
        history
      )

      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: response.reply,
        },
      ])

  const userHistoryMessage: AiChatMessage = {
  role: 'user',
  content: userMessage,
}

      const assistantHistoryMessage: AiChatMessage = {
        role: 'assistant',
        content: response.reply,
      }

      const updatedHistory: AiChatMessage[] = [
        ...history,
        userHistoryMessage,
        assistantHistoryMessage,
      ].slice(-12)

      setHistory(updatedHistory)

      setResults(response.restaurants || [])
      setMenuItems(response.menu_items || [])
    } catch (err) {
      console.error('AI chat error:', err)

      setError(
        'Unable to contact the AI assistant. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  // NEW CHAT
  const handleNewChat = () => {
    setMessages([
      {
        role: 'assistant',
        text: 'Hi! I am your RestroFind AI assistant. Ask me to find dishes, compare prices or discover nearby restaurants.',
      },
    ])

    setHistory([])
    setResults([])
    setMenuItems([])
    setError('')
    setMessage('')
  }

  return (
    <section
      id="ai-assistant"
      className="mx-auto max-w-5xl px-4 py-14 sm:px-6"
    >
      {/* HEADER */}
      <div className="mb-7 text-center">
        <p className="text-sm font-semibold uppercase tracking-wider text-orange-600">
          Powered by Gemini
        </p>

        <h2 className="mt-2 text-3xl font-bold text-gray-900">
          Your AI Food Assistant
        </h2>

        <p className="mt-3 text-gray-500">
          Find dishes, compare prices and discover restaurants.
        </p>
      </div>

      {/* CHAT WINDOW */}
      <div className="overflow-hidden rounded-2xl border border-gray-200 bg-white shadow-sm">
        {/* CHAT HEADER */}
        <div className="flex items-center justify-between border-b border-gray-100 bg-orange-50 px-5 py-4">
          <div>
            <h3 className="font-bold text-gray-900">
              RestroFind AI
            </h3>

            <p className="text-xs text-gray-500">
              Your personal food assistant
            </p>
          </div>

          <div className="flex items-center gap-3">
            <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-semibold text-green-700">
              AI Assistant
            </span>

            <button
              type="button"
              onClick={handleNewChat}
              disabled={loading}
              className="text-xs font-semibold text-orange-700 hover:text-orange-800 disabled:opacity-50"
            >
              New Chat
            </button>
          </div>
        </div>

        {/* MESSAGES */}
        <div className="max-h-96 space-y-4 overflow-y-auto p-5">
          {messages.map((item, index) => (
            <div
              key={index}
              className={`flex ${
                item.role === 'user'
                  ? 'justify-end'
                  : 'justify-start'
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
              RestroFind AI is searching and thinking...
            </div>
          )}

          {error && (
            <p className="text-sm text-red-600">
              {error}
            </p>
          )}
        </div>

      {/* LOCATION STATUS */}
      <div className="border-t border-gray-100 bg-amber-50 px-5 py-3">
        {location ? (
          <p className="text-sm font-medium text-green-700">
            ✓ Current GPS location detected
          </p>
        ) : (
          <>
            <p className="mb-2 text-sm text-gray-700">
              Enable location to discover nearby restaurants.
            </p>

            <button
              type="button"
              onClick={onUseLocation}
              className="text-sm font-semibold text-orange-700 hover:text-orange-800"
            >
              📍 Detect My Location
            </button>
          </>
        )}
      </div>

      {/* SWIGGY ADDRESS SELECTOR */}
      <div className="border-t border-gray-100 bg-amber-50 px-5 py-4">
        <label className="mb-2 block text-sm font-semibold text-gray-800">
          Swiggy Delivery Address
        </label>

        {addressLoading ? (
          <p className="text-sm text-gray-600">
            Loading your saved Swiggy addresses...
          </p>
        ) : addresses.length > 0 ? (
          <>
            <select
              value={addressId}
              onChange={(e) => onAddressChange(e.target.value)}
              className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-sm outline-none focus:border-orange-500 focus:ring-2 focus:ring-orange-100"
            >
              <option value="">Select a delivery address</option>

              {addresses.map((address) => (
                <option
                  key={address.address_id}
                  value={address.address_id}
                >
                  {address.name} — {address.address || address.category}
                </option>
              ))}
            </select>

            {addressId && (
              <p className="mt-2 text-xs font-medium text-green-700">
                ✓ Swiggy address selected
              </p>
            )}
          </>
        ) : (
          <>
            <p className="text-sm text-gray-600">
              {addressError ||
                'Detect your current location to load your saved Swiggy addresses.'}
            </p>

            <button
              type="button"
              onClick={onUseLocation}
              className="mt-2 text-sm font-semibold text-orange-700 hover:text-orange-800"
            >
              Load Saved Addresses
            </button>
          </>
        )}
      </div>

        {/* MESSAGE INPUT */}
        <form
          onSubmit={handleSend}
          className="flex gap-2 border-t border-gray-100 p-4"
        >
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Find the cheapest Chicken Biryani..."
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

      {/* SWIGGY DISH COMPARISON */}
      {menuItems.length > 0 && (
        <div className="mt-8">
          <div className="mb-4">
            <h3 className="text-xl font-bold text-gray-900">
              Swiggy Dish Comparison
            </h3>

            <p className="mt-1 text-sm text-gray-500">
              {menuItems.length} matching dishes found
            </p>
          </div>

          <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
            {menuItems.map((item, index) => (
              <div
                key={`${item.restaurant_id}-${item.menu_item_id}-${index}`}
                className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm"
              >
                {/* NAME AND BADGE */}
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h4 className="font-bold text-gray-900">
                      {item.item_name}
                    </h4>

                    <p className="mt-1 text-sm text-gray-600">
                      {item.restaurant_name}
                    </p>
                  </div>

                  {item.is_cheapest && (
                    <span className="shrink-0 rounded-full bg-green-100 px-3 py-1 text-xs font-semibold text-green-700">
                      Cheapest
                    </span>
                  )}
                </div>

                {/* PRICE */}
                <p className="mt-4 text-2xl font-bold text-orange-600">
                  ₹{item.price.toFixed(0)}
                </p>

                {/* DETAILS */}
                <div className="mt-3 space-y-2 text-sm text-gray-600">
                  <p>
                    Rating:{' '}
                    {item.restaurant_rating !== null
                      ? `⭐ ${item.restaurant_rating.toFixed(1)}`
                      : 'Not available'}
                  </p>

                  <p>
                    Distance:{' '}
                    {item.distance_km !== null
                      ? `${item.distance_km.toFixed(1)} km`
                      : 'Not available'}
                  </p>

                  <p>
                    Match:{' '}
                    {item.match_type === 'exact'
                      ? 'Exact dish match'
                      : 'Similar dish variant'}
                  </p>

                  {item.is_veg !== null && (
                    <p>
                      Food type:{' '}
                      {item.is_veg ? 'Vegetarian' : 'Non-vegetarian'}
                    </p>
                  )}
                </div>

                {/* RANKING */}
                <div className="mt-4 border-t border-gray-100 pt-3">
                  <div className="flex items-center justify-between text-xs text-gray-500">
                    <span>Value score</span>

                    <span className="font-semibold text-gray-700">
                      {(item.value_score * 100).toFixed(0)}/100
                    </span>
                  </div>

                  <p className="mt-2 text-xs text-gray-500">
                    Recommendation rank #{item.recommendation_rank}
                  </p>
                </div>
              </div>
            ))}
          </div>

          <p className="mt-4 text-center text-xs text-gray-500">
            Prices are listed menu prices. Final checkout totals may differ.
          </p>
        </div>
      )}

      {/* RESTAURANT RESULTS */}
      {results.length > 0 && (
        <div className="mt-8">
          <h3 className="mb-4 text-lg font-bold text-gray-900">
            Restaurants Found ({results.length})
          </h3>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            {results.map((restaurant, index) => (
              <div
                key={
                  restaurant.restaurant_id ??
                  restaurant.osm_id ??
                  index
                }
                className="rounded-xl border border-gray-200 bg-white p-4"
              >
                <h4 className="font-bold text-gray-900">
                  {restaurant.restaurant_name || restaurant.name || 'Restaurant'}
                </h4>

                {restaurant.restaurant_rating != null && (
                  <p className="mt-2 text-sm text-gray-600">
                    Rating: ⭐ {restaurant.restaurant_rating.toFixed(1)}
                  </p>
                )}

                {restaurant.distance_km != null && (
                  <p className="mt-1 text-sm text-gray-600">
                    Distance: {restaurant.distance_km.toFixed(1)} km
                  </p>
                )}

                {restaurant.address && (
                  <p className="mt-2 text-sm text-gray-500">
                    {restaurant.address}
                  </p>
                )}

                {restaurant.category && (
                  <p className="mt-2 text-xs text-gray-500">
                    {restaurant.category}
                  </p>
                )}

                {restaurant.osm_id && (
                  <a
                    href={`https://www.openstreetmap.org/${restaurant.osm_id}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-3 inline-block text-sm font-semibold text-orange-600 hover:text-orange-700"
                  >
                    View on OpenStreetMap →
                  </a>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </section>
  )
}

export default AIChat
