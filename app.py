from __future__ import annotations

import csv
import io
import json
import os
import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List, Tuple

import streamlit as st

RAW_ROWS = [
    "1 Fri, 1 Oct 18:45 A Australia v Hong Kong China Perth Stadium, Perth | Boorloo $635 $495 $340 $210 $105 $95 $45 $65 $30",
    "2 Sat, 2 Oct 12:15 F Wales v Zimbabwe Adelaide Oval, Adelaide | Tarntanya $120 $60 $95 $45 $80 $40 $60 $30 $40 $20 $20 $10",
    "3 Sat, 2 Oct 13:15 A New Zealand v Chile Perth Stadium, Perth | Boorloo $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "4 Sat, 2 Oct 17:45 E France v USA Docklands Stadium, Melbourne | Narrm $295 $145 $220 $110 $150 $75 $95 $45 $70 $35 $50 $25",
    "5 Sat, 2 Oct 20:15 F England v Tonga Brisbane Stadium, Brisbane | Meeanjin $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "6 Sun, 3 Oct 12:15 E Japan v Samoa Newcastle Stadium, Newcastle | Awabakal-Worimi $95 $45 $80 $40 $60 $30 $40 $20 $20 $10",
    "7 Sun, 3 Oct 14:15 B South Africa v Italy Adelaide Oval, Adelaide | Tarntanya $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "8 Sun, 3 Oct 17:15 D Scotland v Uruguay Docklands Stadium, Melbourne | Narrm $150 $75 $120 $60 $90 $45 $70 $35 $50 $25 $40 $20",
    "9 Sun, 3 Oct 20:15 B Georgia v Romania North Queensland Stadium, Townsville | Gurambilbarra $95 $45 $80 $40 $60 $30 $40 $20",
    "10 Mon, 4 Oct 14:15 C Fiji v Spain Newcastle Stadium, Newcastle | Awabakal-Worimi $95 $45 $80 $40 $60 $30 $40 $20 $20 $10",
    "11 Mon, 4 Oct 17:15 D Ireland v Portugal Sydney Football Stadium, Sydney | Gadigal $295 $145 $220 $110 $150 $75 $95 $45 $70 $35 $50 $25",
    "12 Mon, 4 Oct 18:45 C Argentina v Canada Brisbane Stadium, Brisbane | Meeanjin $150 $75 $120 $60 $90 $45 $70 $35 $50 $25 $40 $20",
    "13 Fri, 8 Oct 18:15 F Wales v Tonga Docklands Stadium, Melbourne | Narrm $120 $60 $95 $45 $80 $40 $60 $30 $50 $25 $40 $20",
    "14 Fri, 8 Oct 20:15 F England v Zimbabwe Adelaide Oval, Adelaide | Tarntanya $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "15 Sat, 9 Oct 12:15 E USA v Samoa Perth Stadium, Perth | Boorloo $120 $60 $95 $45 $80 $40 $60 $30 $50 $25 $40 $20",
    "16 Sat, 9 Oct 17:10 A New Zealand v Australia Stadium Australia, Sydney | Wangal $635 $495 $340 $210 $105 $95 $45 $65 $30",
    "17 Sat, 9 Oct 18:45 E France v Japan Brisbane Stadium, Brisbane | Meeanjin $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "18 Sat, 9 Oct 20:15 A Chile v Hong Kong China North Queensland Stadium, Townsville | Gurambilbarra $95 $45 $80 $40 $60 $30 $40 $20",
    "19 Sun, 10 Oct 12:15 C Fiji v Canada Adelaide Oval, Adelaide | Tarntanya $120 $60 $95 $45 $80 $40 $60 $30 $40 $20 $20 $10",
    "20 Sun, 10 Oct 15:15 C Argentina v Spain Docklands Stadium, Melbourne | Narrm $150 $75 $120 $60 $90 $45 $70 $35 $50 $25 $40 $20",
    "21 Sun, 10 Oct 16:45 B South Africa v Georgia Brisbane Stadium, Brisbane | Meeanjin $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "22 Sun, 10 Oct 17:45 D Ireland v Scotland Perth Stadium, Perth | Boorloo $635 $495 $340 $210 $105 $95 $45 $65 $30",
    "23 Mon, 11 Oct 17:15 D Uruguay v Portugal Newcastle Stadium, Newcastle | Awabakal-Worimi $95 $45 $80 $40 $60 $30 $40 $20 $20 $10",
    "24 Mon, 11 Oct 19:45 B Italy v Romania Sydney Football Stadium, Sydney | Gadigal $120 $60 $95 $45 $80 $40 $60 $30 $50 $25 $40 $20",
    "25 Fri, 15 Oct 17:15 A New Zealand v Hong Kong China Docklands Stadium, Melbourne | Narrm $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "26 Fri, 15 Oct 20:00 E Japan v USA Adelaide Oval, Adelaide | Tarntanya $120 $60 $95 $45 $80 $40 $60 $30 $40 $20 $20 $10",
    "27 Fri, 15 Oct 20:15 F Tonga v Zimbabwe North Queensland Stadium, Townsville | Gurambilbarra $95 $45 $80 $40 $60 $30 $40 $20",
    "28 Sat, 16 Oct 13:15 C Argentina v Fiji Adelaide Oval, Adelaide | Tarntanya $150 $75 $120 $60 $90 $45 $70 $35 $50 $25 $40 $20",
    "29 Sat, 16 Oct 15:10 A Australia v Chile Brisbane Stadium, Brisbane | Meeanjin $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "30 Sat, 16 Oct 19:45 F England v Wales Stadium Australia, Sydney | Wangal $635 $495 $340 $210 $105 $95 $45 $65 $30",
    "31 Sat, 16 Oct 20:15 C Spain v Canada North Queensland Stadium, Townsville | Gurambilbarra $95 $45 $80 $40 $60 $30 $40 $20",
    "32 Sun, 17 Oct 12:15 B Italy v Georgia Newcastle Stadium, Newcastle | Awabakal-Worimi $95 $45 $80 $40 $60 $30 $40 $20 $20 $10",
    "33 Sun, 17 Oct 14:45 D Ireland v Uruguay Docklands Stadium, Melbourne | Narrm $295 $145 $220 $110 $150 $75 $95 $45 $70 $35 $50 $25",
    "34 Sun, 17 Oct 16:15 D Scotland v Portugal Brisbane Stadium, Brisbane | Meeanjin $150 $75 $120 $60 $90 $45 $70 $35 $50 $25 $40 $20",
    "35 Sun, 17 Oct 19:45 E France v Samoa Sydney Football Stadium, Sydney | Gadigal $295 $145 $220 $110 $150 $75 $95 $45 $70 $35 $50 $25",
    "36 Sun, 17 Oct 19:15 B South Africa v Romania Perth Stadium, Perth | Boorloo $295 $145 $220 $110 $150 $75 $95 $45 $70 $35 $50 $25",
    "37 Sat, 23 Oct 14:15 R16 (1): 2nd Pool C v 2nd Pool F Sydney Football Stadium, Sydney | Gadigal $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "38 Sat, 23 Oct 15:45 R16 (2): 1st Pool A v 3rd Pool C|E|F Brisbane Stadium, Brisbane | Meeanjin $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "39 Sat, 23 Oct 19:15 R16 (3): 1st Pool E v 2nd Pool D Docklands Stadium, Melbourne | Narrm $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "40 Sat, 23 Oct 18:45 R16 (4): 1st Pool B v 3rd Pool D|E|F Perth Stadium, Perth | Boorloo $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "41 Sun, 24 Oct 14:15 R16 (5): 1st Pool C v 3rd Pool A|E|F Sydney Football Stadium, Sydney | Gadigal $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "42 Sun, 24 Oct 16:45 R16 (6): 1st Pool D v 3rd Pool B|E|F Docklands Stadium, Melbourne | Narrm $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "43 Sun, 24 Oct 18:15 R16 (7): 2nd Pool A v 2nd Pool E Brisbane Stadium, Brisbane | Meeanjin $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "44 Sun, 24 Oct 18:45 R16 (8): 1st Pool F v 2nd Pool B Perth Stadium, Perth | Boorloo $425 $330 $240 $120 $160 $80 $95 $45 $65 $30",
    "45 Sat, 30 Oct 16:45 QF1: Winner R16 (2) v Winner R16 (4) Stadium Australia, Sydney | Wangal $890 $690 $520 $380 $190 $230 $115 $130 $65",
    "46 Sat, 30 Oct 18:45 QF2: Winner R16 (1) v Winner R16 (3) Brisbane Stadium, Brisbane | Meeanjin $690 $520 $380 $230 $115 $180 $90 $130 $65",
    "47 Sun, 31 Oct 16:00 QF3: Winner R16 (5) v Winner R16 (6) Brisbane Stadium, Brisbane | Meeanjin $690 $520 $380 $230 $115 $180 $90 $130 $65",
    "48 Sun, 31 Oct 20:00 QF4: Winner R16 (7) v Winner R16 (8) Stadium Australia, Sydney | Wangal $890 $690 $520 $380 $190 $230 $115 $130 $65",
    "49 Fri, 5 Nov 20:00 SF1: Winner QF1 v Winner QF2 Stadium Australia, Sydney | Wangal $1,200 $930 $670 $420 $250 $150",
    "50 Sat, 6 Nov 20:00 SF2: Winner QF3 v Winner QF4 Stadium Australia, Sydney | Wangal $1,200 $930 $670 $420 $250 $150",
    "51 Fri, 12 Nov 19:45 Bronze final: Runner-up SF1 v Runner-up SF2 Stadium Australia, Sydney | Wangal $295 $145 $220 $110 $150 $75 $95 $45 $70 $35 $50 $25",
    "52 Sat, 13 Nov 20:00 Final: Winner SF1 v Winner SF2 Stadium Australia, Sydney | Wangal $1,950 $1,495 $995 $630 $370 $175",
]

