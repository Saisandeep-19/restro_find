
import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { getPriceComparison } from '../services/api'
import type { ComparisonResult } from '../services/api'

function Comparison() {
  const { menuItemId } = useParams()
  const [results, setResults] = useState<ComparisonResult[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchComparison = async () => {
      try {
        setLoading(true)
        setError('')
        const data = await getPriceComparison(Number(menuItemId))
        setResults(data)
      } catch {
        setError('Unable to load price comparison.')
      } finally {
        setLoading(false)
      }
    }

    fetchComparison()
  }, [menuItemId])

  if (loading) return <p className="p-8">Loading comparison...</p>
  if (error) return <p className="p-8 text-red-600">{error}</p>
  if (results.length === 0) {
    return <p className="p-8">No comparison data available.</p>
  }

  const sortedResults = [...results].sort(
    (a, b) => Number(a.effective_price) - Number(b.effective_price)
  )

  const cheapest = Number(sortedResults[0].effective_price)
  const highest = Number(sortedResults[sortedResults.length - 1].effective_price)
  const savings = highest - cheapest

  const formatPrice = (price: string) =>
    `₹${Number(price).toFixed(2)}`

  const openPlatform = (url: string) => {
    try {
      const parsedUrl = new URL(url)

      if (parsedUrl.protocol === 'https:' || parsedUrl.protocol === 'http:') {
        window.open(parsedUrl.href, '_blank', 'noopener,noreferrer')
      }
    } catch {
      return
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 px-6 py-10">
      <div className="max-w-6xl mx-auto">
        <Link to="/" className="text-orange-600 hover:underline">
          ← Back to Home
        </Link>

        <div className="mt-6 mb-8">
          <h1 className="text-3xl font-bold text-gray-900">
            Price Comparison
          </h1>
          <p className="text-gray-600 mt-2">
            {results[0].item_name}
          </p>
        </div>

        <div className="bg-green-50 border border-green-200 rounded-xl p-5 mb-8">
          <p className="text-green-700 font-semibold">
            Best price available
          </p>
          <h2 className="text-2xl font-bold text-green-800 mt-1">
            {formatPrice(sortedResults[0].effective_price)}
          </h2>
          <p className="text-green-700 mt-2">
            {savings > 0
              ? `You save ${formatPrice(String(savings))} with ${sortedResults[0].platform}.`
              : 'This is the lowest available price.'}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {sortedResults.map((item, index) => (
            <div
              key={item.platform}
              className={`bg-white rounded-xl shadow-sm border p-6 ${
                index === 0 ? 'border-green-500 border-2' : 'border-gray-200'
              }`}
            >
              <div className="flex justify-between items-center mb-5">
                <h2 className="text-xl font-bold">
                  {item.platform}
                </h2>

                {index === 0 && (
                  <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm font-semibold">
                    Best Deal
                  </span>
                )}
              </div>

              <div className="space-y-3 text-gray-700">
                <div className="flex justify-between">
                  <span>Item Price</span>
                  <span>{formatPrice(item.price)}</span>
                </div>

                <div className="flex justify-between">
                  <span>Delivery Fee</span>
                  <span>{formatPrice(item.delivery_fee)}</span>
                </div>

                <div className="flex justify-between">
                  <span>Packaging Fee</span>
                  <span>{formatPrice(item.packaging_fee)}</span>
                </div>

                <div className="flex justify-between">
                  <span>Platform Fee</span>
                  <span>{formatPrice(item.platform_fee)}</span>
                </div>

                <div className="flex justify-between">
                  <span>Tax</span>
                  <span>{formatPrice(item.tax)}</span>
                </div>

                <div className="flex justify-between text-green-600">
                  <span>Discount</span>
                  <span>-{formatPrice(item.discount)}</span>
                </div>

                <p className="text-sm text-orange-600">
                  Offer: {item.offer || 'No offer available'}
                </p>

                <hr className="border-gray-200" />

                <div className="flex justify-between text-lg font-bold">
                  <span>Final Price</span>
                  <span className="text-orange-600">
                    {formatPrice(item.effective_price)}
                  </span>
                </div>
              </div>

              <button
                onClick={() => {
                  if (item.restaurant_url) {
                    openPlatform(item.restaurant_url)
                  }
                }}
                disabled={!item.restaurant_url}
                className={`w-full mt-6 py-3 rounded-lg font-semibold ${
                  item.restaurant_url
                    ? 'bg-orange-600 text-white hover:bg-orange-700'
                    : 'bg-gray-200 text-gray-500 cursor-not-allowed'
                }`}
              >
                {item.restaurant_url ? 'Visit Platform' : 'Link Not Available'}
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default Comparison
