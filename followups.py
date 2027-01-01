from leads import has_location_ask, has_price_ask


def sort_by_priority(leads):
    return sorted(leads, key=lambda lead: lead["priority_score"], reverse=True)


def priority_reason(lead):
    if lead["followup_ok"] == "no":
        return "customer ne follow-up mana kiya hai, message mat karo"
    if lead["product"] == "not mentioned":
        return "product clear nahi hai, pehle confirm karo"
    if lead["followup_ok"] == "conflict":
        return "follow-up ki baat clear nahi hai, pehle confirm karo"

    intent = lead["intent"]
    product = lead["product"]
    parts = []

    if intent == "price_check":
        parts.append("price poocha tha")
    elif intent == "buy":
        parts.append(f"{product} lena hai")
    elif intent == "availability":
        parts.append("stock poocha tha")
    elif intent == "order_status":
        parts.append("order ka update maanga hai")
    elif intent == "exchange_return":
        parts.append("exchange/return ka message hai")
    elif intent == "repair_support":
        parts.append("repair ka message hai")
    elif intent == "info":
        parts.append("jaankari maangi hai")
    else:
        parts.append("message clear nahi hai")

    if has_price_ask(lead["message"]) and intent != "price_check":
        parts.append("price bhi poocha tha")
    if has_location_ask(lead["message"]):
        parts.append("location bhi poocha tha")
    if lead["urgent"] == "high":
        parts.append("jaldi chahiye")
    elif lead["urgent"] == "medium":
        parts.append("thoda jaldi chahiye")

    if len(parts) == 1:
        detail = parts[0]
    else:
        detail = ", ".join(parts[:-1]) + " aur " + parts[-1]
    return f"{detail}, reply nahi gaya"


def make_draft(lead):
    name = lead["name"]
    hi = f"Hi {name}," if name != "Unknown" else "Hi,"
    item = lead["product"]

    # customer ne mana kiya hai to draft mat likho
    if lead["followup_ok"] == "no":
        return "NO DRAFT - customer asked not to message again"

    if lead["needs_review"] == "yes":
        return f"{hi} aapka message thoda unclear tha - kis item ke baare me pooch rahe ho? Please naam ya photo bhej dein."

    intent = lead["intent"]
    if intent == "availability":
        if lead["urgent"] == "high":
            return f"{hi} aapka urgent message mila {item} ke liye. Abhi stock aur size check karke 5 min me confirm karte hain."
        return f"{hi} {item} ka stock aur size check karke abhi update dete hain."

    if intent == "price_check":
        return f"{hi} {item} ka rate Rs. [PRICE] hai. Batana agar aapko pack karwana ho ya photos chahiye."

    if intent == "buy":
        return f"{hi} {item} side rakhne ka note kar liya hai. Total Rs. [PRICE] hoga, confirm kar dein kab pick up karna hai."

    if intent == "order_status":
        return f"{hi} sorry for the delay! Aapke {item} order ka status check karke abhi update bhej rahe hain."

    if intent == "exchange_return":
        return f"{hi} bilkul, {item} exchange check kar lenge. Please bill ke saath shop par aa jaiye ya photo bhej dein."

    if intent == "repair_support":
        return f"{hi} {item} ke issue ke liye sorry. Please warranty bill ya item shop par le aaiye, hum check kar denge."

    return f"{hi} thanks for messaging, hum check karke jaldi reply karte hain."
