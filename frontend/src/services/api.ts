
import axios from 'axios'
import type { Restaurant } from '../types/restaurant'
import type { MenuItem } from '../types/restaurant'

const api = axios.create({
  baseURL: 'http://localhost:8000',
})

export const getRestaurants = async (params = {}) => {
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

export default api
