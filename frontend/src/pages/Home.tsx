
import { useEffect, useState } from 'react'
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
    const loadRestaurants = async () => {
      try {
        setLoading(true)
        const data = await getRestaurants()
        setRestaurants(data)
      } catch {
        setError('Unable to load restaurants. Please try again.')
      } finally {
        setLoading(false)
      }
    }

    loadRestaurants()
  }, [])

  const clearFilters = () => {
    setSearch('')
    setCategory('')
    setMinRating('')
    setTimeout(() => {
      // Fetch all restaurants after clearing filters.
      getRestaurants()
        .then(setRestaurants)
        .catch(() => setError('Unable to load restaurants. Please try again.'))
    }, 0)
  }

  return (
    <div className="min-h-screen bg-[#fafafa]">

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-orange-50 via-orange-50 to-amber-100">
        <div className="max-w-7xl mx-auto px-6 py-20 md:py-28 text-center">

          <span className="inline-block bg-white text-orange-600 px-5 py-2 rounded-full text-sm font-semibold shadow-sm mb-7">
            Discover. Compare. Save.
          </span>

          <h1 className="text-4xl sm:text-5xl md:text-7xl font-extrabold text-gray-900 leading-tight">
            Find the Best
            <span className="block text-orange-600">
              Food Deals
            </span>
          </h1>

          <p className="max-w-2xl mx-auto mt-6 text-base md:text-xl text-gray-600 leading-relaxed">
            Discover amazing restaurants and compare food prices across
            platforms. Find your favourite meals at the best prices.
          </p>

          <div className="mt-10 max-w-3xl mx-auto">
            <SearchBar
              search={search}
              setSearch={setSearch}
              onSearch={fetchRestaurants}
            />
          </div>

          <div className="mt-8 flex flex-wrap justify-center gap-6 text-sm text-gray-600">
            <span>✓ Compare food prices</span>
            <span>✓ Discover restaurants</span>
            <span>✓ Find better deals</span>
          </div>
        </div>
      </section>

      {/* Restaurant Section */}
      <main
        id="restaurants"
        className="max-w-7xl mx-auto px-6 py-16"
      >
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6 mb-10">

          <div>
            <p className="text-orange-600 font-semibold text-sm uppercase tracking-wider">
              Explore and discover
            </p>

            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mt-2">
              Explore Restaurants
            </h2>

            <p className="text-gray-500 mt-3">
              Find your next favourite meal.
            </p>
          </div>

          {/* Filters */}
          <div className="flex flex-col sm:flex-row flex-wrap gap-3">

            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="px-4 py-3 rounded-xl border border-gray-200 bg-white text-gray-700 outline-none focus:ring-2 focus:ring-orange-500"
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
              className="px-4 py-3 rounded-xl border border-gray-200 bg-white text-gray-700 outline-none focus:ring-2 focus:ring-orange-500"
            >
              <option value="">All Ratings</option>
              <option value="3">3+ Stars</option>
              <option value="4">4+ Stars</option>
              <option value="4.5">4.5+ Stars</option>
            </select>

            <button
              onClick={fetchRestaurants}
              className="px-6 py-3 bg-orange-600 text-white rounded-xl font-semibold hover:bg-orange-700 transition"
            >
              Apply Filters
            </button>

            <button
              onClick={clearFilters}
              className="px-5 py-3 bg-white border border-gray-200 text-gray-600 rounded-xl hover:bg-gray-100 transition"
            >
              Clear
            </button>
          </div>
        </div>

        {/* Results */}
        <div className="flex items-center justify-between mb-6">
          <p className="text-gray-500 text-sm">
            {loading ? 'Finding restaurants...' : `${restaurants.length} restaurants found`}
          </p>
        </div>

        {loading && (
          <div className="py-20 text-center">
            <div className="w-10 h-10 border-4 border-orange-200 border-t-orange-600 rounded-full animate-spin mx-auto" />
            <p className="mt-4 text-gray-500">
              Loading restaurants...
            </p>
          </div>
        )}

        {!loading && error && (
          <div className="bg-red-50 border border-red-200 rounded-2xl p-8 text-center">
            <p className="text-red-600">{error}</p>
            <button
              onClick={fetchRestaurants}
              className="mt-4 px-5 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700"
            >
              Try Again
            </button>
          </div>
        )}

        {!loading && !error && restaurants.length === 0 && (
          <div className="bg-white border border-gray-200 rounded-2xl p-12 text-center">
            <div className="text-5xl mb-4">🍽️</div>
            <h3 className="text-xl font-bold text-gray-800">
              No restaurants found
            </h3>
            <p className="text-gray-500 mt-2">
              Try changing your search or filters.
            </p>
          </div>
        )}

        {!loading && !error && restaurants.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-7">
            {restaurants.map((restaurant) => (
              <RestaurantCard
                key={restaurant.id}
                restaurant={restaurant}
              />
            ))}
          </div>
        )}
      </main>

      {/* About Section */}
      <section
        id="about"
        className="bg-orange-50 border-t border-orange-100"
      >
        <div className="max-w-5xl mx-auto px-6 py-16 text-center">
          <h2 className="text-3xl font-bold text-gray-900">
            About RestroFind
          </h2>

          <p className="max-w-2xl mx-auto mt-5 text-gray-600 leading-relaxed">
            RestroFind helps you discover restaurants and compare food prices
            across different ordering platforms. Our goal is to make finding
            great food and better deals easier.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-950 text-gray-300">
        <div className="max-w-7xl mx-auto px-6 py-10 flex flex-col md:flex-row justify-between items-center gap-5">

          <div>
            <h2 className="text-2xl font-bold text-orange-500">
              RestroFind.
            </h2>
            <p className="text-sm text-gray-400 mt-2">
              Compare. Save. Enjoy.
            </p>
          </div>

          <p className="text-sm text-gray-500 text-center">
            © {new Date().getFullYear()} RestroFind. All rights reserved.
          </p>

        </div>
      </footer>

    </div>
  )
}

export default Home
