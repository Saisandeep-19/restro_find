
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

  const fetchRestaurants = async (
    filters: {
      search?: string
      category?: string
      min_rating?: string
    } = {
      search: search || undefined,
      category: category || undefined,
      min_rating: minRating || undefined,
    }
  ) => {
    try {
      setLoading(true)
      setError('')

      const data = await getRestaurants(filters)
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
        setError('')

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
    fetchRestaurants({})
  }

  return (
    <div className="min-h-screen overflow-x-hidden bg-[#fafafa]">

      {/* Hero Section */}
      <section className="relative overflow-hidden bg-gradient-to-br from-orange-50 via-orange-50 to-amber-100">
        <div className="mx-auto max-w-7xl px-4 py-14 text-center sm:px-6 sm:py-20 md:py-28">

          <span className="mb-6 inline-block rounded-full bg-white px-4 py-2 text-xs font-semibold text-orange-600 shadow-sm sm:mb-7 sm:px-5 sm:text-sm">
            Discover. Compare. Save.
          </span>

          <h1 className="text-4xl font-extrabold leading-tight text-gray-900 sm:text-5xl md:text-7xl">
            Find the Best
            <span className="block text-orange-600">
              Food Deals
            </span>
          </h1>

          <p className="mx-auto mt-5 max-w-2xl text-base leading-relaxed text-gray-600 sm:mt-6 sm:text-lg md:text-xl">
            Discover amazing restaurants and compare food prices across
            platforms. Find your favourite meals at the best prices.
          </p>

          <div className="mx-auto mt-8 max-w-3xl sm:mt-10">
            <SearchBar
              search={search}
              setSearch={setSearch}
              onSearch={() => fetchRestaurants()}
            />
          </div>

          <div className="mt-7 flex flex-wrap justify-center gap-x-5 gap-y-3 text-xs text-gray-600 sm:mt-8 sm:gap-6 sm:text-sm">
            <span>✓ Compare food prices</span>
            <span>✓ Discover restaurants</span>
            <span>✓ Find better deals</span>
          </div>
        </div>
      </section>

      {/* Restaurant Section */}
      <main
        id="restaurants"
        className="mx-auto max-w-7xl scroll-mt-24 px-4 py-12 sm:px-6 sm:py-16"
      >
        <div className="mb-8 flex flex-col justify-between gap-6 lg:mb-10 lg:flex-row lg:items-end">

          <div>
            <p className="text-sm font-semibold uppercase tracking-wider text-orange-600">
              Explore and discover
            </p>

            <h2 className="mt-2 text-3xl font-bold text-gray-900 sm:text-4xl">
              Explore Restaurants
            </h2>

            <p className="mt-3 text-sm text-gray-500 sm:text-base">
              Find your next favourite meal.
            </p>
          </div>

          {/* Filters */}
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:flex lg:flex-wrap">

            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-gray-700 outline-none focus:ring-2 focus:ring-orange-500 lg:w-auto"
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
              className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-gray-700 outline-none focus:ring-2 focus:ring-orange-500 lg:w-auto"
            >
              <option value="">All Ratings</option>
              <option value="3">3+ Stars</option>
              <option value="4">4+ Stars</option>
              <option value="4.5">4.5+ Stars</option>
            </select>

            <button
              onClick={() => fetchRestaurants()}
              className="w-full rounded-xl bg-orange-600 px-6 py-3 font-semibold text-white transition hover:bg-orange-700 lg:w-auto"
            >
              Apply Filters
            </button>

            <button
              onClick={clearFilters}
              className="w-full rounded-xl border border-gray-200 bg-white px-5 py-3 text-gray-600 transition hover:bg-gray-100 lg:w-auto"
            >
              Clear
            </button>
          </div>
        </div>

        {/* Results Count */}
        <div className="mb-6 flex items-center justify-between">
          <p className="text-sm text-gray-500">
            {loading
              ? 'Finding restaurants...'
              : `${restaurants.length} restaurants found`}
          </p>
        </div>

        {/* Loading */}
        {loading && (
          <div className="py-20 text-center">
            <div className="mx-auto h-10 w-10 animate-spin rounded-full border-4 border-orange-200 border-t-orange-600" />
            <p className="mt-4 text-gray-500">
              Loading restaurants...
            </p>
          </div>
        )}

        {/* Error */}
        {!loading && error && (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-center sm:p-8">
            <p className="text-red-600">{error}</p>

            <button
              onClick={() => fetchRestaurants()}
              className="mt-4 rounded-lg bg-red-600 px-5 py-2 text-white transition hover:bg-red-700"
            >
              Try Again
            </button>
          </div>
        )}

        {/* Empty State */}
        {!loading && !error && restaurants.length === 0 && (
          <div className="rounded-2xl border border-gray-200 bg-white p-8 text-center sm:p-12">
            <div className="mb-4 text-5xl">🍽️</div>

            <h3 className="text-xl font-bold text-gray-800">
              No restaurants found
            </h3>

            <p className="mt-2 text-gray-500">
              Try changing your search or filters.
            </p>
          </div>
        )}

        {/* Restaurant Cards */}
        {!loading && !error && restaurants.length > 0 && (
          <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 sm:gap-7 lg:grid-cols-3">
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
        className="scroll-mt-24 border-t border-orange-100 bg-orange-50"
      >
        <div className="mx-auto max-w-5xl px-4 py-12 text-center sm:px-6 sm:py-16">
          <h2 className="text-3xl font-bold text-gray-900">
            About RestroFind
          </h2>

          <p className="mx-auto mt-5 max-w-2xl text-sm leading-relaxed text-gray-600 sm:text-base">
            RestroFind helps you discover restaurants and compare food prices
            across different ordering platforms. Our goal is to make finding
            great food and better deals easier.
          </p>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-950 text-gray-300">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-5 px-4 py-9 sm:px-6 md:flex-row">
          <div className="text-center md:text-left">
            <h2 className="text-2xl font-bold text-orange-500">
              RestroFind.
            </h2>

            <p className="mt-2 text-sm text-gray-400">
              Compare. Save. Enjoy.
            </p>
          </div>

          <p className="text-center text-xs text-gray-500 sm:text-sm">
            © {new Date().getFullYear()} RestroFind. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  )
}

export default Home
