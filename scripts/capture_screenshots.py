#!/usr/bin/env python
"""
Screenshot capture script for Reservio portfolio.
Requires: pip install playwright && playwright install chromium
"""
import asyncio
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from playwright.async_api import async_playwright
except ImportError:
    print("Playwright not installed. Run:")
    print("  pip install playwright")
    print("  playwright install chromium")
    sys.exit(1)


BASE_URL = "http://127.0.0.1:8000"
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "docs", "screenshots")

# Test credentials (create these users first)
TEST_USER = {"username": "demo", "password": "demo12345"}
ADMIN_USER = {"username": "admin", "password": "admin12345"}


async def capture_screenshots():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 800},
            locale="cs-CZ"
        )
        page = await context.new_page()

        print("Capturing screenshots...")

        # 1. Home page
        print("  -> home.png")
        await page.goto(f"{BASE_URL}/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/home.png", full_page=False)

        # 2. Weekly view (public)
        print("  -> weekly.png")
        await page.goto(f"{BASE_URL}/weekly/")
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(0.5)
        await page.screenshot(path=f"{OUTPUT_DIR}/weekly.png", full_page=False)

        # 3. Login page
        print("  -> login.png")
        await page.goto(f"{BASE_URL}/login/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/login.png", full_page=False)

        # 4. Register page
        print("  -> register.png")
        await page.goto(f"{BASE_URL}/register/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/register.png", full_page=False)

        # Login as regular user
        print("  -> Logging in as user...")
        await page.goto(f"{BASE_URL}/login/")
        await page.fill('input[name="username"]', TEST_USER["username"])
        await page.fill('input[name="password"]', TEST_USER["password"])
        await page.click('button[type="submit"]')
        await page.wait_for_load_state("networkidle")

        # 5. My reservations
        print("  -> my_reservations.png")
        await page.goto(f"{BASE_URL}/my-reservations/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/my_reservations.png", full_page=False)

        # 6. Make reservation form
        print("  -> booking.png")
        await page.goto(f"{BASE_URL}/make-reservation/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/booking.png", full_page=False)

        # 7. Profile page
        print("  -> profile.png")
        await page.goto(f"{BASE_URL}/profile/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/profile.png", full_page=False)

        # Logout by posting to logout form (avoid the dropdown issue)
        print("  -> Logging in as admin...")
        await context.clear_cookies()
        await page.goto(f"{BASE_URL}/login/")
        await page.wait_for_load_state("networkidle")
        await page.fill('input[name="username"]', ADMIN_USER["username"])
        await page.fill('input[name="password"]', ADMIN_USER["password"])
        await page.locator('form button[type="submit"]').first.click()
        await page.wait_for_load_state("networkidle")
        await asyncio.sleep(0.5)

        # 8. Admin reservations
        print("  -> admin_reservations.png")
        await page.goto(f"{BASE_URL}/admin-reservations/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/admin_reservations.png", full_page=False)

        # 9. Admin courts
        print("  -> admin_courts.png")
        await page.goto(f"{BASE_URL}/admin-courts/")
        await page.wait_for_load_state("networkidle")
        await page.screenshot(path=f"{OUTPUT_DIR}/admin_courts.png", full_page=False)

        # Mobile screenshots
        print("  -> Creating mobile screenshots...")
        await context.close()

        mobile_context = await browser.new_context(
            viewport={"width": 375, "height": 812},
            locale="cs-CZ",
            is_mobile=True
        )
        mobile_page = await mobile_context.new_page()

        # Mobile home
        print("  -> mobile_home.png")
        await mobile_page.goto(f"{BASE_URL}/")
        await mobile_page.wait_for_load_state("networkidle")
        await mobile_page.screenshot(path=f"{OUTPUT_DIR}/mobile_home.png", full_page=False)

        # Mobile weekly
        print("  -> mobile_weekly.png")
        await mobile_page.goto(f"{BASE_URL}/weekly/")
        await mobile_page.wait_for_load_state("networkidle")
        await mobile_page.screenshot(path=f"{OUTPUT_DIR}/mobile_weekly.png", full_page=False)

        await mobile_context.close()
        await browser.close()

        print(f"\n✅ Screenshots saved to: {OUTPUT_DIR}")
        print("\nGenerated files:")
        for f in sorted(os.listdir(OUTPUT_DIR)):
            if f.endswith('.png'):
                size = os.path.getsize(os.path.join(OUTPUT_DIR, f)) / 1024
                print(f"  - {f} ({size:.1f} KB)")


if __name__ == "__main__":
    print("=" * 50)
    print("Reservio Screenshot Capture")
    print("=" * 50)
    print()
    print("Prerequisites:")
    print("1. Django server running at http://127.0.0.1:8000")
    print("2. Test users created:")
    print(f"   - User: {TEST_USER['username']} / {TEST_USER['password']}")
    print(f"   - Admin: {ADMIN_USER['username']} / {ADMIN_USER['password']}")
    print()

    asyncio.run(capture_screenshots())
