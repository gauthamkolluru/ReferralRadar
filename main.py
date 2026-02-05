import argparse

from config import get_settings
from db import init_db, has_message, mark_message
from linkedin_scraper import LinkedInScraper
from notion_writer import NotionWriter, ReferralRecord
from referral_detector import is_referral_request
from scheduler import run_daily


def process_messages() -> None:
    settings = get_settings()
    init_db(settings.db_path)

    scraper = LinkedInScraper(
        chrome_user_data_dir=settings.chrome_user_data_dir,
        chrome_profile_dir=settings.chrome_profile_dir,
        chrome_binary=settings.chrome_binary,
        headless=settings.headless,
    )
    writer = NotionWriter(
        notion_token=settings.notion_token,
        database_id=settings.notion_database_id,
        page_id=settings.notion_page_id,
    )

    messages = scraper.fetch_unread_messages()
    if not messages:
        print("No unread messages found.")
        return

    for message in messages:
        if has_message(settings.db_path, message.message_id):
            continue
        if settings.notion_database_id and writer.message_exists(message.message_id):
            mark_message(settings.db_path, message.message_id, message.sender_name, message.received_at)
            continue

        match = is_referral_request(message.message_text)
        if match.matched:
            record = ReferralRecord(
                message_id=message.message_id,
                sender_name=message.sender_name,
                sender_url=message.sender_url,
                message_text=message.message_text,
                received_at=message.received_at,
            )
            writer.write_referral(record)
            print(f"Logged referral from {message.sender_name} (keyword: {match.keyword}).")
        else:
            print(f"No referral keyword found in message from {message.sender_name}.")

        mark_message(settings.db_path, message.message_id, message.sender_name, message.received_at)


def main() -> None:
    parser = argparse.ArgumentParser(description="ReferralRadar")
    parser.add_argument("--run-once", action="store_true", help="Run once and exit.")
    parser.add_argument(
        "--schedule",
        action="store_true",
        help="Run daily based on RUN_HOUR/RUN_MINUTE.",
    )
    args = parser.parse_args()

    if args.schedule:
        settings = get_settings()
        run_daily(process_messages, settings.run_timezone, settings.run_hour, settings.run_minute)
        return

    process_messages()


if __name__ == "__main__":
    main()
