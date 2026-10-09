from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        try:
            print("Navigating to http://localhost:3000")
            page.goto("http://localhost:3000")

            # Wait for title
            page.wait_for_selector("text=GroceryCompare")
            print("Page loaded")

            # Fill search
            page.fill("input[type='text']", "butter")
            print("Filled search")

            # Click search
            page.click("button[type='submit']")
            print("Clicked search")

            # Wait for results
            # The mock scraper has 800ms delay.
            page.wait_for_selector("text=Amul Pasteurised Butter", timeout=5000)
            print("Results loaded")

            # Take screenshot
            page.screenshot(path="verification/search_results.png", full_page=True)
            print("Screenshot taken")

        except Exception as e:
            print(f"Error: {e}")
            page.screenshot(path="verification/error.png")
        finally:
            browser.close()

if __name__ == "__main__":
    run()
