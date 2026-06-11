import uuid
from datetime import datetime
import streamlit as st
import pandas as pd

from dataset  import OTT_DATASET, get_all_platforms, get_price_comparison
from analyzer import analyze_platform, generate_battlecard, quick_summary
from alerts   import load_alerts, save_alert, mark_as_read, get_stats, clear_all_alerts, get_latest_run_id
from memory   import retain_alert, get_platform_history, get_trend_analysis, check_memory_connection

# ── Page Configuration ───────────────────────────────────────
icon= "icon/stream.png"
setting="icon/settings.png"
filter="icon/filter.png"
st.set_page_config(
    page_title="StreamIQ",
    page_icon=icon,
    layout="wide"
)

# ── Header ───────────────────────────────────────────────────
col_icon, col_title = st.columns([1, 6])
col_icon.image(icon, width=100)
col_title.markdown("<h2 style='margin:0; padding-top:5px;'>StreamIQ — OTT Competitive Intelligence Agent</h2>", unsafe_allow_html=True)

# ── Memory Status Check ──────────────────────────────────────
mem_ok = check_memory_connection()

# ── Sidebar Controls ─────────────────────────────────────────
col_s_icon, col_s_text = st.sidebar.columns([1, 4])
col_s_icon.image(icon, width=100)
col_s_text.markdown("<h2 style='margin:0; padding-top:5px;'>StreamIQ</h2>", unsafe_allow_html=True)
st.sidebar.markdown("<br>",unsafe_allow_html=True)

# Settings icon and Controls label inline
st.sidebar.markdown("<h3 style='margin:0; padding-top:5px;'>Controls</h3>", unsafe_allow_html=True)
scan_type = st.sidebar.radio("Select Platforms to Analyze",["All platforms", "Select platform"])

selected_platform = "All platforms"
if scan_type == "Select platform":
    selected_platform = st.sidebar.selectbox(
        "Select platform",
        get_all_platforms()
    )

# ── Run Analysis ─────────────────────────────────────────────
if st.sidebar.button("Run Analysis", type="primary"):

    platforms_to_scan = (
        get_all_platforms()
        if scan_type == "All platforms"
        else [selected_platform]
    )

    # Unique ID for this run — prevents stale deduplication across runs
    run_id = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:6]

    progress = st.sidebar.progress(0)
    status   = st.sidebar.empty()

    for i, platform in enumerate(platforms_to_scan):
        status.caption(f"Analyzing {platform}...")

        # Get data from dataset
        platform_data = OTT_DATASET[platform]

        # Groq AI analysis
        alert = analyze_platform(platform, platform_data)
        save_alert(alert, run_id=run_id)

        # Store in Hindsight memory — agent will remember this
        if mem_ok:
            retain_alert(
                platform=alert["platform"],
                title=alert["title"],
                summary=alert["summary"],
                impact=alert["impact"],
                category=alert["category"]
            )

        progress.progress((i + 1) / len(platforms_to_scan))

    status.empty()
    st.sidebar.success(f"Done! {len(platforms_to_scan)} platform(s) analyzed.")
    st.rerun()

# ── Filters ──────────────────────────────────────────────────
st.sidebar.divider()
st.sidebar.markdown("<h3 style='margin:0; padding-top:5px;'>Filters</h3>", unsafe_allow_html=True)

show_latest_only = st.sidebar.toggle("Latest run only", value=False)
impact_filter   = st.sidebar.selectbox("Impact level", ["All", "high", "medium", "low"])
platform_filter = st.sidebar.selectbox("Platform", ["All"] + get_all_platforms())

st.sidebar.divider()
if st.sidebar.button("🗑️ Clear All Alerts"):
    clear_all_alerts()
    st.sidebar.success("All alerts cleared.")
    st.rerun()

# ── Main Tabs ────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Latest Updates",
    "Competitive Arena",
    "Market Intelligence",
    "Knowledge Base",
    "Executive Summary"
])

# ── Shared filtered loader ────────────────────────────────────
def load_filtered_alerts(latest_only: bool = False) -> pd.DataFrame:
    df = load_alerts()
    if df.empty:
        return df
    if latest_only:
        latest_run = get_latest_run_id()
        if latest_run:
            df = df[df["run_id"] == latest_run]
    if impact_filter != "All":
        df = df[df["impact"] == impact_filter]
    if platform_filter != "All":
        df = df[df["platform"] == platform_filter]
    return df

