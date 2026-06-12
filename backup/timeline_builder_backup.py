import re
from dateutil import parser


def build_timeline(text: str):
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    timeline = []

    date_pattern = re.compile(
        r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s?\d{2,4}?)",
        flags=re.IGNORECASE
    )
    time_pattern = re.compile(r"\b\d{1,2}:\d{2}\s?(?:AM|PM|am|pm)\b")

    for line in lines:
        date_match = date_pattern.search(line)
        time_match = time_pattern.search(line)

        if date_match:
            raw_date = date_match.group(1)
            parsed = parse_date_safe(raw_date)
            timeline.append({"date": parsed if parsed else raw_date, "event": line[:300]})
        elif time_match:
            timeline.append({"date": time_match.group(0), "event": line[:300]})
        elif "today" in line.lower():
            timeline.append({"date": "Today", "event": line[:300]})
        elif "yesterday" in line.lower():
            timeline.append({"date": "Yesterday", "event": line[:300]})

    return timeline


def parse_date_safe(raw_date):
    try:
        dt = parser.parse(raw_date, dayfirst=True, fuzzy=True)
        return dt.strftime("%Y-%m-%d")
    except Exception:
        return None
