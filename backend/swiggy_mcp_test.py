
import asyncio
import base64
import hashlib
import secrets
import webbrowser
import json
import time
import ctypes
from ctypes import wintypes
from pathlib import Path

import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlencode, urlparse, parse_qs


BASE_URL = "https://mcp.swiggy.com"
FOOD_URL = f"{BASE_URL}/food"
REDIRECT_URI = "http://localhost:8765/callback"

TOKEN_FILE = Path(__file__).with_name("swiggy_tokens.dat")

callback_data = {}


# ---------------- WINDOWS DPAPI ----------------

class DATA_BLOB(ctypes.Structure):
    _fields_ = [
        ("cbData", wintypes.DWORD),
        ("pbData", ctypes.POINTER(ctypes.c_ubyte))
    ]


crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

crypt32.CryptProtectData.argtypes = [
    ctypes.POINTER(DATA_BLOB),
    wintypes.LPCWSTR,
    ctypes.POINTER(DATA_BLOB),
    wintypes.LPVOID,
    wintypes.LPVOID,
    wintypes.DWORD,
    ctypes.POINTER(DATA_BLOB)
]
crypt32.CryptProtectData.restype = wintypes.BOOL

crypt32.CryptUnprotectData.argtypes = [
    ctypes.POINTER(DATA_BLOB),
    ctypes.POINTER(wintypes.LPWSTR),
    ctypes.POINTER(DATA_BLOB),
    wintypes.LPVOID,
    wintypes.LPVOID,
    wintypes.DWORD,
    ctypes.POINTER(DATA_BLOB)
]
crypt32.CryptUnprotectData.restype = wintypes.BOOL

kernel32.LocalFree.argtypes = [ctypes.c_void_p]
kernel32.LocalFree.restype = ctypes.c_void_p


def make_blob(data):

    buffer = ctypes.create_string_buffer(data)

    blob = DATA_BLOB(
        len(data),
        ctypes.cast(
            buffer,
            ctypes.POINTER(ctypes.c_ubyte)
        )
    )

    return blob, buffer


def save_tokens(token_data):

    raw_data = json.dumps(token_data).encode("utf-8")

    input_blob, input_buffer = make_blob(raw_data)
    output_blob = DATA_BLOB()

    success = crypt32.CryptProtectData(
        ctypes.byref(input_blob),
        "RestroFind Swiggy OAuth Tokens",
        None,
        None,
        None,
        0,
        ctypes.byref(output_blob)
    )

    if not success:
        raise ctypes.WinError(ctypes.get_last_error())

    try:
        encrypted_data = ctypes.string_at(
            output_blob.pbData,
            output_blob.cbData
        )

        TOKEN_FILE.write_bytes(encrypted_data)

    finally:
        kernel32.LocalFree(output_blob.pbData)

    print("\nTokens saved in encrypted local storage.")


def load_tokens():

    if not TOKEN_FILE.exists():
        return None

    encrypted_data = TOKEN_FILE.read_bytes()

    input_blob, input_buffer = make_blob(encrypted_data)
    output_blob = DATA_BLOB()
    description = wintypes.LPWSTR()

    success = crypt32.CryptUnprotectData(
        ctypes.byref(input_blob),
        ctypes.byref(description),
        None,
        None,
        None,
        0,
        ctypes.byref(output_blob)
    )

    if not success:
        raise ctypes.WinError(ctypes.get_last_error())

    try:
        decrypted_data = ctypes.string_at(
            output_blob.pbData,
            output_blob.cbData
        )

        return json.loads(decrypted_data.decode("utf-8"))

    finally:
        kernel32.LocalFree(output_blob.pbData)

        if description:
            kernel32.LocalFree(description)


# ---------------- OAUTH CALLBACK ----------------

class CallbackHandler(BaseHTTPRequestHandler):

    def do_GET(self):

        query = parse_qs(urlparse(self.path).query)

        callback_data["code"] = query.get("code", [None])[0]
        callback_data["state"] = query.get("state", [None])[0]
        callback_data["error"] = query.get("error", [None])[0]

        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()

        self.wfile.write(
            b"<h2>Swiggy login completed. You can close this window.</h2>"
        )

    def log_message(self, format, *args):
        pass


# ---------------- OAUTH LOGIN ----------------

