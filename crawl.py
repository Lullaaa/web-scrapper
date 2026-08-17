import asyncio
from urllib.parse import urljoin, urlparse
from typing import TypedDict
import aiohttp
from bs4 import BeautifulSoup


class PageData(TypedDict):
    url: str
    heading: str
    first_paragraph: str
    outgoing_links: list[str]
    image_urls: list[str]


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    full_path = f"{parsed.netloc}{parsed.path}"
    full_path = full_path.rstrip("/")
    return full_path.lower()


def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    h1 = soup.find("h1")
    if h1:
        return h1.get_text().strip()
    h2 = soup.find("h2")
    if h2:
        return h2.get_text().strip()
    return ""


def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find("main")
    p = None
    if main:
        p = main.find("p")
    if not p:
        p = soup.find("p")
    if p:
        return p.get_text().strip()
    return ""


def get_urls_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    result = []
    for link in soup.find_all("a"):
        href = link.get("href")
        if not href:
            continue
        result.append(urljoin(base_url, href))
    return result


def get_images_from_html(html: str, base_url: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    result = []
    for img in soup.find_all("img"):
        src = img.get("src")
        if not src:
            continue
        result.append(urljoin(base_url, src))
    return result


def extract_page_data(html: str, page_url: str) -> PageData:
    return {
        "url": page_url,
        "heading": get_heading_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url),
    }


class AsyncCrawler:
    def __init__(self, base_url: str, max_concurrency: int = 5, max_pages: int = 100):
        self.base_url = base_url
        self.base_domain = urlparse(base_url).netloc
        self.page_data = {}
        self.lock = asyncio.Lock()
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.session = None

        self.max_pages = max_pages
        self.should_stop = False
        self.all_tasks = set()

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def add_page_visit(self, normalized_url: str) -> bool:
        async with self.lock:
            if self.should_stop:
                return False

            if normalized_url in self.page_data:
                return False

            if len(self.page_data) >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                for task in self.all_tasks:
                    task.cancel()
                return False

            self.page_data[normalized_url] = None
            return True

    async def get_html(self, url: str) -> str:
        headers = {"User-Agent": "BootCrawler/1.0"}
        async with self.session.get(url, headers=headers) as response:
            if response.status >= 400:
                raise Exception(f"HTTP error {response.status}: {response.reason}")
            content_type = response.headers.get("content-type", "")
            if "text/html" not in content_type:
                raise Exception(
                    f"Invalid content-type: expected text/html, got {content_type}"
                )
            return await response.text()

    async def crawl_page(self, current_url: str = None):
        if self.should_stop:
            return

        if current_url is None:
            current_url = self.base_url

        current_domain = urlparse(current_url).netloc
        if current_domain != self.base_domain:
            return

        normalized_url = normalize_url(current_url)

        async with self.semaphore:
            if self.should_stop:
                return

            is_first_visit = await self.add_page_visit(normalized_url)
            if not is_first_visit:
                return

            print(f"Crawling: {current_url}")
            try:
                html = await self.get_html(current_url)
            except Exception as e:
                print(f"Error fetching {current_url}: {e}")
                return

        page_info = extract_page_data(html, current_url)
        async with self.lock:
            self.page_data[normalized_url] = page_info

        if self.should_stop:
            return

        outgoing_urls = get_urls_from_html(html, self.base_url)
        tasks = []
        for url in outgoing_urls:
            if self.should_stop:
                break
            task = asyncio.create_task(self.crawl_page(url))
            self.all_tasks.add(task)
            task.add_done_callback(self.all_tasks.discard)
            tasks.append(task)

        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def crawl(self):
        await self.crawl_page(self.base_url)
        async with self.lock:
            return {k: v for k, v in self.page_data.items() if v is not None}


async def crawl_site_async(
    base_url: str, max_concurrency: int = 5, max_pages: int = 100
):
    async with AsyncCrawler(
        base_url, max_concurrency=max_concurrency, max_pages=max_pages
    ) as crawler:
        return await crawler.crawl()