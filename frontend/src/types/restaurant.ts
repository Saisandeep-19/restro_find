
export interface Restaurant {
  id: number
  name: string
  description: string | null
  address: string | null
  latitude: number | null
  longitude: number | null
  rating: number | null
  review_count: number
  image_url: string | null
}

export interface MenuItem {
  id: number
  name: string
  description: string | null
  category: string | null
  base_price: number
  is_available: boolean
  image_url: string | null
}


export interface DiscoveredRestaurant {
  osm_id: string
  name: string
  address: string | null
  latitude: number
  longitude: number
  category: string | null
  distance_km: number
  source: string
}
