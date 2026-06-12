import re

SUSPICIOUS_WORDS = [
    "blackmail", "threat", "leak", "fraud", "scam", "money", "transfer",
    "pay", "password", "otp", "account", "hack", "harass", "abuse",
    "fake", "loan", "crypto", "urgent", "private photo", "morphed",
    "sextortion", "ransom", "illegal", "warning", "ignore", "photos",
    "data", "amount", "access", "blackmailing", "family", "friends",
    "waste", "last warning", "send", "leak everything", "payment"
]

COMMON_LOCATIONS = [
    "Chennai", "Madurai", "Coimbatore", "Salem", "Theni", "Dindigul",
    "Trichy", "Bangalore", "Mumbai", "Delhi", "Hyderabad", "Kerala",
    "Tamil Nadu", "India"
]

IGNORE_NAMES = {
    "Today", "Inbox", "Account", "Message", "Phone", "Numbers", "Emails",
    "Money", "Demands", "Threat", "Messages", "Unknown", "Regarding",
    "Contact", "Team", "Send", "Call", "Okay", "Dont", "Don", "Think",
    "Carefully", "Evidence", "File", "Your", "You", "This", "That",
    "Screenshot", "Analysis", "Case", "Save", "Whois", "Hello", "Hi",
    "Last", "Seen", "Amount", "Data", "Everything", "Warning", "Safely",
    "Access", "User", "Online", "Photo", "Photos", "Chat", "Chats",
    "Family", "Friends", "Time", "Tomorrow", "Yesterday", "Now",
    "Subject", "Email", "URL", "URLs", "Location", "Locations",
    "Extracted", "Investigation", "Assistant", "Risk", "Level"
}


def unique_sorted(items):
    cleaned = []
    seen = set()
    for item in items:
        item = str(item).strip(" .,:;|[](){}<>")
        if not item:
            continue
        key = item.lower()
        if key not in seen:
            cleaned.append(item)
            seen.add(key)
    return sorted(cleaned, key=lambda x: x.lower())


def normalize_ocr_text(text):
    text = text.replace("₹", " Rs ")
    text = text.replace("|", " ")
    text = text.replace(" at ", "@")
    text = text.replace(" dot ", ".")
    text = text.replace("[at]", "@").replace("(at)", "@")
    text = text.replace("[dot]", ".").replace("(dot)", ".")
    text = re.sub(r"\s*@\s*", "@", text)
    text = re.sub(r"\s+\.\s+", ".", text)
    text = re.sub(r"\s+", " ", text)
    return text


def extract_emails(text):
    emails = []

    normal = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
    emails += re.findall(normal, text)

    fixed_text = (
        text.replace("gmaiI", "gmail")
        .replace("gmaii", "gmail")
        .replace("gmall", "gmail")
        .replace("gnail", "gmail")
    )
    emails += re.findall(normal, fixed_text)

    broken_patterns = [
        r"\b([A-Za-z0-9._%+-]{3,})\s+(gmail|yahoo|outlook|hotmail)\s+(com|in|org|net)\b",
        r"\b([A-Za-z0-9._%+-]{3,})@(gmail|yahoo|outlook|hotmail)\s+(com|in|org|net)\b",
        r"\b([A-Za-z0-9._%+-]{3,})\s+(gmail|yahoo|outlook|hotmail)\.(com|in|org|net)\b",
    ]

    for pattern in broken_patterns:
        for user, domain, tld in re.findall(pattern, fixed_text, flags=re.IGNORECASE):
            emails.append(f"{user}@{domain}.{tld}".lower())

    return emails


def extract_person_names(text):
    possible_names = re.findall(r"\b[A-Z][a-z]{2,20}\b", text)
    names = []

    for name in possible_names:
        if name in IGNORE_NAMES:
            continue
        if name.lower() in [w.lower() for w in SUSPICIOUS_WORDS]:
            continue

        # Keep common/person-like names and chat sender names.
        if re.search(rf"\b{name}\b\s*[:\-]", text):
            names.append(name)
        elif name in {"Allen", "Jerries", "David", "John", "Rahul", "Arun", "Kumar"}:
            names.append(name)

    return unique_sorted(names)


def extract_entities(text: str) -> dict:
    normalized_text = normalize_ocr_text(text)
    lower_text = normalized_text.lower()

    phones = re.findall(r"(?:(?:\+91[\-\s]?)|0)?[6-9]\d{9}\b", normalized_text)
    emails = extract_emails(normalized_text)
    urls = re.findall(r"https?://[^\s]+|www\.[^\s]+", normalized_text)

    money = re.findall(
        r"(?:Rs\.?|INR)?\s?\d{1,3}(?:,\d{3})+(?:\.\d+)?|(?:Rs\.?|INR)\s?\d+(?:\.\d+)?",
        normalized_text
    )

    dates = re.findall(
        r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s?\d{2,4}?)\b",
        normalized_text,
        flags=re.IGNORECASE
    )

    suspicious_found = []
    for word in SUSPICIOUS_WORDS:
        if word.lower() in lower_text:
            suspicious_found.append(word)

    locations = []
    for loc in COMMON_LOCATIONS:
        if re.search(rf"\b{re.escape(loc)}\b", normalized_text, re.IGNORECASE):
            locations.append(loc)

    persons = extract_person_names(normalized_text)

    return {
        "phones": unique_sorted(phones),
        "emails": unique_sorted(emails),
        "urls": unique_sorted(urls),
        "money": unique_sorted(money),
        "dates": unique_sorted(dates),
        "suspicious_keywords": unique_sorted(suspicious_found),
        "locations": unique_sorted(locations),
        "persons": unique_sorted(persons),
        "organizations": []
    }
