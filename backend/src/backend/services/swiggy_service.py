
import asyncio
import base64
import asyncio
import base64
import ctypes
import hashlib
import json
import secrets
import threading
import time
import webbrowser
import os
import sys

from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlencode, urlparse, parse_qs

import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

if sys.platform == "win32":
    from ctypes import wintypes
import httpx

from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client


BASE_URL = "https://mcp.swiggy.com"
FOOD_URL = f"{BASE_URL}/food"
REDIRECT_URI = "http://localhost:8765/callback"

# Reuse the token file created by swiggy_mcp_test.py
TOKEN_FILE = Path(__file__).resolve().parents[3] / "swiggy_tokens.dat"

callback_data = {}
token_lock = threading.Lock()


# ---------------- WINDOWS DPAPI ----------------

if sys.platform == "win32":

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
        ctypes.cast(buffer, ctypes.POINTER(ctypes.c_ubyte))
    )

    return blob, buffer


def save_tokens(token_data):
    if sys.platform != "win32":
        raise RuntimeError(
            "Swiggy token storage is not configured on this platform."
        )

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
        TOKEN_FILE.write_bytes(
            ctypes.string_at(output_blob.pbData, output_blob.cbData)
        )
    finally:
        kernel32.LocalFree(output_blob.pbData)


def load_tokens():
    if sys.platform != "win32":
        return None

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
        raw_data = ctypes.string_at(
            output_blob.pbData,
            output_blob.cbData
        )
        return json.loads(raw_data.decode("utf-8"))
    finally:
        kernel32.LocalFree(output_blob.pbData)

        if description:
            kernel32.LocalFree(description)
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
        raw_data = ctypes.string_at(
            output_blob.pbData,
            output_blob.cbData
        )
        return json.loads(raw_data.decode("utf-8"))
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
    server.timeout = 300

    try:
        webbrowser.open(auth_url)
        server.handle_request()
    finally:
        server.server_close()

    if callback_data.get("error"):
        raise RuntimeError(
            f"Swiggy authorization failed: {callback_data['error']}"
        )

    if callback_data.get("state") != state:
        raise RuntimeError("Invalid OAuth state.")

    code = callback_data.get("code")

    if not code:
        raise RuntimeError("Authorization code was not received.")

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
    return tokens


# ---------------- TOKEN REFRESH ----------------

def refresh_tokens(tokens):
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
    return updated_tokens


def get_access_token():
    if sys.platform != "win32":
        raise RuntimeError(
            "Swiggy authentication is currently available only "
            "in the local Windows environment."
        )

    with token_lock:
        tokens = load_tokens()

        if tokens:
            if tokens["expires_at"] > time.time() + 60:
                return tokens["access_token"]

            try:
                tokens = refresh_tokens(tokens)
                return tokens["access_token"]
            except Exception:
                pass

        tokens = authenticate()
        return tokens["access_token"]

# ---------------- MCP HELPERS ----------------

def extract_result(result):
    if result.isError:
        messages = [
            item.text
            for item in result.content
            if hasattr(item, "text")
        ]
        raise RuntimeError(
            "\n".join(messages) or "Swiggy MCP request failed."
        )

    if result.structuredContent:
        data = result.structuredContent
        if isinstance(data, dict) and "data" in data:
            return data["data"]
        return data

    for item in result.content:
        if hasattr(item, "text"):
            try:
                return json.loads(item.text)
            except json.JSONDecodeError:
                return {"message": item.text}

    return {}


async def call_swiggy_tool(tool_name, arguments):
    access_token = await asyncio.to_thread(get_access_token)

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    async with streamablehttp_client(
        FOOD_URL,
        headers=headers
    ) as (read_stream, write_stream, _):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            result = await session.call_tool(
                tool_name,
                arguments=arguments
            )

            return extract_result(result)


# ---------------- PUBLIC SERVICE FUNCTIONS ----------------

async def get_saved_addresses(latitude, longitude):
    result = await call_swiggy_tool(
        "get_addresses",
        {
            "latitude": latitude,
            "longitude": longitude
        }
    )
    addresses = result.get("addresses", [])

    if addresses:
        print("SWIGGY ADDRESS FIELD NAMES:")
        print(list(addresses[0].keys()))

        print("SWIGGY ADDRESS COORDINATE FIELDS:")
        print({
            key: value
            for key, value in addresses[0].items()
            if "lat" in key.lower() or "lon" in key.lower()
        })

    return addresses


async def search_menu(
    query,
    address_id,
    restaurant_id=None,
    offset=0,
    veg_filter=None
):
    arguments = {
        "query": query,
        "addressId": address_id,
        "offset": offset
    }

    if restaurant_id:
        arguments["restaurantIdOfAddedItem"] = restaurant_id

    if veg_filter is not None:
        arguments["vegFilter"] = veg_filter

    return await call_swiggy_tool(
        "search_menu",
        arguments
    )
