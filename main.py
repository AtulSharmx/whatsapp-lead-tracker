import csv
from pathlib import Path
import sys

from followups import make_draft, priority_reason, sort_by_priority
from leads import collect_leads, read_messages

ROOT = Path(__file__).parent
INPUT_FILE = ROOT / "data" / "sample_messages.txt"
OUTPUT_FILE = ROOT / "output" / "leads.csv"
COLUMNS = ["name", "intent", "product", "urgent", "priority_score", "followup_ok", "needs_review", "reason", "followup_reason", "draft", "message"]


def save_table(leads, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(leads)


def print_summary(leads, total, skipped, out_path):
    urgent = [lead for lead in leads if lead["urgent"] == "high"]
    review = [lead for lead in leads if lead["needs_review"] == "yes"]
    opt_out = [lead for lead in leads if lead["followup_ok"] == "no"]
    no_name = [lead for lead in leads if lead["name"] == "Unknown"]

    print(f"Messages read:      {total}")
    print(f"Duplicates skipped: {skipped}")
    print(f"Unique leads saved: {len(leads)}")
    print(f"Urgent leads:       {len(urgent)}")
    print(f"Needs review:       {len(review)}")
    print(f"Do not message:     {len(opt_out)}")
    print(f"Missing name:       {len(no_name)}")
    print()

    print("Follow-up list (hot leads first):")
    for lead in leads:
        tag = ""
        if lead["urgent"] == "high":
            tag = " [URGENT]"
        elif lead["needs_review"] == "yes":
            tag = f" [NEEDS REVIEW: {lead['reason']}]"
        elif lead["followup_ok"] == "no":
            tag = " [DO NOT MESSAGE]"
        print(f"- {lead['name']} | {lead['intent']} | {lead['product']} | score {lead['priority_score']}{tag}")
        print(f"  Reason: {lead['followup_reason']}")

    print()
    print(f"Saved table to: {out_path}")
    print("Note: Drafts are NOT sent. Review and approve before sending.")


def main():
    if not INPUT_FILE.exists():
        print(f"Error: input file not found: {INPUT_FILE}")
        sys.exit(1)

    messages = read_messages(INPUT_FILE)
    if not messages:
        print("No messages found in sample file.")
        return

    leads, skipped = collect_leads(messages)
    leads = sort_by_priority(leads)
    for lead in leads:
        lead["followup_reason"] = priority_reason(lead)
        lead["draft"] = make_draft(lead)

    save_table(leads, OUTPUT_FILE)
    print_summary(leads, len(messages), skipped, OUTPUT_FILE)


if __name__ == "__main__":
    main()
