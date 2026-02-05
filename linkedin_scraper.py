from dataclasses import dataclass
import random
import time
from typing import Iterable

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


MESSAGING_URL = "https://www.linkedin.com/messaging/"


@dataclass(frozen=True)
class LinkedInMessage:
    message_id: str
    sender_name: str
    sender_url: str | None
    message_text: str
    received_at: str | None


class LinkedInScraper:
    def __init__(
        self,
        chrome_user_data_dir: str,
        chrome_profile_dir: str | None,
        chrome_binary: str | None,
        headless: bool,
    ):
        self.chrome_user_data_dir = chrome_user_data_dir
        self.chrome_profile_dir = chrome_profile_dir
        self.chrome_binary = chrome_binary
        self.headless = headless

    def fetch_unread_messages(self) -> list[LinkedInMessage]:
        driver = self._build_driver()
        try:
            self._open_messaging(driver)
            unread_items = self._find_unread_conversations(driver)
            results: list[LinkedInMessage] = []
            for item in unread_items:
                message = self._extract_message_from_item(driver, item)
                if message:
                    results.append(message)
                self._random_pause()
            return results
        finally:
            driver.quit()

    def _build_driver(self) -> webdriver.Chrome:
        options = Options()
        options.add_argument(f"user-data-dir={self.chrome_user_data_dir}")
        if self.chrome_profile_dir:
            options.add_argument(f"profile-directory={self.chrome_profile_dir}")
        if self.chrome_binary:
            options.binary_location = self.chrome_binary
        if self.headless:
            options.add_argument("--headless=new")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--start-maximized")
        return webdriver.Chrome(options=options)

    def _open_messaging(self, driver: webdriver.Chrome) -> None:
        driver.get(MESSAGING_URL)
        WebDriverWait(driver, 20).until(
            lambda d: d.current_url.startswith("https://www.linkedin.com/")
        )
        if "login" in driver.current_url:
            print("LinkedIn login required. Please log in manually.")
            print("After login completes, press Enter here to continue.")
            input()
            driver.get(MESSAGING_URL)
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "body"))
        )

    def _find_unread_conversations(self, driver: webdriver.Chrome) -> list:
        WebDriverWait(driver, 30).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, "li.msg-conversation-listitem")
            )
        )
        items = driver.find_elements(By.CSS_SELECTOR, "li.msg-conversation-listitem")
        unread: list = []
        for item in items:
            if item.find_elements(
                By.CSS_SELECTOR,
                ".msg-conversation-card__unread-count, "
                ".notification-badge, "
                ".msg-conversation-card__unread-state",
            ):
                unread.append(item)
        return unread

    def _extract_message_from_item(
        self, driver: webdriver.Chrome, item
    ) -> LinkedInMessage | None:
        try:
            link_el = item.find_element(By.CSS_SELECTOR, "a.msg-conversation-listitem__link")
        except Exception:
            return None

        conversation_url = link_el.get_attribute("href")
        message_id = self._derive_message_id(item, conversation_url)
        sender_name = self._safe_text(
            item,
            ".msg-conversation-card__participant-names, .msg-conversation-listitem__participant-names",
        )
        snippet = self._safe_text(
            item,
            ".msg-conversation-card__message-snippet, .msg-conversation-listitem__message-snippet",
        )
        timestamp = self._safe_text(item, "time")

        link_el.click()
        self._random_pause()

        sender_url = self._safe_attr(
            driver,
            "a.msg-thread__profile-link, a.msg-thread__participant-link",
            "href",
        )
        full_message = self._latest_message_text(driver) or snippet
        return LinkedInMessage(
            message_id=message_id,
            sender_name=sender_name or "Unknown",
            sender_url=sender_url,
            message_text=full_message or "",
            received_at=timestamp or None,
        )

    def _latest_message_text(self, driver: webdriver.Chrome) -> str | None:
        selectors: Iterable[str] = [
            "div.msg-s-message-group__messages > div.msg-s-message-group__message",
            "div.msg-s-message-list-container li.msg-s-message-list__event",
        ]
        for selector in selectors:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                return elements[-1].text.strip()
        return None

    def _safe_text(self, root, selector: str) -> str | None:
        try:
            return root.find_element(By.CSS_SELECTOR, selector).text.strip()
        except Exception:
            return None

    def _safe_attr(self, root, selector: str, attr: str) -> str | None:
        try:
            return root.find_element(By.CSS_SELECTOR, selector).get_attribute(attr)
        except Exception:
            return None

    def _derive_message_id(self, item, conversation_url: str | None) -> str:
        for attr in ("data-urn", "data-id"):
            value = item.get_attribute(attr)
            if value:
                return value
        return conversation_url or f"unknown-{random.randint(1, 1_000_000)}"

    def _random_pause(self) -> None:
        time.sleep(random.uniform(2.0, 5.0))
