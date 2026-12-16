
import httpx
import time
from collections import OrderedDict
from threading import Lock

from backend.services.restaurant_service import calculate_distance


OVERPASS_URL = "https://ovp.dresel.systems/api-as/interpreter"

CACHE_TTL = 600
MAX_CACHE_SIZE = 100

restaurant_cache = OrderedDict()
cache_lock = Lock()


def get_osm_address(tags: dict) -> str | None:
    full_address = tags.get("addr:full")

    if full_address:
        return full_address

    parts = []

    street = tags.get("addr:street")
    house_number = tags.get("addr:housenumber")

    if street:
        parts.append(
            f"{house_number} {street}" if house_number else street
        )

    for key in ("addr:suburb", "addr:city", "addr:state"):
        value = tags.get(key)

        if value and value not in parts:
            parts.append(value)

    return ", ".join(parts) if parts else None


def get_cache_key(latitude, longitude, radius_km, limit):
    return (
        round(latitude, 5),
        round(longitude, 5),
        radius_km,
        limit,
    )


def get_cached_restaurants(key):
    with cache_lock:
        cached = restaurant_cache.get(key)

        if cached is None:
            return None

        expiry, restaurants = cached

        if time.monotonic() > expiry:
            restaurant_cache.pop(key, None)
            return None

        restaurant_cache.move_to_end(key)

        return [item.copy() for item in restaurants]


def save_restaurants_to_cache(key, restaurants):
    with cache_lock:
        restaurant_cache[key] = (
            time.monotonic() + CACHE_TTL,
            [item.copy() for item in restaurants],
        )

        restaurant_cache.move_to_end(key)

        while len(restaurant_cache) > MAX_CACHE_SIZE:
            restaurant_cache.popitem(last=False)


def discover_nearby_restaurants(
    latitude,
    longitude,
    radius_km=10,
    limit=20,
):
    cache_key = get_cache_key(
        latitude,
        longitude,
        radius_km,
        limit,
    )

    cached_restaurants = get_cached_restaurants(cache_key)

    if cached_restaurants is not None:
        print("OSM cache: using cached restaurant results")
        return cached_restaurants

    print("OSM cache: requesting fresh restaurant results")

    radius_m = int(radius_km * 1000)

    query = f"""
    [out:json][timeout:25];
    (
      node(around:{radius_m},{latitude},{longitude})["amenity"~"^(restaurant|fast_food|cafe)$"];
      way(around:{radius_m},{latitude},{longitude})["amenity"~"^(restaurant|fast_food|cafe)$"];
      relation(around:{radius_m},{latitude},{longitude})["amenity"~"^(restaurant|fast_food|cafe)$"];
    );
    out center tags;
    """

    try:
        response = httpx.post(
            OVERPASS_URL,
            data={"data": query},
            headers={
                "User-Agent": "RestroFind/1.0 (restaurant discovery project)"
            },
            timeout=35,
        )

        response.raise_for_status()
        data = response.json()

    except httpx.TimeoutException:
        raise RuntimeError(
            "Restaurant search took too long. Please try again."
        )

    except httpx.HTTPStatusError as error:
        print("Overpass status:", error.response.status_code)
        print("Overpass response:", error.response.text[:1000])

        raise RuntimeError(
            f"OpenStreetMap returned HTTP "
            f"{error.response.status_code}. Please try again later."
        )

    except httpx.RequestError:
        raise RuntimeError(
            "Could not connect to the OpenStreetMap service."
        )

    except ValueError:
        raise RuntimeError(
            "Received an invalid response from OpenStreetMap."
        )

    elements = data.get("elements", [])
    restaurants = []

    for element in elements:
        tags = element.get("tags", {})
        name = tags.get("name")

        if not name:
            continue

        if element["type"] == "node":
            lat = element.get("lat")
            lon = element.get("lon")
        else:
            center = element.get("center", {})
            lat = center.get("lat")
            lon = center.get("lon")

        if lat is None or lon is None:
            continue

        distance = calculate_distance(
            latitude,
            longitude,
            lat,
            lon,
        )

        if distance > radius_km:
            continue

        restaurants.append({
            "osm_id": f'{element["type"]}/{element["id"]}',
            "name": name,
            "address": get_osm_address(tags),
            "latitude": lat,
            "longitude": lon,
            "category": tags.get("cuisine") or tags.get("amenity"),
            "distance_km": round(distance, 2),
            "source": "OpenStreetMap",
        })

    restaurants.sort(key=lambda item: item["distance_km"])

    restaurants = restaurants[:limit]

    save_restaurants_to_cache(cache_key, restaurants)

    return restaurants
