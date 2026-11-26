# BackOffice retail email assistant

Reads unread Gmail messages, classifies each request, looks up the sender and orders in a local SQLite database, drafts a reply, and checks it before sending. It creates 30 fictional customers and sample orders on first run. The sample addresses use `example.com` and will not match real customers; replace the synthetic rows with a real customer/order import before using it with real customer mail.

The database also seeds a 30-item fictional product catalogue with SKU, category, description, price, delivery fee, warranty period, and availability. Order records store the product price and delivery fee separately, with the total in `amount`. Catalogue and sample order prices are demo values in USD; replace them with your store's current catalogue before sending customer replies.

## Setup

1. Activate the project virtual environment and install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

2. Put your OpenRouter key in `.env` (never commit this file):

   ```dotenv
   OPENROUTER_API_KEY=your-key
   OPENROUTER_MODEL=openrouter/free
   ```

3. Place your Google OAuth desktop client JSON at `credentials.json` (or set `GMAIL_CREDENTIALS_FILE` in `.env`).
4. Run `python main.py`. The first run opens Google consent for Gmail read and send access. If you previously authorized read-only access, approve the expanded scopes again.

## Usage

```powershell
python main.py                 # Preview generated replies; sends nothing
python main.py --send          # Send approved replies
python main.py --limit 10      # Process at most 10 unread emails
```

Messages are selected by `GMAIL_QUERY` (default: `in:inbox is:unread`). Return/refund requests, sensitive cases, and senders absent from the database are held for human review. Sent and review-required messages are recorded to prevent duplicate processing. The local database is created at `data/backoffice.sqlite3`.

The `.env`, OAuth credentials, token, and local database are excluded from Git. Revoke and replace any API key that was shared or committed.
