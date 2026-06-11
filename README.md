# OTT Competitive Intelligence Agent

Track Netflix, Hotstar, Amazon Prime, Zee5, and SonyLIV automatically.
The agent remembers every scan using Hindsight long-term memory.

## Tech Stack
- **Python** — core language
- **Streamlit** — dashboard UI
- **Pandas** — data processing and CSV storage
- **Groq API** — free LLaMA 3 AI for analysis and battlecards
- **Hindsight** — agent long-term memory (retain / recall / reflect)

## Setup

```bash
# Step 1 — Install dependencies
pip install -r requirements.txt

# Step 2 — Fill in your .env file
GROQ_API_KEY=gsk_xxxxxxxx          # Get from: console.groq.com
HINDSIGHT_API_KEY=hs_xxxxxxxx      # Get from: ui.hindsight.vectorize.io
HINDSIGHT_BANK_ID=ott-intel-bank   # Your memory bank name
HINDSIGHT_BASE_URL=https://api.hindsight.vectorize.io

# Step 3 — Run the app
python -m streamlit run app.py
```

## Features

| Tab | What it does |
|-----|-------------|
| Alert Feed | AI-generated competitive alerts with recommended actions |
| Battlecards | Sales battlecard vs any competitor |
| Market Data | Real pricing and stats dataset for all 5 platforms |
| Agent Memory | Hindsight retain / recall / reflect — agent remembers past scans |
| AI Summary | Executive brief from Groq AI |

## How Hindsight Memory Works

Every time you run an analysis, the agent automatically stores the findings
in Hindsight memory using `retain()`.

Later, you can:
- Use `recall()` to retrieve a platform's full history
- Use `reflect()` to get an intelligent trend analysis based on everything stored

This means the agent gets smarter with every scan.
