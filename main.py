import sys
import asyncio
from crawl import crawl_site_async
from csv_report import write_csv_report
# https://wagslane.dev

async def main_async():
    cli_args = sys.argv
    len_cli_args = len(cli_args)
    
    if len_cli_args != 4:
        print("usage: uv run main.py URL max_concurrency max_pages")
        sys.exit(1)

    base_url = cli_args[1]
    max_concurrency = int(cli_args[2])
    max_pages = int(cli_args[3])
    
    print("starting crawl of:", base_url)

    page_data = await crawl_site_async(base_url, max_concurrency, max_pages)
    write_csv_report(page_data)

    print(f"Crawled {len(page_data)} pages.")
    #for page in page_data.values():
        #print(f"{page['url']} (links: {len(page['outgoing_links'])}, images: {len(page['image_urls'])})")


if __name__ == "__main__":
    asyncio.run(main_async())