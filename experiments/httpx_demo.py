#!/usr/bin/env python3
"""httpx demo - learning modern HTTP client with async support."""
import httpx
import asyncio


def sync_demo():
    """Synchronous HTTP requests with httpx."""
    print("=== Sync Demo ===")

    # Simple GET
    response = httpx.get("https://httpbin.org/get")
    print(f"GET status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('content-type')}")

    # POST with JSON
    payload = {"service": "github", "action": "signup"}
    response = httpx.post("https://httpbin.org/post", json=payload)
    data = response.json()
    print(f"POST echoed back: {data['json']}")

    # Custom headers
    headers = {"User-Agent": "SaoriBot/1.0"}
    response = httpx.get("https://httpbin.org/headers", headers=headers)
    print(f"Custom headers sent: {response.json()['headers']}")


def client_session_demo():
    """Using Client for connection pooling."""
    print("\n=== Connection Pooling Demo ===")

    with httpx.Client() as client:
        r1 = client.get("https://httpbin.org/get")
        r2 = client.get("https://httpbin.org/uuid")
        r3 = client.get("https://httpbin.org/ip")

        print(f"Request 1: {r1.status_code}")
        print(f"Request 2 UUID: {r2.json()['uuid'][:8]}...")
        print(f"Request 3 IP: {r3.json()['origin']}")


async def async_demo():
    """Async HTTP requests - concurrent."""
    print("\n=== Async Demo (Concurrent) ===")

    async with httpx.AsyncClient() as client:
        tasks = [
            client.get("https://httpbin.org/uuid"),
            client.get("https://httpbin.org/uuid"),
            client.get("https://httpbin.org/uuid"),
        ]

        results = await asyncio.gather(*tasks)

        for i, resp in enumerate(results, 1):
            uuid = resp.json()["uuid"]
            print(f"Request {i}: {uuid[:8]}...{uuid[-4:]}")


def error_handling_demo():
    """Graceful error handling."""
    print("\n=== Error Handling ===")

    try:
        response = httpx.get("https://httpbin.org/status/404")
        response.raise_for_status()
    except httpx.HTTPStatusError as e:
        print(f"Caught HTTP error: {e.response.status_code}")

    try:
        response = httpx.get("https://invalid-domain-12345.xyz", timeout=3.0)
    except httpx.ConnectError:
        print("Caught connection error (expected)")


def streaming_demo():
    """Streaming response handling."""
    print("\n=== Streaming Demo ===")

    client = httpx.Client(timeout=10.0)

    with client.stream("GET", "https://httpbin.org/bytes/1024") as stream:
        total = 0
        for chunk in stream.iter_bytes(chunk_size=256):
            total += len(chunk)
        print(f"Streamed {total} bytes in chunks")

    client.close()


if __name__ == "__main__":
    sync_demo()
    client_session_demo()
    error_handling_demo()
    streaming_demo()

    asyncio.run(async_demo())

    print("\n✅ httpx demo complete!")