def authenticate():

    print("\nStarting Swiggy login...")

    registration = httpx.post(
        f"{BASE_URL}/auth/register",
        json={
            "client_name": "RestroFind Local",
            "redirect_uris": [REDIRECT_URI],
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
            "token_endpoint_auth_method": "none"
        },
        timeout=30
    )

    registration.raise_for_status()

    client_id = registration.json()["client_id"]

    verifier = secrets.token_urlsafe(64)

    challenge = base64.urlsafe_b64encode(
        hashlib.sha256(verifier.encode()).digest()
    ).decode().rstrip("=")

    state = secrets.token_urlsafe(32)

    params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": REDIRECT_URI,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "state": state,
        "scope": "mcp:tools"
    }

    auth_url = f"{BASE_URL}/auth/authorize?" + urlencode(params)

    callback_data.clear()

    server = HTTPServer(("localhost", 8765), CallbackHandler)

    print("\nOpening Swiggy login...")
    webbrowser.open(auth_url)

    print("Complete the phone/OTP login in your browser.")

    server.handle_request()
    server.server_close()

    if callback_data.get("error"):
        raise Exception(
            f"Swiggy authorization failed: {callback_data['error']}"
        )

    if callback_data.get("state") != state:
        raise Exception("Invalid OAuth state.")

    code = callback_data.get("code")

    if not code:
        raise Exception("Authorization code was not received.")

    response = httpx.post(
        f"{BASE_URL}/auth/token",
        json={
            "grant_type": "authorization_code",
            "code": code,
            "code_verifier": verifier,
            "redirect_uri": REDIRECT_URI
        },
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    tokens = {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_at": time.time() + data["expires_in"]
    }

    save_tokens(tokens)

    print("\nSwiggy login successful!")

    return tokens


# ---------------- TOKEN REFRESH ----------------

def refresh_tokens(tokens):

    print("\nRefreshing Swiggy session...")

    response = httpx.post(
        f"{BASE_URL}/auth/token",
        json={
            "grant_type": "refresh_token",
            "refresh_token": tokens["refresh_token"]
        },
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    updated_tokens = {
        "access_token": data["access_token"],
        "refresh_token": data.get(
            "refresh_token",
            tokens["refresh_token"]
        ),
        "expires_at": time.time() + data["expires_in"]
    }

    save_tokens(updated_tokens)

    print("Swiggy session refreshed successfully.")

    return updated_tokens


# ---------------- GET ACCESS TOKEN ----------------

def get_access_token():

    tokens = load_tokens()

    if tokens:

        if tokens["expires_at"] > time.time() + 60:

            print("\nUsing saved Swiggy session.")

            return tokens["access_token"]

        try:

            tokens = refresh_tokens(tokens)

            return tokens["access_token"]

        except Exception as error:

            print("\nSaved session could not be refreshed.")
            print("Reason:", str(error))
            print("Starting a new login...")

    tokens = authenticate()

    return tokens["access_token"]


# ---------------- SWIGGY MCP CONNECTION ----------------


async def connect_swiggy(access_token, latitude, longitude, query):

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    print("\nConnecting to Swiggy Food MCP...")

    async with streamablehttp_client(
        FOOD_URL,
        headers=headers
    ) as (read_stream, write_stream, _):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            print("Connection successful!")

            # Get saved Swiggy delivery addresses
            print("\nFetching saved Swiggy addresses...")

            address_result = await session.call_tool(
                "get_addresses",
                arguments={
                    "latitude": latitude,
                    "longitude": longitude
                }
            )

            if address_result.isError:
                print("Address lookup failed:")
                for item in address_result.content:
                    if hasattr(item, "text"):
                        print(item.text)
                return

            data = address_result.structuredContent

            if not data:
                print("No structured address data returned.")
                return

            if "data" in data:
                data = data["data"]

            addresses = data.get("addresses", [])

            if not addresses:
                print("\nNo saved Swiggy addresses found.")
                print(json.dumps(data, indent=2, ensure_ascii=False))
                return

            print("\nYOUR SAVED ADDRESSES")
            print("=" * 40)

            for i, address in enumerate(addresses):
                print(
                    f"\n{i + 1}. "
                    f"{address.get('addressTag', 'Saved address')}"
                )
                print(
                    f"   Category: "
                    f"{address.get('addressCategory', 'N/A')}"
                )
                print(
                    f"   Address: "
                    f"{address.get('addressLine', 'N/A')}"
                )

            choice = int(input("\nSelect your delivery address number: "))

            if choice < 1 or choice > len(addresses):
                print("Invalid address selection.")
                return

            address_id = addresses[choice - 1]["id"]

            print("\nSearching Swiggy menu...")
            print("=" * 40)

            result = await session.call_tool(
                "search_menu",
                arguments={
                    "query": query,
                    "addressId": address_id
                }
            )

            if result.isError:
                print("\nMenu search failed:")
                for item in result.content:
                    if hasattr(item, "text"):
                        print(item.text)
                return

            if result.structuredContent:
                print(json.dumps(
                    result.structuredContent,
                    indent=2,
                    ensure_ascii=False
                ))
            else:
                for item in result.content:
                    if hasattr(item, "text"):
                        print(item.text)

            print("\nMenu search completed.")
            
            restaurant_id = input(
                "\nEnter a restaurant ID to inspect its dish details: "
            ).strip()

            print("\nFetching restaurant-specific dish details...")

            detail_result = await session.call_tool(
                "search_menu",
                arguments={
                    "query": query,
                    "addressId": address_id,
                    "restaurantIdOfAddedItem": restaurant_id
                }
            )

            if detail_result.isError:
                print("Detail search failed:")
                for item in detail_result.content:
                    if hasattr(item, "text"):
                        print(item.text)
                return

            if detail_result.structuredContent:
                print(json.dumps(
                    detail_result.structuredContent,
                    indent=2,
                    ensure_ascii=False
                ))
            else:
                for item in detail_result.content:
                    if hasattr(item, "text"):
                        print(item.text)




# ---------------- MAIN ----------------

def main():

    try:

        print("RESTROFIND - SWIGGY LIVE SEARCH TEST")

        latitude = float(
            input("\nEnter your current GPS latitude: ")
        )

        longitude = float(
            input("Enter your current GPS longitude: ")
        )

        query = input(
            "Enter cuisine or restaurant to search: "
        ).strip()

        if not query:
            raise ValueError("Search query cannot be empty.")

        access_token = get_access_token()

        asyncio.run(
            connect_swiggy(
                access_token,
                latitude,
                longitude,
                query
            )
        )

    except Exception as error:

        print("\nERROR:", str(error))
        print("\nCheck the error before retrying.")


if __name__ == "__main__":
    main()