# ════════════════════════════════════════════════════════════
# TAB 1 — Latest Updates
# ════════════════════════════════════════════════════════════
with tab1:

    # Metrics row
    stats = get_stats()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Alerts",   stats["total"])
    c2.metric("High Impact",    stats["high_impact"])
    c3.metric("Unread",         stats["unread"])
    c4.metric("Platforms Tracked", stats["platforms"])

    st.divider()

    # Load and filter alerts
    df = load_filtered_alerts(latest_only=show_latest_only)

    if df.empty:
        st.info("No alerts yet. Click **Run Analysis** in the sidebar to get started.")
    else:
        for _, row in df.iterrows():
            emoji = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(str(row["impact"]), "⚪")
            unread_indicator = "" if row["read"] else " 🔵"

            with st.expander(
                f"{emoji} **{row['platform']}** — {row['title']}{unread_indicator}  `{row['time']}`"
            ):
                st.write(f"**What happened:** {row['summary']}")
                st.info(f"💡 **Recommended Action:** {row['action']}")

                col_a, col_b, col_c = st.columns(3)
                col_a.write(f"Category: `{row['category']}`")
                col_b.write(f"Impact: `{row['impact']}`")
                col_c.write(f"Confidence: `{row.get('confidence', 'medium')}`")

                if not row["read"]:
                    key = f"read_{row['id']}_{str(row['time']).replace(' ', '').replace(':', '')}"
                    if st.button("Mark as Read", key=key):
                        mark_as_read(row["id"])
                        st.rerun()

# ════════════════════════════════════════════════════════════
# TAB 2 — Competitive Arena
# ════════════════════════════════════════════════════════════
with tab2:

    # Header section
    st.markdown("## Competitive Battlecards")
    st.markdown(
        "AI-powered battlecard — strengths, weaknesses, and exactly what to say in a sales call."
    )
    st.divider()

    # Platform selector with friendly label
    bc_platform = st.selectbox(
        "🎯 Who are you going up against?",
        get_all_platforms(),
        key="bc",
        help="Choose the competitor you want to benchmark against.",
    )

    # CTA button
    generate_clicked = st.button(
        f"Build Battlecard for {bc_platform}",
        type="primary",
    )

    if generate_clicked:
        with st.spinner(f"Researching {bc_platform} and crafting your battlecard..."):
            bc = generate_battlecard(bc_platform, OTT_DATASET[bc_platform])

        if bc:
            st.markdown(f"# {bc_platform}")
            tagline = bc.get("tagline", "")
            if tagline:
                st.markdown(
                    f"<p style='font-size:1.1rem; color: #888; font-style: italic;'>{tagline}</p>",
                    unsafe_allow_html=True,
                )

            st.divider()

            # Two-column breakdown
            col1, col2 = st.columns(2, gap="large")

            with col1:
                st.markdown("### ✅ What they do well")
                st.caption("Know your opponent's real strengths — don't underestimate them.")
                for s in bc.get("strengths", []):
                    st.markdown(f"- {s}")

                st.markdown("---")
                st.markdown("### 💰 How they price it")
                st.markdown(bc.get("pricing_summary", "No pricing data available."))

                st.markdown("---")
                st.markdown("### 👥 Who they're targeting")
                st.markdown(bc.get("target_audience", "Not specified."))

            with col2:
                st.markdown("### ❌ Where they fall short")
                st.caption("These are the gaps you can exploit in a conversation.")
                for w in bc.get("weaknesses", []):
                    st.markdown(f"- {w}")

                st.markdown("---")
                st.markdown("### 🚀 Your opening")
                st.info(
                    bc.get("opportunity", "No opportunity data available."),
                )

            st.divider()

            # Sales talking points
            st.markdown("### 📣 What to say in the room")
            st.caption(
                "Use these talking points when pitching against "
                f"{bc_platform}. Adapt them to your audience."
            )

            talking_points = bc.get("talking_points", [])
            if talking_points:
                for i, tp in enumerate(talking_points, 1):
                    with st.container():
                        st.markdown(f"**{i}.** {tp}")
            else:
                st.warning("No talking points generated. Try regenerating the battlecard.")

        else:
            st.error(
                f"Hmm, we couldn't generate a battlecard for {bc_platform} right now. "
                "Please try again or pick a different platform.",
                icon="⚠️",
            )

