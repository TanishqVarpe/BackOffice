"""Read and triage retail support email."""

import argparse

from database.connection import initialize_database
from email_service.gmail_reader import list_unread_messages
from workflows.graph import process_message


def main() -> None:
    parser = argparse.ArgumentParser(description="Classify and respond to retail support email")
    parser.add_argument("--send", action="store_true", help="Send approved replies (default is preview only)")
    parser.add_argument("--limit", type=int, default=25, help="Maximum unread messages to read")
    args = parser.parse_args()

    initialize_database()
    messages = list_unread_messages(max_results=max(1, min(args.limit, 100)))
    if not messages:
        print("No matching emails found.")
        return

    for message in messages:
        print(f"\n[{message['id']}] {message['from_email']} - {message['subject']}")
        try:
            state = process_message(message, send=args.send)
        except Exception as exc:
            print(f"  Processing error: {exc}")
            continue
        print(f"  Category: {state.category} | Outcome: {state.outcome}")
        print(f"  Summary: {state.summary}")
        print(f"  Note: {state.reason}")
        if state.reply:
            print(f"  Reply:\n{state.reply}")


if __name__ == "__main__":
    main()
