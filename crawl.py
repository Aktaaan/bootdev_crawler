#⁂ : projects/webcrawler/crawl.py
#⁂

from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup # here or test file, or both?
import aiohttp
import asyncio
import sys

# reformat, conform; url
def normalize_url(url):
    parsed = urlparse(url)
    netloc = parsed.netloc
    path = parsed.path
   
    if path.endswith("/"):
        path = path[:-1] 
    string_url = netloc + path
    return string_url

# h1 from html
def get_h1_from_html(html):
    soup = BeautifulSoup(html, 'html.parser')
    h1_tag = soup.find("h1")
    if h1_tag is not None:
        return h1_tag.get_text().strip()
    else:
        return ""

def get_first_paragraph_from_html(html):
    soup = BeautifulSoup(html, "html.parser")
    main_tag = soup.find("main")

    if main_tag is not None:
        first_p = main_tag.find("p")
    else:
        first_p = soup.find("p")
    
    if first_p is not None:
        return first_p.get_text()
    else:
        return ""

def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    snag_url = soup.find_all("a")
    urls = []
    for snag in snag_url:
        href_list = snag.get("href")
        if href_list is None:
            continue
        href_list = urljoin(base_url, href_list)
        urls.append(href_list)

    return urls

def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    get_image = soup.find_all("img")
    #print(f"Found {len(get_image)} img tags")  # Debug line
    images = []
    for i in get_image:
        image_list = i.get("src")
        #print(f"src attribute: {image_list}")  # Debug line
        if image_list is None:
            continue
        image_list = urljoin(base_url, image_list)
        images.append(image_list)

    return images

def extract_page_data(html, page_url):
    h1 = get_h1_from_html(html)
    first_p = get_first_paragraph_from_html(html)
    links = get_urls_from_html(html, page_url)
    images = get_images_from_html(html, page_url)
    boots_only_paws_url = {"url": page_url, "h1": h1, "first_paragraph": first_p, "outgoing_links": links, "image_urls": images}

    return boots_only_paws_url

class AsyncCrawler():
    def __init__(self, base_url, max_concurrency, max_pages):
        self.base_url = base_url
        #self.base_domain = urlparse(self.base_url)
        parsed = urlparse(self.base_url)
        self.base_domain = parsed.netloc
        self.page_data = {}
        self.lock = asyncio.Lock()
        self.max_pages = max_pages
        self.max_concurrency = max_concurrency
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session = None
        self.should_stop = False
        self.all_tasks = set()
        self.page_counter = 0


    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()
    
    # WIP
    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop:
                return False

            if normalized_url in self.page_data:
                return False

            if self.page_counter >= self.max_pages:
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                for task in self.all_tasks:
                    task.cancel()
                return False

            # don't modify page_counter or page_data here
            return True
        
    async def get_html(self, url):
        try:
            async with self.session.get(
                url,
                headers={"User-Agent": "BootCrawler/1.0"},
            ) as response:
                if response.status >= 400:
                    return None
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    #raise Exception("non-HTML content")
                    return None
                return await response.text()
        except Exception:
            return None

    # Crawl Page
    async def crawl_page(self, current_url):
        # stop early if we've hit the limit
        if self.should_stop:
            return

        # stay on the same domain
        current_url_obj = urlparse(current_url)
        if current_url_obj.netloc != self.base_domain:
            return    

        # normalize URL
        normalized_url = normalize_url(current_url)

        # check if it’s a new page and if we should keep going
        is_new = await self.add_page_visit(normalized_url)
        if not is_new:
            return

        async with self.semaphore:
            html = await self.get_html(current_url)
            if html is None:
                return

            page_info = extract_page_data(html, current_url)

            # now that we have real page data, count and store it
            async with self.lock:
                self.page_counter += 1
                self.page_data[normalized_url] = page_info

            next_urls = get_urls_from_html(html, self.base_url)
        
        tasks = []
        for next_url in next_urls:
            task = asyncio.create_task(self.crawl_page(next_url))
            self.all_tasks.add(task)
            task.add_done_callback(self._task_done)
            tasks.append(task)

        if tasks:
            try:
                await asyncio.gather(*tasks)
            except asyncio.CancelledError:
                return

    async def crawl(self):
        await self.crawl_page(self.base_url)
        return self.page_data

    def _task_done(self, task):
        self.all_tasks.discard(task)


async def crawl_site_async(base_url, max_concurrency, max_pages):
    async with AsyncCrawler(base_url, max_concurrency, max_pages) as crawler:
        return await crawler.crawl()