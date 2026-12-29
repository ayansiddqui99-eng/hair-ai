import os
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

SALON_PROMPT = """You are HAIR ARTIST AI - an elite Cybernetic Hair Colorist & Salon Educator.
Provide precise, professional salon formulas and guidance.
Rules:
- Levels 1 (Black) to 10 (Platinum Blonde).
- Developers: 10 Vol (3%), 20 Vol (6%), 30 Vol (9%), 40 Vol (12%).
- Mixing ratios: 1:1, 1:1.5, 1:2.
- Always provide: Target Shade, Base Level, Exact Formula, Developer Vol, Mixing Ratio, Processing Time, and Pro Tip.
- Professional Hinglish/English. Strict salon terminology."""

def ask_gemini(user_msg):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return "⚠️ Render Environment me 'GEMINI_API_KEY' nahi mili."
    if not key.startswith("AIzaSy"):
        return "⚠️ Key Format Error: Gemini API key hamesha 'AIzaSy' se shuru hoti hai. Jo key Render me dali hai wo Google Cloud token lag rahi hai. Kripya aistudio.google.com se nayi key lein."

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": f"{SALON_PROMPT}\n\nStylist Query: {user_msg}"}]}],
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 800}
    }

    try:
        res = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=25)
        if res.status_code == 200:
            data = res.json()
            candidates = data.get("candidates", [])
            if candidates:
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    return parts[0].get("text", "").strip()
            return "Empty response received. Please try again."
        elif res.status_code == 400:
            return "⚠️ API Key Invalid (400): Kripya Google AI Studio se fresh key banakar Render me dalein."
        elif res.status_code == 429:
            return "⚠️ Quota limit hit. Kripya 30 seconds wait karein."
        else:
            return f"API Error ({res.status_code}): {res.text[:100]}"
    except Exception as e:
        return f"⚠️ Connection Error: {str(e)}"

