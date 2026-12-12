
import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { getPriceComparison } from '../services/api'
import type { ComparisonResult } from '../services/api'
import PlatformBadge from '../components/PlatformBadge'

function isValidPlatformUrl(platform: string, url: string | null) {
  if (!url) return false

  try {
    const parsed = new URL(url)
    const host = parsed.hostname.toLowerCase()

    if (parsed.protocol !== 'https:') return false

    if (platform.toLowerCase() === 'swiggy') {
      return host === 'swiggy.com' || host.endsWith('.swiggy.com')
    }

    if (platform.toLowerCase() === 'zomato') {
      return host === 'zomato.com' || host.endsWith('.zomato.com')
    }

    return false
  } catch {
    return false
  }
}

function formatPrice(value: string | number) {
  return `₹${Number(value).toFixed(2)}`
}

function Comparison() {
  const { menuItemId } = useParams()

  const [results, setResults] = useState<ComparisonResult[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [couponInput, setCouponInput] = useState('')
  const [appliedCoupon, setAppliedCoupon] = useState('')

  const fetchComparison = async (couponCode?: string) => {
    if (!menuItemId || !Number.isInteger(Number(menuItemId)) || Number(menuItemId) <= 0) {
      setError('Invalid menu item.')
      setLoading(false)
      return
    }

    try {
      setLoading(true)
      setError('')

      const data = await getPriceComparison(
        Number(menuItemId),
        couponCode
      )

      setResults(data)
      setAppliedCoupon(couponCode || '')
    } catch (err: any) {
      const message =
        err.response?.data?.detail ||
        'Unable to load price comparison. Please try again.'

      setError(message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchComparison()
  }, [menuItemId])

  const handleApplyCoupon = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()

    const code = couponInput.trim()

    if (!code) {
      setError('Please enter a coupon code.')
      return
    }

    await fetchComparison(code)
  }

  const handleClearCoupon = async () => {
    setCouponInput('')
    await fetchComparison()
  }

  const sortedResults = [...results].sort(
    (a, b) => Number(a.effective_price) - Number(b.effective_price)
  )

  const cheapest = sortedResults[0]
  const highest = sortedResults[sortedResults.length - 1]

  const savings = cheapest && highest
    ? Number(highest.effective_price) - Number(cheapest.effective_price)
    : 0

  if (loading && results.length === 0) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="text-center">
          <div className="mx-auto mb-4 h-10 w-10 animate-spin rounded-full border-4 border-orange-200 border-t-orange-500" />
          <p className="font-medium text-stone-600">
            Comparing prices across platforms...
          </p>
        </div>
      </div>
    )
  }

  if (error && results.length === 0) {
    return (
      <div className="page-container py-20 text-center">
        <p className="mb-4 text-lg font-semibold text-red-600">{error}</p>
        <Link
          to="/"
          className="font-semibold text-orange-600 hover:text-orange-700"
        >
          Go back home
        </Link>
      </div>
    )
  }

  if (results.length === 0) {
    return (
      <div className="page-container py-20 text-center">
        <div className="mb-4 text-5xl">🍽️</div>
        <h2 className="mb-2 text-2xl font-bold text-stone-800">
          No comparison available
        </h2>
        <p className="mb-6 text-stone-500">
          We couldn't find platform prices for this menu item.
        </p>
        <Link
          to="/"
          className="rounded-xl bg-orange-500 px-6 py-3 font-semibold text-white hover:bg-orange-600"
        >
          Explore restaurants
        </Link>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-stone-50">
      {/* Header */}
      <section className="bg-gradient-to-r from-orange-500 to-orange-600 px-4 py-12 text-white">
        <div className="page-container">
          <Link
            to="/"
            className="mb-5 inline-block text-sm text-orange-100 hover:text-white"
          >
            ← Back to restaurants
          </Link>

          <p className="mb-2 text-sm font-semibold uppercase tracking-widest text-orange-100">
            RestroFind Price Comparison
          </p>

          <h1 className="text-3xl font-extrabold md:text-4xl">
            Compare. Save. Enjoy.
          </h1>

          <p className="mt-3 max-w-xl text-orange-50">
            Compare the final payable price across platforms and find the
            better deal for your favourite food.
          </p>
        </div>
      </section>

      <main className="page-container py-10">
        {/* Coupon section */}
        <section className="surface-card mb-8 p-5 sm:p-6">
          <h2 className="text-xl font-bold text-stone-800">
            Have a coupon code?
          </h2>

          <p className="mt-1 text-sm text-stone-500">
            Apply a coupon to check whether you can get a better deal.
          </p>

          <form
            onSubmit={handleApplyCoupon}
            className="mt-4 flex flex-col gap-3 sm:flex-row"
          >
            <input
              type="text"
              value={couponInput}
              onChange={(event) => setCouponInput(event.target.value)}
              placeholder="Enter coupon code"
              className="min-w-0 flex-1 rounded-xl border border-stone-300 px-4 py-3 text-stone-800 outline-none transition focus:border-orange-500 focus:ring-2 focus:ring-orange-100"
            />

            <button
              type="submit"
              disabled={loading}
              className="rounded-xl bg-orange-500 px-6 py-3 font-semibold text-white transition hover:bg-orange-600 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? 'Applying...' : 'Apply Coupon'}
            </button>

            {appliedCoupon && (
              <button
                type="button"
                onClick={handleClearCoupon}
                disabled={loading}
                className="rounded-xl border border-stone-300 px-6 py-3 font-semibold text-stone-600 transition hover:bg-stone-100 disabled:opacity-60"
              >
                Clear
              </button>
            )}
          </form>

          {error && (
            <p className="mt-3 text-sm font-medium text-red-600">
              {error}
            </p>
          )}

          {appliedCoupon && !error && (
            <p className="mt-3 text-sm font-semibold text-green-700">
              ✓ Coupon "{appliedCoupon}" applied successfully.
            </p>
          )}
        </section>

        {/* Best deal */}
        {cheapest && (
          <section className="mb-10 rounded-2xl border border-green-200 bg-green-50 p-6">
            <div className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
              <div>
                <div className="mb-2 inline-flex items-center gap-2 rounded-full bg-green-100 px-3 py-1 text-sm font-bold text-green-700">
                  <span>✓</span>
                  Best available price
                </div>

                <h2 className="text-2xl font-extrabold text-stone-800">
                  {cheapest.platform}
                </h2>

                <p className="mt-1 text-sm text-stone-600">
                  Lowest final payable amount among the available results.
                </p>
              </div>

              <div className="sm:text-right">
                <p className="text-sm font-medium text-stone-500">
                  Final price
                </p>

                <p className="text-4xl font-extrabold text-green-700">
                  {formatPrice(cheapest.effective_price)}
                </p>

                {savings > 0 && (
                  <p className="mt-1 text-sm font-semibold text-green-700">
                    Save {formatPrice(savings)}
                  </p>
                )}
              </div>
            </div>
          </section>
        )}

        {/* Comparison heading */}
        <div className="mb-6">
          <h2 className="section-heading">Platform-wise comparison</h2>
          <p className="mt-2 text-sm text-stone-500">
            Prices are sorted from lowest to highest final payable amount.
          </p>
        </div>

        {/* Platform cards */}
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {sortedResults.map((item, index) => {
            const canVisit = isValidPlatformUrl(
              item.platform,
              item.restaurant_url
            )

            const isCheapest = index === 0

            return (
              <div
                key={`${item.platform}-${index}`}
                className={`surface-card overflow-hidden ${
                  isCheapest ? 'border-2 border-green-400' : ''
                }`}
              >
                {/* Card header */}
                <div className="flex items-center justify-between border-b border-stone-100 p-5">
                  <PlatformBadge platform={item.platform} />

                  {isCheapest && (
                    <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-bold text-green-700">
                      BEST DEAL
                    </span>
                  )}
                </div>

                <div className="p-5">
                  <h3 className="mb-5 text-lg font-bold text-stone-800">
                    {item.item_name}
                  </h3>

                  {/* Price breakdown */}
                  <div className="space-y-4">
                    <div className="flex justify-between text-sm">
                      <span className="text-stone-500">Item price</span>
                      <span className="font-semibold text-stone-800">
                        {formatPrice(item.price)}
                      </span>
                    </div>

                    <div className="flex justify-between text-sm">
                      <span className="text-stone-500">Delivery fee</span>
                      <span className="font-semibold text-stone-800">
                        {formatPrice(item.delivery_fee)}
                      </span>
                    </div>

                    <div className="flex justify-between text-sm">
                      <span className="text-stone-500">Packaging fee</span>
                      <span className="font-semibold text-stone-800">
                        {formatPrice(item.packaging_fee)}
                      </span>
                    </div>

                    <div className="flex justify-between text-sm">
                      <span className="text-stone-500">Platform fee</span>
                      <span className="font-semibold text-stone-800">
                        {formatPrice(item.platform_fee)}
                      </span>
                    </div>

                    <div className="flex justify-between text-sm">
                      <span className="text-stone-500">Taxes</span>
                      <span className="font-semibold text-stone-800">
                        {formatPrice(item.tax)}
                      </span>
                    </div>

                    <div className="flex justify-between text-sm">
                      <span className="text-green-700">Discount</span>
                      <span className="font-semibold text-green-700">
                        -{formatPrice(item.discount)}
                      </span>
                    </div>
                  </div>

                  {/* Offer */}
                  {item.offer && (
                    <div className="mt-5 rounded-xl bg-orange-50 p-3">
                      <p className="text-xs font-bold uppercase tracking-wide text-orange-600">
                        Available offer
                      </p>

                      <p className="mt-1 text-sm font-medium text-orange-800">
                        {item.offer}
                      </p>

                      {item.coupon_code && (
                        <p className="mt-1 text-xs font-semibold text-orange-700">
                          Coupon: {item.coupon_code}
                        </p>
                      )}
                    </div>
                  )}

                  {/* Final price */}
                  <div className="mt-6 flex items-center justify-between border-t border-dashed border-stone-300 pt-5">
                    <span className="font-bold text-stone-700">
                      Final payable
                    </span>

                    <span
                      className={`text-2xl font-extrabold ${
                        isCheapest ? 'text-green-700' : 'text-stone-900'
                      }`}
                    >
                      {formatPrice(item.effective_price)}
                    </span>
                  </div>

                  {/* Visit platform */}
                  <button
                    onClick={() => {
                      if (canVisit && item.restaurant_url) {
                        window.open(
                          item.restaurant_url,
                          '_blank',
                          'noopener,noreferrer'
                        )
                      }
                    }}
                    disabled={!canVisit}
                    className={`mt-6 w-full rounded-xl px-4 py-3 font-semibold transition ${
                      canVisit
                        ? 'bg-orange-500 text-white hover:bg-orange-600'
                        : 'cursor-not-allowed bg-stone-200 text-stone-500'
                    }`}
                  >
                    {canVisit ? 'Visit Platform →' : 'Link unavailable'}
                  </button>

                  {!canVisit && (
                    <p className="mt-2 text-center text-xs text-stone-400">
                      A verified restaurant listing link is not available yet.
                    </p>
                  )}
                </div>
              </div>
            )
          })}
        </div>

        {/* Savings information */}
        {sortedResults.length > 1 && (
          <section className="mt-10 rounded-2xl bg-white p-6 shadow-sm">
            <h2 className="mb-3 text-xl font-bold text-stone-800">
              Your potential savings
            </h2>

            <p className="text-stone-600">
              By choosing <strong>{cheapest.platform}</strong> instead of{' '}
              <strong>{highest.platform}</strong>, you could save{' '}
              <strong className="text-green-700">
                {formatPrice(savings)}
              </strong>{' '}
              on this order based on the currently available comparison data.
            </p>
          </section>
        )}

        {/* Disclaimer */}
        <p className="mt-8 text-center text-xs text-stone-400">
          Prices and offers are based on the data currently available in
          RestroFind. Actual checkout prices may vary by location, account,
          restaurant and time.
        </p>
      </main>
    </div>
  )
}

export default Comparison
