# WhatsApp Lead Tracker

Shop owners get a lot of WhatsApp enquiries every day, and the urgent ones
get buried under the rest. This tool reads those enquiries, turns each
customer into one clean lead, scores how hot the lead is, and writes a
follow-up draft the owner can approve before sending.

It reads sample messages from a text file, saves one row per unique
customer to a CSV, and prints a follow-up list with the hottest leads
first. Drafts are never sent automatically.

## How to run

Python 3, standard library only — nothing to install.

```bash
python main.py
```

## How it works

1. Reads each message from `data/sample_messages.txt`.
2. Splits the customer name from the message. It understands the common
   WhatsApp export formats (`[10:18 AM] Name:`, `10:42 - Name:`,
   `Name:`) and introductions like "Hi this is Pooja".
3. Uses keyword matching to detect the product, intent (buy, price check,
   availability, order status, exchange, repair, unclear), urgency, and
   whether the customer asked for price or location.
4. Handles Hinglish the way customers actually type it — spelling
   variants, and negations like "jaldi nahi hai" (not urgent) or
   "message mat karna" (do not follow up).
5. Skips duplicate customers by name, so each person appears once.
6. Scores every lead, sorts hot leads first, and writes the CSV with the
   score, a one-line follow-up reason, and a draft reply.
7. Prints summary counts and the follow-up list on screen.

## Priority score

Simple points, so the owner can see why a lead is on top:

| Signal | Points |
|---|---|
| Product named | +3 |
| Buy / order intent | +2 |
| Urgent (high / medium) | +3 / +1 |
| Asked the price | +2 |
| Asked the location | +2 |

A customer who said not to message again always scores 0 and gets no
draft.

## Sample output

Running on the 18 sample messages prints:

```text
Messages read:      18
Duplicates skipped: 1
Unique leads saved: 17
Urgent leads:       3
Needs review:       2
Do not message:     1
Missing name:       1
```

The top of the follow-up list in `output/leads.csv`:

| Name | Intent | Product | Score | Follow-up reason |
|---|---|---|---|---|
| Pinky | buy | black hoodie | 8 | black hoodie lena hai aur jaldi chahiye, reply nahi gaya |
| Kiran | price_check | smartwatch | 7 | price poocha tha aur location bhi poocha tha, reply nahi gaya |
| Simran | availability | yellow kurti | 6 | stock poocha tha aur jaldi chahiye, reply nahi gaya |
| Deepak | opt_out | smartwatch | 0 | customer ne follow-up mana kiya hai, message mat karo |

Example drafts the owner approves before sending:

> Hi Pinky, black hoodie side rakhne ka note kar liya hai. Total Rs. [PRICE] hoga, confirm kar dein kab pick up karna hai.

> Hi Kiran, smartwatch ka rate Rs. [PRICE] hai. Batana agar aapko pack karwana ho ya photos chahiye.

Prices are left as `[PRICE]` on purpose — the tool never invents a price.

## Folder structure

```text
whatsapp-lead-tracker/
  main.py        entry point, summary printing
  leads.py       parsing and lead detection
  followups.py   priority sorting, reasons and draft replies
  data/
    sample_messages.txt
  output/
    leads.csv    generated, not committed
```

## What it cannot do yet

- It reads a sample text file, not the real WhatsApp app.
- It uses keyword matching, so unusual wording can be missed; unclear
  messages are flagged for review instead of guessed.
- The product list is written into the code, not loaded from a file.
- Duplicates are matched by name only.
- It does not send any messages. Every draft needs owner approval first.
