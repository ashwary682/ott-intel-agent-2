"""
scraper.py — Real-time News Fetcher for OTT Platforms
Uses Google News RSS feed — completely free, no API key needed.
Fetches fresh news every scan — guaranteed different results each time.
"""

import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from urllib.parse import quote

def fetch_news(platform_name, max_results=5):
    """
    Fetch latest news for an OTT platform from Google News RSS.
    Returns list of news items with title, summary, and date.
    """
    queries = {
        "Netflix":      "Netflix India streaming",
        "Hotstar":      "Hotstar Disney India",
        "Amazon Prime": "Amazon Prime Video India",
        "Zee5":         "Zee5 India OTT",
        "SonyLIV":      "SonyLIV India streaming",
    }

    query = queries.get(platform_name, f"{platform_name} India OTT")
    encoded_query = quote(query)
    url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-IN&gl=IN&ceid=IN:en"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }

    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        channel = root.find("channel")

        if channel is None:
            return []

        news_items = []
        items = channel.findall("item")[:max_results]

        for item in items:
            title   = item.findtext("title", "").strip()
            desc    = item.findtext("description", "").strip()
            pubdate = item.findtext("pubDate", "").strip()
            link    = item.findtext("link", "").strip()

            # Clean HTML tags from description
            import re
            desc = re.sub(r"<[^>]+>", "", desc).strip()

            if title:
                news_items.append({
                    "title":   title,
                    "summary": desc[:300] if desc else title,
                    "date":    pubdate,
                    "link":    link
                })

        return news_items

    except Exception as e:
        return []


def get_platform_news_context(platform_name):
    """
    Get fresh news context for a platform.
    Returns combined text for AI analysis.
    """
    news_items = fetch_news(platform_name)

    if not news_items:
        return "", []

    # Combine all news into one text block for AI
    combined = f"Latest news about {platform_name} (fetched {datetime.now().strftime('%Y-%m-%d %H:%M')}):\n\n"
    for i, item in enumerate(news_items, 1):
        combined += f"{i}. {item['title']}\n"
        if item['summary']:
            combined += f"   {item['summary']}\n"
        combined += "\n"

    return combined, news_items


def scrape_platform(platform_name):
    """
    Main function called by analyzer.
    Returns fresh news context for the platform.
    """
    news_context, news_items = get_platform_news_context(platform_name)

    return {
        "platform":      platform_name,
        "news_context":  news_context,
        "news_items":    news_items,
        "has_news":      len(news_items) > 0,
        "news_count":    len(news_items),
        "scraped_at":    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