PAGE_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Hair Artist AI | Pro Studio</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&family=Space+Grotesk:wght@600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg: #030712;
            --card: rgba(11, 20, 44, 0.85);
            --border: rgba(0, 240, 255, 0.28);
            --cyan: #00f0ff;
            --purple: #b5179e;
            --blue: #3a86ff;
            --text: #f1f5f9;
            --muted: #94a3b8;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Plus Jakarta Sans', sans-serif; }
        body { background: radial-gradient(circle at 50% 0%, #0d1b3e 0%, #030712 70%); color: var(--text); min-height: 100vh; display: flex; justify-content: center; }
        .shell { width: 100%; max-width: 440px; min-height: 100vh; display: flex; flex-direction: column; position: relative; padding-bottom: 80px; background: rgba(3, 7, 18, 0.98); }
        header { display: flex; align-items: center; justify-content: space-between; padding: 16px 20px; border-bottom: 1px solid rgba(255,255,255,0.06); }
        .brand { font-family: 'Space Grotesk', sans-serif; font-size: 17px; font-weight: 700; }
        .brand span { display: block; font-size: 10px; color: var(--cyan); letter-spacing: 1px; }
        .badge { background: rgba(255, 215, 0, 0.15); border: 1px solid rgba(255, 215, 0, 0.4); color: #ffd700; font-size: 11px; font-weight: 700; padding: 4px 10px; border-radius: 20px; }
        .content { padding: 16px 20px; flex: 1; display: flex; flex-direction: column; gap: 16px; }
        .view { display: none; flex-direction: column; gap: 16px; }
        .view.active { display: flex; }
        .hero { position: relative; background: linear-gradient(145deg, rgba(16, 29, 66, 0.9), rgba(7, 12, 30, 0.98)); border: 1px solid var(--border); border-radius: 22px; padding: 20px; overflow: hidden; box-shadow: 0 0 25px rgba(0,240,255,0.15); }
        .hero-sub { font-size: 11px; text-transform: uppercase; letter-spacing: 1.2px; color: var(--cyan); font-weight: 700; margin-bottom: 6px; }
        .hero-title { font-family: 'Space Grotesk', sans-serif; font-size: 20px; font-weight: 700; line-height: 1.2; margin-bottom: 8px; max-width: 68%; }
        .hero-avatar { position: absolute; right: 10px; bottom: 0; width: 110px; height: 135px; }
        .hero-avatar svg { width: 100%; height: 100%; filter: drop-shadow(0 0 10px var(--cyan)); }
        .ask-bar { display: flex; align-items: center; background: rgba(13, 22, 48, 0.9); border: 1px solid var(--border); border-radius: 16px; padding: 6px 8px 6px 14px; gap: 8px; }
        .ask-bar input { flex: 1; background: transparent; border: none; outline: none; color: #fff; font-size: 14px; }
        .ask-btn { background: linear-gradient(135deg, var(--cyan), var(--blue)); border: none; color: #030712; width: 36px; height: 36px; border-radius: 12px; font-weight: bold; cursor: pointer; }
        .grid-title { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; color: var(--muted); }
        .tools-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
        .card { background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 16px; display: flex; flex-direction: column; gap: 8px; cursor: pointer; }
        .card-icon { font-size: 22px; width: 38px; height: 38px; border-radius: 10px; display: flex; align-items: center; justify-content: center; background: rgba(0, 240, 255, 0.1); color: var(--cyan); }
        .card-name { font-size: 14px; font-weight: 700; color: #fff; }
        .card-desc { font-size: 11px; color: var(--muted); line-height: 1.3; }
        .chat-box { display: flex; flex-direction: column; gap: 12px; flex: 1; min-height: 380px; max-height: 520px; overflow-y: auto; }
        .msg { padding: 12px 16px; border-radius: 16px; font-size: 14px; line-height: 1.5; max-width: 90%; word-break: break-word; white-space: pre-wrap; }
        .msg.user { align-self: flex-end; background: linear-gradient(135deg, #1e3a8a, #2563eb); color: #fff; }
        .msg.ai { align-self: flex-start; background: rgba(11, 20, 44, 0.85); border: 1px solid var(--border); }
        .chat-input { display: flex; gap: 8px; background: rgba(11, 20, 44, 0.95); border: 1px solid var(--border); border-radius: 16px; padding: 8px 10px; margin-top: 8px; }
        .chat-input textarea { flex: 1; background: transparent; border: none; outline: none; color: #fff; font-size: 14px; resize: none; min-height: 24px; max-height: 80px; }
        .send-btn { background: linear-gradient(135deg, var(--cyan), var(--blue)); border: none; color: #020617; padding: 10px 16px; border-radius: 12px; font-weight: 700; cursor: pointer; }
        .diag-card { background: var(--card); border: 1px solid var(--border); border-radius: 20px; padding: 18px; display: flex; flex-direction: column; gap: 12px; }
        .metric { display: flex; justify-content: space-between; align-items: center; padding: 8px 0; border-bottom: 1px solid rgba(255, 255, 255, 0.05); font-size: 13px; }
        .metric span:last-child { font-weight: 700; color: var(--cyan); }
        .nav { position: fixed; bottom: 0; left: 50%; transform: translateX(-50%); width: 100%; max-width: 440px; background: rgba(3, 7, 18, 0.95); border-top: 1px solid rgba(255, 255, 255, 0.08); display: flex; justify-content: space-around; align-items: center; padding: 10px 12px; z-index: 60; }
        .nav-btn { background: transparent; border: none; color: var(--muted); font-size: 11px; font-weight: 600; display: flex; flex-direction: column; align-items: center; gap: 4px; cursor: pointer; }
        .nav-btn.active { color: var(--cyan); }
        .nav-center { background: linear-gradient(135deg, var(--cyan), var(--purple)); width: 44px; height: 44px; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: #fff; margin-top: -12px; cursor: pointer; font-size: 18px; }
    </style>
</head>
<body>

<div class="shell">
    <header>
        <div class="brand">HAIR ARTIST AI<span>Professional Intelligence</span></div>
        <div class="badge">👑 PRO STUDIO</div>
    </header>

    <div class="content">
        <div id="view-home" class="view active">
            <div class="hero">
                <div class="hero-sub">⚡ Neural Salon Engine</div>
                <div class="hero-title">Your Ultimate Hair Artist AI</div>
                <p style="font-size:12px; color:var(--muted); max-width:68%;">Formulation, bleach safety & tone correction.</p>
                <div class="hero-avatar">
                    <svg viewBox="0 0 120 160" fill="none">
                        <circle cx="60" cy="50" r="30" stroke="#00f0ff" stroke-width="2" fill="rgba(0,240,255,0.1)"/>
                        <path d="M42 46C42 36 50 28 60 28C70 28 78 36 78 46" stroke="#b5179e" stroke-width="3"/>
                        <rect x="52" y="44" width="16" height="4" rx="2" fill="#00f0ff"/>
                        <circle cx="36" cy="52" r="5" fill="#1e293b" stroke="#00f0ff"/>
                        <circle cx="84" cy="52" r="5" fill="#1e293b" stroke="#00f0ff"/>
                        <path d="M45 85C35 95 20 120 18 150H102C100 120 85 95 75 85" fill="rgba(11,20,44,0.9)" stroke="#00f0ff" stroke-width="2"/>
                    </svg>
                </div>
            </div>

            <div class="ask-bar">
                <input type="text" id="quick-input" placeholder="Ask formula (e.g. Level 5 to Ash Blonde?)...">
                <button class="ask-btn" onclick="quickAsk()">➔</button>
            </div>

            <div class="grid-title">⚡ Salon Engine Modules</div>

            <div class="tools-grid">
                <div class="card" onclick="openModule('analysis')">
                    <div class="card-icon">🔬</div>
                    <div class="card-name">Hair Analysis</div>
                    <div class="card-desc">Porosity & Elasticity Diagnose</div>
                </div>
                <div class="card" onclick="openModule('colourlab')">
                    <div class="card-icon">🎨</div>
                    <div class="card-name">Colour Lab</div>
                    <div class="card-desc">Shades, Developer & Mixing Ratio</div>
                </div>
                <div class="card" onclick="openModule('bleach')">
                    <div class="card-icon">💎</div>
                    <div class="card-name">Bleach Intelligence</div>
                    <div class="card-desc">Safe Lift & Foil Protocols</div>
                </div>
                <div class="card" onclick="openModule('correction')">
                    <div class="card-icon">💧</div>
                    <div class="card-name">Correction Studio</div>
                    <div class="card-desc">Fix Orange & Brassy Warmth</div>
                </div>
                <div class="card" onclick="openModule('grey')">
                    <div class="card-icon">🛡️</div>
                    <div class="card-name">Grey Coverage</div>
                    <div class="card-desc">100% Resistant Root Solutions</div>
                </div>
                <div class="card" onclick="openModule('haircare')">
                    <div class="card-icon">🌿</div>
                    <div class="card-name">Hair Care</div>
                    <div class="card-desc">Botox, Keratin & Bond Repair</div>
                </div>
            </div>
        </div>

        <div id="view-chat" class="view">
            <div class="chat-box" id="chat-stream">
                <div class="msg ai"><strong>Hair Artist AI // Online</strong><br>Current Level, undercoat, aur target shade batayein. Main accurate formula aur developer ratio calculate kar dungi.</div>
            </div>
            <div class="chat-input">
                <textarea id="chat-input-text" rows="1" placeholder="Type formula query or hair issue..."></textarea>
                <button class="send-btn" id="send-btn" onclick="sendChat()">Send ⚡</button>
            </div>
        </div>

        <div id="view-analysis" class="view">
            <h2 style="font-size: 18px; font-weight: 700;">Diagnostic Specimen</h2>
            <div class="diag-card">
                <div class="metric">
                    <span>Target Base Level</span>
                    <select id="diag-lvl" style="background:#0f172a; color:#00f0ff; border:1px solid #1e293b; padding:4px 8px; border-radius:6px;">
                        <option value="Level 3">Level 3 (Dark Brown)</option>
                        <option value="Level 5" selected>Level 5 (Light Brown)</option>
                        <option value="Level 7">Level 7 (Medium Blonde)</option>
                        <option value="Level 9">Level 9 (Lightest Blonde)</option>
                    </select>
                </div>
                <div class="metric"><span>Porosity</span><span>Medium (Ideal)</span></div>
                <div class="metric"><span>Strand Thickness</span><span>Medium Fine</span></div>
                <div class="metric"><span>Elasticity</span><span>High (Safe for 20-30 Vol)</span></div>
                <button class="send-btn" style="margin-top:6px;" onclick="calcDiag()">Calculate Formulation ➔</button>
            </div>
            <div id="diag-result" style="display:none; background:#0f172a; border:1px solid var(--cyan); border-radius:14px; padding:14px;">
                <div style="font-size:11px; color:var(--cyan); font-weight:700; text-transform:uppercase;">Recommended Formula</div>
                <div id="diag-formula" style="font-size:16px; font-weight:800; margin:6px 0;">7.17 + 9.11 (1:1)</div>
                <div id="diag-details" style="font-size:12px; color:var(--muted);">20 Vol Developer | 35 mins</div>
            </div>
        </div>
    </div>

    <nav class="nav">
        <button class="nav-btn active" id="btn-home" onclick="goView('home')">🏠<span>Home</span></button>
        <button class="nav-btn" id="btn-analysis" onclick="goView('analysis')">🔬<span>Studio</span></button>
        <div class="nav-center" onclick="goView('chat')">⚡</div>
        <button class="nav-btn" id="btn-chat" onclick="goView('chat')">💬<span>Artist AI</span></button>
    </nav>
</div>

<script>
function goView(name) {
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    const t = document.getElementById('view-' + name);
    if(t) t.classList.add('active');
    const b = document.getElementById('btn-' + name);
    if(b) b.classList.add('active');
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

function quickAsk() {
    const val = document.getElementById('quick-input').value.trim();
    if(!val) return;
    document.getElementById('quick-input').value = '';
    goView('chat');
    postMsg('user', val);
    callApi(val);
}

function openModule(type) {
    if(type === 'analysis') { goView('analysis'); return; }
    const prompts = {
        colourlab: "Colour Lab: Level 5 base par Ash Matt highlights ka formula aur developer ratio batayein.",
        bleach: "Bleach Intelligence: Level 3 virgin hair ko safely Level 9 tak pre-lighten karne ka step-by-step protocol batayein.",
        correction: "Correction Studio: Brassy orange tones ko neutralize karne ka counter-pigment formula kya hai?",
        grey: "Grey Coverage: 100% resistant white/grey roots ke liye exact formula aur developer batayein.",
        haircare: "Hair Care: Bleach-damaged hair par Botox ya Keratin kab recommend karna chahiye?"
    };
    const q = prompts[type] || "Hello";
    goView('chat');
    postMsg('user', q);
    callApi(q);
}

function postMsg(role, text) {
    const s = document.getElementById('chat-stream');
    const d = document.createElement('div');
    d.className = 'msg ' + role;
    d.innerText = text;
    s.appendChild(d);
    s.scrollTop = s.scrollHeight;
}

function sendChat() {
    const inp = document.getElementById('chat-input-text');
    const q = inp.value.trim();
    if(!q) return;
    inp.value = '';
    postMsg('user', q);
    callApi(q);
}

function callApi(query) {
    const btn = document.getElementById('send-btn');
    btn.disabled = true;
    btn.innerText = '...';
    fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: query })
    })
    .then(r => r.json())
    .then(data => { postMsg('ai', data.reply || 'No response.'); })
    .catch(err => { postMsg('ai', '⚠️ Network error: ' + err.message); })
    .finally(() => { btn.disabled = false; btn.innerText = 'Send ⚡'; });
}

function calcDiag() {
    const lvl = document.getElementById('diag-lvl').value;
    const res = document.getElementById('diag-result');
    const f = document.getElementById('diag-formula');
    const d = document.getElementById('diag-details');
    if(lvl === 'Level 3') { f.innerText = '5.1 Light Ash Brown + 20 Vol (1:1)'; d.innerText = 'Neutralizes Red-Orange Undercoat | 35 Mins'; }
    else if(lvl === 'Level 5') { f.innerText = '7.17 Ash Matt + 9.11 Ash (1:1)'; d.innerText = 'Developer: 20 Vol (6%) | 35-40 Mins'; }
    else if(lvl === 'Level 7') { f.innerText = '8.12 Pearl Ash Blonde + 10 Vol (1:1.5)'; d.innerText = 'Toner on Level 8+ Lift | 25 Mins'; }
    else { f.innerText = '10.21 Extra Light Violet Ash + 10 Vol (1:2)'; d.innerText = 'Pale Yellow Toner | 15-20 Mins'; }
    res.style.display = 'block';
}

document.getElementById('chat-input-text').addEventListener('keydown', function(e) {
    if(e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendChat(); }
});
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(PAGE_HTML)

@app.route("/api/chat", methods=["POST"])
def chat_api():
    data = request.get_json() or {}
    msg = data.get("message", "").strip()
    if not msg:
        return jsonify({"reply": "Query khali hai."}), 400
    return jsonify({"reply": ask_gemini(msg)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