# ════════════════════════════════════════════════════════════
# TAB 3 — Market Intelligence
# ════════════════════════════════════════════════════════════
with tab3:

    st.subheader("India OTT Market Data")
    st.caption("Verified dataset — real pricing and statistics")

    # Pricing comparison table
    st.markdown("#### Pricing Comparison — All Platforms")
    price_df = get_price_comparison()
    st.dataframe(price_df, use_container_width=True, hide_index=True)

    st.divider()

    # Users bar chart
    st.markdown("#### Users in India (Millions)")
    users_series = pd.Series(
        {p: OTT_DATASET[p]["users_india_million"] for p in get_all_platforms()}
    )
    st.bar_chart(users_series)

    st.divider()

    # Platform deep dive
    st.markdown("#### Platform Deep Dive")
    detail_platform = st.selectbox("Select platform", get_all_platforms(), key="detail")
    pdata = OTT_DATASET[detail_platform]

    col1, col2, col3 = st.columns(3)
    col1.metric("Users in India", f"{pdata['users_india_million']}M")
    col2.metric("Live Sports",    "Yes" if pdata["has_live_sports"] else "No")
    col3.metric("Ads on Paid",    "Yes" if pdata["has_ads"] else "No")

    st.markdown("**Plans:**")
    plans_df = pd.DataFrame(pdata["plans"]).T
    st.dataframe(plans_df, use_container_width=True)

    col_s, col_w = st.columns(2)
    with col_s:
        st.markdown("**Strengths:**")
        for s in pdata["strengths"]:
            st.write(f"+ {s}")
    with col_w:
        st.markdown("**Weaknesses:**")
        for w in pdata["weaknesses"]:
            st.write(f"- {w}")

    st.markdown("**Recent Strategic Moves:**")
    for m in pdata["recent_moves"]:
        st.write(f"→ {m}")

# ════════════════════════════════════════════════════════════
# TAB 4 — Knowledge Base
# ════════════════════════════════════════════════════════════
with tab4:

    st.subheader("Agent Memory — Powered by Hindsight")
    st.caption("The agent remembers every scan. Retrieve any platform's full history at any time.")

    if mem_ok:
        st.success("Memory system is active and connected.")
    else:
        st.warning("Memory offline — running on local cache.")

    # Platform history recall
    st.markdown("#### Recall Platform History")
    st.caption("Retrieve everything the agent has stored about a specific platform.")

    recall_platform = st.selectbox("Select platform", get_all_platforms(), key="recall")

    if st.button("Retrieve History", type="primary"):
        with st.spinner(f"Searching Hindsight memory for {recall_platform}..."):
            history = get_platform_history(recall_platform)

        if history:
            st.success(f"Found {len(history)} memories.")
            for i, mem in enumerate(history, 1):
                st.write(f"**{i}.** {mem}")
        else:
            st.info("No memories found yet. Run an analysis first to populate memory.")

    st.divider()

    # Market trend reflection
    st.markdown("#### AI Trend Analysis from Memory")
    st.caption("Uses Hindsight reflect() — reasons over all stored memories to find patterns.")

    if st.button("Generate Trend Analysis", type="secondary"):
        with st.spinner("Hindsight is analyzing stored memories for trends..."):
            trend = get_trend_analysis()

        if trend["success"]:
            st.info(f"Memories used in this analysis: **{trend['memories_used']}**")
            st.write(trend["answer"])
        else:
            st.error(trend["answer"])

    st.divider()

    # Manual memory entry
    st.markdown("#### Add Custom Memory")
    st.caption("Manually store any piece of information into the agent's long-term memory.")

    custom_memory = st.text_area(
        "What should the agent remember?",
        placeholder="e.g., Netflix enforced password sharing restrictions in India starting March 2025"
    )

    if st.button("Save to Memory"):
        if custom_memory.strip():
            from memory import retain
            result = retain(custom_memory)
            if result["success"]:
                st.success("Memory saved. The agent will remember this going forward.")
            else:
                st.error(f"Failed to save: {result['message']}")
        else:
            st.warning("Please enter something to remember.")

# ════════════════════════════════════════════════════════════
# TAB 5 — AI SUMMARY
# ════════════════════════════════════════════════════════════
with tab5:

    st.subheader("AI Executive Summary")
    st.caption("Groq AI generates a concise brief from all current Updates.")

    df_all = load_filtered_alerts(latest_only=show_latest_only)

    if df_all.empty:
        st.info("No data yet. Run an analysis first.")
    else:
        if st.button("Generate Summary", type="primary"):
            with st.spinner("Groq AI is analyzing alerts..."):
                summary = quick_summary(df_all)
            st.success("Summary ready.")
            st.write(summary)

        st.divider()

        st.markdown("### High Impact Alerts")
        high_df = df_all[df_all["impact"] == "high"][["platform", "title", "time"]]
        if not high_df.empty:
            st.dataframe(high_df, use_container_width=True, hide_index=True)
        else:
            st.write("No high impact alerts at this time.")

        st.divider()
        # CSV export
        st.markdown("### Download Alerts as CSV")
        csv = df_all.to_csv(index=False)
        st.download_button(
            label="Download Alerts as CSV",
            data=csv,
            file_name="ott_alerts.csv",
            mime="text/csv"
        )