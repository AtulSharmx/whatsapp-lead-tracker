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
