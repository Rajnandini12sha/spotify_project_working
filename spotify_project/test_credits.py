"""
Quick test - fetch credits using sp_dc cookie from browser.
"""
import json
import os
import re
from dotenv import load_dotenv
import requests

load_dotenv()

# Get sp_dc cookie from .env
sp_dc = os.getenv("SP_DC")

if not sp_dc:
    print("❌ SP_DC cookie not found in .env file!")
    print("\nTo get it:")
    print("1. Open https://open.spotify.com in your browser (logged in)")
    print("2. Open Developer Tools (Cmd + Option + I)")
    print("3. Go to Application tab → Cookies → https://open.spotify.com")
    print("4. Find cookie named 'sp_dc' and copy its value")
    print("5. Add to your .env file: SP_DC=your_cookie_value_here")
    exit(1)

print("🔑 Using sp_dc cookie to get web player token...")

# Step 1: Get web player access token using sp_dc cookie
token_url = "https://open.spotify.com/get_access_token?reason=transport&productType=web_player"
resp = requests.get(token_url, headers={
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Cookie": f"sp_dc={sp_dc}",
})

print(f"Token request status: {resp.status_code}")
if resp.status_code != 200:
    print(f"❌ Failed to get token: {resp.text[:200]}")
    print("Your sp_dc cookie may have expired. Get a fresh one from browser.")
    exit(1)

token_data = resp.json()
web_token = token_data.get("accessToken")
if not web_token:
    print(f"❌ No access token in response: {token_data}")
    exit(1)

print(f"✅ Got web player token: {web_token[:30]}...")

# Step 2: Try to fetch credits with this token
test_track_id = "6XqByEYtFrbH2OPwQuGn8q"  # Chris Brown - Leave Me Alone
print(f"\n🔍 Fetching credits for track: {test_track_id}")

headers = {
    "Authorization": f"Bearer {web_token}",
    "app-platform": "WebPlayer",
    "Accept": "application/json",
}

credits_url = f"https://spclient.wg.spotify.com/track-credits/v2/trackid/{test_track_id}"
resp2 = requests.get(credits_url, headers=headers)
print(f"Credits status: {resp2.status_code}")

if resp2.status_code == 200:
    credits = resp2.json()
    print("\n🎉 CREDITS FOUND! Here's the data:\n")
    print(json.dumps(credits, indent=2))

    # Save to file
    with open("test_credits_result.json", "w") as f:
        json.dump(credits, f, indent=2)
    print("\n💾 Saved to test_credits_result.json")
else:
    print(f"❌ Failed: {resp2.text[:300]}")
    # Try alternative URL
    alt_url = f"https://spclient.wg.spotify.com/track-credits/v1/trackid/{test_track_id}"
    resp3 = requests.get(alt_url, headers=headers)
    print(f"\nAlternative (v1) status: {resp3.status_code}")
    if resp3.status_code == 200:
        print("✅ v1 worked!")
        print(json.dumps(resp3.json(), indent=2))
    else:
        print(f"❌ v1 also failed: {resp3.text[:200]}")

print("\n✅ Test complete!")
