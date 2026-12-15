
import {
  MapContainer,
  TileLayer,
  Marker,
  Popup,
  CircleMarker,
} from 'react-leaflet'
import 'leaflet/dist/leaflet.css'
import type { DiscoveredRestaurant } from '../types/restaurant'

interface RestaurantMapProps {
  latitude: number
  longitude: number
  restaurants: DiscoveredRestaurant[]
}

function RestaurantMap({
  latitude,
  longitude,
  restaurants,
}: RestaurantMapProps) {
  return (
    <MapContainer
      center={[latitude, longitude]}
      zoom={14}
      scrollWheelZoom={true}
      style={{ height: '450px', width: '100%' }}
    >
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />

      <CircleMarker
        center={[latitude, longitude]}
        radius={9}
        pathOptions={{
          color: '#ffffff',
          fillColor: '#2563eb',
          fillOpacity: 1,
          weight: 3,
        }}
      >
        <Popup>Your current location</Popup>
      </CircleMarker>

      {restaurants.map((restaurant) => (
        <Marker
          key={restaurant.osm_id}
          position={[restaurant.latitude, restaurant.longitude]}
        >
          <Popup>
            <strong>{restaurant.name}</strong>
            <br />
            {restaurant.category || 'Restaurant'}
            <br />
            {restaurant.distance_km} km away
            <br />
            {restaurant.address || 'Address not available'}
            <br />
            <a
              href={`https://www.openstreetmap.org/${restaurant.osm_id}`}
              target="_blank"
              rel="noreferrer"
            >
              View on OpenStreetMap
            </a>
          </Popup>
        </Marker>
      ))}
    </MapContainer>
  )
}

export default RestaurantMap
