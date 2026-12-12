
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getRestaurant, getRestaurantMenu } from '../services/api'
import type { Restaurant, MenuItem } from '../types/restaurant'

function RestaurantDetails() {
  const { id } = useParams()

  const [restaurant, setRestaurant] = useState<Restaurant | null>(null)
  const [menu, setMenu] = useState<MenuItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [restaurantImageError, setRestaurantImageError] = useState(false)

  useEffect(() => {
    const fetchDetails = async () => {
      try {
        setLoading(true)
        setError('')
        setRestaurantImageError(false)

        const restaurantId = Number(id)

        if (!id || !Number.isInteger(restaurantId) || restaurantId <= 0) {
          throw new Error('Invalid restaurant ID')
        }

        const [restaurantData, menuData] = await Promise.all([
          getRestaurant(restaurantId),
          getRestaurantMenu(restaurantId),
        ])

        setRestaurant(restaurantData)
        setMenu(menuData)
      } catch {
        setError('Unable to load restaurant details. Please try again.')
      } finally {
        setLoading(false)
      }
    }

    fetchDetails()
  }, [id])

  return (
    <div className="min-h-screen bg-[#fafafa]">
      <main className="mx-auto max-w-7xl px-4 py-10 md:px-6">

        <Link
          to="/"
          className="inline-flex items-center gap-2 font-semibold text-orange-600 hover:text-orange-700"
        >
          ← Back to restaurants
        </Link>

        {/* Loading */}
        {loading && (
          <div className="py-24 text-center">
            <div className="mx-auto h-10 w-10 animate-spin rounded-full border-4 border-orange-200 border-t-orange-600" />
            <p className="mt-4 text-gray-500">
              Loading restaurant details...
            </p>
          </div>
        )}

        {/* Error */}
        {!loading && error && (
          <div className="mt-8 rounded-2xl border border-red-200 bg-red-50 p-10 text-center">
            <p className="text-red-600">{error}</p>
            <Link
              to="/"
              className="mt-4 inline-block font-semibold text-orange-600"
            >
              Return Home
            </Link>
          </div>
        )}

        {!loading && !error && restaurant && (
          <>
            {/* Restaurant Hero */}
            <section className="mt-7 overflow-hidden rounded-3xl bg-gradient-to-r from-orange-600 to-orange-400 text-white shadow-lg">

              {restaurant.image_url && !restaurantImageError ? (
                <div className="relative h-64 md:h-80">
                  <img
                    src={restaurant.image_url}
                    alt={restaurant.name}
                    onError={() => setRestaurantImageError(true)}
                    className="h-full w-full object-cover"
                  />
                  <div className="absolute inset-0 bg-gradient-to-t from-black/75 via-black/30 to-transparent" />

                  <div className="absolute inset-x-0 bottom-0 p-6 md:p-10">
                    <span className="inline-block rounded-full bg-white/20 px-4 py-2 text-sm font-semibold backdrop-blur-sm">
                      Restaurant Details
                    </span>

                    <h1 className="mt-4 text-3xl font-extrabold md:text-5xl">
                      {restaurant.name}
                    </h1>

                    <p className="mt-3 text-orange-50">
                      📍 {restaurant.address || 'Location unavailable'}
                    </p>
                  </div>
                </div>
              ) : (
                <div className="p-8 md:p-12">
                  <span className="inline-block rounded-full bg-white/20 px-4 py-2 text-sm font-semibold">
                    Restaurant Details
                  </span>

                  <h1 className="mt-5 text-3xl font-extrabold md:text-5xl">
                    {restaurant.name}
                  </h1>

                  <p className="mt-4 text-orange-50">
                    📍 {restaurant.address || 'Location unavailable'}
                  </p>
                </div>
              )}

              <div className="px-8 pb-8 md:px-12">
                <p className="max-w-2xl leading-relaxed text-orange-50">
                  {restaurant.description ||
                    'Discover delicious food and compare prices across platforms.'}
                </p>

                <div className="mt-8 flex flex-wrap gap-4">
                  <div className="rounded-xl bg-white px-5 py-3 text-gray-900">
                    <p className="text-xs text-gray-500">Rating</p>
                    <p className="text-lg font-bold text-green-700">
                      ★ {restaurant.rating ?? 'N/A'}
                    </p>
                  </div>

                  <div className="rounded-xl bg-white px-5 py-3 text-gray-900">
                    <p className="text-xs text-gray-500">Customer Reviews</p>
                    <p className="text-lg font-bold">
                      {restaurant.review_count.toLocaleString()}
                    </p>
                  </div>

                  <div className="rounded-xl bg-white px-5 py-3 text-gray-900">
                    <p className="text-xs text-gray-500">Menu Items</p>
                    <p className="text-lg font-bold">{menu.length}</p>
                  </div>
                </div>
              </div>
            </section>

            {/* Menu Section */}
            <section className="mt-14">
              <div className="mb-8">
                <p className="text-sm font-semibold uppercase tracking-wider text-orange-600">
                  Discover the menu
                </p>

                <h2 className="mt-2 text-3xl font-bold text-gray-900">
                  Explore Our Menu
                </h2>

                <p className="mt-3 text-gray-500">
                  Choose your favourite food and compare prices across platforms.
                </p>
              </div>

              {menu.length === 0 ? (
                <div className="rounded-2xl border border-gray-200 bg-white p-12 text-center">
                  <div className="mb-4 text-5xl">🍽️</div>
                  <h3 className="text-xl font-bold text-gray-800">
                    No menu items available
                  </h3>
                  <p className="mt-2 text-gray-500">
                    Please check back later.
                  </p>
                </div>
              ) : (
                <div className="grid grid-cols-1 gap-7 md:grid-cols-2 lg:grid-cols-3">
                  {menu.map((item) => (
                    <MenuCard key={item.id} item={item} />
                  ))}
                </div>
              )}
            </section>

            {/* Bottom Call to Action */}
            <section className="mt-16 rounded-3xl border border-orange-100 bg-orange-50 p-8 text-center md:p-12">
              <h2 className="text-2xl font-bold text-gray-900 md:text-3xl">
                Looking for the best food deal?
              </h2>

              <p className="mt-3 text-gray-600">
                Compare prices and find better offers with RestroFind.
              </p>

              <Link
                to="/"
                className="mt-6 inline-block rounded-xl bg-orange-600 px-8 py-3 font-semibold text-white transition hover:bg-orange-700"
              >
                Explore More Restaurants
              </Link>
            </section>
          </>
        )}
      </main>
    </div>
  )
}

