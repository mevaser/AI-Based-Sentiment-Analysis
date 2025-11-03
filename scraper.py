# scraper.py
import logging
import hashlib
import time
import json
import os
from typing import List, Dict, Optional

import undetected_chromedriver as uc
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import WebDriverException, NoSuchWindowException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
from bs4 import BeautifulSoup
from bs4.element import Tag
import trafilatura


class InvestingNewsScraperSelenium:
    BASE_URL = "https://www.investing.com"
    NEWS_URL = "https://www.investing.com/news"

    def __init__(
        self,
        chromedriver_path: Optional[str] = None,
        headless: bool = False,
        request_delay: float = 0.7,
        logger: Optional[logging.Logger] = None,
    ) -> None:
        """
        Initialize undetected_chromedriver WebDriver with custom options.
        """
        self.request_delay = request_delay
        self.logger = logger or logging.getLogger(self.__class__.__name__)

        options = Options()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--window-size=1920,1080")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-extensions")
        options.add_argument("--start-maximized")
        options.add_argument("--disable-infobars")
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/137.0.7151.68 Safari/537.36"
        )
        try:
            if chromedriver_path:
                self.driver = uc.Chrome(
                    options=options, driver_executable_path=chromedriver_path
                )
            else:
                self.driver = uc.Chrome(options=options)
            self.logger.info("Initialized undetected Chrome WebDriver successfully.")
        except WebDriverException as e:
            self.logger.error(f"Failed to initialize undetected Chrome WebDriver: {e}")
            raise

    def close_popup(self):
        """
        Close the popup window if it appears.
        """
        try:
            close_button = WebDriverWait(self.driver, 2).until(
                EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, 'button[aria-label="Close"]')
                )
            )
            close_button.click()
            self.logger.info("Closed popup window.")
            time.sleep(0.5)
        except TimeoutException:
            self.logger.info("No popup detected.")
        except Exception as e:
            self.logger.info(f"Exception closing popup: {e}")

    def fetch_categories_stable(self, html: str) -> List[Dict[str, str]]:
        """
        Parse all available news categories using BeautifulSoup.
        """
        soup = BeautifulSoup(html, "html.parser")
        categories: List[Dict[str, str]] = []
        nav = soup.find("nav")
        if not nav or not isinstance(nav, Tag):
            self.logger.warning("Could not find the nav bar for categories!")
            return categories
        for a in nav.find_all("a", href=True):
            if not isinstance(a, Tag):
                continue
            cat_url = a.get("href")
            cat_name = a.get_text(strip=True)
            if not cat_url or not isinstance(cat_url, str):
                continue
            cat_url_full = (
                self.BASE_URL + cat_url if not cat_url.startswith("http") else cat_url
            )
            if cat_name and "/news/" in cat_url_full:
                categories.append({"name": cat_name, "url": cat_url_full})
        self.logger.info(f"Found {len(categories)} categories (stable parse)")
        return categories

    def fetch_article_links(
        self, page_url: str, max_articles: int = 10
    ) -> List[Dict[str, str]]:
        """
        Extract all article links from the category/news page.
        """
        self.logger.info(f"Fetching news listing page: {page_url}")
        self.driver.get(page_url)
        time.sleep(self.request_delay + 0.6)
        self.close_popup()
        html = self.driver.page_source
        soup = BeautifulSoup(html, "html.parser")
        articles: List[Dict[str, str]] = []
        for article in soup.select('article[data-test="article-item"]')[:max_articles]:
            if not isinstance(article, Tag):
                continue
            a_tag = article.select_one('a[data-test="article-title-link"]')
            if not a_tag or not isinstance(a_tag, Tag):
                continue
            url = a_tag.get("href", "")
            if not isinstance(url, str):
                continue
            url = self.BASE_URL + url if not url.startswith("http") else url
            title = a_tag.get_text(strip=True)
            date_elem = article.select_one("time")
            published = (
                date_elem.get("datetime", "")
                if date_elem and isinstance(date_elem, Tag)
                else ""
            )
            articles.append(
                {
                    "url": str(url),
                    "title": str(title),
                    "published": str(published),
                }
            )
        self.logger.info(f"Found {len(articles)} articles on page: {page_url}")
        return articles

    def fetch_full_article(self, url: str) -> Optional[Dict[str, str]]:
        """
        Load the article page, extract its full text and metadata.
        """
        self.logger.info(f"Fetching article (selenium): {url}")
        try:
            self.driver.get(url)
            time.sleep(self.request_delay + 0.7)
            html = self.driver.page_source
        except Exception as e:
            self.logger.error(f"Failed to load article page: {e}")
            return None

        text = trafilatura.extract(html, favor_recall=True)
        if not text or len(text) < 50:
            self.logger.warning(f"Failed to extract main text for: {url}")
            return None

        soup = BeautifulSoup(html, "html.parser")
        title_tag = soup.find("title")
        title = title_tag.get_text(strip=True) if title_tag else ""
        meta_time = soup.find("meta", {"property": "article:published_time"})
        published = meta_time.get("content", "") if isinstance(meta_time, Tag) else ""
        article_id = hashlib.sha1(url.encode("utf-8")).hexdigest()
        self.logger.info(f"Extracted article: {title[:50]}... ({len(text)} chars)")
        return {
            "url": str(url),
            "id": str(article_id),
            "title": str(title),
            "published": str(published),
            "text": str(text),
        }

    def scrape_all_categories(
        self, max_articles_per_category: int = 8
    ) -> List[Dict[str, str]]:
        """
        Scrape articles from all news categories.
        """
        self.driver.get(self.NEWS_URL)
        time.sleep(self.request_delay + 0.6)
        self.close_popup()
        html = self.driver.page_source
        categories = self.fetch_categories_stable(html)
        if not categories:
            self.logger.warning("No categories found, scraping the default page only!")
            categories = [{"name": "All News", "url": self.NEWS_URL}]
        all_articles = []
        for cat in categories:
            self.logger.info(f"Switching to category: {cat['name']}")
            links = self.fetch_article_links(
                cat["url"], max_articles=max_articles_per_category
            )
            for i, article_info in enumerate(links, 1):
                self.logger.info(
                    f"Processing article {i}/{len(links)} in {cat['name']}: {article_info['title']}"
                )
                full = self.fetch_full_article(article_info["url"])
                if full:
                    if not full.get("published"):
                        full["published"] = article_info.get("published", "")
                    full["category"] = cat["name"]
                    all_articles.append(full)
                time.sleep(self.request_delay)
        self.logger.info(
            f"Scraped {len(all_articles)} unique articles from all categories."
        )
        return all_articles

    def append_unique_articles(
        self, articles: List[Dict[str, str]], filename: str = "articles.json"
    ):
        """
        Append only unique articles (by article id hash) to JSON file.
        """
        all_articles = []
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                try:
                    all_articles = json.load(f)
                except Exception:
                    all_articles = []
        seen_ids = set(str(a.get("id")) for a in all_articles if "id" in a)
        added = 0
        for article in articles:
            if str(article["id"]) not in seen_ids:
                article["num"] = str(len(all_articles) + 1)
                all_articles.append(article)
                seen_ids.add(str(article["id"]))
                added += 1
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(all_articles, f, ensure_ascii=False, indent=2)
        self.logger.info(
            f"Saved {len(all_articles)} unique articles to {filename} (added {added})"
        )

    def close(self):
        """
        Quit the browser and cleanup.
        """
        try:
            self.driver.quit()
            self.logger.info("Closed undetected Chrome WebDriver.")
        except Exception:
            pass


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s :: %(message)s",
    )
    scraper = InvestingNewsScraperSelenium(headless=False)
    try:
        articles = scraper.scrape_all_categories(max_articles_per_category=6)
        scraper.append_unique_articles(articles, filename="articles.json")
        for i, art in enumerate(articles, 1):
            print(f"\n--- Article {i} ---")
            print(f"Num: (new/this run): {i}")
            print(f"Category: {art.get('category', '-')}")
            print(f"Title: {art['title']}")
            print(f"URL: {art['url']}")
            print(f"Published: {art['published']}")
            print(f"Text: {art['text'][:300]}...")
            print(f"Full text length: {len(art['text'])} chars")
    finally:
        scraper.close()
