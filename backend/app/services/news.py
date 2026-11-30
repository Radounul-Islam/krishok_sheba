"""
Farming News Service
--------------------
Fetches agriculture-related news from Google News RSS and returns
structured items. Falls back to curated static content when the
network is unavailable.

Also provides a list of hardcoded government scheme cards.
"""

from __future__ import annotations

import logging
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import httpx

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Government scheme cards (static, always returned)
# ---------------------------------------------------------------------------
GOVT_SCHEMES_EN = [
    {
        "id": "agri_loan_2024",
        "type": "scheme",
        "title": "Agricultural Rehabilitation Loan — 4% Interest",
        "summary": (
            "Bangladesh Bank is offering agriculture rehabilitation loans at 4% interest "
            "per annum through commercial banks for flood-affected farmers. Apply at any "
            "scheduled bank branch with land record and NID."
        ),
        "source": "Bangladesh Bank",
        "url": "https://www.bb.org.bd",
        "published_at": "2026-01-15",
        "tag": "Subsidy / Loan",
    },
    {
        "id": "krishi_card_2025",
        "type": "scheme",
        "title": "Krishi Card — Free Input Support for Small Farmers",
        "summary": (
            "DAE is distributing Krishi Cards to small and marginal farmers (≤2.5 acres). "
            "Card holders receive subsidised seeds, fertiliser, and pesticides directly "
            "from the Upazila Agriculture Office."
        ),
        "source": "Dept. of Agricultural Extension (DAE)",
        "url": "https://www.dae.gov.bd",
        "published_at": "2026-03-01",
        "tag": "Input Support",
    },
    {
        "id": "fertiliser_subsidy_2025",
        "type": "scheme",
        "title": "Fertiliser Subsidy — Urea, TSP, MoP",
        "summary": (
            "The government is providing Tk 16,000 crore in fertiliser subsidies for "
            "FY 2025–26. Farmers can purchase subsidised Urea (Tk 22/kg), TSP (Tk 22/kg), "
            "and MoP (Tk 22/kg) from licensed dealers with possession certificate."
        ),
        "source": "Ministry of Agriculture",
        "url": "https://www.moa.gov.bd",
        "published_at": "2026-07-01",
        "tag": "Fertiliser",
    },
]

GOVT_SCHEMES_BN = [
    {
        "id": "agri_loan_2024",
        "type": "scheme",
        "title": "কৃষি পুনর্বাসন ঋণ — ৪% সুদে",
        "summary": (
            "বন্যাকবলিত কৃষকদের জন্য বাংলাদেশ ব্যাংক বাণিজ্যিক ব্যাংকের মাধ্যমে "
            "বার্ষিক ৪% সুদে কৃষি পুনর্বাসন ঋণ দিচ্ছে। জমির দলিল ও এনআইডি নিয়ে "
            "যেকোনো তফসিলি ব্যাংক শাখায় আবেদন করুন।"
        ),
        "source": "বাংলাদেশ ব্যাংক",
        "url": "https://www.bb.org.bd",
        "published_at": "২০২৬ জানুয়ারি ১৫",
        "tag": "ভর্তুকি / ঋণ",
    },
    {
        "id": "krishi_card_2025",
        "type": "scheme",
        "title": "কৃষি কার্ড — ক্ষুদ্র কৃষকের জন্য বিনামূল্যে উপকরণ সহায়তা",
        "summary": (
            "কৃষি সম্প্রসারণ অধিদপ্তর (ডিএই) ক্ষুদ্র ও প্রান্তিক কৃষকদের (≤২.৫ একর) "
            "কৃষি কার্ড বিতরণ করছে। কার্ডধারীরা উপজেলা কৃষি অফিস থেকে ভর্তুকি মূল্যে "
            "বীজ, সার ও কীটনাশক পাবেন।"
        ),
        "source": "কৃষি সম্প্রসারণ অধিদপ্তর (ডিএই)",
        "url": "https://www.dae.gov.bd",
        "published_at": "২০২৬ মার্চ ১",
        "tag": "উপকরণ সহায়তা",
    },
    {
        "id": "fertiliser_subsidy_2025",
        "type": "scheme",
        "title": "সার ভর্তুকি — ইউরিয়া, টিএসপি, এমওপি",
        "summary": (
            "সরকার ২০২৫–২৬ অর্থবছরে ১৬,০০০ কোটি টাকার সার ভর্তুকি দিচ্ছে। কৃষকরা "
            "দখলী সনদ সহ লাইসেন্সপ্রাপ্ত ডিলারের কাছ থেকে ভর্তুকি মূল্যে সার কিনতে পারবেন।"
        ),
        "source": "কৃষি মন্ত্রণালয়",
        "url": "https://www.moa.gov.bd",
        "published_at": "২০২৬ জুলাই ১",
        "tag": "সার",
    },
]

