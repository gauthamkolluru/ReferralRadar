# ReferralRadar
Personal LinkedIn referral request tracker. It opens your logged-in Chrome profile, pulls unread LinkedIn messages, detects referral requests, and logs them to an existing Notion page or database.

## What it does
- Opens `https://www.linkedin.com/messaging/` in Chrome using your existing profile
- Detects unread conversations and extracts the latest message
- Matches referral intent with simple keywords
- Writes results to Notion (append to a page or create a database row)
- Stores processed message IDs in local SQLite to avoid duplicates

## Setup
1. Create a virtualenv (recommended)
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and fill values:
   - `NOTION_TOKEN`, `NOTION_DATABASE_ID` or `NOTION_PAGE_ID`
   - `CHROME_USER_DATA_DIR` and `CHROME_PROFILE_DIR`

## Run once
```bash
python main.py --run-once
```

## Daily run (Option 1: local cron)
Example cron (9 AM daily):
```bash
0 9 * * * cd /Users/sakollur/40-personal-projects/ReferralRadar && /usr/bin/python3 main.py --run-once >> referralradar.log 2>&1
```

## Authentication
This project **does not** automate LinkedIn login. It uses your existing Chrome profile to reuse your authenticated session.

If LinkedIn redirects to login:
1. The script will open Chrome in non-headless mode.
2. Log in manually once.
3. Close the browser window.
4. Re-run the script.

## Notion target
You can write to **either**:
- A Notion **database**: set `NOTION_DATABASE_ID`
- A Notion **page**: set `NOTION_PAGE_ID` (the script appends a new bullet block per referral)

If you use a database, ensure these properties exist:
- `Requester` (Title)
- `LinkedIn URL` (URL)
- `Message` (Rich Text)
- `Date Received` (Date)
- `Status` (Checkbox)
- `Message ID` (Rich Text)

## Notes
See `DEPLOYMENT_NOTES.md` for cloud options (Option 2 and 3).