VENUES = [
    "Perth Stadium",
    "Adelaide Oval",
    "Docklands Stadium",
    "Brisbane Stadium",
    "Newcastle Stadium",
    "North Queensland Stadium",
    "Sydney Football Stadium",
    "Stadium Australia",
]

TICKET_LABEL_SEQUENCE = [
    "Cat 1",
    "Cat 1 Child",
    "Cat 2",
    "Cat 2 Child",
    "Cat 3",
    "Cat 3 Child",
    "Cat 4",
    "Cat 4 Child",
    "Cat 5",
    "Cat 5 Child",
    "Cat 6",
    "Cat 6 Child",
    "Standing",
    "Standing Child",
]
BASE_TICKET_CATEGORIES = [c for c in TICKET_LABEL_SEQUENCE if "Child" not in c]

POOL_TEAMS = {
    "A": ["Australia", "New Zealand", "Hong Kong China", "Chile"],
    "B": ["South Africa", "Italy", "Georgia", "Romania"],
    "C": ["Argentina", "Fiji", "Spain", "Canada"],
    "D": ["Ireland", "Scotland", "Uruguay", "Portugal"],
    "E": ["France", "Japan", "USA", "Samoa"],
    "F": ["England", "Wales", "Tonga", "Zimbabwe"],
}

