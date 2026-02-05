from dataclasses import dataclass
from datetime import datetime, timezone
from notion_client import Client


@dataclass(frozen=True)
class ReferralRecord:
    message_id: str
    sender_name: str
    sender_url: str | None
    message_text: str
    received_at: str | None


class NotionWriter:
    def __init__(self, notion_token: str, database_id: str | None, page_id: str | None):
        self.client = Client(auth=notion_token)
        self.database_id = database_id
        self.page_id = page_id

    def message_exists(self, message_id: str) -> bool:
        if not self.database_id:
            return False
        response = self.client.databases.query(
            database_id=self.database_id,
            filter={
                "property": "Message ID",
                "rich_text": {"equals": message_id},
            },
        )
        return response.get("results", []) != []

    def write_referral(self, record: ReferralRecord) -> None:
        if self.database_id:
            self._create_database_row(record)
            return
        if self.page_id:
            self._append_page_block(record)
            return
        raise ValueError("Notion target not configured.")

    def _create_database_row(self, record: ReferralRecord) -> None:
        received = record.received_at or datetime.now(timezone.utc).isoformat()
        self.client.pages.create(
            parent={"database_id": self.database_id},
            properties={
                "Requester": {"title": [{"text": {"content": record.sender_name}}]},
                "LinkedIn URL": {"url": record.sender_url},
                "Message": {"rich_text": [{"text": {"content": record.message_text[:2000]}}]},
                "Date Received": {"date": {"start": received}},
                "Status": {"checkbox": False},
                "Message ID": {"rich_text": [{"text": {"content": record.message_id}}]},
            },
        )

    def _append_page_block(self, record: ReferralRecord) -> None:
        received = record.received_at or datetime.now(timezone.utc).isoformat()
        summary = (
            f"{record.sender_name} | {received} | "
            f"{record.sender_url or 'no profile url'}\n{record.message_text}"
        )
        self.client.blocks.children.append(
            block_id=self.page_id,
            children=[
                {
                    "object": "block",
                    "type": "bulleted_list_item",
                    "bulleted_list_item": {
                        "rich_text": [{"type": "text", "text": {"content": summary[:2000]}}]
                    },
                }
            ],
        )
