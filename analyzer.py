"""
analyzer.py — Groq AI Analysis Engine
Uses real-time Google News + static dataset for genuine fresh alerts.
"""

import os
import json
import random
from groq import Groq
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

MODEL = "llama3-8b-8192"


def get_client():
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")
    return Groq(api_key=api_key)


def analyze_platform(platform_name, platform_data):
    """
    Analyze platform using:
    1. Real-time Google News (fresh every scan)
    2. Static dataset (baseline)
    3. Groq AI (intelligent alert generation)
    """
    from scraper import scrape_platform

    # Step 1: Fetch real-time news
    scraped = scrape_platform(platform_name)
    news_context = scraped.get("news_context", "")
    news_count   = scraped.get("news_count", 0)

    # Step 2: Build full context
    strengths    = ", ".join(platform_data.get("strengths", []))
    weaknesses   = ", ".join(platform_data.get("weaknesses", []))
    recent_moves = ", ".join(platform_data.get("recent_moves", []))
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M")

    try:
        client = get_client()

        if news_count > 0:
            # AI analyzes REAL fresh news
            prompt = f"""You are a real-time OTT competitive intelligence analyst for India.
Current time: {current_time}

Platform: {platform_name}
Users in India: {platform_data.get('users_india_million')}M
Content Focus: {platform_data.get('content_focus')}
Known Strengths: {strengths}
Known Weaknesses: {weaknesses}

REAL-TIME NEWS (just fetched from Google News):
{news_context}

Based on the REAL-TIME NEWS above, generate ONE competitive intelligence alert.
Focus on the most important and actionable news item.
Return ONLY valid JSON with no extra text:

{{
    "title": "specific insight from the news in maximum 10 words",
    "summary": "2-3 sentences explaining what this news means competitively for {platform_name} in India",
    "impact": "high or medium or low",
    "category": "Pricing or Content or Feature or Sports or Strategy or Partnership",
    "action": "specific action a competing OTT platform should take based on this news",
    "confidence": "high or medium or low",
    "news_source": "title of the main news article you used"
}}"""
        else:
            # Fallback if news fetch failed
            prompt = f"""You are an OTT market analyst for India.
Current time: {current_time}

Platform: {platform_name}
Users in India: {platform_data.get('users_india_million')}M
Content Focus: {platform_data.get('content_focus')}
Strengths: {strengths}
Weaknesses: {weaknesses}
Recent Moves: {recent_moves}

Generate ONE specific competitive intelligence alert about {platform_name}.
Be specific and actionable. Vary your analysis — focus on a different angle each time.
Return ONLY valid JSON:

{{
    "title": "specific insight in maximum 10 words",
    "summary": "2-3 sentences with concrete competitive insight",
    "impact": "high or medium or low",
    "category": "Pricing or Content or Feature or Sports or Strategy",
    "action": "specific action a competing OTT platform should take",
    "confidence": "medium",
    "news_source": "internal dataset analysis"
}}"""

        response = get_client().chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=500,
            temperature=0.8
        )

        text = response.choices[0].message.content.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        result = json.loads(text)
        result["platform"]   = platform_name
        result["has_news"]   = news_count > 0
        result["news_count"] = news_count
        return result

    except Exception:
        return generate_smart_fallback(platform_name, platform_data, scraped)


def generate_smart_fallback(platform_name, platform_data, scraped=None):
    """Generate varied alert from dataset if AI fails."""
    weaknesses = platform_data.get("weaknesses", [])
    strengths  = platform_data.get("strengths", [])
    moves      = platform_data.get("recent_moves", [])
    users      = platform_data.get("users_india_million", 0)

    # Use news title if available
    news_items = scraped.get("news_items", []) if scraped else []
    if news_items:
        top_news = news_items[0]["title"]
        return {
            "platform":    platform_name,
            "title":       top_news[:60],
            "summary":     (
                f"Latest news: {top_news}. "
                f"{platform_name} has {users}M users in India. "
                f"Monitor this development closely."
            ),
            "impact":      "medium",
            "category":    "Strategy",
            "action":      f"Research this {platform_name} development and brief your team.",
            "confidence":  "medium",
            "has_news":    True,
            "news_count":  len(news_items),
            "news_source": top_news
        }

    templates = [
        {
            "title":    f"{platform_name} weakness creates market opportunity",
            "summary":  (
                f"{platform_name} struggles with '{weaknesses[0] if weaknesses else 'user experience'}'. "
                f"With {users}M users in India, even 5% churn is a major opportunity. "
                f"Recent move — {moves[0] if moves else 'platform update'} — may accelerate this."
            ),
            "impact":   "high",
            "category": "Strategy",
            "action":   f"Launch targeted campaign addressing {platform_name}'s weakness."
        },
        {
            "title":    f"{platform_name} strength gap — act now",
            "summary":  (
                f"{platform_name}'s key advantage: '{strengths[0] if strengths else 'content library'}'. "
                f"This directly drives retention of their {users}M users. "
                f"Competing platforms must build a counter-strategy immediately."
            ),
            "impact":   "medium",
            "category": "Content",
            "action":   f"Invest in differentiating against {platform_name}'s core strength."
        },
        {
            "title":    f"{platform_name} strategy shift detected",
            "summary":  (
                f"{platform_name} recently: {moves[0] if moves else 'updated their platform'}. "
                f"This signals a clear directional change. "
                f"Their {users}M user base gives them leverage to execute this quickly."
            ),
            "impact":   "medium",
            "category": "Strategy",
            "action":   f"Prepare a competitive response to {platform_name}'s strategy shift within 30 days."
        },
        {
            "title":    f"{platform_name} pricing pressure building",
            "summary":  (
                f"{platform_name} faces pressure from '{weaknesses[-1] if weaknesses else 'competition'}'. "
                f"Their pricing model may need revision to retain {users}M subscribers. "
                f"This creates a window for competitors to offer better value."
            ),
            "impact":   "high" if users > 15 else "medium",
            "category": "Pricing",
            "action":   "Review your pricing tiers and identify gaps to exploit."
        },
    ]

    chosen = random.choice(templates)
    chosen["platform"]    = platform_name
    chosen["confidence"]  = "medium"
    chosen["has_news"]    = False
    chosen["news_count"]  = 0
    chosen["news_source"] = "dataset analysis"
    return chosen


