
import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import Navbar from '../components/Navbar'
import { getRestaurant, getRestaurantMenu } from '../services/api'
import type { Restaurant, MenuItem } from '../types/restaurant'

function RestaurantDetails() {
  const { id } = useParams()

  const [restaurant, setRestaurant] = useState<Restaurant | null>(null)
  const [menu, setMenu] = useState<MenuItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const fetchDetails = async () => {
      try {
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
        setError('Unable to load restaurant details.')
      } finally {
        setLoading(false)
      }
    }

    fetchDetails()
  }, [id])

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <main className="max-w-7xl mx-auto px-6 py-10">
        <Link to="/" className="text-orange-600 hover:underline">
          ← Back to restaurants
        </Link>

        {loading && (
          <p className="text-center py-16 text-gray-500">
            Loading restaurant details...
          </p>
        )}

        {error && (
          <p className="text-center py-16 text-red-600">
            {error}
          </p>
        )}

        {!loading && !error && restaurant && (
          <>
            <section className="bg-white rounded-2xl p-8 mt-6 shadow-sm">
              <h1 className="text-3xl font-bold text-gray-900">
                {restaurant.name}
              </h1>

              <p className="text-gray-500 mt-3">
                {restaurant.address || 'Location unavailable'}
              </p>

              <p className="text-gray-600 mt-4">
                {restaurant.description || 'No description available.'}
              </p>

              <div className="flex gap-6 mt-6 text-sm">
                <span className="text-green-700 font-semibold">
                  ★ {restaurant.rating ?? 'N/A'} Rating
                </span>

                <span className="text-gray-500">
                  {restaurant.review_count} Reviews
                </span>
              </div>
            </section>

            <section className="mt-12">
              <h2 className="text-2xl font-bold text-gray-900">
                Menu
              </h2>

              <p className="text-gray-500 mt-2 mb-6">
                Explore the available food items.
              </p>

              {menu.length === 0 ? (
                <p className="text-gray-500 py-8">
                  No menu items available.
                </p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
                  {menu.map((item) => (
                    <div
                      key={item.id}
                      className="bg-white border border-gray-200 rounded-xl p-6"
                    >
                      <div className="flex justify-between gap-4">
                        <div>
                          <h3 className="font-bold text-lg text-gray-900">
                            {item.name}
                          </h3>

                          <p className="text-sm text-gray-500 mt-1">
                            {item.category || 'Other'}
                          </p>
                        </div>

                        <span className="font-bold text-orange-600">
                          ₹{Number(item.base_price).toFixed(2)}
                        </span>
                      </div>

                      <p className="text-gray-500 text-sm mt-4">
                        {item.description || 'No description available.'}
                      </p>

                      <p className={`text-sm mt-4 font-medium ${
                        item.is_available ? 'text-green-600' : 'text-red-500'
                      }`}>
                        {item.is_available ? 'Available' : 'Currently unavailable'}
                      </p>

                      <Link
                        to={`/compare/${item.id}`}
                        className={`inline-block mt-5 px-5 py-2 rounded-lg text-sm font-semibold ${
                          item.is_available
                            ? 'bg-orange-600 text-white hover:bg-orange-700'
                            : 'bg-gray-300 text-gray-500 pointer-events-none'
                        }`}
                        aria-disabled={!item.is_available}
                        onClick={(e) => {
                          if (!item.is_available) e.preventDefault()
                        }}
                      >
                        Compare Prices
                      </Link>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </>
        )}
      </main>
    </div>
  )
}

export default RestaurantDetails
