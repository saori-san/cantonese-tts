#!/usr/bin/env python3
"""Generate image using Gemini and save to file."""
import requests
import base64
import json
import os

# Get API key from environment or use the one from config
API_KEY = "AIzaSyDZnpaX3L4oAY9Unf9nZ_bPFpkqlf-geM0"
MODEL = "gemini-2.0-flash-exp-image-generation"

prompt = """A Monet-style impressionist oil painting of a family of three walking towards the ocean during golden sunset, viewed from behind. The child boy walks in the middle holding hands with his parents on each side. Soft dappled light, gentle brushstrokes, pastel colors of orange pink and purple sky reflecting on water. The scene conveys pure happiness, innocence and the peaceful joy of childhood. Loose expressive brushwork, atmospheric perspective, golden hour lighting, beach grass and wildflowers in foreground."""

url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"
headers = {"Content-Type": "application/json"}
payload = {
    "contents": [{
        "parts": [{"text": prompt}]
    }],
    "generationConfig": {
        "responseModalities": ["TEXT", "IMAGE"]
    }
}

try:
    response = requests.post(url, json=payload, headers=headers, timeout=90)
    response.raise_for_status()
    data = response.json()
    
    # Extract and save image
    for candidate in data.get("candidates", []):
        for part in candidate.get("content", {}).get("parts", []):
            if "inlineData" in part:
                img_data = part["inlineData"]["data"]
                img_bytes = base64.b64decode(img_data)
                output_path = "/home/wkso/.openclaw/workspace/monet-family.png"
                with open(output_path, "wb") as f:
                    f.write(img_bytes)
                print(f"Image saved to: {output_path}")
                break
except Exception as e:
    print(f"Error: {e}")