def generate_battlecard(platform_name, platform_data):
    """Generate sales battlecard using Groq + dataset fallback."""
    try:
        client = get_client()
        prompt = f"""You are a product strategist for an OTT startup competing in India.

Competitor: {platform_name}
Their Plans: {json.dumps(platform_data.get('plans', {}))}
Their Strengths: {', '.join(platform_data.get('strengths', []))}
Their Weaknesses: {', '.join(platform_data.get('weaknesses', []))}
Their Key Content: {', '.join(platform_data.get('key_shows', []))}
Has Live Sports: {platform_data.get('has_live_sports')}
Users in India: {platform_data.get('users_india_million')}M

Create a competitive sales battlecard.
Return ONLY valid JSON with no extra text:

{{
    "tagline": "their core market positioning in one line",
    "strengths": ["strength 1", "strength 2", "strength 3"],
    "weaknesses": ["weakness 1", "weakness 2", "weakness 3"],
    "pricing_summary": "cheapest to most expensive plan with prices in INR",
    "target_audience": "who primarily uses this platform",
    "talking_points": [
        "talking point 1 to use against them in sales",
        "talking point 2 to use against them in sales",
        "talking point 3 to use against them in sales"
    ],
    "opportunity": "where and how we can capture their dissatisfied users"
}}"""

        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.4
        )
        text = response.choices[0].message.content.strip()
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)

    except Exception:
        plans     = platform_data.get("plans", {})
        min_price = min((p["price"] for p in plans.values()), default=0)
        max_price = max((p["price"] for p in plans.values()), default=0)
        return {
            "tagline":        platform_data.get("content_focus", "OTT Platform"),
            "strengths":      platform_data.get("strengths", []),
            "weaknesses":     platform_data.get("weaknesses", []),
            "pricing_summary": f"₹{min_price}/month to ₹{max_price}/month",
            "target_audience": f"Users seeking {platform_data.get('content_focus', 'entertainment')}",
            "talking_points": [
                f"They struggle with: {platform_data.get('weaknesses', ['N/A'])[0]}",
                f"Their users complain about: {platform_data.get('weaknesses', ['N/A'])[-1]}",
                "We offer better value and user experience"
            ],
            "opportunity": (
                f"Target {platform_name}'s {platform_data.get('users_india_million')}M users "
                f"unhappy with: {', '.join(platform_data.get('weaknesses', [])[:2])}"
            )
        }


def quick_summary(alerts_df):
    """Generate executive summary from recent alerts."""
    if alerts_df.empty:
        return "No alerts available. Run an analysis first."

    try:
        client      = get_client()
        alerts_text = alerts_df[["platform", "title", "impact", "category"]].head(8).to_string()

        response = client.chat.completions.create(
            model=MODEL,
            messages=[{
                "role": "user",
                "content": f"""You are a senior OTT industry analyst.

Recent competitive intelligence alerts from India's streaming market:
{alerts_text}

Write a clear 3-4 sentence executive summary:
- Most important development right now?
- Which platform is most active?
- What immediate action should our team take?

Be direct, specific, and actionable."""
            }],
            max_tokens=250,
            temperature=0.5
        )
        return response.choices[0].message.content.strip()

    except Exception:
        top  = alerts_df["platform"].value_counts().idxmax()
        high = len(alerts_df[alerts_df["impact"] == "high"])
        return (
            f"Analysis complete across {alerts_df['platform'].nunique()} OTT platforms. "
            f"{top} shows the most competitive activity this period. "
            f"{high} high-impact alerts require immediate attention. "
            f"Review the Alert Feed for specific recommended actions."
        )