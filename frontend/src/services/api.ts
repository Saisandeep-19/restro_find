
import axios from 'axios'
import type {
  Restaurant,
  MenuItem,
  DiscoveredRestaurant,
} from '../types/restaurant'

const api = axios.create({
  baseURL: 'http://localhost:8000',
})

export interface RestaurantFilters {
  search?: string
  category?: string
  min_rating?: string
  location?: string
  sort_by?: 'name' | 'rating'
  sort_order?: 'asc' | 'desc'
  limit?: number
  offset?: number
}

export const getRestaurants = async (
  params: RestaurantFilters = {}
) => {
  const response = await api.get<Restaurant[]>('/restaurants/', {
    params,
  })

  return response.data
}

export const getRestaurant = async (id: number) => {
  const response = await api.get<Restaurant>(`/restaurants/${id}`)
  return response.data
}

export const getRestaurantMenu = async (id: number) => {
  const response = await api.get<MenuItem[]>(`/restaurants/${id}/menu`)
  return response.data
}

export const getDiscoveredRestaurants = async (
  latitude: number,
  longitude: number,
  radiusKm: number = 10,
  limit: number = 50
) => {
  const response = await api.get<DiscoveredRestaurant[]>(
    '/restaurants/discover',
    {
      params: {
        latitude,
        longitude,
        radius_km: radiusKm,
        limit,
      },
    }
  )

  return response.data
}

export interface ComparisonResult {
  platform: string
  item_name: string
  price: string
  delivery_fee: string
  packaging_fee: string
  platform_fee: string
  tax: string
  discount: string
  offer: string | null
  coupon_code: string | null
  effective_price: string
  restaurant_url: string | null
}

export const getPriceComparison = async (
  menuItemId: number,
  couponCode?: string
) => {
  const response = await api.get<ComparisonResult[]>(
    `/comparison/${menuItemId}/`,
    {
      params: couponCode ? { coupon_code: couponCode } : {},
    }
  )

  return response.data
}

export interface AiMenuItem {
  item_name: string
  price: number
  restaurant_name: string
  restaurant_id: string | number | null
  menu_item_id: string | number | null
  restaurant_rating: number | null
  distance_km: number | null
  is_veg: boolean | null
  availability: string | null
  match_type: 'exact' | 'similar'
  match_score: number
  value_score: number
  recommendation_rank: number
  is_cheapest: boolean
}

export interface AiChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface AiRestaurant {
  restaurant_id?: string | number | null
  restaurant_name?: string
  restaurant_rating?: number | null
  distance_km?: number | null
  osm_id?: string
  name?: string
  address?: string
  category?: string
}

export interface AiChatResponse {
  reply: string
  restaurants: AiRestaurant[]
  menu_items: AiMenuItem[]
  comparisons: ComparisonResult[]
}

export const sendAiMessage = async (
  message: string,
  latitude?: number,
  longitude?: number,
  history: AiChatMessage[] = []
) => {
  const response = await api.post<AiChatResponse>('/ai/chat', {
    message,
    latitude,
    longitude,
    history,
  })

  return response.data
}

export default api
