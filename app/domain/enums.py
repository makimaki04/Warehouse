from enum import Enum


class EventType(str, Enum):
    RECEIPT = "receipt"
    ISSUE = "issue"