TEAM_ORDER = [team for pool in ["A", "B", "C", "D", "E", "F"] for team in POOL_TEAMS[pool]]
TEAM_TO_POOL = {team: pool for pool, teams in POOL_TEAMS.items() for team in teams}


def apply_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;600;700&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

        :root {
            --bg: #f3eee2;
            --panel: #fffaf0;
            --ink: #132018;
            --muted: #475447;
            --brand: #0f5a43;
            --brand-2: #ca4a1f;
            --line: #d9d1bf;
        }

        .stApp {
            background:
                radial-gradient(circle at 0% 0%, #ffe3be 0%, rgba(255, 227, 190, 0) 42%),
                radial-gradient(circle at 100% 0%, #b7dfcc 0%, rgba(183, 223, 204, 0) 36%),
                var(--bg);
            color: var(--ink);
            font-family: "IBM Plex Sans", sans-serif;
        }

        h1, h2, h3 {
            font-family: "Barlow Condensed", sans-serif !important;
            letter-spacing: 0.01em;
        }

        .hero {
            background: linear-gradient(125deg, #0d4734 0%, #1f7f5f 70%);
            border-radius: 16px;
            padding: 1.2rem 1.3rem;
            color: #f6f6f2;
            border: 1px solid rgba(255, 255, 255, 0.22);
            box-shadow: 0 8px 24px rgba(14, 50, 37, 0.15);
            margin-bottom: 1rem;
        }
        .hero h1 {
            margin: 0;
            font-size: 2.3rem;
            line-height: 1;
            text-transform: uppercase;
        }
        .hero p {
            margin: 0.45rem 0 0 0;
            color: #d7ecdf;
            font-size: 0.95rem;
        }

        .panel {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 14px;
            padding: 0.8rem 0.9rem;
            box-shadow: 0 4px 10px rgba(16, 32, 24, 0.06);
        }

        .section-title {
            margin-top: 0.9rem;
            margin-bottom: 0.35rem;
            color: var(--brand);
            font-weight: 700;
            font-size: 1.55rem;
            text-transform: uppercase;
            letter-spacing: 0.02em;
        }

        .section-subtitle {
            color: var(--muted);
            margin-bottom: 0.6rem;
            font-size: 0.95rem;
        }

        .stMetric {
            background: var(--panel);
            border: 1px solid var(--line);
            border-radius: 12px;
            padding: 0.4rem 0.6rem;
        }

        /* Improve table readability for ticket and planner tables */
        .stTable table {
            background: #ffffff;
            border: 1px solid #cfc6b3;
        }
        .stTable th {
            background: #e8f0eb;
            color: #102219;
            border-bottom: 1px solid #cfc6b3;
            font-weight: 700;
        }
        .stTable td {
            color: #111111;
            border-bottom: 1px solid #e7decc;
        }
        .stTable tr:nth-child(even) td {
            background: #fbf8f2;
        }

        /* Make select/radio controls high-contrast and easier to read */
        div[data-baseweb="select"] > div {
            background: #ffffff !important;
            border: 1px solid #b9af99 !important;
            color: #0f1f16 !important;
        }
        div[role="radiogroup"] {
            background: #ffffff;
            border: 1px solid #cfc6b3;
            border-radius: 10px;
            padding: 0.35rem 0.5rem;
        }
        div[role="radiogroup"] label,
        div[role="radiogroup"] span,
        div[role="radiogroup"] p {
            color: #0f1f16 !important;
            font-weight: 600 !important;
        }
        .stCheckbox label, .stCheckbox span, .stCheckbox p {
            color: #0f1f16 !important;
            font-weight: 600 !important;
        }
        .stSelectbox label, .stRadio label, .stMultiSelect label, .stMultiSelect p {
            color: #0f1f16 !important;
            font-weight: 600 !important;
        }
        .stNumberInput label, .stNumberInput p, .stNumberInput span {
            color: #0f1f16 !important;
            font-weight: 600 !important;
        }

        .stButton > button, .stDownloadButton > button {
            background: linear-gradient(90deg, var(--brand-2), #db6d2b);
            color: #fff;
            border: 0;
            border-radius: 10px;
            font-weight: 600;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            filter: brightness(1.04);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str = "") -> None:
    st.markdown(f"<div class='section-title'>{title}</div>", unsafe_allow_html=True)
    if subtitle:
        st.markdown(f"<div class='section-subtitle'>{subtitle}</div>", unsafe_allow_html=True)


@dataclass
class Match:
    match_no: int
    date_label: str
    kickoff: str
    stage: str
    fixture: str
    venue: str
    city: str
    place_label: str
    kickoff_dt: datetime
    ticket_options: Dict[str, int]
    teams: List[str]


@st.cache_data(show_spinner=False)
def load_pdf_price_map(pdf_path: str) -> Dict[int, Dict[str, int]]:
    """
    Parse ticket prices by true table columns from the local PDF.

    Uses macOS Quartz line selections with x-positions to map values into:
    Cat 1, Cat 1 Child, ... Cat 6 Child, Standing, Standing Child.
    Blank cells in the PDF remain blank and do not shift later categories.
    """
    try:
        import Quartz
        from Foundation import NSURL
    except Exception:
        return {}

    if not os.path.exists(pdf_path):
        return {}

    url = NSURL.fileURLWithPath_(pdf_path)
    doc = Quartz.PDFDocument.alloc().initWithURL_(url)
    if doc is None or doc.pageCount() == 0:
        return {}

    page = doc.pageAtIndex_(0)
    lines = page.selectionForAll().selectionsByLine()

    entries = []
    for sel in lines:
        text = (sel.string() or "").replace("\n", " ").strip()
        if not text:
            continue
        b = sel.boundsForPage_(page)
        entries.append({"x": float(b.origin.x), "y": float(b.origin.y), "text": text})

    # Discover price column anchors from one-price chunks near the ticket table.
    single_price_x = []
    for e in entries:
        if e["x"] < 600:
            continue
        if len(re.findall(r"\$[\d,]+", e["text"])) == 1:
            single_price_x.append(e["x"])
    single_price_x.sort()

    clusters: List[List[float]] = []
    for x in single_price_x:
        if not clusters or abs(x - (sum(clusters[-1]) / len(clusters[-1]))) > 15:
            clusters.append([x])
        else:
            clusters[-1].append(x)

    anchors = [sum(c) / len(c) for c in clusters]
    if len(anchors) < 12:
        return {}
    anchors = anchors[-14:]

    row_entries = [e for e in entries if re.match(r"^\d+\s(?:Mon|Tue|Wed|Thu|Fri|Sat|Sun),", e["text"])]
    if len(row_entries) < 52:
        return {}

    row_entries.sort(key=lambda e: -e["y"])
    row_y = [r["y"] for r in row_entries]

    prices_by_match: Dict[int, Dict[str, int | None]] = {}
    for r in row_entries:
        match_no = int(re.match(r"^(\d+)", r["text"]).group(1))  # type: ignore[union-attr]
        prices_by_match[match_no] = {label: None for label in TICKET_LABEL_SEQUENCE}

    def nearest_row_index(y: float) -> int:
        return min(range(len(row_y)), key=lambda i: abs(row_y[i] - y))

    for e in entries:
        price_tokens = re.findall(r"\$([\d,]+)", e["text"])
        if not price_tokens:
            continue

        idx = nearest_row_index(e["y"])
        if abs(row_y[idx] - e["y"]) > 2.0:
            continue
        match_no = int(re.match(r"^(\d+)", row_entries[idx]["text"]).group(1))  # type: ignore[union-attr]

        if e["x"] < anchors[0] - 20:
            # Prices embedded in the left metadata chunk: start from first empty column.
            start_col = next(
                (i for i, label in enumerate(TICKET_LABEL_SEQUENCE) if prices_by_match[match_no][label] is None),
                0,
            )
        else:
            start_col = min(range(len(anchors)), key=lambda i: abs(anchors[i] - e["x"]))

        for offset, tok in enumerate(price_tokens):
            col = start_col + offset
            if col >= len(TICKET_LABEL_SEQUENCE):
                break
            prices_by_match[match_no][TICKET_LABEL_SEQUENCE[col]] = int(tok.replace(",", ""))

    out: Dict[int, Dict[str, int]] = {}
    for match_no, mapping in prices_by_match.items():
        out[match_no] = {k: v for k, v in mapping.items() if v is not None}
    return out


@st.cache_data(show_spinner=False)
def load_static_price_map(json_path: str) -> Dict[int, Dict[str, int]]:
    if not os.path.exists(json_path):
        return {}
    with open(json_path, "r", encoding="utf-8") as f:
        raw = json.load(f)
    out: Dict[int, Dict[str, int]] = {}
    for k, v in raw.items():
        out[int(k)] = {str(label): int(price) for label, price in v.items()}
    return out


def parse_ticket_options(prices: List[int]) -> Dict[str, int]:
    """
    Map ordered prices to ticket categories.

    The PDF text extraction flattens blank cells. Some matches omit child prices in specific
    categories, so we infer child rows by the observed pricing pattern (typically around 50%
    of the corresponding adult price) instead of assuming a fixed alternating sequence.
    """
    options: Dict[str, int] = {}

    def is_probable_child(curr_adult: int, next_price: int, next_next_price: int | None) -> bool:
        # Typical child prices are around half of adult.
        if next_price > curr_adult * 0.62:
            return False
        # If the next value itself appears to have its own child after it, treat next as adult.
        if next_next_price is not None and next_next_price <= next_price * 0.62:
            return False
        return True

    active_base_labels = BASE_TICKET_CATEGORIES
    pairwise_pattern = (
        len(prices) % 2 == 0
        and all(prices[i + 1] <= prices[i] * 0.62 for i in range(0, len(prices), 2))
    )
    if pairwise_pattern:
        adult_categories = min(len(active_base_labels), len(prices) // 2)
    else:
        adult_categories = min(len(active_base_labels), len(prices))
    active_labels = active_base_labels[:adult_categories]

    i = 0
    price_idx = 0
    while i < len(active_labels) and price_idx < len(prices):
        cat_label = active_labels[i]
        adult_price = prices[price_idx]
        options[cat_label] = adult_price
        price_idx += 1

        if price_idx < len(prices):
            next_price = prices[price_idx]
            next_next_price = prices[price_idx + 1] if price_idx + 1 < len(prices) else None
            remaining_prices = len(prices) - price_idx
            remaining_adult_categories = len(active_labels) - (i + 1)
            can_consume_child = (remaining_prices - 1) >= remaining_adult_categories
            if can_consume_child and is_probable_child(adult_price, next_price, next_next_price):
                options[f"{cat_label} Child"] = next_price
                price_idx += 1
        i += 1

    while price_idx < len(prices):
        options[f"Extra {price_idx + 1}"] = prices[price_idx]
        price_idx += 1
    return options


def parse_row(raw: str, pdf_price_map: Dict[int, Dict[str, int]]) -> Match:
    prices = [int(p.replace(",", "")) for p in re.findall(r"\$([\d,]+)", raw)]
    left = re.sub(r"\s*\$[\d,]+", "", raw).strip()

    m = re.match(r"^(\d+)\s([A-Za-z]{3},\s\d+\s[A-Za-z]{3})\s(\d{2}:\d{2})\s(.+)$", left)
    if not m:
        raise ValueError(f"Unable to parse row prefix: {raw}")

    match_no = int(m.group(1))
    date_label = m.group(2)
    kickoff = m.group(3)
    remainder = m.group(4)

    venue_name = next((v for v in VENUES if v in remainder), None)
    if not venue_name:
        raise ValueError(f"Could not detect venue for row: {raw}")

    stage_and_fixture, venue_tail = remainder.split(venue_name, 1)
    stage_and_fixture = stage_and_fixture.strip()

    if " " in stage_and_fixture:
        first_token, rest = stage_and_fixture.split(" ", 1)
    else:
        first_token, rest = stage_and_fixture, ""

    if first_token in {"A", "B", "C", "D", "E", "F"}:
        stage = first_token
        fixture = rest.strip()
    else:
        stage = "Knockout"
        fixture = stage_and_fixture

    venue_tail = venue_tail.strip()
    city_part, place_label = venue_tail.split("|", 1)
    city = city_part.lstrip(",").strip()
    place_label = place_label.strip()

    kickoff_dt = datetime.strptime(f"{date_label} 2027 {kickoff}", "%a, %d %b %Y %H:%M")
    teams = [t.strip() for t in fixture.split(" v ", 1)] if " v " in fixture else []

    ticket_options = pdf_price_map.get(match_no, parse_ticket_options(prices))

    return Match(
        match_no=match_no,
        date_label=date_label,
        kickoff=kickoff,
        stage=stage,
        fixture=fixture,
        venue=venue_name,
        city=city,
        place_label=place_label,
        kickoff_dt=kickoff_dt,
        ticket_options=ticket_options,
        teams=teams,
    )


def load_matches() -> List[Match]:
    base_dir = os.path.dirname(__file__)
    pdf_price_map = load_static_price_map(os.path.join(base_dir, "price_map.json"))
    if not pdf_price_map:
        pdf_price_map = load_pdf_price_map(
            os.path.join(base_dir, "RWC-2027_Match-Schedule_Ticketing_Public.pdf")
        )
    matches = [parse_row(row, pdf_price_map) for row in RAW_ROWS]
    return sorted(matches, key=lambda m: m.kickoff_dt)


def init_state() -> None:
    if "planner" not in st.session_state:
        st.session_state.planner = []
    if "selected_team" not in st.session_state:
        st.session_state.selected_team = None
    if "expected_position" not in st.session_state:
        st.session_state.expected_position = "1st"
    if "party_adults" not in st.session_state:
        st.session_state.party_adults = 1
    if "party_children" not in st.session_state:
        st.session_state.party_children = 0


def add_to_planner(
    match: Match,
    adult_ticket_label: str,
    adult_price: int,
    child_ticket_label: str,
    child_price: int,
    adults: int,
    children: int,
) -> None:
    line_total = adults * adult_price + children * child_price
    st.session_state.planner.append(
        {
            "match_no": match.match_no,
            "date": match.kickoff_dt.strftime("%a %d %b %Y"),
            "kickoff": match.kickoff,
            "fixture": match.fixture,
            "stage": match.stage,
            "location": f"{match.venue}, {match.city}",
            "adult_ticket": adult_ticket_label,
            "adult_price": adult_price,
            "adults": adults,
            "child_ticket": child_ticket_label,
            "child_price": child_price,
            "children": children,
            "line_total": line_total,
        }
    )


def sorted_planner_items() -> List[Dict[str, str]]:
    return sorted(
        st.session_state.planner,
        key=lambda item: datetime.strptime(
            f"{item['date']} {item['kickoff']}",
            "%a %d %b %Y %H:%M",
        ),
    )


def planner_table_rows() -> List[Dict[str, str]]:
    rows = []
    for i, item in enumerate(sorted_planner_items(), start=1):
        rows.append(
            {
                "#": str(i),
                "Match": f"{item['match_no']} - {item['fixture']}",
                "When": f"{item['date']} {item['kickoff']}",
                "Location": item["location"],
                "Adults": str(item["adults"]),
                "Children": str(item["children"]),
                "Ticket(s)": f"A:{item['adult_ticket']} / C:{item['child_ticket']}",
                "Price (AUD)": item["line_total"],
            }
        )
    if rows:
        total = sum(item["line_total"] for item in st.session_state.planner)
        rows.append(
            {
                "#": "TOTAL",
                "Match": "",
                "When": "",
                "Location": "",
                "Adults": "",
                "Children": "",
                "Ticket(s)": "",
                "Price (AUD)": total,
            }
        )
    return rows


def planner_csv_bytes() -> bytes:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "match_no",
            "date",
            "kickoff",
            "stage",
            "fixture",
            "location",
            "adult_ticket_option",
            "adult_price_aud",
            "adults",
            "child_ticket_option",
            "child_price_aud",
            "children",
            "line_total_aud",
        ]
    )

    for item in sorted_planner_items():
        writer.writerow(
            [
                item["match_no"],
                item["date"],
                item["kickoff"],
                item["stage"],
                item["fixture"],
                item["location"],
                item["adult_ticket"],
                item["adult_price"],
                item["adults"],
                item["child_ticket"],
                item["child_price"],
                item["children"],
                item["line_total"],
            ]
        )

    total = sum(item["line_total"] for item in st.session_state.planner)
    writer.writerow([])
    writer.writerow(["", "", "", "", "", "", "", "", "", "", "", "TOTAL_AUD", total])
    return output.getvalue().encode("utf-8")


def planner_print_text() -> str:
    grouped = defaultdict(list)
    for item in sorted_planner_items():
        grouped[(item["date"], item["location"])].append(item)

    lines = []
    lines.append("RWC 2027 Planner - Print Summary")
    lines.append("")

    grand_total = 0
    for (date, location) in sorted(grouped.keys()):
        entries = grouped[(date, location)]
        lines.append(f"{date} | {location}")
        lines.append("-" * 72)
        subtotal = 0
        for i, entry in enumerate(entries, start=1):
            price = entry["line_total"]
            subtotal += price
            grand_total += price
            lines.append(
                f"{i}. {entry['kickoff']}  {entry['fixture']}  [A:{entry['adult_ticket']} x{entry['adults']}, C:{entry['child_ticket']} x{entry['children']}]  AUD ${price:,}"
            )
        lines.append(f"Subtotal: AUD ${subtotal:,}")
        lines.append("")

    lines.append("=" * 72)
    lines.append(f"Grand Total: AUD ${grand_total:,}")
    lines.append("=" * 72)
    return "\n".join(lines)


def compute_knockout_path(matches: List[Match], pool: str, position: str) -> Tuple[List[Match], List[Match], List[Match], List[Match]]:
    def mregex(pattern: str, text: str) -> str | None:
        m = re.search(pattern, text)
        return m.group(1) if m else None

    r16 = [
        m
        for m in matches
        if m.stage == "Knockout" and "R16 (" in m.fixture and f"{position} Pool {pool}" in m.fixture
    ]
    r16_ids = {mregex(r"R16 \((\d+)\)", m.fixture) for m in r16}
    r16_ids.discard(None)

    qf = [
        m
        for m in matches
        if m.stage == "Knockout"
        and m.fixture.startswith("QF")
        and any(f"R16 ({rid})" in m.fixture for rid in r16_ids)
    ]
    qf_ids = {mregex(r"(QF\d+):", m.fixture) for m in qf}
    qf_ids.discard(None)

    sf = [
        m
        for m in matches
        if m.stage == "Knockout"
        and m.fixture.startswith("SF")
        and any(qid in m.fixture for qid in qf_ids)
    ]
    sf_ids = {mregex(r"(SF\d+):", m.fixture) for m in sf}
    sf_ids.discard(None)

    finals: List[Match] = []
    if sf_ids:
        finals = [
            m
            for m in matches
            if m.stage == "Knockout"
            and (m.fixture.startswith("Final:") or m.fixture.startswith("Bronze final:"))
        ]
    return r16, qf, sf, finals


def resolve_ticket_for_match(match: Match, preferred_label: str) -> Tuple[str, int, bool]:
    if preferred_label in match.ticket_options:
        return preferred_label, match.ticket_options[preferred_label], False

    fallback_candidates = [
        preferred_label.replace(" Child", ""),
        "Cat 3",
        "Cat 2",
        "Cat 4",
        "Standing",
    ]
    for label in fallback_candidates:
        if label in match.ticket_options:
            return label, match.ticket_options[label], True

    first_label = next(iter(match.ticket_options.keys()))
    return first_label, match.ticket_options[first_label], True


def resolve_party_tickets(
    match: Match,
    preferred_category: str,
) -> Tuple[str, int, str, int, bool]:
    adult_label, adult_price, adult_fallback = resolve_ticket_for_match(match, preferred_category)
    child_preferred = f"{preferred_category} Child"
    child_fallback = False

    if child_preferred in match.ticket_options:
        child_label = child_preferred
        child_price = match.ticket_options[child_preferred]
    else:
        child_label = "No child fare"
        child_price = adult_price
        child_fallback = True

    return adult_label, adult_price, child_label, child_price, (adult_fallback or child_fallback)


def planner_contains(
    match_no: int,
    adult_ticket: str,
    child_ticket: str,
    adults: int,
    children: int,
) -> bool:
    return any(
        item["match_no"] == match_no
        and item["adult_ticket"] == adult_ticket
        and item["child_ticket"] == child_ticket
        and item["adults"] == adults
        and item["children"] == children
        for item in st.session_state.planner
    )


def add_matches_with_category(matches: List[Match], preferred_category: str) -> Tuple[int, int]:
    added_count = 0
    fallback_count = 0
    for m in matches:
        adults = int(st.session_state.party_adults)
        children = int(st.session_state.party_children)
        adult_label, adult_price, child_label, child_price, used_fallback = resolve_party_tickets(m, preferred_category)
        if planner_contains(m.match_no, adult_label, child_label, adults, children):
            continue
        add_to_planner(m, adult_label, adult_price, child_label, child_price, adults, children)
        added_count += 1
        if used_fallback:
            fallback_count += 1
    return added_count, fallback_count


def nearby_same_location_matches(reference_matches: List[Match], all_matches: List[Match]) -> List[Match]:
    schedule = sorted(all_matches, key=lambda m: m.kickoff_dt)
    ref_ids = {m.match_no for m in reference_matches}
    out: List[Match] = []
    seen = set()

    for ref in reference_matches:
        ref_day = ref.kickoff_dt.date()
        ref_location = f"{ref.venue}, {ref.city}"
        for candidate in schedule:
            if candidate.match_no in ref_ids or candidate.match_no in seen:
                continue
            candidate_location = f"{candidate.venue}, {candidate.city}"
            if candidate_location != ref_location:
                continue
            day_diff = abs((candidate.kickoff_dt.date() - ref_day).days)
            if day_diff <= 1:
                seen.add(candidate.match_no)
                out.append(candidate)

    return sorted(out, key=lambda m: m.kickoff_dt)


def render_match_cards(matches: List[Match], selected_category: str, key_prefix: str) -> None:
    columns = st.columns(3)
    for idx, m in enumerate(sorted(matches, key=lambda x: x.kickoff_dt)):
        adults = int(st.session_state.party_adults)
        children = int(st.session_state.party_children)
        adult_label, adult_price, child_label, child_price, used_fallback = resolve_party_tickets(m, selected_category)
        line_total = adults * adult_price + children * child_price
        with columns[idx % 3]:
            with st.container(border=True):
                st.markdown(f"**{m.fixture}**")
                st.caption(
                    f"{m.kickoff_dt.strftime('%a, %d %b %H:%M')} | {m.venue}, {m.city}"
                )
                st.markdown(f"Pool/Stage: `{m.stage}`")
                st.markdown(f"Adult: `{adult_label}` @ `${adult_price:,}`")
                st.markdown(f"Child: `{child_label}` @ `${child_price:,}`")
                st.markdown(f"Party Total: `${line_total:,}`")
                if st.button(
                    f"Add Match {m.match_no}",
                    key=f"{key_prefix}_add_{m.match_no}_{adult_label}_{child_label}",
                    use_container_width=True,
                ):
                    add_to_planner(
                        m,
                        adult_label,
                        adult_price,
                        child_label,
                        child_price,
                        adults,
                        children,
                    )
                    if used_fallback:
                        st.warning(
                            f"Exact adult/child category not fully available for match {m.match_no}; fallback pricing applied."
                        )
                    else:
                        st.success(f"Added match {m.match_no} for {adults} adult(s) and {children} child(ren).")


def match_table_rows(matches: List[Match]) -> List[Dict[str, str]]:
    rows: List[Dict[str, str]] = []
    for m in sorted(matches, key=lambda x: x.kickoff_dt):
        row: Dict[str, str] = {
            "Match #": str(m.match_no),
            "Date": m.kickoff_dt.strftime("%a %d %b %Y"),
            "Kickoff": m.kickoff,
            "Pool/Stage": f"Pool {m.stage}" if m.stage in {"A", "B", "C", "D", "E", "F"} else m.stage,
            "Fixture": m.fixture,
            "Venue": m.venue,
            "City": m.city,
        }
        for label in TICKET_LABEL_SEQUENCE:
            value = m.ticket_options.get(label)
            row[label] = f"${value:,}" if value is not None else ""
        rows.append(row)
    return rows


def render() -> None:
    st.set_page_config(page_title="RWC 2027 Planner", layout="wide")
    apply_theme()
    st.markdown(
        """
        <div class="hero">
            <h1>RWC 2027 Planner</h1>
            <p>Filter fixtures by city and team, choose ticket options, and build a total-cost match plan.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    init_state()
    matches = load_matches()
    section_header("Select Your Team")
    top_pools = st.columns(3)
    bottom_pools = st.columns(3)
    pool_rows = [("A", top_pools[0]), ("B", top_pools[1]), ("C", top_pools[2]), ("D", bottom_pools[0]), ("E", bottom_pools[1]), ("F", bottom_pools[2])]
    for pool, col in pool_rows:
        with col:
            st.markdown(f"**Pool {pool}**")
            for team in POOL_TEAMS[pool]:
                is_selected = st.session_state.selected_team == team
                button_type = "primary" if is_selected else "secondary"
                if st.button(
                    team,
                    key=f"team_{pool}_{team}",
                    use_container_width=True,
                    type=button_type,
                ):
                    st.session_state.selected_team = team
                    st.rerun()

    col_a, col_b = st.columns([1, 1])
    with col_a:
        section_header("Expected Pool Position")
        pos_cols = st.columns(3)
        for idx, pos in enumerate(["1st", "2nd", "3rd"]):
            btn_type = "primary" if st.session_state.expected_position == pos else "secondary"
            if pos_cols[idx].button(
                pos,
                key=f"expected_position_{pos}",
                use_container_width=True,
                type=btn_type,
            ):
                st.session_state.expected_position = pos
                st.rerun()
        selected_position = st.session_state.expected_position
    with col_b:
        section_header("Select Ticket Category")
        selected_category = st.selectbox(
            "Ticket category",
            options=BASE_TICKET_CATEGORIES,
            index=2,
            label_visibility="collapsed",
            key="selected_ticket_category",
        )
        party_cols = st.columns(2)
        with party_cols[0]:
            st.number_input(
                "Adults",
                min_value=1,
                max_value=20,
                step=1,
                key="party_adults",
            )
        with party_cols[1]:
            st.number_input(
                "Children",
                min_value=0,
                max_value=20,
                step=1,
                key="party_children",
            )

    section_header("View Matches")
    match_view_mode = st.radio(
        "View match list by",
        options=["By Date", "By City"],
        horizontal=True,
        key="match_view_mode",
    )

    if match_view_mode == "By Date":
        unique_dates = sorted(
            {m.kickoff_dt.strftime("%a %d %b %Y") for m in matches},
            key=lambda d: datetime.strptime(d, "%a %d %b %Y"),
        )
        selected_date = st.selectbox(
            "Choose date",
            options=["All Dates"] + unique_dates,
            key="date_view_selector",
        )
        table_matches = (
            matches
            if selected_date == "All Dates"
            else [m for m in matches if m.kickoff_dt.strftime("%a %d %b %Y") == selected_date]
        )
        st.caption(f"Showing {len(table_matches)} matches")
        st.dataframe(match_table_rows(table_matches), use_container_width=True, hide_index=True)
    else:
        cities = sorted({m.city for m in matches})
        selected_city = st.selectbox(
            "Choose city",
            options=["All Cities"] + cities,
            key="city_view_selector",
        )
        table_matches = matches if selected_city == "All Cities" else [m for m in matches if m.city == selected_city]
        st.caption(f"Showing {len(table_matches)} matches")
        st.dataframe(match_table_rows(table_matches), use_container_width=True, hide_index=True)

    table_add_col1, table_add_col2, table_add_col3 = st.columns([1.2, 2.3, 1.2])
    with table_add_col1:
        table_add_category = st.selectbox(
            "Category for selected matches",
            options=BASE_TICKET_CATEGORIES,
            index=2,
            key="table_add_category",
        )
    with table_add_col2:
        match_option_map = {
            f"{m.match_no}. {m.kickoff_dt.strftime('%a %d %b %H:%M')} | {m.fixture} | {m.venue}, {m.city}": m
            for m in sorted(table_matches, key=lambda x: x.kickoff_dt)
        }
        selected_match_labels = st.multiselect(
            "Matches to add from this table",
            options=list(match_option_map.keys()),
            key="table_add_matches",
        )
    with table_add_col3:
        st.write("")
        st.write("")
        if st.button("Add Selected to Planner", use_container_width=True, key="add_selected_from_table"):
            selected_matches = [match_option_map[label] for label in selected_match_labels]
            added_count, fallback_count = add_matches_with_category(selected_matches, table_add_category)
            if fallback_count:
                st.warning(
                    f"Added {added_count} matches. {fallback_count} used a fallback category where `{table_add_category}` was unavailable."
                )
            else:
                st.success(f"Added {added_count} matches to planner.")

    selected_team = st.session_state.selected_team
    if selected_team:
        st.markdown(
            f"""
            <div class="panel">
                <strong>Selected team:</strong> {selected_team} (Pool {TEAM_TO_POOL[selected_team]})<br/>
                <strong>Selected category:</strong> {selected_category}<br/>
                <strong>Party size:</strong> {int(st.session_state.party_adults)} adult(s), {int(st.session_state.party_children)} child(ren)
            </div>
            """,
            unsafe_allow_html=True,
        )

        pool_matches = [m for m in matches if selected_team in m.teams]
        section_header("Pool Stage Fixtures")
        pool_view_mode = st.radio(
            "Fixture view mode",
            options=["By Match", "By Date"],
            horizontal=True,
            key=f"pool_view_mode_{selected_team}",
        )
        context_col1, context_col2 = st.columns([2, 1])
        with context_col1:
            show_adjacent = st.checkbox(
                "Show surrounding matches (before/after each team fixture)",
                value=False,
                key=f"show_adjacent_{selected_team}",
            )
        with context_col2:
            st.caption("Same location, +/-1 day window")
        if not pool_matches:
            st.info("No pool fixtures found for selected team.")
        elif st.button("Add All Pool Fixtures", key=f"add_all_pool_{selected_team}", use_container_width=True):
            added_count, fallback_count = add_matches_with_category(pool_matches, selected_category)
            if fallback_count:
                st.warning(
                    f"Added {added_count} pool fixtures. {fallback_count} used fallback adult/child pricing."
                )
            else:
                st.success(f"Added {added_count} pool fixtures to planner.")
        if pool_view_mode == "By Match":
            render_match_cards(pool_matches, selected_category, f"pool_{selected_team}")
        else:
            date_sorted_pool = sorted(pool_matches, key=lambda m: m.kickoff_dt)
            render_match_cards(date_sorted_pool, selected_category, f"pool_{selected_team}_by_date")

        if show_adjacent:
            nearby = nearby_same_location_matches(pool_matches, matches)
            section_header("Surrounding Matches", "Matches at the same location within 1 day (before/after/same day).")
            if nearby:
                render_match_cards(nearby, selected_category, f"nearby_{selected_team}")
            else:
                st.info("No nearby same-location matches found for the selected team fixtures.")

        section_header("Potential Knockout Path", f"Assuming {selected_team} finishes {selected_position} in Pool {TEAM_TO_POOL[selected_team]}.")
        r16, qf, sf, finals = compute_knockout_path(matches, TEAM_TO_POOL[selected_team], selected_position)
        path_matches = r16 + qf + sf + finals
        if not path_matches:
            st.info("No knockout path generated for this selection.")
        elif st.button("Add Full Knockout Path", key=f"add_all_path_{selected_team}_{selected_position}", use_container_width=True):
            added_count, fallback_count = add_matches_with_category(path_matches, selected_category)
            if fallback_count:
                st.warning(
                    f"Added {added_count} knockout matches. {fallback_count} used fallback adult/child pricing."
                )
            else:
                st.success(f"Added {added_count} knockout-path matches to planner.")
        render_match_cards(path_matches, selected_category, f"path_{selected_team}_{selected_position}")
    else:
        st.info("Pick a team above to show their pool fixtures and possible knockout path.")

    section_header("Your Planner", "Review selected tickets and export your itinerary.")
    planner_rows = planner_table_rows()

    if not planner_rows:
        st.info("No matches added yet.")
    else:
        st.table(planner_rows)
        total = sum(item["line_total"] for item in st.session_state.planner)
        st.metric("Total Planned Ticket Cost (AUD)", f"${total:,}")
        st.download_button(
            label="Download Plan as CSV",
            data=planner_csv_bytes(),
            file_name="rwc_2027_plan.csv",
            mime="text/csv",
        )
        st.download_button(
            label="Download Print-Friendly Plan (.txt)",
            data=planner_print_text().encode("utf-8"),
            file_name="rwc_2027_plan_print.txt",
            mime="text/plain",
        )

        if st.button("Clear Planner"):
            st.session_state.planner = []
            st.rerun()

    with st.expander("Data source and parsing notes"):
        st.write(
            "Source: RWC 2027 Match Schedule & Ticketing PDF (02/2026). "
            "When the local PDF file is present, prices are mapped by actual table column positions "
            "(Cat 1..Cat 6 + Child and Standing + Standing Child), so missing child cells do not shift categories."
        )
        st.code(json.dumps({"matches_loaded": len(matches)}, indent=2), language="json")


if __name__ == "__main__":
    render()
