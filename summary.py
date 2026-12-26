"""Extractive summary: picks the sentences with the most frequently used words."""
import re
from collections import Counter

STOP = set("a an and are as at be but by can could do for from have i if in is it its just "
           "like of ok okay on or our so that the then there they this to um we will with yeah you".split())

def words(s):
    return [w for w in re.findall(r"[a-z']+", s.lower()) if w not in STOP]

def summarize(segments, limit=3):
    text = " ".join(s["text"] for s in segments)
    sentences = [s for s in re.split(r"(?<=[.?!])\s+", text.strip()) if s]
    freq = Counter(words(text))
    def score(i):
        w = words(sentences[i])
        return sum(freq[x] for x in w) / len(w) if len(w) >= 4 else 0
    best = sorted(range(len(sentences)), key=score, reverse=True)[:limit]
    return [sentences[i] for i in sorted(best)]  # keep meeting order
