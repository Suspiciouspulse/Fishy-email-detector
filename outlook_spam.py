"""Score recent Outlook emails with the spam model.

Needs classic Outlook (not "new Outlook") signed in on this computer.

    python outlook_spam.py                      # dry run: only prints, changes nothing
    python outlook_spam.py --tag                # adds a red "Spam (model)" category to spam
    python outlook_spam.py --count 50           # look at the 50 newest emails (default 20)
    python outlook_spam.py --list-accounts      # show mailbox names
    python outlook_spam.py --account "demo@outlook.com" --tag   # use a specific mailbox
"""
import argparse
from pathlib import Path

import joblib
import win32com.client

CATEGORY = "Spam (model)"
MAIL_ITEM = 43           # Outlook's code for an email (skips meeting invites etc.)
INBOX = 6                # Outlook's code for the Inbox folder
RED = 1                  # Outlook's code for the red category colour

args = argparse.ArgumentParser()
args.add_argument("--tag", action="store_true", help="add the category to spam (default: dry run)")
args.add_argument("--count", type=int, default=20, help="how many of the newest emails to check")
args.add_argument("--account", help="mailbox name, as shown by --list-accounts (default: your main one)")
args.add_argument("--list-accounts", action="store_true")
args = args.parse_args()

outlook = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")

if args.list_accounts:
    for store in outlook.Stores:
        print(store.DisplayName)
    raise SystemExit

if args.account:
    store = next((s for s in outlook.Stores if s.DisplayName.lower() == args.account.lower()), None)
    if store is None:
        raise SystemExit(f"No mailbox called {args.account!r}. Run with --list-accounts to see the names.")
else:
    store = outlook.DefaultStore

saved = joblib.load(Path(__file__).parent / "spam_model.joblib")
model, threshold = saved["model"], saved["threshold"]

if args.tag and CATEGORY not in [c.Name for c in store.Categories]:
    store.Categories.Add(CATEGORY, RED)

emails = store.GetDefaultFolder(INBOX).Items
emails.Sort("[ReceivedTime]", True)  # newest first

checked = flagged = 0
for email in emails:
    if checked >= args.count:
        break
    if email.Class != MAIL_ITEM:
        continue
    checked += 1

    p = model.predict_proba([(email.Subject or "") + " " + (email.Body or "")[:5_000]])[0, 1]
    is_spam = p >= threshold
    flagged += is_spam
    print(f"{'SPAM' if is_spam else 'ok  '}  {p:4.0%}  {(email.Subject or '(no subject)')[:70]}")

    if is_spam and args.tag and CATEGORY not in (email.Categories or ""):
        email.Categories = f"{email.Categories}, {CATEGORY}" if email.Categories else CATEGORY
        email.Save()

print(f"\n{flagged} of {checked} emails look like spam (threshold {threshold:.0%}).")
if not args.tag:
    print("Dry run: nothing was changed. Add --tag to mark them in Outlook.")
