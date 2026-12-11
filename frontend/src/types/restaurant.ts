
export interface Restaurant {
  id: number
  name: string
  description: string | null
  address: string | null
  latitude: number | null
  longitude: number | null
  rating: number | null
  review_count: number
}

export interface MenuItem {
  id: number
  name: string
  description: string | null
  category: string | null
  base_price: number
  is_available: boolean
}
