# BackOffice retail email assistant

Reads unread Gmail messages, classifies each request, looks up the sender, orders, and products in PostgreSQL, drafts a reply, and checks it before sending. The sample dataset uses fictional customers and `example.com` addresses, so it will not match real customer mail.

The SQL dump is a PostgreSQL dump and cannot be imported into SQLite. Product prices and delivery charges are read from the fields present in the database; the dump does not specify a currency on those records.

## Setup

1. Install PostgreSQL, create an empty database named `backoffice`, and restore the dump from the project root (use a PostgreSQL administrator account because the dump creates roles and schemas):

   ```powershell
   createdb -U postgres backoffice
   psql -U postgres -d backoffice -v ON_ERROR_STOP=1 -f .\data\retail_Sample_Dataset.sql
   ```

2. Activate the project virtual environment and install dependencies:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Add your PostgreSQL connection URL and OpenRouter key to `.env` (never commit this file):

   ```dotenv
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/backoffice
   OPENROUTER_API_KEY=your-key
   OPENROUTER_MODEL=openrouter/free
   ```

   URL-encode special characters in the database password. The dump enables row-level security for Supabase-authenticated users, but this Gmail app does not set Supabase auth claims. For this local sample, connect using the same PostgreSQL owner account used to restore the dump; do not use that unrestricted setup for a production database.

4. Place your Google OAuth desktop client JSON at `credentials.json` (or set `GMAIL_CREDENTIALS_FILE` in `.env`).
5. Run `python main.py`. The first run opens Google consent for Gmail read and send access. If you previously authorized read-only access, approve the expanded scopes again.

## Usage

```powershell
python main.py                 # Preview generated replies; sends nothing
python main.py --send          # Send approved replies
python main.py --limit 10      # Process at most 10 unread emails
```

Messages are selected by `GMAIL_QUERY` (default: `in:inbox is:unread`). Return/refund requests, sensitive cases, and senders absent from the database are held for human review. Sent and review-required messages are recorded in PostgreSQL to prevent duplicate processing.

When a message contains a labelled order number, the app looks up that order number regardless of sender. If the sender email matches the customer record, the order details can be used in the draft; otherwise, the app shows the match only in the local console, excludes its details from the reply, and holds the message for human review.

Run the focused workflow tests with:

```powershell
python -m unittest discover -s tests -v
```

The `.env`, OAuth credentials, and token are excluded from Git. Revoke and replace any API key that was shared or committed.
