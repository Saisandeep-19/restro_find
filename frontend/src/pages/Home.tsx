
import { useCallback, useEffect, useState } from 'react'

import AIChat from '../components/AIChat'
import SearchBar from '../components/SearchBar'
import RestaurantCard from '../components/RestaurantCard'
import RestaurantMap from '../components/RestaurantMap'

import {
  getRestaurants,
  getDiscoveredRestaurants,
  getSwiggyAddresses,
  type RestaurantFilters,
  type SwiggyAddress,
} from '../services/api'

import type {
  DiscoveredRestaurant,
  Restaurant,
} from '../types/restaurant'

function Home() {
  const [restaurants, setRestaurants] = useState<Restaurant[]>([])
  const [discoveredRestaurants, setDiscoveredRestaurants] =
    useState<DiscoveredRestaurant[]>([])

  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [minRating, setMinRating] = useState('')
  const [location, setLocation] = useState('')
  const [sortBy, setSortBy] = useState<'name' | 'rating'>('name')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc')

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [locationLoading, setLocationLoading] = useState(false)
  const [locationError, setLocationError] = useState('')
  const [nearbyMode, setNearbyMode] = useState(false)

  const [currentLocation, setCurrentLocation] = useState<{
    latitude: number
    longitude: number
  } | null>(null)

  // SWIGGY ADDRESS STATE

  const [swiggyAddresses, setSwiggyAddresses] =
    useState<SwiggyAddress[]>([])

  const [selectedSwiggyAddressId, setSelectedSwiggyAddressId] =
    useState('')

  const [swiggyAddressLoading, setSwiggyAddressLoading] =
    useState(false)

  const [swiggyAddressError, setSwiggyAddressError] =
    useState('')

  const fetchRestaurants = useCallback(
    async (filters: RestaurantFilters = {}) => {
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
    },
    []
  )

  useEffect(() => {
    let cancelled = false

    const loadInitialRestaurants = async () => {
      try {
        const data = await getRestaurants({})

        if (!cancelled) {
          setRestaurants(data)
        }
      } catch {
        if (!cancelled) {
          setError('Unable to load restaurants. Please try again.')
        }
      } finally {
        if (!cancelled) {
          setLoading(false)
        }
      }
    }

    loadInitialRestaurants()

    return () => {
      cancelled = true
    }
  }, [])

  // LOAD SWIGGY ADDRESSES AFTER GPS IS AVAILABLE

  useEffect(() => {
    if (!currentLocation) return

    let cancelled = false

    const loadSwiggyAddresses = async () => {
      setSwiggyAddressLoading(true)
      setSwiggyAddressError('')
      setSwiggyAddresses([])
      setSelectedSwiggyAddressId('')

      try {
        const addresses = await getSwiggyAddresses(
          currentLocation.latitude,
          currentLocation.longitude
        )

        if (cancelled) return

        setSwiggyAddresses(addresses)

        if (addresses.length === 0) {
          setSwiggyAddressError(
            'No saved Swiggy addresses were found.'
          )
        }
      } catch (error) {
        console.error('Swiggy address loading error:', error)

        if (!cancelled) {
          setSwiggyAddressError(
            'Unable to load saved Swiggy addresses. Please try again.'
          )
        }
      } finally {
        if (!cancelled) {
          setSwiggyAddressLoading(false)
        }
      }
    }

    loadSwiggyAddresses()

    return () => {
      cancelled = true
    }
  }, [currentLocation])

  const applyFilters = () => {
    setNearbyMode(false)
    setLocationError('')
    setDiscoveredRestaurants([])

    fetchRestaurants({
      search: search.trim() || undefined,
      category: category || undefined,
      min_rating: minRating || undefined,
      location: location.trim() || undefined,
      sort_by: sortBy,
      sort_order: sortOrder,
    })
  }

  const clearFilters = () => {
    setSearch('')
    setCategory('')
    setMinRating('')
    setLocation('')
    setSortBy('name')
    setSortOrder('asc')
    setNearbyMode(false)
    setLocationError('')
    setDiscoveredRestaurants([])

    fetchRestaurants({})
  }

  const handleUseMyLocation = () => {
    if (!navigator.geolocation) {
      setLocationError('Geolocation is not supported by your browser.')
      return
    }

    setLocationLoading(true)
    setLocationError('')
    setError('')
    setNearbyMode(false)
    setDiscoveredRestaurants([])

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const latitude = position.coords.latitude
        const longitude = position.coords.longitude

        // Keep GPS coordinates separate from the Swiggy address.

        setCurrentLocation({ latitude, longitude })

        try {
          const data = await getDiscoveredRestaurants(
            latitude,
            longitude,
            10,
            50
          )

          setDiscoveredRestaurants(data)
          setNearbyMode(true)
        } catch (error) {
          console.error('OSM discovery error:', error)

          setLocationError(
            'Unable to discover nearby restaurants. Please try again.'
          )
        } finally {
          setLocationLoading(false)
        }
      },
      (error) => {
        console.error('GPS error:', error)

        setLocationError(
          error.code === error.PERMISSION_DENIED
            ? 'Please allow location access to find nearby restaurants.'
            : 'Unable to get your location. Please try again.'
        )

        setLocationLoading(false)
      },
      {
        enableHighAccuracy: true,
        timeout: 15000,
        maximumAge: 60000,
      }
    )
  }

  return (
    <div className="min-h-screen overflow-x-hidden bg-[#fafafa]">
      {/* HERO SECTION */}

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
              onSearch={applyFilters}
            />
          </div>

          {/* GPS LOCATION BUTTON */}

          <div className="mt-5">
            <button
              onClick={handleUseMyLocation}
              disabled={locationLoading}
              className="rounded-xl border border-orange-300 bg-white px-6 py-3 font-semibold text-orange-700 shadow-sm transition hover:bg-orange-50 disabled:opacity-60"
            >
              {locationLoading
                ? 'Finding your location...'
                : '📍 Use My Location'}
            </button>
          </div>

          {locationError && (
            <p className="mx-auto mt-3 max-w-xl text-sm text-red-600">
              {locationError}
            </p>
          )}

          <div className="mt-7 flex flex-wrap justify-center gap-x-5 gap-y-3 text-xs text-gray-600 sm:mt-8 sm:gap-6 sm:text-sm">
            <span>✓ Compare food prices</span>
            <span>✓ Discover restaurants</span>
            <span>✓ Find better deals</span>
          </div>
        </div>
      </section>

      {/* AI ASSISTANT */}

      <AIChat
        location={currentLocation}
        swiggyAddresses={swiggyAddresses}
        selectedSwiggyAddressId={selectedSwiggyAddressId}
        onSwiggyAddressChange={setSelectedSwiggyAddressId}
        swiggyAddressLoading={swiggyAddressLoading}
        swiggyAddressError={swiggyAddressError}
        onUseLocation={handleUseMyLocation}
      />

      {/* RESTAURANT SECTION */}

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
              {nearbyMode
                ? 'Nearby Restaurants'
                : 'Explore Restaurants'}
            </h2>

            <p className="mt-3 text-sm text-gray-500 sm:text-base">
              {nearbyMode
                ? 'Restaurants near your current location, discovered using OpenStreetMap.'
                : 'Find your next favourite meal.'}
            </p>
          </div>

          {/* FILTERS */}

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

            <input
              type="text"
              value={location}
              onChange={(e) => setLocation(e.target.value)}
              placeholder="Enter location"
              className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-gray-700 outline-none focus:ring-2 focus:ring-orange-500 lg:w-40"
            />

            <select
              value={sortBy}
              onChange={(e) =>
                setSortBy(e.target.value as 'name' | 'rating')
              }
              className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-gray-700 outline-none focus:ring-2 focus:ring-orange-500 lg:w-auto"
            >
              <option value="name">Sort by Name</option>
              <option value="rating">Sort by Rating</option>
            </select>

            <select
              value={sortOrder}
              onChange={(e) =>
                setSortOrder(e.target.value as 'asc' | 'desc')
              }
              className="w-full rounded-xl border border-gray-200 bg-white px-4 py-3 text-gray-700 outline-none focus:ring-2 focus:ring-orange-500 lg:w-auto"
            >
              <option value="asc">
                {sortBy === 'rating' ? 'Lowest First' : 'A to Z'}
              </option>
              <option value="desc">
                {sortBy === 'rating' ? 'Highest First' : 'Z to A'}
              </option>
            </select>

            <button
              onClick={applyFilters}
              disabled={loading || locationLoading}
              className="w-full rounded-xl bg-orange-600 px-6 py-3 font-semibold text-white transition hover:bg-orange-700 disabled:opacity-60 lg:w-auto"
            >
              Apply Filters
            </button>

            <button
              onClick={clearFilters}
              disabled={loading || locationLoading}
              className="w-full rounded-xl border border-gray-200 bg-white px-5 py-3 text-gray-600 transition hover:bg-gray-100 disabled:opacity-60 lg:w-auto"
            >
              Clear
            </button>
          </div>
        </div>

        {/* RESULTS COUNT */}

        <div className="mb-6 flex items-center justify-between">
          <p className="text-sm text-gray-500">
            {loading || locationLoading
              ? 'Finding restaurants...'
              : nearbyMode
                ? `${discoveredRestaurants.length} nearby restaurants found`
                : `${restaurants.length} restaurants found`}
          </p>
        </div>

        {/* LOADING */}

        {(loading || locationLoading) && (
          <div className="py-20 text-center">
            <div className="mx-auto h-10 w-10 animate-spin rounded-full border-4 border-orange-200 border-t-orange-600" />
            <p className="mt-4 text-gray-500">
              {locationLoading
                ? 'Finding nearby restaurants...'
                : 'Loading restaurants...'}
            </p>
          </div>
        )}

        {/* DATABASE ERROR */}

        {!loading && !locationLoading && error && !nearbyMode && (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-6 text-center sm:p-8">
            <p className="text-red-600">{error}</p>

            <button
              onClick={applyFilters}
              className="mt-4 rounded-lg bg-red-600 px-5 py-2 text-white transition hover:bg-red-700"
            >
              Try Again
            </button>
          </div>
        )}

        {/* NEARBY RESTAURANTS MAP */}

        {!loading && !locationLoading && nearbyMode && currentLocation && (
          <div className="mb-8 overflow-hidden rounded-2xl border border-gray-200 shadow-sm">
            <RestaurantMap
              key={`${currentLocation.latitude}-${currentLocation.longitude}`}
              latitude={currentLocation.latitude}
              longitude={currentLocation.longitude}
              restaurants={discoveredRestaurants}
            />
          </div>
        )}

        {/* OSM EMPTY STATE */}

        {!loading &&
          !locationLoading &&
          nearbyMode &&
          discoveredRestaurants.length === 0 && (
            <div className="rounded-2xl border border-gray-200 bg-white p-8 text-center sm:p-12">
              <div className="mb-4 text-5xl">🍽️</div>

              <h3 className="text-xl font-bold text-gray-800">
                No nearby restaurants found
              </h3>

              <p className="mt-2 text-gray-500">
                Try searching again or increasing the search radius later.
              </p>
            </div>
          )}

        {/* OSM DISCOVERED RESTAURANT CARDS */}

        {!loading &&
          !locationLoading &&
          nearbyMode &&
          discoveredRestaurants.length > 0 && (
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 sm:gap-7 lg:grid-cols-3">
              {discoveredRestaurants.map((restaurant) => (
                <div
                  key={restaurant.osm_id}
                  className="rounded-2xl border border-gray-200 bg-white p-5 shadow-sm transition hover:-translate-y-1 hover:shadow-md"
                >
                  <div className="mb-3 flex items-start justify-between gap-2">
                    <h3 className="text-lg font-bold text-gray-900">
                      {restaurant.name}
                    </h3>

                    <span className="shrink-0 rounded-full bg-orange-50 px-3 py-1 text-xs font-semibold text-orange-600">
                      {restaurant.distance_km} km
                    </span>
                  </div>

                  <p className="text-sm text-gray-500">
                    {restaurant.address || 'Address not available'}
                  </p>

                  <div className="mt-4 flex flex-wrap items-center gap-2">
                    <span className="rounded-lg bg-gray-100 px-3 py-1 text-xs text-gray-700">
                      {restaurant.category || 'Restaurant'}
                    </span>

                    <span className="rounded-lg bg-green-50 px-3 py-1 text-xs text-green-700">
                      OpenStreetMap
                    </span>
                  </div>

                  <a
                    href={`https://www.openstreetmap.org/${restaurant.osm_id}`}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="mt-5 inline-block text-sm font-semibold text-orange-600 hover:text-orange-700"
                  >
                    View on OpenStreetMap →
                  </a>
                </div>
              ))}
            </div>
          )}

        {/* DATABASE EMPTY STATE */}

        {!loading &&
          !locationLoading &&
          !nearbyMode &&
          !error &&
          restaurants.length === 0 && (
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

        {/* DATABASE RESTAURANT CARDS */}

        {!loading &&
          !locationLoading &&
          !nearbyMode &&
          !error &&
          restaurants.length > 0 && (
            <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 sm:gap-7 lg:grid-cols-3">
              {restaurants.map((restaurant) => (
                <div key={restaurant.id}>
                  <RestaurantCard restaurant={restaurant} />
                </div>
              ))}
            </div>
          )}

        {/* OSM ATTRIBUTION */}

        {nearbyMode && (
          <p className="mt-8 text-center text-xs text-gray-500">
            Map and restaurant data ©{' '}
            <a
              href="https://www.openstreetmap.org/copyright"
              target="_blank"
              rel="noopener noreferrer"
              className="underline hover:text-orange-600"
            >
              OpenStreetMap contributors
            </a>
          </p>
        )}
      </main>

      {/* ABOUT SECTION */}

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

      {/* FOOTER */}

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
