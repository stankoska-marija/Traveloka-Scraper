import random

import requests
from playwright.sync_api import sync_playwright

EXCLUDE_HEADERS = ["content-length", "transfer-encoding", "set-cookie", "accept-encoding"]


class TravelokaAPIClient:
    def __init__(self):
        self.http_session = requests.Session()

    def intercept_browser_context(self, url):
        for attempt in range(30):
            try:
                with sync_playwright() as p:
                    browser = p.chromium.launch(headless=False)
                    page = browser.new_page()
                    page.goto('https://google.com')

                    page.wait_for_timeout(random.randint(500, 1000))
                    page.goto('https://www.traveloka.com/en-en?cur=USD')
                    page.wait_for_timeout(random.randint(300, 1000))

                    def capture_request(request):
                        if 'api/v2/hotel/search/rooms' in request.url:
                            for key, value in request.headers.items():
                                if key.lower() not in EXCLUDE_HEADERS:
                                    self.http_session.headers.update({key: value})

                    page.on("request", capture_request)
                    page.goto(url)
                    guest_mode_btn = page.get_by_text("Browse as a guest")
                    guest_mode_btn.wait_for(state='visible', timeout=100000)
                    guest_mode_btn.click()
                    page.wait_for_load_state("networkidle")
                    page.wait_for_timeout(100)
                    browser.close()
                    break

            except Exception as e:
                print(f"Attempt {attempt} failed: {e}")

    def fetch_rooms_api(self, url, payload):
        payload['data']['contexts']['marketingContextCapsule']['client_user_agent'] = self.http_session.headers.get('user-agent')
        for attempt in range(3):
            try:
                response = self.http_session.post(url, json=payload, timeout=60)
                if response.status_code == 200:
                    return response
            except Exception as e:
                print(f"API Request failed (Attempt {attempt}): {e}")
        return None