from dataclasses import dataclass


DEFAULT_KEYWORDS = [
    "referral",
    "refer me",
    "reference",
    "job opportunity",
    "position at",
    "opening at",
    "apply",
    "interview",
    "hiring",
]


@dataclass(frozen=True)
class ReferralMatch:
    matched: bool
    keyword: str | None


def is_referral_request(text: str, keywords: list[str] | None = None) -> ReferralMatch:
    if not text:
        return ReferralMatch(matched=False, keyword=None)
    text_lower = text.lower()
    for keyword in (keywords or DEFAULT_KEYWORDS):
        if keyword in text_lower:
            return ReferralMatch(matched=True, keyword=keyword)
    return ReferralMatch(matched=False, keyword=None)
