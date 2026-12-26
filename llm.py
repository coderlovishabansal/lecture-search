"""Optional LLM task detection. Returns None without a key or on error, so rules are used."""
import json, os, urllib.request

def llm_tasks(segments, day):
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return None
    lines = "\n".join(f"[{s['start']:.0f}] {s['text']}" for s in segments)
    prompt = (f"Meeting date: {day} ({day:%A}). Transcript lines start with seconds.\n{lines}\n\n"
              'Return only a JSON array of real tasks: {"text": str, "owner": str or null, '
              '"due": "YYYY-MM-DD" or null, "start": number}. Do not invent tasks.')
    body = {"model": "claude-haiku-5-5", "max_tokens": 2000,
            "messages": [{"role": "user", "content": prompt}]}
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", json.dumps(body).encode(),
        {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            text = "".join(b.get("text", "") for b in json.load(r)["content"])
        items = json.loads(text[text.index("["):text.rindex("]") + 1])
        return [{"text": str(t["text"]), "owner": t.get("owner"), "due": t.get("due"),
                 "start": float(t.get("start", 0))} for t in items]
    except Exception as e:
        print("LLM failed, using rules:", e)
        return None
