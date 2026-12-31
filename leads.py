import os
import re

NON_NAMES = {
    "hi", "hello", "hey", "urgent", "note", "query", "order", "enquiry", "inquiry",
    "bhaiya", "bhai", "sir", "madam", "maam", "bro", "please", "pls", "customer",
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

# Alag-alag Hinglish spellings ko ek sahi canonical product naam me map karo
KIRANA_PRODUCTS = [
    ("aata", r"\b(?:a+t+a+|a+t{2,}[ae]|a+t+h+a+|wheat\s+flour)\b"),
    ("chawal", r"\b(?:ch+a+[vw]+a*l+|basmati(?:\s+rice)?|rice)\b"),
    ("doodh", r"\b(?:d+h?o{2,}d+h*|d+o+d+h+|d+h?ud+h+|milk)\b"),
    ("sabun", r"\b(?:s+h?a+b+(?:oo+|u+)n+|soap)\b"),
    ("tel", r"\b(?:tel|teel|tail|teil|tael|oil)\b"),
    ("cheeni", r"\b(?:ch+h?(?:ee+|i+)n+(?:ee+|i+|y)|sh+a+k+a*r|s+a+k+a+r|sugar)\b"),
    ("namak", r"\b(?:n+[au]?m+[au]?k+|salt)\b"),
    ("masala", r"\b(?:m+a*s+a+l+(?:a+|e+y?)|spices?)\b"),
    ("chai patti", r"\b(?:(?:ch+a+[iy]?e?|tea)\s*-?\s*(?:ki\s+)?p+a*t+(?:i+|e{2,})|tea\s+(?:powder|lea(?:f|ves)))\b"),
    ("biscuit", r"\b(?:b+i+s+[ck]+(?:u?i|iu|oo+|u|e|o)?t+e?s?|bicsuit)\b"),
    ("shampoo", r"\b(?:s+h?[ae]m+p+(?:oo+|u+|o+e?|ow)s?)\b"),
    ("detergent", r"\b(?:d+[ei]t+[aei]?r[gj][ae]?nt[es]?|surf(?:\s+excel)?|washing\s+powder)\b"),
    ("ghee", r"\b(?:g+h+e{2,}|g+h+i+)\b"),
    ("dahi", r"\b(?:d+a+h+(?:i+|e{2,})|curd)\b"),
    ("paneer", r"\b(?:p+a+n+(?:ee+|i+)r|paner)\b"),
    ("besan", r"\b(?:b+e+s+a+n|baisan)\b"),
    ("maida", r"\b(?:m+a+i+d+a+|meda)\b"),
    ("suji", r"\b(?:s+(?:oo+|u+)j+(?:i+|e{2,})|rava)\b"),
    ("haldi", r"\b(?:h+a+l+d+(?:i+|e{2,})|turmeric)\b"),
    ("jeera", r"\b(?:[jz]+(?:ee+|i+)r+a+)\b"),
    ("coffee", r"\b(?:c+o+f{1,2}e{1,2}|k+o+f{1,2}e{1,2})\b"),
    ("toothpaste", r"\b(?:tooth\s*paste|colgate|manjan)\b"),
    ("bread", r"\b(?:bread|bred)\b"),
    ("butter", r"\b(?:butter|buter|makk?han)\b"),
    ("dal", r"\b(?:(?:toor|tuvar|arhar|moong|mung|masoor|urad|chana)\s+da+l|\d+\s*(?:kg|kilo|g|gm|gram|packet|pkt)\s+da+l)\b"),
]

DEFERRED_URGENCY_PATTERNS = (
    r"\b(?:koi|itni|zyada|jada|kuch)?\s*(?:jaldi|jldi|urgent)\s+(?:nahi|nhi|na|mat)(?:\s+h(?:ai)?)?\b",
    r"\bnot\s+urgent\b",
    r"\bno\s+(?:hurry|rush)\b",
    r"\bba+d\s*(?:me|mein)\b(?!\s+mat\b)",
    r"\bbaadme\b",
    r"\ba+ra+m\s+se\b",
    r"\bjab\s+time\s+mile\b",
)

NON_URGENT_ABHI_PATTERNS = (
    r"\babhi\s+tak\b",
    r"\babhi\s+(?:nahi|nhi|na|mat)\b",
    r"\babhi\s+(?:bas|sirf)\s+puch\w*\b",
    r"\b(?:price|rate|cost|mrp|kya\s+h(?:ai)?)\b[^.?!\n]{0,25}\babhi\b",
    r"\babhi\s+(?:kya\s+)?(?:price|rate|cost)\b",
)

HIGH_URGENCY_PATTERNS = (
    r"\burgent(?:\s+h(?:ai)?)?\b",
    r"\burgnt\b",
    r"\basap\b",
    r"\bimmediately\b",
    r"\bemergency\b",
    r"\bright\s+now\b",
    r"\btur+a*nt\b",
    r"\bfa?uran\b",
    r"\bjaldi(?:\s+(?:chahiye|bhej\w*|do|dena|kar\w*))?\b",
    r"\bjldi\b",
    r"\baaj\s+(?:hi|he|sha+m)\b",
    r"\b(?:bahut|bht|bhaut)\s+zar+[ou]+r+i\b",
    r"\bzar+[ou]+r+i\s+h(?:ai)?\b",
    r"\babhi\b",
)

MEDIUM_URGENCY_PATTERNS = (
    r"\btomorrow\b",
    r"\bthis\s+week\b",
    r"\bi+s+\s+hafte\b",
    r"\bweekend\b",
    r"\bparso+n?\b",
    r"\babhi\s+tak\s+(?:mila\s+nahi|nahi\s+aaya|nhi\s+aaya)\b",
)

NO_FOLLOWUP_PATTERNS = (
    r"\bdo\s*not\s+message\b",
    r"\bdon'?t\s+message\b",
    r"\b(?:mat\s+message|message\s+mat|msg\s+mat)\b",
    r"\bdobara\s+(?:message|msg|mat\s+bhejna)\b",
    r"\b(?:message|msg|offer|update)\s+mat\s+bhejna\b",
    r"\bstop\s+messaging\b",
    r"\bno\s+follow\s*-?up\b",
    r"\bnot\s+interested\b",
    r"\bcall\s+mat\b",
)

YES_FOLLOWUP_PATTERNS = (
    r"\bfollow\s*-?up\b",
    r"\bupdate\s+(?:me|kar|kr)\b",
    r"\bbata\s+dena\b",
    r"\bbta\s+dena\b",
    r"\bbatana\b",
    r"\bping\b",
    r"\breply\b",
    r"\b(?:message|msg)\s+(?:kar|kr)\b",
    r"\bcall\s+back\b",
    r"\bcall\s+ya\s+msg\b",
    r"\bwhatsapp\s+(?:kar|kr|pe)\b",
    r"\bphoto\s+bhej\b",
    r"\bconfirm\s+(?:kr|kar)\b",
    r"\blet\s+me\s+know\b",
)

REPAIR_PATTERNS = (
    r"\b(?:work|kaam)\s+(?:nahi|nhi)\b",
    r"\bkhara+b\b",
    r"\bwarranty\b",
    r"\brepair\b",
    r"\breplace\b",
    r"\bdefect(?:ive)?\b",
    r"\bbroken\b",
    r"\bt[ou]+ta\b",
    r"\bdamaged\b",
)

EXCHANGE_PATTERNS = (
    r"\bexchange\b",
    r"\breturn\b",
    r"\brefund\b",
    r"\btight\b",
    r"\bloose\b",
    r"\bbadalna\b",
    r"\bwapas\b",
    r"\bvapas\b",
)

ORDER_STATUS_PATTERNS = (
    r"\border\s+kiya\b",
    r"\bordered\b",
    r"\babhi\s+tak\s+(?:mila|aaya)\b",
    r"\bdelivery\s+(?:kab|status)\b",
    r"\bdispatch\b",
    r"\bkab\s+tak\s+aayeg[aei]\b",
    r"\btrack(?:ing)?\b",
)

PRICE_PATTERNS = (
    r"\b(?:price|rate|cost|mrp|discount|bha+v|da+m|keemat|kimat)\b",
    r"\bkitn[aei]\s+(?:ka|ki|ke|me|mein|rupay|rupees|rs|pais[ae]|hoga|hogi|hua|hue|padega|padegi|lagega)\b",
    r"\bhow\s+much\b",
    r"\bkya\s+(?:price|rate|bha+v|da+m|cost)\b",
    r"\b(?:total|bill)\s+kitn[ae]\b",
    r"\bkitn[ae]\s+(?:total|bill)\b",
)

AVAILABILITY_PATTERNS = (
    r"\bavailable\b",
    r"\bstock\b",
    r"\bmileg[aei]\b",
    r"\bmilt[aei]\s+h(?:ai)?\b",
    r"\brakhte\s+h(?:o|ai)?\b",
    r"\bpaas\b[^.?!\n]{0,30}\bh(?:ai)?\b",
    r"\bh(?:ai)?\s+kya\b",
)

INFO_PATTERNS = (
    r"\b(?:ja+nka+ri|info(?:rmation)?|details?)\b",
    r"\b(?:sirf|bas|only|just)\s+(?:puch|pooch|ja+nka+ri|asking|dekh)\w*\b",
    r"\b(?:kaun\s*s[aei]|kons[aei]|brand|variety|quality|expiry|timing|catalog(?:ue)?)\b",
    r"\b(?:home\s+delivery|delivery\s+hoti|cod\s+h(?:ai)?)\b",
    r"\bke\s+ba+re\s+me\b",
)

MEDIA_INFO_PATTERNS = (
    r"\b(?:photo|pic|list|menu)\s+(?:bhej\w*|chahiye|chahie|chaiye|chaye)\b",
)

UNCLEAR_HINTS = (
    r"\bsamajh\s+(?:nahi|nhi)\b",
    r"\bpata\s+(?:nahi|nhi)\b",
    r"\bsoch\s+ke\b",
    r"\bdecide\s+(?:nahi|nhi)\b",
    r"\bconfirm\s+(?:nahi|nhi)\b",
    r"\bconfused?\b",
)

BUY_NEGATIONS = (
    r"\b(?:nahi|nhi|na)\s+(?:chahiye|chahie|chaiye|chaye|lena|kharidna)\b",
    r"\border\s+(?:nahi|nhi|cancel)\b",
    r"\bcancel\s+kar\w*\b",
    r"\bmat\s+bhej\w*\b",
)

NON_BUY_CHAHIYE = r"\b(?:ja+nka+ri|info(?:rmation)?|details?|photo|pic|list|menu|rate|price|bill|reply|update)\s+(?:chahiye|chahie|chaiye|chaye)\b"
NON_BUY_BHEJ = r"\b(?:photo|pic|list|menu|rate|price|bill|details?|reply)\s+bhej\w*\b"
NON_BUY_DENA = r"\b(?:bata|bta|kar|kr|bhej|de|jaane|reh|bol|puch|soch|samajh)\s+dena\b"

BUY_PATTERNS = (
    r"\b(?:lena\s+h(?:ai)?|kharidna|buy|(?:side|alag)\s+rakh\w*)\b",
    r"\b(?:pack\s*(?:kar\w*|kr\w*|rakh\w*)|book(?:\s*(?:kar\w*|kr\w*))?|note\s+(?:kar|kr)\w*)\b",
    r"\border\s+(?:kar\w*|kr\w*|rakh\w*|le\s*lo|likh\w*|de\s*do|de\s*dena|dedo|place)\b",
    r"\b(?:de\s*do|dedo|de\s*dena|dedena|de\s*dijiye|dedijiye|bhijwa\w*|bhejwa\w*|mangwa\w*)\b",
    r"\bbhej(?:\s*(?:do|de|dena|dijiye)|o|na)\b",
    r"\b(?:chahiye|chahie|chaiye|chaye)\b",
    r"\bdena\b",
)


def _has_any(text, patterns):
    return any(re.search(pat, text, re.I) for pat in patterns)


def _strip_patterns(text, patterns):
    out = text
    for pat in patterns:
        out = re.sub(pat, " ", out, flags=re.I)
    return out


def _overlaps(span, used):
    s, e = span
    return any(not (e <= us or s >= ue) for us, ue in used)


def _is_verb_aata(text, start, end, matched):
    # "aata" jab verb ho ("nahi aata", "kitne ka aata hai") to flour mat maano
    if "tt" in matched.lower() or "flour" in matched.lower():
        return False
    before = text[:start].lower()
    after = text[end:].lower()
    if re.search(
        r"(?:nahi|nhi|na|samajh|kaam|kitne\s+k[aei]|kitne\s+me|kitna|kab|kahan|kyu|kaise)\s+$",
        before,
    ):
        return True
    if re.match(r"^\s+(?:tha|thi|the|hoga|hogi|rehta|raha|jaata|jata)\b", after):
        return True
    if re.match(r"^\s+h(?:ai)?\b", after) and not re.match(r"^\s+h(?:ai)?\s+kya\b", after):
        if re.search(
            r"(?:pasand|yaad|samajh|kaam|maza|late|roj|daily|ghar|yahan|wahan)\s+$",
            before,
        ):
            return True
        if not re.search(
            r"(?:aur|ya|\d+|kg|kilo|gm|g|packet|pkt|bori|bhaiya|bhai|sir|madam)\s+$",
            before,
        ):
            return True
    return False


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
            if not _overlaps(m.span(), used):
                used.append(m.span())
                hits.append((m.start(), m.group(0).strip()))

    for label, pat in KIRANA_PRODUCTS:
        for m in re.finditer(pat, text, re.I):
            if _overlaps(m.span(), used):
                continue
            if label == "aata" and _is_verb_aata(text, m.start(), m.end(), m.group(0)):
                continue
            used.append(m.span())
            hits.append((m.start(), label))

    hits.sort()
    unique = []
    seen = set()
    for _, item in hits:
        key = item.lower()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return ", ".join(unique)


def find_urgency(text):
    low = text.lower()
    # "jaldi nahi hai" / "baad me chalega" jaise phrases urgent nahi hain
    if _has_any(low, DEFERRED_URGENCY_PATTERNS):
        clean = ""
    else:
        # "abhi tak" aur "price kya hai abhi" ko urgent mat maano
        clean = _strip_patterns(low, NON_URGENT_ABHI_PATTERNS)

    if clean and _has_any(clean, HIGH_URGENCY_PATTERNS):
        return "high"

    if _has_any(low, MEDIUM_URGENCY_PATTERNS):
        return "medium"

    past_kal = ("kal wala", "kal wali", "li thi", "liya tha", "diya tha", "kharida tha")
    if re.search(r"\bkal\b", low) and not any(p in low for p in past_kal):
        return "medium"

    return "low"


def check_followup(text):
    low = text.lower()
    has_no = _has_any(low, NO_FOLLOWUP_PATTERNS)
    has_yes = _has_any(low, YES_FOLLOWUP_PATTERNS)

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
    if _has_any(low, REPAIR_PATTERNS):
        return "repair_support"
    if _has_any(low, EXCHANGE_PATTERNS):
        return "exchange_return"
    if _has_any(low, ORDER_STATUS_PATTERNS):
        return "order_status"
    if _has_any(low, PRICE_PATTERNS):
        return "price_check"
    if _has_any(low, UNCLEAR_HINTS):
        return "unclear"
    if _has_any(low, INFO_PATTERNS):
        return "info"
    if _has_any(low, AVAILABILITY_PATTERNS):
        return "availability"
    if _has_any(low, MEDIA_INFO_PATTERNS):
        return "info"
    if _has_any(low, BUY_NEGATIONS):
        return "unclear"

    # "jaankari chahiye" / "photo bhej" / "bata dena" ko order mat samjho
    buy_text = _strip_patterns(low, (NON_BUY_CHAHIYE, NON_BUY_BHEJ, NON_BUY_DENA))
    if _has_any(buy_text, BUY_PATTERNS):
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
