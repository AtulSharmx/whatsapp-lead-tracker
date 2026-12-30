import os
import re

NON_NAMES = {
    "hi", "hello", "hey", "urgent", "note", "query",
    "bhaiya", "bhai", "sir", "madam", "maam", "bro", "please", "pls",
}

INTRO_STOP = {
    "looking", "asking", "interested", "calling", "from", "here",
    "fine", "good", "not", "very", "so", "really", "sorry", "urgent",
}

PRODUCT_PATTERNS = [
    r"\b(?:boat\s+)?airdopes(?:\s+\d+)?(?:\s+earbuds)?\b",
    r"\b(?:wireless\s+|bluetooth\s+)?earbuds\b",
    r"\bneckband(?:\s+earphones)?\b",
    r"\b(?:earphones|headphones)\b",
    r"\b(?:bluetooth\s+)?speaker\b",
    r"\bsmart\s?watch\b",
    r"\b(?:\d+\s*mah\s+)?power\s?bank\b",
    r"\b(?:(?:type[- ]?c|samsung|iphone|original|fast|\d+w)\s+)*charger(?:\s+\d+w)?\b",
    r"\b(?:data\s+|usb[- ]?c\s+|usb\s+)?cable\b",
    r"\b(?:phone\s+|back\s+)?cover\b",
    r"\btempered\s+glass\b",
    r"\btrimmer\b",
    r"\b(?:(?:black|white|blue|dark\s+blue|red|yellow|green|pink|grey|cotton|denim|formal|casual)\s+)*(?:hoodie|kurti|jeans|formal\s+shirt|shirt|t-?shirt|jacket|saree|suit|trousers|joggers|sweater|sweatshirt)\b",
]


def read_messages(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Sample file not found: {path}")

    msgs = []
    with open(path, encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if line:
                msgs.append(line)
    return msgs


def split_msg(raw):
    text = re.sub(r"^\[\d{1,2}:\d{2}(?:\s*[ap]m)?\]\s*", "", raw.strip(), flags=re.I)
    text = re.sub(r"^\d{1,2}:\d{2}(?:\s*[ap]m)?\s*[-:]\s*", "", text, flags=re.I)

    if ":" in text:
        left, right = text.split(":", 1)
        name = left.strip()
        words = name.split()
        if 1 <= len(words) <= 3 and name.lower() not in NON_NAMES:
            if all(w.replace(".", "").isalpha() for w in words):
                return name, right.strip()

    m = re.search(r"\bthis is\s+([A-Z][a-z]+)\b", text)
    if not m:
        m = re.search(r"\b(?:mera naam|name is)\s+([A-Za-z]+)\b", text, re.I)
    if m and m.group(1).lower() not in INTRO_STOP:
        return m.group(1), text

    return "Unknown", text


def find_product(text):
    hits = []
    used = []
    for pat in PRODUCT_PATTERNS:
        for m in re.finditer(pat, text, re.I):
            s, e = m.span()
            if any(not (e <= us or s >= ue) for us, ue in used):
                continue
            used.append((s, e))
            hits.append((s, m.group(0).strip()))
    hits.sort()
    return ", ".join(item for _, item in hits)


def find_urgency(text):
    low = text.lower()
    # "fast charger" me "fast" aur "abhi tak" ko urgent mat maano
    high_terms = (
        "urgent", "asap", "immediately", "turant", "jaldi",
        "aaj hi", "aaj shaam", "right now", "abhi chahiye",
        "abhi bhejo", "abhi batao", "bahut zaroori", "emergency",
    )
    if any(t in low for t in high_terms):
        return "high"

    med_terms = (
        "tomorrow", "this week", "is hafte", "weekend", "parso",
        "abhi tak mila nahi",
    )
    if any(t in low for t in med_terms):
        return "medium"

    past_kal = ("kal wala", "kal wali", "li thi", "liya tha", "diya tha", "kharida tha")
    if re.search(r"\bkal\b", low) and not any(p in low for p in past_kal):
        return "medium"

    return "low"


def check_followup(text):
    low = text.lower()
    no_terms = (
        "do not message", "don't message", "dont message",
        "mat message", "message mat", "msg mat",
        "dobara message", "dobara msg", "stop messaging",
        "no follow", "not interested", "mat bhejna", "call mat",
    )
    yes_terms = (
        "follow up", "followup", "update me", "update kar",
        "bata dena", "bta dena", "batana", "ping", "reply",
        "message kar", "msg kar", "msg kr", "call back",
        "call ya msg", "whatsapp kar", "whatsapp pe",
        "photo bhej", "confirm kr", "confirm kar", "let me know",
    )
    has_no = any(t in low for t in no_terms)
    has_yes = any(t in low for t in yes_terms)

    if has_no and has_yes:
        return "conflict"
    if has_no:
        return "no"
    if has_yes:
        return "yes"
    return "not_mentioned"


def find_intent(text, followup_ok):
    low = text.lower()
    if followup_ok == "no":
        return "opt_out"
    if any(t in low for t in ("work nahi", "kharab", "warranty", "repair", "replace", "defect", "broken")):
        return "repair_support"
    if any(t in low for t in ("exchange", "return", "refund", "tight", "loose", "badalna")):
        return "exchange_return"
    if any(t in low for t in ("order kiya", "ordered", "abhi tak mila", "delivery", "dispatch", "kab tak aayegi")):
        return "order_status"
    if any(t in low for t in ("price", "rate", "kitne ka", "kitne ki", "how much", "cost", "discount")):
        return "price_check"
    if any(t in low for t in ("available", "stock", "milega", "milegi", "hai kya", "h kya")):
        return "availability"
    if any(t in low for t in ("lena hai", "pack rakhna", "book", "order karna", "buy", "chahiye")):
        return "buy"
    return "unclear"


def collect_leads(messages):
    leads = []
    seen = set()
    skipped = 0

    for msg in messages:
        name, body = split_msg(msg)
        key = name.lower()

        # naam nahi pata to merge mat karo, alag log ho sakte hain
        if name != "Unknown":
            if key in seen:
                # duplicate customer hai to dusri baar mat lo
                skipped += 1
                continue
            seen.add(key)

        product = find_product(body)
        followup_ok = check_followup(body)
        intent = find_intent(body, followup_ok)
        urgent = find_urgency(body)

        reasons = []
        if intent == "unclear":
            reasons.append("intent unclear")
        if not product and intent != "opt_out":
            reasons.append("no product mentioned")
        if followup_ok == "conflict":
            reasons.append("conflicting follow-up")

        # product ya intent clear na ho to guess mat karo, review pe daalo
        needs_review = bool(reasons)

        leads.append({
            "name": name,
            "intent": intent,
            "product": product or "not mentioned",
            "urgent": urgent,
            "followup_ok": followup_ok,
            "needs_review": "yes" if needs_review else "no",
            "reason": "; ".join(reasons),
            "message": msg,
        })

    return leads, skipped
