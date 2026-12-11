#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Clean bounces.json — remove orphan emails without ANY matching lead in leads.csv.
Also removes test email teste.formspree@gmail.com.

Strategy: keeps a bounce if its email appears ANYWHERE in leads.csv (any status).
This prevents re-sending to addresses that already bounced, even if the lead was
corrected to a different email.

Uso: python clean_bounces.py [--dry-run]
"""
import argparse, csv, json, os, sys

BASE = os.path.dirname(os.path.abspath(__file__))
BOUNCE_PATH = os.path.join(BASE, "bounces.json")
LEADS_PATH = os.path.join(BASE, "leads.csv")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="mostra o que removeria sem salvar")
    args = ap.parse_args()

    # Load bounces
    with open(BOUNCE_PATH, encoding="utf-8") as f:
        bounces = set(json.load(f))
    print(f"Bounces antes: {len(bounces)}")

    # All unique emails in leads.csv (any status)
    lead_emails = set()
    if os.path.exists(LEADS_PATH):
        with open(LEADS_PATH, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                email = (row.get("email") or "").strip().lower()
                if email:
                    lead_emails.add(email)
    print(f"Emails únicos em leads.csv: {len(lead_emails)}")

    # Orphans: in bounces but not in any lead. Also remove test email.
    orphans = set()
    for e in bounces:
        el = e.lower()
        if el not in lead_emails:
            orphans.add(e)
        if "teste.formspree" in el:
            orphans.add(e)
    print(f"Orphans to remove: {len(orphans)}")

    if args.dry_run:
        print("\n--- ORPHANS (would be removed) ---")
        for o in sorted(orphans):
            print(f"  {o}")
        print(f"Total removals: {len(orphans)}")
        return

    cleaned = {e for e in bounces if e not in orphans}
    with open(BOUNCE_PATH, "w", encoding="utf-8") as f:
        json.dump(sorted(cleaned), f, ensure_ascii=False, indent=2)
    print(f"✅ bounces.json: {len(cleaned)} entradas ({len(bounces) - len(cleaned)} removidas)")

if __name__ == "__main__":
    main()