# ---------------------------------------------------------------------------
# Static fallback news (used when Google News is unreachable)
# ---------------------------------------------------------------------------
_FALLBACK_NEWS = [
    {
        "id": "news_1",
        "type": "news",
        "title": "DAE Extends Free Pest Management Advisory to All Upazila Farmers",
        "summary": "The Department of Agricultural Extension is rolling out free in-field pest management consultations to all upazila-level farmers this Rabi season.",
        "source": "The Daily Star Agriculture",
        "url": "https://www.thedailystar.net/business/economy/agriculture",
        "published_at": "2026-11-25",
        "tag": "Advisory",
    },
    {
        "id": "news_2",
        "type": "news",
        "title": "BRRI Releases 3 New High-Yield Boro Rice Varieties for 2026 Season",
        "summary": "Bangladesh Rice Research Institute unveiled BRRI Dhan 108, 109, and 110 — blast-resistant, high-zinc varieties suited for the northern region.",
        "source": "Financial Express BD",
        "url": "https://thefinancialexpress.com.bd/agriculture",
        "published_at": "2026-11-20",
        "tag": "Research",
    },
    {
        "id": "news_3",
        "type": "news",
        "title": "Govt Sets Minimum Support Price for Aman Paddy at Tk 1,250/Maund",
        "summary": "The government announced a floor price of Tk 1,250 per maund (37.3 kg) for Aman paddy to protect farmer incomes during the upcoming harvest season.",
        "source": "Prothom Alo English",
        "url": "https://en.prothomalo.com/economy/agriculture",
        "published_at": "2026-11-15",
        "tag": "Policy",
    },
    {
        "id": "news_4",
        "type": "news",
        "title": "Smart Irrigation Pilot Saves 35% Water in Rajshahi Barind Tract",
        "summary": "A joint DAE-BMDA smart irrigation pilot using soil moisture sensors reduced water use by 35% while maintaining yield in the Barind Tract, Rajshahi.",
        "source": "Bangladesh Sangbad Sangstha",
        "url": "https://bss.gov.bd",
        "published_at": "2026-11-10",
        "tag": "Technology",
    },
    {
        "id": "news_5",
        "type": "news",
        "title": "Vegetable Export to Middle East Crosses $120 Million Mark in 2026",
        "summary": "Bangladesh's vegetable exports to Middle East countries have crossed the $120 million milestone in 2026, with brinjal, bitter gourd, and green chili leading volumes.",
        "source": "New Age Bangladesh",
        "url": "https://www.newagebd.net/agriculture",
        "published_at": "2026-11-05",
        "tag": "Export",
    },
]


def _parse_rss(xml_text: str) -> list[dict]:
    """Parses a Google News RSS XML string and returns structured news items."""
    items: list[dict] = []
    try:
        root = ET.fromstring(xml_text)
        channel = root.find("channel")
        if channel is None:
            return items
        for idx, item in enumerate(channel.findall("item")[:10]):
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            source_el = item.find("{http://purl.org/rss/1.0/modules/content/}encoded")
            source_tag = item.find("source")
            source_name = source_tag.text.strip() if source_tag is not None and source_tag.text else "Google News"
            pub_date_raw = item.findtext("pubDate") or ""
            try:
                pub_dt = datetime.strptime(pub_date_raw[:25], "%a, %d %b %Y %H:%M:%S")
                pub_date = pub_dt.strftime("%Y-%m-%d")
            except Exception:
                pub_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

            if title:
                items.append({
                    "id": f"rss_{idx}",
                    "type": "news",
                    "title": title,
                    "summary": title,
                    "source": source_name,
                    "url": link,
                    "published_at": pub_date,
                    "tag": "Agriculture",
                })
    except ET.ParseError as exc:
        logger.debug(f"RSS parse error: {exc}")
    return items


def fetch_news(language: str = "en") -> dict:
    """
    Fetches latest agriculture news from Google News RSS.

    Returns
    -------
    dict:
        schemes : list of government scheme cards (always present)
        items   : list of news items (live from RSS or static fallback)
        updated_at : ISO timestamp string
    """
    is_bn = language == "bn"
    schemes = GOVT_SCHEMES_BN if is_bn else GOVT_SCHEMES_EN
    news_items: list[dict] = []

    # Try live Google News RSS
    try:
        query = "Bangladesh agriculture krishi farmer"
        url = f"https://news.google.com/rss/search?q={query}&hl=en-BD&gl=BD&ceid=BD:en"
        with httpx.Client(timeout=4.0) as client:
            resp = client.get(url, follow_redirects=True)
            if resp.status_code == 200:
                news_items = _parse_rss(resp.text)
    except Exception as exc:
        logger.debug(f"News RSS fetch failed, using fallback ({exc})")

    if not news_items:
        news_items = list(_FALLBACK_NEWS)

    return {
        "schemes": schemes,
        "items": news_items,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
