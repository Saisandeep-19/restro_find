
import { useState } from 'react'
import { Link } from 'react-router-dom'
import type { Restaurant } from '../types/restaurant'

interface Props {
  restaurant: Restaurant
}

function RestaurantCard({ restaurant }: Props) {
  const [imageError, setImageError] = useState(false)

  return (
    <div className="group overflow-hidden rounded-2xl border border-gray-200 bg-white transition duration-300 hover:-translate-y-1 hover:shadow-xl">

      {/* Restaurant Image */}
      <div className="relative flex h-48 items-center justify-center overflow-hidden bg-gradient-to-br from-orange-100 via-orange-50 to-amber-100">

        {restaurant.image_url && !imageError ? (
          <img
            src={restaurant.image_url}
            alt={restaurant.name}
            loading="lazy"
            onError={() => setImageError(true)}
            className="h-full w-full object-cover transition duration-500 group-hover:scale-105"
          />
        ) : (
          <span className="text-7xl transition duration-300 group-hover:scale-110">
            🍽️
          </span>
        )}

        <span className="absolute left-4 top-4 rounded-full bg-white px-3 py-1.5 text-xs font-semibold text-orange-600 shadow-sm">
          Restaurant
        </span>

        <span className="absolute right-4 top-4 rounded-lg bg-white px-3 py-1.5 text-sm font-bold text-green-700 shadow-sm">
          ★ {restaurant.rating ?? 'N/A'}
        </span>
      </div>

      {/* Card Content */}
      <div className="p-6">
        <h3 className="text-xl font-bold text-gray-900 transition group-hover:text-orange-600">
          {restaurant.name}
        </h3>

        <p className="mt-2 text-sm text-gray-500">
          <span className="mr-2">📍</span>
          {restaurant.address || 'Location unavailable'}
        </p>

        <p className="mt-4 min-h-12 line-clamp-2 leading-relaxed text-gray-600">
          {restaurant.description ||
            'Discover delicious food and compare prices across platforms.'}
        </p>

        <div className="mt-5 flex items-center justify-between border-t border-gray-100 pt-4">
          <span className="text-sm text-gray-500">
            ★ {restaurant.review_count.toLocaleString()} reviews
          </span>

          <span className="text-xs font-semibold text-orange-600">
            Compare prices
          </span>
        </div>

        <Link
          to={`/restaurants/${restaurant.id}`}
          className="mt-5 block w-full rounded-xl bg-orange-600 py-3 text-center font-semibold text-white transition hover:bg-orange-700"
        >
          View Restaurant →
        </Link>
      </div>
    </div>
  )
}

export default RestaurantCard
