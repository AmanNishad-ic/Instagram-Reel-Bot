
import asyncio
import csv
import re
from pathlib import Path
from playwright.async_api import async_playwright

MAX_LINKS = 50
OUTPUT_FILE = "instagram_comedy_links.csv"
PROFILE_DIR = "instagram_browser"

KEYWORDS = [
    "funny reels today",
    "new comedy reels",
]


def extract_reel_links(urls):
    links = set()

    for url in urls:
        match = re.search(
            r"https?://(?:www\.)?instagram\.com/(?:reel|p)/[A-Za-z0-9_-]+/?",
            url
        )

        if match:
            links.add(match.group(0).rstrip("/") + "/")

    return links


def save_links(links):
    with open(
        OUTPUT_FILE,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.writer(file)
        writer.writerow(["Instagram Reel URL"])

        for link in links:
            writer.writerow([link])

    print(f"\nSaved {len(links)} links in {OUTPUT_FILE}")


async def main():

    all_links = set()

    async with async_playwright() as p:

        # Persistent browser: login session can remain saved
        context = await p.chromium.launch_persistent_context(
            PROFILE_DIR,
            headless=False,
            viewport={"width": 1366, "height": 900}
        )

        page = context.pages[0] if context.pages else await context.new_page()

        print("Opening Instagram...")
        await page.goto(
            "https://www.instagram.com/",
            wait_until="domcontentloaded"
        )

        print("\nLogin to Instagram manually in browser.")
        input("After login, press ENTER here in terminal...")

        for keyword in KEYWORDS:

            if len(all_links) >= MAX_LINKS:
                break

            print(f"\nSearching Instagram: {keyword}")

            search_url = (
                "https://www.instagram.com/explore/search/keyword/"
                f"?q={keyword.replace(' ', '%20')}"
            )

            try:
                await page.goto(
                    search_url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                await page.wait_for_timeout(5000)

                # Scroll the actual Instagram page to load more posts
                for scroll in range(5):

                    urls = await page.locator(
                        'a[href*="/reel/"], a[href*="/p/"]'
                    ).evaluate_all(
                        "(elements) => elements.map(a => a.href)"
                    )

                    new_links = extract_reel_links(urls)
                    before = len(all_links)

                    all_links.update(new_links)

                    print(
                        f"Scroll {scroll + 1}: "
                        f"{len(all_links)} total unique links"
                    )

                    if len(all_links) >= MAX_LINKS:
                        break

                    await page.mouse.wheel(0, 1200)
                    await page.wait_for_timeout(2500)

                    if len(all_links) == before and scroll >= 2:
                        print("No new links loaded yet.")

                print("Keyword completed:", keyword)

            except Exception as error:
                print("Search issue:", error)

        final_links = list(all_links)[:MAX_LINKS]

        if final_links:
            save_links(final_links)
        else:
            print("\nNo Reel links found.")
            print("Check login and Instagram search access.")

        print("\nTotal links:", len(final_links))
        

        await context.close()


if __name__ == "__main__":
    asyncio.run(main())
