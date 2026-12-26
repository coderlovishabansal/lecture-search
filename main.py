import csv, hashlib, io, json, secrets, shutil, sqlite3, uuid
from datetime import date
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, HTTPException, Header, Depends, Response
from fastapi.staticfiles import StaticFiles
from extract import extract_tasks
from summary import summarize
from llm import llm_tasks
from fetch import download

UPLOADS = Path("uploads"); UPLOADS.mkdir(exist_ok=True)
AUDIO = {".mp3", ".wav", ".m4a", ".ogg", ".webm", ".flac", ".mp4"}
app = FastAPI()
model = None

def query(sql, args=()):
    con = sqlite3.connect("app.db")
    con.row_factory = sqlite3.Row
    with con:
        cur = con.execute(sql, args)
        rows, last = [dict(r) for r in cur.fetchall()], cur.lastrowid
    con.close()
    return rows, last

for table in ("users(id INTEGER PRIMARY KEY, name TEXT UNIQUE, salt BLOB, hash BLOB)",
              "sessions(token TEXT PRIMARY KEY, user_id INTEGER)",
              "meetings(id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT, file TEXT, day TEXT, status TEXT, transcript TEXT)",
              "tasks(id INTEGER PRIMARY KEY, meeting_id INTEGER, text TEXT, owner TEXT, due TEXT, start REAL, done INTEGER DEFAULT 0)"):
    query(f"CREATE TABLE IF NOT EXISTS {table}")

def hashed(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)

def user(x_token: str = Header("")):
    rows, _ = query("SELECT user_id FROM sessions WHERE token=?", (x_token,))
    if not rows:
        raise HTTPException(401, "Please log in")
    return rows[0]["user_id"]

@app.post("/api/{action}")
def auth(action: str, name: str = Form(...), password: str = Form(..., min_length=8)):
    found, _ = query("SELECT * FROM users WHERE name=?", (name,))
    if action == "signup":
        if found:
            raise HTTPException(400, "Name already taken")
        salt = secrets.token_bytes(16)
        _, uid = query("INSERT INTO users(name,salt,hash) VALUES(?,?,?)", (name, salt, hashed(password, salt)))
    elif action == "login":
        if not found or not secrets.compare_digest(found[0]["hash"], hashed(password, found[0]["salt"])):
            raise HTTPException(401, "Wrong name or password")
        uid = found[0]["id"]
    else:
        raise HTTPException(404)
    token = secrets.token_urlsafe(32)
    query("INSERT INTO sessions VALUES(?,?)", (token, uid))
    return {"token": token}

def process(mid, path, day, language):
    global model
    try:
        from faster_whisper import WhisperModel
        model = model or WhisperModel("base", compute_type="int8")
        result, _ = model.transcribe(str(path), language=language or None)
        segments = [{"start": s.start, "text": s.text.strip()} for s in result]
        tasks = llm_tasks(segments, day)
        if tasks is None:
            tasks = extract_tasks(segments, day)
        for t in tasks:
            query("INSERT INTO tasks(meeting_id,text,owner,due,start) VALUES(?,?,?,?,?)",
                  (mid, t["text"], t["owner"], t["due"], t["start"]))
        query("UPDATE meetings SET status='done', transcript=? WHERE id=?", (json.dumps(segments), mid))
    except Exception as e:
        print("Processing failed:", e)
        query("UPDATE meetings SET status='failed' WHERE id=?", (mid,))

@app.post("/api/meetings/upload")
def upload(bg: BackgroundTasks, title: str = Form(...), day: date = Form(...), language: str = Form(""),
           link: str = Form(...), uid: int = Depends(user)):
    try:
        path = download(link.strip(), UPLOADS)
    except Exception as e:
        raise HTTPException(400, f"Could not get the recording: {e}")
    _, mid = query("INSERT INTO meetings(user_id,title,file,day,status) VALUES(?,?,?,?,'processing')",
                   (uid, title, path.name, day.isoformat()))
    bg.add_task(process, mid, path, day, language)
    return {"id": mid}

@app.get("/api/meetings")
def history(q: str = "", uid: int = Depends(user)):
    return query("SELECT id,title,day,status FROM meetings WHERE user_id=? AND "
                 "(title LIKE ? OR IFNULL(transcript,'') LIKE ?) ORDER BY id DESC",
                 (uid, f"%{q}%", f"%{q}%"))[0]

@app.get("/api/meetings/{mid}")
def meeting(mid: int, uid: int = Depends(user)):
    rows, _ = query("SELECT * FROM meetings WHERE id=? AND user_id=?", (mid, uid))
    if not rows:
        raise HTTPException(404, "Meeting not found")
    segments = json.loads(rows[0]["transcript"] or "[]")
    tasks, _ = query("SELECT * FROM tasks WHERE meeting_id=?", (mid,))
    return {**rows[0], "transcript": segments, "summary": summarize(segments), "tasks": tasks}

MINE = "SELECT tasks.* FROM tasks JOIN meetings m ON m.id=meeting_id WHERE m.user_id=? ORDER BY due IS NULL, due"

@app.get("/api/tasks")
def all_tasks(uid: int = Depends(user)):
    return query(MINE, (uid,))[0]

@app.patch("/api/tasks/{tid}")
def update_task(tid: int, body: dict, uid: int = Depends(user)):
    if tid not in [t["id"] for t in query(MINE, (uid,))[0]]:
        raise HTTPException(404, "Task not found")
    for field in ("owner", "due", "done"):
        if field in body:
            query(f"UPDATE tasks SET {field}=? WHERE id=?", (body[field], tid))
    return {"ok": True}

@app.get("/api/export")
def export(uid: int = Depends(user)):
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["task", "owner", "due", "done"])
    for t in query(MINE, (uid,))[0]:
        cells = [t["text"], t["owner"] or "", t["due"] or ""]
        w.writerow(["'" + c if c.startswith(("=", "+", "-", "@")) else c for c in cells] + [bool(t["done"])])
    return Response(out.getvalue(), media_type="text/csv")

app.mount("/audio", StaticFiles(directory=UPLOADS), name="audio")
app.mount("/", StaticFiles(directory="static", html=True), name="static")
