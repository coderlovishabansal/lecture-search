"""Rule-based task extraction: the baseline to compare any ML model against."""
import re
from datetime import date, timedelta

DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
REQUEST = re.compile(r"\b(can you|could you|please|will|needs? to|has to|have to|i'll|i will|let's|should)\b", re.I)
# "Riya, can you ..." or "Aman will ..."
OWNER = [re.compile(r"\b([A-Z][a-z]+),\s*(?i:can you|could you|please)"),
         re.compile(r"\b([A-Z][a-z]+)\s+(?:will|needs to|has to|should)\b")]
NOT_NAMES = {"We", "It", "This", "That", "They", "You", "He", "She", "There", "Someone", "Everyone"}

def find_deadline(text, meeting_day):
    t = text.lower()
    if re.search(r"\btomorrow\b", t):
        return (meeting_day + timedelta(days=1)).isoformat()
    if re.search(r"\b(today|tonight)\b", t):
        return meeting_day.isoformat()
    for i, name in enumerate(DAYS):
        if re.search(rf"\b(by|on|before|next)\s+{name}\b", t):
            ahead = (i - meeting_day.weekday()) % 7 or 7
            return (meeting_day + timedelta(days=ahead)).isoformat()
    return None

def find_owner(text):
    for pattern in OWNER:
        m = pattern.search(text)
        if m and m.group(1) not in NOT_NAMES:
            return m.group(1)
    return None

def extract_tasks(segments, meeting_day=None):
    meeting_day = meeting_day or date.today()
    tasks = []
    for seg in segments:
        for sentence in re.split(r"(?<=[.?!])\s+", seg["text"].strip()):
            if not REQUEST.search(sentence):
                continue
            owner = find_owner(sentence)
            due = find_deadline(sentence, meeting_day)
            if owner or due:  # skips vague suggestions
                tasks.append({"text": sentence, "owner": owner, "due": due, "start": seg["start"]})
    return tasks
