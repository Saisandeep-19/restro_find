import { Link } from 'react-router-dom'
import type { Restaurant } from '../types/restaurant'

interface Props {
  restaurant: Restaurant
}

function RestaurantCard({ restaurant }: Props) {
  return (
    <div className="bg-white rounded-2xl border border-gray-200 p-6 shadow-sm hover:shadow-md transition">

      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-xl font-bold text-gray-900">
            {restaurant.name}
          </h2>

          <p className="text-sm text-gray-500 mt-2">
            {restaurant.address || 'Location unavailable'}
          </p>
        </div>

        <span className="bg-green-100 text-green-700 px-3 py-1 rounded-lg text-sm font-semibold">
          ★ {restaurant.rating ?? 'N/A'}
        </span>
      </div>

      <p className="text-gray-600 mt-4">
        {restaurant.description || 'No description available.'}
      </p>

      <p className="text-sm text-gray-500 mt-5">
        {restaurant.review_count} reviews
      </p>

      <Link
        to={`/restaurants/${restaurant.id}`}
        className="mt-5 block w-full bg-orange-600 text-white py-3 rounded-lg text-center hover:bg-orange-700 transition"
        >
        View Restaurant
      </Link>

    </div>
  )
}

export default RestaurantCard
