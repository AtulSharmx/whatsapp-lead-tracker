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
3. It uses keyword matching to detect the product, intent, urgency, price/location ask, and whether follow-up is allowed.
4. It skips duplicate customers by name, so each person appears only once.
5. It gives each lead a simple priority score, sorts hot leads first, and writes rows with score, one-line follow-up reason, and draft reply to `output/leads.csv`.
6. It prints summary counts on screen.

The draft replies are for the shop owner to check and approve. They are never sent automatically.

## Priority score

Har lead ko simple points milte hain: product ka naam +3, buy/order intent +2, jaldi high +3 ya medium +1, price poocha +2, location poocha +2.
Opt-out customer ka score 0 rehta hai.
Score jitna zyada, lead utna hot; follow-up list mein high score wale pehle aate hain aur har lead ke saath ek line ka reason dikhta hai.

## Sample output

Running on the 18 sample messages saves `output/leads.csv` and prints:

- Messages read: 18
- Duplicates skipped: 1
- Unique leads saved: 17
- Urgent leads: 3
- Needs review: 2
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
