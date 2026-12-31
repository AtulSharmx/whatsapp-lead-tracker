# WhatsApp Lead Tracker

Reads sample WhatsApp shop enquiries from a text file, pulls out customer details, and writes follow-up drafts for owner approval.
Saves one row per unique customer into a CSV table and prints a short summary on screen.

## How to run

```bash
python main.py
```

## How it works

1. It reads each line from `data/sample_messages.txt`.
2. It splits the customer name from the message.
3. It uses keyword matching to detect the product, intent, urgency, and whether follow-up is allowed.
4. It skips duplicate customers by name, so each person appears only once.
5. It writes one row per lead to `output/leads.csv`, including a draft reply.
6. It prints summary counts on screen.

The draft replies are for the shop owner to check and approve. They are never sent automatically.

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

- It reads a sample text file, not the real WhatsApp app.
- It uses simple keyword matching, so it can miss unusual wording.
- It does not send any messages. Every draft needs owner approval first.
