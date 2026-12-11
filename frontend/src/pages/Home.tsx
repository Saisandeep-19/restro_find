
import { useEffect, useState } from 'react'
import Navbar from '../components/Navbar'
import SearchBar from '../components/SearchBar'
import RestaurantCard from '../components/RestaurantCard'
import { getRestaurants } from '../services/api'
import type { Restaurant } from '../types/restaurant'

function Home() {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [minRating, setMinRating] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const fetchRestaurants = async () => {
    try {
      setLoading(true)
      setError('')

      const data = await getRestaurants({
        search: search || undefined,
        category: category || undefined,
        min_rating: minRating || undefined,
      })

      setRestaurants(data)
    } catch {
      setError('Unable to load restaurants. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRestaurants()
  }, [])

  return (
    <div className="min-h-screen bg-gray-50">
      <Navbar />

      <section className="bg-orange-50 px-6 py-20 text-center">
        <h1 className="text-4xl md:text-6xl font-bold text-gray-900">
          Find the Best Food Deals
        </h1>

        <p className="mt-5 text-lg text-gray-600">
          Discover restaurants and compare food prices across platforms.
        </p>

        <div className="mt-10">
          <SearchBar
            search={search}
            setSearch={setSearch}
            onSearch={fetchRestaurants}
          />
        </div>
      </section>

      <main className="max-w-7xl mx-auto px-6 py-12">

        <div className="flex flex-col md:flex-row justify-between gap-5 mb-8">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">
              Explore Restaurants
            </h2>
            <p className="text-gray-500 mt-1">
              Find your next favourite meal.
            </p>
          </div>

          <div className="flex flex-wrap gap-3">
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="px-4 py-3 rounded-lg border border-gray-300 bg-white"
            >
              <option value="">All Categories</option>
              <option value="Biryani">Biryani</option>
              <option value="Pizza">Pizza</option>
              <option value="Burger">Burger</option>
              <option value="Chinese">Chinese</option>
            </select>

            <select
              value={minRating}
              onChange={(e) => setMinRating(e.target.value)}
              className="px-4 py-3 rounded-lg border border-gray-300 bg-white"
            >
              <option value="">All Ratings</option>
              <option value="3">3+ Stars</option>
              <option value="4">4+ Stars</option>
              <option value="4.5">4.5+ Stars</option>
            </select>

            <button
              onClick={fetchRestaurants}
              className="px-5 py-3 bg-gray-900 text-white rounded-lg hover:bg-gray-800"
            >
              Apply Filters
            </button>
          </div>
        </div>

        {loading && (
          <p className="text-center py-12 text-gray-500">
            Loading restaurants...
          </p>
        )}

        {error && (
          <p className="text-center py-12 text-red-600">
            {error}
          </p>
        )}

        {!loading && !error && restaurants.length === 0 && (
          <p className="text-center py-12 text-gray-500">
            No restaurants found.
          </p>
        )}

        {!loading && !error && restaurants.length > 0 && (
          <>
            <p className="text-gray-500 mb-5">
              {restaurants.length} restaurants found
            </p>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {restaurants.map((restaurant) => (
                <RestaurantCard
                  key={restaurant.id}
                  restaurant={restaurant}
                />
              ))}
            </div>
          </>
        )}

      </main>
    </div>
  )
}

export default Home
