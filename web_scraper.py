"""Project 04: Web Scraper for Headlines & Quotes

Install first:
    pip install requests beautifulsoup4
"""

import json
from datetime import datetime

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (student-project web scraper)"}
QUOTES_URL = "https://quotes.toscrape.com/"
HEADLINES_URL = "https://news.ycombinator.com/"


def fetch_page(url):
    """Send an HTTP GET request and return a BeautifulSoup object (or None on error)."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()  # raises an error for 4xx / 5xx status codes
    except requests.exceptions.Timeout:
        print("Error: the request timed out.")
    except requests.exceptions.ConnectionError:
        print("Error: could not connect. Check your internet.")
    except requests.exceptions.HTTPError as err:
        print(f"HTTP error: {err}")
    except requests.exceptions.RequestException as err:
        print(f"Request failed: {err}")
    else:
        print(f"Fetched {url} (status {response.status_code})")
        return BeautifulSoup(response.text, "html.parser")
    return None


def scrape_quotes(pages=2):
    """Extract quotes, authors and tags from quotes.toscrape.com."""
    quotes = []
    for page in range(1, pages + 1):
        soup = fetch_page(f"{QUOTES_URL}page/{page}/")
        if soup is None:
            break
        for block in soup.find_all("div", class_="quote"):
            quotes.append({
                "quote": block.find("span", class_="text").get_text(strip=True),
                "author": block.find("small", class_="author").get_text(strip=True),
                "tags": [t.get_text(strip=True) for t in block.find_all("a", class_="tag")],
            })
    return quotes


def scrape_headlines(limit=15):
    """Extract top tech headlines and links from Hacker News."""
    soup = fetch_page(HEADLINES_URL)
    if soup is None:
        return []
    headlines = []
    for item in soup.select("span.titleline > a")[:limit]:
        headlines.append({
            "title": item.get_text(strip=True),
            "link": item.get("href"),
        })
    return headlines


def save_json(data, filename):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    print(f"Saved {len(data)} items to {filename}")


def save_text(quotes, headlines, filename="scraped_data.txt"):
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    with open(filename, "w", encoding="utf-8") as f:
        f.write(f"Scraped on {stamp}\n\n")
        f.write("=== TECH HEADLINES ===\n")
        for i, h in enumerate(headlines, 1):
            f.write(f"{i}. {h['title']}\n   {h['link']}\n")
        f.write("\n=== QUOTES ===\n")
        for i, q in enumerate(quotes, 1):
            f.write(f"{i}. {q['quote']} - {q['author']}\n")
            f.write(f"   Tags: {', '.join(q['tags'])}\n")
    print(f"Saved readable text to {filename}")


def main():
    print("=== Web Scraper: Headlines & Quotes ===")
    quotes = scrape_quotes(pages=2)
    headlines = scrape_headlines(limit=15)

    if quotes:
        save_json(quotes, "quotes.json")
    if headlines:
        save_json(headlines, "headlines.json")
    if quotes or headlines:
        save_text(quotes, headlines)
        print("\nSample output:")
        if headlines:
            print("Headline:", headlines[0]["title"])
        if quotes:
            print("Quote:", quotes[0]["quote"], "-", quotes[0]["author"])
    else:
        print("Nothing scraped. Check your connection and try again.")


if __name__ == "__main__":
    main()
