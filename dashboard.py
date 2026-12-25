import os, requests
from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse

app = FastAPI()
SUPOCLIP_URL = os.getenv("SUPOCLIP_URL", "http://127.0.0.1:8000")
SUPOCLIP_API_KEY = os.getenv("SUPOCLIP_API_KEY", "")
RESEARCH_KEY = os.getenv("RESEARCH_GEMINI_KEY", "")
MARKETING_KEY = os.getenv("MARKETING_GEMINI_KEY", "")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
NICHES = {"gaming": "Gaming highlights, clutches, updates", "anime": "Anime reactions, fights, theories", "vlogs": "Vlogs, storytelling peaks, POVs"}

def gemini(key, prompt):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent?key={key}"
    r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]

def page(body: str):
    return f"""<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Content Factory Hub</title><style>
:root{{--bg:#090b10;--panel:#111520;--panel2:#161b2a;--line:#242b3d;--text:#eef2ff;--muted:#94a3b8;--accent:#7c3aed;--accent2:#06b6d4}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(900px 420px at 15% -10%,rgba(124,58,237,.22),transparent),radial-gradient(800px 400px at 90% 0%,rgba(6,182,212,.16),transparent),var(--bg);color:var(--text);font-family:Inter,system-ui,-apple-system,sans-serif}}
.wrap{{max-width:980px;margin:36px auto;padding:0 20px}}
.top{{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:24px}}
.brand{{display:flex;align-items:center;gap:12px}}.dot{{width:12px;height:12px;border-radius:999px;background:linear-gradient(135deg,var(--accent),var(--accent2));box-shadow:0 0 18px rgba(124,58,237,.8)}}
h1{{margin:0;font-size:22px;letter-spacing:-.02em}}.sub{{color:var(--muted);font-size:13px}}
.pills{{display:flex;gap:8px;flex-wrap:wrap}}.pill{{font-size:12px;padding:6px 10px;border-radius:999px;background:var(--panel);border:1px solid var(--line);color:var(--muted)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:18px}}
.card{{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:16px;padding:22px;box-shadow:0 18px 45px rgba(0,0,0,.35)}}
.card h3{{margin:0 0 6px;font-size:16px}}.card p{{margin:0 0 16px;color:var(--muted);font-size:13px}}
label{{display:block;font-size:12px;color:var(--muted);margin:12px 0 6px}}
input,select,textarea{{width:100%;padding:11px 12px;border-radius:10px;border:1px solid var(--line);background:#0c0f17;color:var(--text);font:inherit;outline:none}}
input:focus,select:focus,textarea:focus{{border-color:var(--accent);box-shadow:0 0 0 3px rgba(124,58,237,.2)}}
button{{margin-top:16px;width:100%;padding:12px 14px;border:0;border-radius:10px;background:linear-gradient(135deg,var(--accent),var(--accent2));color:#fff;font-weight:600;font:inherit;cursor:pointer}}
button:hover{{filter:brightness(1.08)}}
pre{{margin:0;padding:20px;border-radius:14px;background:#0c0f17;border:1px solid var(--line);white-space:pre-wrap;line-height:1.55;font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:13px}}
.btn{{display:inline-block;margin-top:16px;padding:10px 14px;border-radius:10px;background:var(--panel2);border:1px solid var(--line);color:var(--text);text-decoration:none;font-size:13px}}
</style></head><body><div class="wrap">
<div class="top"><div class="brand"><div class="dot"></div><div><h1>Content Factory Hub</h1><div class="sub">Gaming · Anime · Vlogs — 24/7 Clip &amp; Growth Console</div></div></div>
<div class="pills"><span class="pill">Model: {MODEL_NAME}</span><span class="pill">SupoClip: {"ready" if SUPOCLIP_API_KEY else "no key"}</span></div></div>
{body}</div></body></html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return page("""<div class="grid">
<form class="card" action="/research-and-clip" method="post">
  <h3>1. Research &amp; Queue Clip</h3><p>Score hook potential, pick the best angle, and send to SupoClip.</p>
  <label>Niche</label><select name="niche"><option value="gaming">Gaming</option><option value="anime">Anime</option><option value="vlogs">Vlogs</option></select>
  <label>Source Video URL</label><input name="video_url" placeholder="https://www.youtube.com/watch?v=..." required>
  <label>Topic / Notes</label><input name="topic" placeholder="Clutch round, plot twist, story beat...">
  <button type="submit">Score &amp; Queue</button>
</form>
<form class="card" action="/marketing" method="post">
  <h3>2. Marketing Kit</h3><p>Generate titles, Shorts/TikTok/Reels captions, tags, and pinned comment.</p>
  <label>Niche</label><select name="niche"><option value="gaming">Gaming</option><option value="anime">Anime</option><option value="vlogs">Vlogs</option></select>
  <label>Clip Summary</label><textarea name="summary" rows="5" placeholder="Paste clip summary or transcript highlights..." required></textarea>
  <button type="submit">Generate Kit</button>
</form></div>""")

@app.post("/research-and-clip", response_class=HTMLResponse)
def research_and_clip(niche: str = Form(...), video_url: str = Form(...), topic: str = Form("")):
    score = gemini(RESEARCH_KEY, f"Score 1-10, best clip angle, and 5-word hook for {niche} ({NICHES[niche]}): {topic or video_url}")
    r = requests.post(f"{SUPOCLIP_URL}/tasks/", json={"url": video_url}, headers={"Authorization": f"Bearer {SUPOCLIP_API_KEY}"}, timeout=15)
    return page(f"<div class='card'><h3>Research &amp; Queue Result</h3><pre>{score}\n\nSupoClip: {r.status_code} {r.text}</pre><a class='btn' href='/'>← Back to Hub</a></div>")

@app.post("/marketing", response_class=HTMLResponse)
def marketing(niche: str = Form(...), summary: str = Form(...)):
    kit = gemini(MARKETING_KEY, f"Give 3 titles (<60 chars), Shorts caption+5 tags, TikTok/Reels caption+5 tags, 1 pinned comment for {niche}:\n{summary}")
    return page(f"<div class='card'><h3>Marketing Kit</h3><pre>{kit}</pre><a class='btn' href='/'>← Back to Hub</a></div>")
