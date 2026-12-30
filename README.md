# WhatsApp Lead Tracker

Reads sample WhatsApp shop enquiries from a text file, pulls out customer details, and writes follow-up drafts for owner approval.
Saves one row per unique customer into a CSV table and prints a short summary on screen.

## How to run

```bash
python main.py
```

## Sample output

Running on the 12 sample messages saves `output/leads.csv` and prints:

- Messages read: 12
- Duplicates skipped: 1
- Unique leads saved: 11
- Urgent leads: 1
- Needs review: 1
- Do not message: 1
- Missing name: 1

## Folder structure

```text
whatsapp-lead-tracker/
  README.md
  .gitignore
  main.py
  leads.py
  followups.py
  data/
    sample_messages.txt
  output/
    .gitkeep
```

## What it cannot do yet

- Does not connect to WhatsApp or send any messages.
- Uses simple keyword matching, so unusual phrasing or new items may get marked for review.
- Deduplicates by customer name only, so two people with the same name would count as one.
- Drafts include a `[PRICE]` placeholder for the shop owner to fill in before sending.
