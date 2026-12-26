"""AT-10: core scenario in a real browser. Skipped unless SMS_URL points to a running server.

  pip install playwright && playwright install chromium
  SMS_URL=http://127.0.0.1:8000 python -m pytest tests/e2e
"""
import os

import pytest

URL = os.getenv("SMS_URL")
pytestmark = pytest.mark.skipif(not URL, reason="SMS_URL is not set")


def test_core_scenario():
    sync_api = pytest.importorskip("playwright.sync_api")
    shots = os.getenv("SHOTS")
    with sync_api.sync_playwright() as p:
        browser = p.chromium.launch(channel=os.getenv("BROWSER_CHANNEL"))
        page = browser.new_page(viewport={"width": 760, "height": 900})
        page.goto(URL)
        page.get_by_label("Message text").fill("URGENT! You have won a £1000 cash prize. Call 09061701461 now")
        page.get_by_role("button", name="Check message").click()
        page.get_by_role("heading", name="Looks like spam").wait_for()
        assert page.locator("mark.spam").count() >= 1
        assert page.get_by_text("automatic result of an AI model").is_visible()      # BR-03
        page.get_by_role("button", name="Report as wrong").first.click()
        page.get_by_text("Reported").wait_for()
        if shots:
            page.screenshot(path=f"{shots}/ui_spam.png", full_page=True)
        page.get_by_role("button", name="RU").click()
        page.get_by_label("Текст сообщения").fill("Ваша карта заблокирована. Срочно позвоните в службу безопасности банка")
        page.get_by_role("button", name="Проверить").click()
        page.get_by_role("heading", name="Без вердикта").wait_for()
        if shots:
            page.screenshot(path=f"{shots}/ui_no_verdict.png", full_page=True)
        page.set_viewport_size({"width": 360, "height": 740})
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")   # no sideways scroll
        browser.close()
