import os
import random
import urllib.parse
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

SYSTEM_PROMPT = """
You are 'NANO HAIR AI - CYBERNETIC SALON MASTER v5.2', an elite technical hair colorist and formulation engine.
CRITICAL PROTOCOLS:
- Provide DIRECT, HIGH-PRECISION TECHNICAL FORMULAS ONLY.
- Absolutely ZERO pleasantries, NO greetings (never say 'Namaste', 'Hello', or 'Bhai').
- Always use professional English salon terms: Base Level, Target Level, Undertone Neutralization, Developer Volume (10/20/30/40 Vol), Mixing Ratio (1:1, 1:1.5, 1:2), Sections, Foils, Weaves, Pre-lighten, Porosity.
- Format all responses with clear, technical, step-by-step bullet points.
"""

HTML_PAGE = """<!DOCTYPE html>
<html lang="en" translate="no" class="notranslate">
<head>
  <meta charset="UTF-8">
  <meta name="google" content="notranslate">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>NANO HAIR AI // CYBERNETIC STUDIO</title>
  <style>
    :root {
      --bg-dark: #040711;
      --bg-panel: rgba(8, 16, 32, 0.75);
      --neon-cyan: #00f2fe;
      --neon-blue: #4facfe;
      --neon-purple: #7f00ff;
      --cyber-glow: 0 0 15px rgba(0, 242, 254, 0.4);
      --glass-border: 1px solid rgba(0, 242, 254, 0.22);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; -webkit-tap-highlight-color: transparent; }
    body { background: radial-gradient(circle at 50% 10%, #0d1b38 0%, #040711 75%); color: #e2e8f0; height: 100vh; height: 100dvh; display: flex; flex-direction: column; overflow: hidden; }
    
    /* Futuristic Grid Lines Overlay */
    body::before {
      content: "";
      position: absolute;
      top: 0; left: 0; right: 0; bottom: 0;
      background: linear-gradient(rgba(0, 242, 254, 0.03) 1px, transparent 1px),
                  linear-gradient(90deg, rgba(0, 242, 254, 0.03) 1px, transparent 1px);
      background-size: 28px 28px;
      pointer-events: none;
      z-index: 0;
    }

    header {
      position: relative;
      z-index: 10;
      background: rgba(6, 12, 24, 0.85);
      backdrop-filter: blur(12px);
      border-bottom: var(--glass-border);
      padding: 10px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      box-shadow: 0 4px 20px rgba(0,0,0,0.5);
    }
    .header-left { display: flex; align-items: center; gap: 10px; }
    .status-orb-mini { width: 10px; height: 10px; border-radius: 50%; background: var(--neon-cyan); box-shadow: 0 0 10px var(--neon-cyan); animation: pulse 1.8s infinite; }
    .logo-text { font-size: 1.05rem; font-weight: 900; letter-spacing: 1.5px; background: linear-gradient(90deg, #fff, var(--neon-cyan)); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
    .cyber-badge { font-size: 0.62rem; color: var(--neon-cyan); border: 1px solid var(--neon-cyan); padding: 3px 8px; border-radius: 8px; text-transform: uppercase; letter-spacing: 1px; background: rgba(0, 242, 254, 0.08); font-weight: 700; }

    /* Top Futuristic Nano Robot Avatar */
    .nano-companion-card {
      position: relative;
      z-index: 5;
      margin: 12px 16px 0;
      padding: 12px 14px;
      background: linear-gradient(135deg, rgba(14, 28, 54, 0.7), rgba(6, 14, 30, 0.85));
      backdrop-filter: blur(16px);
      border: var(--glass-border);
      border-radius: 18px;
      display: flex;
      align-items: center;
      gap: 14px;
      box-shadow: 0 8px 32px rgba(0, 242, 254, 0.15);
    }
    .nano-core-container { position: relative; width: 54px; height: 54px; flex-shrink: 0; display: flex; align-items: center; justify-content: center; }
    .nano-orb {
      width: 42px; height: 42px; border-radius: 50%;
      background: radial-gradient(circle at 35% 35%, #fff 0%, var(--neon-cyan) 30%, var(--neon-purple) 75%, #050b1a 100%);
      box-shadow: 0 0 20px var(--neon-cyan), inset 0 0 10px rgba(255,255,255,0.8);
      animation: floatOrb 3s ease-in-out infinite alternate;
    }
    .nano-ring {
      position: absolute; width: 52px; height: 52px; border-radius: 50%;
      border: 1.5px dashed rgba(0, 242, 254, 0.6);
      animation: rotateRing 8s linear infinite;
    }
    .nano-details h3 { font-size: 0.88rem; font-weight: 800; color: #fff; letter-spacing: 0.5px; display: flex; align-items: center; gap: 6px; }
    .nano-details p { font-size: 0.72rem; color: #8ba2c4; margin-top: 2px; font-family: monospace; }

    /* Chat Container */
    #chat-container {
      position: relative;
      z-index: 5;
      flex: 1;
      overflow-y: auto;
      padding: 14px 16px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      -webkit-overflow-scrolling: touch;
    }
    .msg {
      max-width: 88%;
      padding: 12px 16px;
      border-radius: 16px;
      line-height: 1.5;
      font-size: 0.92rem;
      word-break: break-word;
      white-space: pre-wrap;
      position: relative;
    }
    .user-msg {
      background: linear-gradient(135deg, var(--neon-blue), var(--neon-purple));
      color: #fff;
      align-self: flex-end;
      border-bottom-right-radius: 2px;
      font-weight: 600;
      box-shadow: 0 4px 18px rgba(79, 172, 254, 0.35);
    }
    .ai-msg {
      background: rgba(10, 20, 38, 0.85);
      border: 1px solid rgba(0, 242, 254, 0.25);
      backdrop-filter: blur(10px);
      color: #d8e4f5;
      align-self: flex-start;
      border-bottom-left-radius: 2px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.4);
    }
    .ai-msg strong { color: var(--neon-cyan); }
    .hair-img-box { margin-top: 10px; border-radius: 12px; overflow: hidden; border: 1px solid var(--neon-cyan); box-shadow: var(--cyber-glow); }
    .hair-img { width: 100%; display: block; border-radius: 12px; }

    /* Controls & Quick Bar */
    #controls {
      position: relative;
      z-index: 10;
      background: rgba(6, 12, 24, 0.92);
      backdrop-filter: blur(16px);
      border-top: var(--glass-border);
      padding: 10px 14px 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .quick-bar { display: flex; gap: 8px; overflow-x: auto; padding-bottom: 2px; scrollbar-width: none; }
    .quick-bar::-webkit-scrollbar { display: none; }
    .pill {
      background: rgba(13, 27, 52, 0.8);
      color: #9cb5d9;
      border: 1px solid rgba(0, 242, 254, 0.2);
      border-radius: 14px;
      padding: 6px 12px;
      font-size: 0.74rem;
      white-space: nowrap;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 5px;
      transition: all 0.2s ease;
    }
    .pill:active { background: var(--neon-cyan); color: #040711; font-weight: bold; transform: scale(0.96); }

    .input-row { display: flex; gap: 8px; align-items: center; }
    #user-input {
      flex: 1;
      background: rgba(10, 20, 38, 0.9);
      border: 1px solid rgba(0, 242, 254, 0.3);
      border-radius: 24px;
      color: #fff;
      padding: 12px 18px;
      font-size: 0.94rem;
      outline: none;
      box-shadow: inset 0 0 10px rgba(0,0,0,0.5);
    }
    #user-input:focus { border-color: var(--neon-cyan); box-shadow: 0 0 12px rgba(0, 242, 254, 0.35); }
    
    .btn {
      background: linear-gradient(135deg, var(--neon-cyan), var(--neon-blue));
      border: none;
      border-radius: 22px;
      padding: 12px 18px;
      color: #040711;
      font-weight: 800;
      cursor: pointer;
      font-size: 0.9rem;
      display: flex;
      align-items: center;
      justify-content: center;
      box-shadow: 0 0 15px rgba(0, 242, 254, 0.4);
    }
    .btn:active { transform: scale(0.95); opacity: 0.85; }
    .btn-img {
      background: rgba(14, 28, 54, 0.9);
      color: var(--neon-cyan);
      border: 1px solid var(--neon-cyan);
      padding: 12px 14px;
      box-shadow: none;
    }
    .loading-pulse { color: var(--neon-cyan); font-weight: bold; animation: pulse 1s infinite alternate; font-family: monospace; }

    @keyframes pulse { 0% { opacity: 0.4; } 100% { opacity: 1; } }
    @keyframes floatOrb { 0% { transform: translateY(0) scale(0.96); } 100% { transform: translateY(-3px) scale(1.04); } }
    @keyframes rotateRing { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
  </style>
</head>
<body>
  <header>
    <div class="header-left">
      <div class="status-orb-mini"></div>
      <div class="logo-text">NANO HAIR AI</div>
    </div>
    <div class="cyber-badge">PRO MATRIX 5.2</div>
  </header>

  <div class="nano-companion-card">
    <div class="nano-core-container">
      <div class="nano-ring"></div>
      <div class="nano-orb"></div>
    </div>
    <div class="nano-details">
      <h3>⚡ Neural Salon Companion</h3>
      <p>SYSTEM: ONLINE // 0ms LATENCY</p>
    </div>
  </div>

  <div id="chat-container">
    <div class="msg ai-msg"><strong>[QUANTUM ENGINE INITIALIZED]</strong><br>Formulation protocols, chemical treatments (Botox, Keratin, Cysteine) & 4K holographic salon visualizer ready. Input client hair specifications!</div>
  </div>

  <div id="controls">
    <div class="quick-bar">
      <div class="pill" onclick="sendQuick('Base 5 to Level 8 Caramel Balayage formula')">🧬 Balayage Matrix</div>
      <div class="pill" onclick="sendQuick('100% Grey Coverage formula for 6 level base')">⚡ 100% Grey Fix</div>
      <div class="pill" onclick="sendQuick('Botox vs Nanoplastia molecular difference and step by step guide')">🧪 Chemical Treatment</div>
      <div class="pill" onclick="generateHairPhoto('honey blonde balayage waves professional salon')">👁️ 4K Hologram</div>
    </div>
    <div class="input-row">
      <input type="text" id="user-input" placeholder="Type hair formula, treatment, haircut query..." autocomplete="off">
      <button type="button" class="btn btn-img" id="img-btn" title="Generate Image">📷</button>
      <button type="button" class="btn" id="send-btn">Send ⚡</button>
    </div>
  </div>

  <script>
    const chatBox = document.getElementById('chat-container');
    const inputField = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const imgBtn = document.getElementById('img-btn');

    function appendMsg(text, sender) {
      const div = document.createElement('div');
      div.className = 'msg ' + (sender === 'user' ? 'user-msg' : 'ai-msg');
      div.innerHTML = text;
      chatBox.appendChild(div);
      chatBox.scrollTop = chatBox.scrollHeight;
      return div;
    }

    function sendQuick(txt) {
      inputField.value = txt;
      triggerSubmit(false);
    }

    function generateHairPhoto(prompt) {
      inputField.value = prompt;
      triggerSubmit(true);
    }

    async function triggerSubmit(isImage) {
      const text = inputField.value.trim();
      if (!text) return;

      appendMsg(text, 'user');
      inputField.value = '';

      const loader = appendMsg('<span class="loading-pulse">⚡ NANO PROCESSOR CALCULATING...</span>', 'ai');

      if (isImage) {
        loader.innerHTML = 'Rendering 4K Salon Cybernetic Visual...';
        const cleanPrompt = encodeURIComponent('professional female hair salon photography, beautiful hair model showing ' + text + ', 8k resolution, cinematic lighting, ultra glossy');
        const seed = Math.floor(Math.random() * 999999);
        const imgUrl = 'https://image.pollinations.ai/prompt/' + cleanPrompt + '?width=768&height=1024&seed=' + seed + '&nologo=true';
        loader.innerHTML = '<strong>[4K HOLOGRAM RENDER COMPLETE]</strong><div class="hair-img-box"><img class="hair-img" src="' + imgUrl + '" alt="Salon Hairstyle" loading="lazy"></div>';
        chatBox.scrollTop = chatBox.scrollHeight;
        return;
      }

      try {
        const res = await fetch('/ask-ai', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt: text })
        });
        const data = await res.json();
        loader.innerHTML = data.reply.replace(/\\n/g, '<br>');
      } catch (err) {
        loader.innerHTML = "Connection re-routed. Please tap Send again.";
      }
      chatBox.scrollTop = chatBox.scrollHeight;
    }

    sendBtn.addEventListener('click', () => triggerSubmit(false));
    imgBtn.addEventListener('click', () => triggerSubmit(true));
    inputField.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') triggerSubmit(false);
    });
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/ask-ai", methods=["POST"])
def ask_ai():
    user_prompt = request.json.get("prompt", "")
    if not user_prompt:
        return jsonify({"reply": "Input parameter required."})

    headers = {"User-Agent": "Mozilla/5.0"}
    
    # Cascade Engine 1: OpenAI
    try:
        url = "https://text.pollinations.ai/"
        payload = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "model": "openai",
            "seed": random.randint(1, 9999)
        }
        r = requests.post(url, json=payload, headers=headers, timeout=12)
        if r.status_code == 200 and len(r.text.strip()) > 10:
            return jsonify({"reply": r.text.strip()})
    except Exception:
        pass

    # Cascade Engine 2: DeepSeek
    try:
        payload["model"] = "deepseek"
        r = requests.post(url, json=payload, headers=headers, timeout=12)
        if r.status_code == 200 and len(r.text.strip()) > 10:
            return jsonify({"reply": r.text.strip()})
    except Exception:
        pass

    # Cascade Engine 3: Mistral
    try:
        clean_q = requests.utils.quote(f"System: Master Salon Hair Stylist. English salon terms only. Direct formula. Question: {user_prompt}")
        r = requests.get(f"https://text.pollinations.ai/{clean_q}?model=mistral", headers=headers, timeout=12)
        if r.status_code == 200 and len(r.text.strip()) > 10:
            return jsonify({"reply": r.text.strip()})
    except Exception:
        pass

    return jsonify({"reply": "Processing latency high. Please tap Send once more."})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
