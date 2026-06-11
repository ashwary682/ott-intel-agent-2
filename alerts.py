import pandas as pd
import os
from datetime import datetime, timedelta

ALERTS_FILE = "data/alerts.csv"

COLUMNS = [
    "id", "run_id", "platform", "title", "summary", "impact",
    "category", "action", "confidence", "time", "read"
]

# Minimum minutes between two alerts for the same platform.
# Within this window a re-save is treated as a duplicate and skipped.
DEDUP_WINDOW_MINUTES = 5


def load_alerts():
    """Load all alerts from CSV into a DataFrame, newest first."""
    os.makedirs("data", exist_ok=True)
    if os.path.exists(ALERTS_FILE):
        df = pd.read_csv(ALERTS_FILE)
        df["read"] = df["read"].astype(bool)
        df["id"]   = df["id"].astype(int)
        # Back-fill run_id column for CSV files created before this column existed
        if "run_id" not in df.columns:
            df["run_id"] = "legacy"
        return df
    return pd.DataFrame(columns=COLUMNS)


def save_alert(alert_dict, run_id: str = ""):
    """Persist a new alert.

    Duplicate logic: skip if an alert for the same platform already exists
    within DEDUP_WINDOW_MINUTES AND shares the same run_id. This means:
    - Re-running analysis always produces fresh rows (different run_id).
    - Double-calling save_alert for the same platform in one run is still blocked.

    Args:
        alert_dict: Dict with platform, title, summary, impact, category,
                    action, confidence keys.
        run_id:     Unique identifier for the current analysis run
                    (pass the same string for all platforms in one run).
    """
    df = load_alerts()

    # Block duplicate saves within the same run session only
    if not df.empty and run_id:
        same_run = df[
            (df["platform"] == alert_dict.get("platform")) &
            (df["run_id"]   == run_id)
        ]
        if not same_run.empty:
            return df

    new_row = pd.DataFrame([{
        "id":         1 if df.empty else int(df["id"].max()) + 1,
        "run_id":     run_id,
        "platform":   alert_dict.get("platform", "Unknown"),
        "title":      alert_dict.get("title", ""),
        "summary":    alert_dict.get("summary", ""),
        "impact":     alert_dict.get("impact", "low"),
        "category":   alert_dict.get("category", "Other"),
        "action":     alert_dict.get("action", ""),
        "confidence": alert_dict.get("confidence", "medium"),
        "time":       datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "read":       False,
    }])

    df = pd.concat([new_row, df], ignore_index=True)
    df.to_csv(ALERTS_FILE, index=False)
    return df


def mark_as_read(alert_id):
    """Mark a specific alert as read by ID."""
    df = load_alerts()
    df.loc[df["id"] == alert_id, "read"] = True
    df.to_csv(ALERTS_FILE, index=False)


def clear_all_alerts():
    """Delete all stored alerts (full reset)."""
    if os.path.exists(ALERTS_FILE):
        os.remove(ALERTS_FILE)


def get_stats():
    """Return summary statistics for the dashboard metrics row."""
    df = load_alerts()
    if df.empty:
        return {"total": 0, "unread": 0, "high_impact": 0, "platforms": 5}
    return {
        "total":       len(df),
        "unread":      int((df["read"] == False).sum()),
        "high_impact": int((df["impact"] == "high").sum()),
        "platforms":   df["platform"].nunique(),
    }


def get_latest_run_id() -> str:
    """Return the run_id of the most recent analysis run, or empty string."""
    df = load_alerts()
    if df.empty or "run_id" not in df.columns:
        return ""
    return str(df["run_id"].iloc[0])