function MenuCard({ item }: { item: MenuItem }) {
  const [imageError, setImageError] = useState(false)

  return (
    <div className="group overflow-hidden rounded-2xl border border-gray-200 bg-white transition duration-300 hover:-translate-y-1 hover:shadow-xl">

      {/* Food Image */}
      <div className="relative flex h-48 items-center justify-center overflow-hidden bg-gradient-to-br from-orange-100 to-amber-100">
        {item.image_url && !imageError ? (
          <img
            src={item.image_url}
            alt={item.name}
            loading="lazy"
            onError={() => setImageError(true)}
            className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
          />
        ) : (
          <span className="text-7xl transition duration-300 group-hover:scale-110">
            🍛
          </span>
        )}

        <span className="absolute left-4 top-4 rounded-full bg-white px-3 py-1.5 text-xs font-semibold text-orange-600">
          {item.category || 'Food'}
        </span>
      </div>

      {/* Food Details */}
      <div className="p-6">
        <div className="flex items-start justify-between gap-3">
          <h3 className="text-xl font-bold text-gray-900">
            {item.name}
          </h3>

          <span className="whitespace-nowrap text-lg font-bold text-orange-600">
            ₹{Number(item.base_price).toFixed(2)}
          </span>
        </div>

        <p className="mt-3 min-h-10 text-sm leading-relaxed text-gray-500">
          {item.description || 'Enjoy this delicious menu item.'}
        </p>

        <div className="mt-5 flex items-center justify-between">
          <span
            className={`text-sm font-semibold ${
              item.is_available ? 'text-green-600' : 'text-red-500'
            }`}
          >
            {item.is_available
              ? '● Available'
              : '● Currently unavailable'}
          </span>
        </div>

        <Link
          to={`/compare/${item.id}`}
          className={`mt-6 block w-full rounded-xl py-3 text-center font-semibold transition ${
            item.is_available
              ? 'bg-orange-600 text-white hover:bg-orange-700'
              : 'cursor-not-allowed bg-gray-200 text-gray-400'
          }`}
          aria-disabled={!item.is_available}
          onClick={(e) => {
            if (!item.is_available) e.preventDefault()
          }}
        >
          Compare Prices →
        </Link>
      </div>
    </div>
  )
}

export default RestaurantDetails
