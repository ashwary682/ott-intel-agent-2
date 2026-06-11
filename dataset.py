# OTT Platforms Static Dataset
# Verified pricing and information for India market

OTT_DATASET = {
    "Netflix": {
        "plans": {
            "Mobile": {"price": 149, "screens": 1, "quality": "480p"},
            "Basic":  {"price": 199, "screens": 1, "quality": "1080p"},
            "Standard": {"price": 499, "screens": 2, "quality": "1080p"},
            "Premium": {"price": 649, "screens": 4, "quality": "4K"},
        },
        "users_india_million": 6,
        "languages": ["Hindi", "English", "Tamil", "Telugu", "Malayalam"],
        "content_focus": "International Originals",
        "has_live_sports": False,
        "has_ads": True,
        "downloads": True,
        "key_shows": ["Sacred Games", "Delhi Crime", "Stranger Things", "Wednesday"],
        "strengths": [
            "Best original content globally",
            "No ads on standard plans",
            "Offline download supported",
            "4K quality available"
        ],
        "weaknesses": [
            "Most expensive OTT in India",
            "No live sports coverage",
            "Password sharing restrictions",
            "Limited regional language content"
        ],
        "recent_moves": [
            "Launched ad-supported mobile plan",
            "Enforced password sharing restrictions",
            "Testing live events feature"
        ]
    },
    "Hotstar": {
        "plans": {
            "Mobile":  {"price": 149, "screens": 1, "quality": "720p"},
            "Super":   {"price": 299, "screens": 2, "quality": "1080p"},
            "Premium": {"price": 899, "screens": 4, "quality": "4K"},
        },
        "users_india_million": 40,
        "languages": ["Hindi", "English", "Tamil", "Telugu", "Bengali", "Marathi"],
        "content_focus": "Sports + Disney + Entertainment",
        "has_live_sports": True,
        "has_ads": True,
        "downloads": True,
        "key_shows": ["IPL", "ICC Cricket", "The Mandalorian", "Koffee with Karan"],
        "strengths": [
            "Exclusive IPL and cricket rights",
            "Disney content library",
            "Largest user base in India",
            "Most affordable plans"
        ],
        "weaknesses": [
            "Heavy ads even on paid plans",
            "App crashes during live events",
            "Non-sports content is weak",
            "Poor user interface experience"
        ],
        "recent_moves": [
            "Rebranded from Disney+ Hotstar to Hotstar",
            "Lost some Disney content rights",
            "Signed new sports content deals",
            "Revised pricing in 2024"
        ]
    },
    "Amazon Prime": {
        "plans": {
            "Monthly":   {"price": 299, "screens": 3, "quality": "4K"},
            "Quarterly": {"price": 599, "screens": 3, "quality": "4K"},
            "Annual":    {"price": 1499, "screens": 3, "quality": "4K"},
        },
        "users_india_million": 20,
        "languages": ["Hindi", "English", "Tamil", "Telugu", "Malayalam", "Kannada"],
        "content_focus": "Movies + Originals + Shopping Bundle",
        "has_live_sports": False,
        "has_ads": False,
        "downloads": True,
        "key_shows": ["Panchayat", "Mirzapur", "The Boys", "Reacher"],
        "strengths": [
            "Best value — shopping + video bundle",
            "Strong Hindi original series",
            "No ads on any plan",
            "3 simultaneous screens"
        ],
        "weaknesses": [
            "Confusing and cluttered UI",
            "No live sports",
            "Content discovery is difficult",
            "Some content requires extra purchase"
        ],
        "recent_moves": [
            "Introduced ads in some regions",
            "Price increase in 2024",
            "Expanding regional language content",
            "Testing live sports"
        ]
    },
    "Zee5": {
        "plans": {
            "Monthly": {"price": 59,  "screens": 2, "quality": "1080p"},
            "Annual":  {"price": 365, "screens": 2, "quality": "1080p"},
        },
        "users_india_million": 7,
        "languages": ["Hindi", "Bengali", "Tamil", "Telugu", "Kannada", "Marathi", "Gujarati"],
        "content_focus": "Indian Regional Content",
        "has_live_sports": False,
        "has_ads": True,
        "downloads": True,
        "key_shows": ["Scam 1992", "Jamtara", "Aspirants"],
        "strengths": [
            "Cheapest premium OTT in India",
            "Best regional language content library",
            "Good quality Hindi originals",
            "Large total content library"
        ],
        "weaknesses": [
            "Low brand awareness among youth",
            "App performance issues",
            "Very limited international content",
            "No sports coverage"
        ],
        "recent_moves": [
            "Partnership with LIV Sports",
            "Increased original content investment",
            "International market expansion"
        ]
    },
    "SonyLIV": {
        "plans": {
            "Monthly":   {"price": 99,  "screens": 2, "quality": "1080p"},
            "Quarterly": {"price": 299, "screens": 2, "quality": "1080p"},
            "Annual":    {"price": 599, "screens": 2, "quality": "1080p"},
        },
        "users_india_million": 10,
        "languages": ["Hindi", "English", "Tamil", "Telugu"],
        "content_focus": "Sports + Reality Shows + Sony TV",
        "has_live_sports": True,
        "has_ads": True,
        "downloads": True,
        "key_shows": ["KBC", "WWE", "Scam 2003", "Indian Idol"],
        "strengths": [
            "Exclusive WWE content",
            "Popular reality shows like KBC",
            "Good cricket coverage",
            "Affordable annual plan"
        ],
        "weaknesses": [
            "App crashes frequently",
            "Inconsistent content quality",
            "Limited original productions",
            "Poor recommendation engine"
        ],
        "recent_moves": [
            "Lost IPL rights to JioCinema",
            "Pushing more original content",
            "Signing new sports broadcast deals"
        ]
    }
}


def get_platform_data(platform_name):
    """Return data for a single platform."""
    return OTT_DATASET.get(platform_name, {})


def get_all_platforms():
    """Return list of all tracked platforms."""
    return list(OTT_DATASET.keys())


def get_price_comparison():
    """
    Build a price comparison DataFrame for all platforms.
    Used for the market data charts tab.
    """
    import pandas as pd
    rows = []
    for platform, data in OTT_DATASET.items():
        plans = data.get("plans", {})
        if plans:
            cheapest_name = min(plans, key=lambda k: plans[k]["price"])
            cheapest = plans[cheapest_name]
            rows.append({
                "Platform": platform,
                "Cheapest Plan": cheapest_name,
                "Price (₹/month)": cheapest["price"],
                "Users (Million)": data["users_india_million"],
                "Live Sports": "Yes" if data["has_live_sports"] else "No",
                "Ads on Paid": "Yes" if data["has_ads"] else "No",
            })
    return pd.DataFrame(rows)