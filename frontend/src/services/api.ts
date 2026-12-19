
import axios from 'axios'

import type {
  Restaurant,
  MenuItem,
  DiscoveredRestaurant,
} from '../types/restaurant'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
})

export interface RestaurantFilters {
  search?: string
  category?: string
  min_rating?: string
  location?: string
  sort_by?: 'name' | 'rating'
  sort_order?: 'asc' | 'desc'
}

export const getRestaurants = async (
  filters: RestaurantFilters = {}
): Promise<Restaurant[]> => {
  const response = await api.get('/restaurants/', {
    params: filters,
  })

  return response.data
}

export const getRestaurant = async (
  restaurantId: number
) => {
  const response = await api.get(
    `/restaurants/${restaurantId}`
  )

  return response.data
}

export const getRestaurantMenu = async (
  restaurantId: number
): Promise<MenuItem[]> => {
  const response = await api.get(
    `/restaurants/${restaurantId}/menu`
  )

  return response.data
}

export const getDiscoveredRestaurants = async (
  latitude: number,
  longitude: number,
  radiusKm = 10,
  limit = 50
): Promise<DiscoveredRestaurant[]> => {
  const response = await api.get('/restaurants/discover', {
    params: {
      latitude,
      longitude,
      radius_km: radiusKm,
      limit,
    },
  })

  return response.data
}

// PRICE COMPARISON

export interface ComparisonResult {
  platform: string
  item_name: string
  price: number
  delivery_fee: number
  packaging_fee: number
  platform_fee: number
  tax: number
  discount: number
  offer: string | null
  effective_price: number
  restaurant_url: string | null
  coupon_code: string | null
}

export const getPriceComparison = async (
  menuItemId: number,
  couponCode?: string
) => {
  const response = await api.get<ComparisonResult[]>(
    `/comparison/${menuItemId}`,
    {
      params: couponCode ? { coupon_code: couponCode } : {},
    }
  )

  return response.data
}

// SWIGGY SAVED ADDRESSES

export interface SwiggyAddress {
  id: string
  addressLine: string
  phoneNumber?: string
  addressCategory?: string
  addressTag?: string
}

interface SwiggyAddressResponse {
  addresses: SwiggyAddress[]
  total: number
}

export const getSwiggyAddresses = async (
  latitude: number,
  longitude: number
): Promise<SwiggyAddress[]> => {
  const response = await api.get<SwiggyAddressResponse>(
    '/swiggy/addresses',
    {
      params: {
        latitude,
        longitude,
      },
    }
  )

  return response.data.addresses || []
}

// AI CHAT

export interface AiChatMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface AiMenuItem {
  menu_item_id: string | number
  restaurant_id: string | number
  item_name: string
  restaurant_name: string
  price: number
  restaurant_rating: number | null
  distance_km: number | null
  match_type: string
  is_veg: boolean | null
  is_cheapest: boolean
  value_score: number
  recommendation_rank: number
}

export interface AiRestaurant {
  restaurant_id?: string | number
  osm_id?: string
  restaurant_name?: string
  name?: string
  restaurant_rating?: number | null
  distance_km?: number | null
  address?: string
  category?: string
}

export interface AiChatResponse {
  reply: string
  restaurants: AiRestaurant[]
  menu_items: AiMenuItem[]
  comparisons: Record<string, unknown>[]
}

export const sendAiMessage = async (
  message: string,
  latitude?: number,
  longitude?: number,
  addressId?: string,
  history: AiChatMessage[] = []
): Promise<AiChatResponse> => {
  const response = await api.post<AiChatResponse>(
    '/ai/chat',
    {
      message,
      latitude,
      longitude,
      address_id: addressId,
      history,
    }
  )

  return response.data
}

export default api
