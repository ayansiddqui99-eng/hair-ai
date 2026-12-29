import os
import random
import urllib.parse
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

SYSTEM_PROMPT = """
You are 'Hair Pro AI', an elite master salon educator and technical hair colorist/stylist.
Tone & Rules:
- Direct, highly technical, professional salon formulation.
- Absolutely NO pleasantries, NO greetings (no 'Namaste' or 'Bhai'). Directly start with the formula and technical reasoning.
- Use professional salon vocabulary: Sections, Strands, Parting, Foils, Weaves, Pre-lighten, Undercoat, Level, Developer (10/20/30/40 Vol), Mixing Ratio.
- NEVER use nonsensical literal translations like 'taang' for hair strands.
- When formulating: Clearly specify Target Level, Underlying Pigment/Neutralization, Base Formula, Developer Volume, Ratio, and Processing Time.
"""

HTML_PAGE = """<!DOCTYPE html>
<html lang="en" translate="no" class="notranslate">
<head>
  <meta charset="UTF-8">
  <meta name="google" content="notranslate">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>HAIR PRO AI | Luxury Salon Studio</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }
    body { background-color: #0d0f12; color: #f0f2f5; display: flex; flex-direction: column; height: 100vh; height: 100dvh; overflow: hidden; }
    header { background: #141820; border-bottom: 1px solid #2d3446; padding: 12px 16px; display: flex; align-items: center; justify-content: space-between; }
    .logo { font-size: 1.1rem; font-weight: 800; color: #d4af37; letter-spacing: 0.5px; display: flex; align-items: center; gap: 8px; }
    .badge { font-size: 0.65rem; background: #242c3d; color: #d4af37; padding: 3px 8px; border-radius: 12px; border: 1px solid #d4af37; text-transform: uppercase; font-weight: bold; }
    #chat-container { flex: 1; overflow-y: auto; padding: 16px; display: flex; flex-direction: column; gap: 14px; -webkit-overflow-scrolling: touch; }
    .msg { max-width: 88%; padding: 12px 14px; border-radius: 14px; line-height: 1.45; font-size: 0.92rem; word-break: break-word; white-space: pre-wrap; }
    .user-msg { background: #d4af37; color: #0d0f12; align-self: flex-end; font-weight: 600; border-bottom-right-radius: 2px; }
    .ai-msg { background: #181d26; color: #e6e8ec; align-self: flex-start; border: 1px solid #283042; border-bottom-left-radius: 2px; }
    .ai-msg strong { color: #d4af37; }
    .hair-img { width: 100%; max-width: 320px; border-radius: 10px; margin-top: 10px; border: 1px solid #d4af37; display: block; }
    #controls { background: #141820; border-top: 1px solid #2d3446; padding: 10px 12px; display: flex; flex-direction: column; gap: 8px; }
    .quick-bar { display: flex; gap: 8px; overflow-x: auto; padding-bottom: 4px; scrollbar-width: none; }
    .quick-bar::-webkit-scrollbar { display: none; }
    .pill { background: #1c2230; color: #c5cad6; border: 1px solid #2e384d; border-radius: 16px; padding: 6px 12px; font-size: 0.75rem; white-space: nowrap; cursor: pointer; }
    .input-row { display: flex; gap: 8px; align-items: center; }
    #user-input { flex: 1; background: #0d0f12; border: 1px solid #333d52; border-radius: 22px; color: #fff; padding: 12px 16px; font-size: 0.95rem; outline: none; }
    #user-input:focus { border-color: #d4af37; }
    .btn { background: #d4af37; border: none; border-radius: 22px; padding: 12px 18px; color: #0d0f12; font-weight: 700; cursor: pointer; display: flex; align-items: center; justify-content: center; min-width: 65px; font-size: 0.9rem; }
    .btn-img { background: #1e2638; color: #d4af37; border: 1px solid #d4af37; padding: 12px 14px; min-width: 44px; }
    .loading-dots { display: inline-block; font-weight: bold; color: #d4af37; }
  </style>
</head>
<body>
  <header>
    <div class="logo">✂️ HAIR PRO AI</div>
    <div class="badge">Master Studio</div>
  </header>

  <div id="chat-container">
    <div class="msg ai-msg"><strong>Hair Pro AI Active.</strong><br>Color formulation, chemical treatments (Botox, Keratin, Nanoplastia), haircuts & salon HD imaging ready. Direct technical sawal puchiye!</div>
  </div>

  <div id="controls">
    <div class="quick-bar">
      <div class="pill" onclick="sendQuick('Base 5 se level 8 Balayage caramel formula do')">🎨 Balayage</div>
      <div class="pill" onclick="sendQuick('100% Grey Coverage formula for 6 level base')">👵 Grey Coverage</div>
      <div class="pill" onclick="sendQuick('Botox vs Nanoplastia comparison aur step by step procedure')">🧪 Chemical Treatment</div>
      <div class="pill" onclick="generateHairPhoto('ash blonde balayage waves professional salon')">📸 Generate Photo</div>
    </div>
    <div class="input-row">
      <input type="text" id="user-input" placeholder="Formulation ya sawal likhein..." autocomplete="off">
      <button class="btn btn-img" onclick="askAI(true)" title="Generate Image">📷</button>
      <button class="btn" id="send-btn" onclick="askAI(false)">Send</button>
    </div>
  </div>

  <script>
    const chatBox = document.getElementById('chat-container');
    const inputField = document.getElementById('user-input');

    inputField.addEventListener('keydown', function(e) {
      if (e.key === 'Enter') askAI(false);
    });

    function sendQuick(txt) {
      inputField.value = txt;
      askAI(false);
    }

    function generateHairPhoto(prompt) {
      inputField.value = prompt;
      askAI(true);
    }

    function appendMsg(text, sender) {
      const div = document.createElement('div');
      div.className = 'msg ' + (sender === 'user' ? 'user-msg' : 'ai-msg');
      div.innerHTML = text;
      chatBox.appendChild(div);
      chatBox.scrollTop = chatBox.scrollHeight;
      return div;
    }

    async function askAI(isImageRequest) {
      const text = inputField.value.trim();
      if (!text) return;

      appendMsg(text, 'user');
      inputField.value = '';

      const loader = appendMsg('<span class="loading-dots">Master Colorist Thinking...</span>', 'ai');

      try {
        if (isImageRequest) {
          loader.innerHTML = 'Generating 4K Salon Hairstyle Image...';
          const res = await fetch('/generate-image', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt: text })
          });
          const data = await res.json();
          if (data.url) {
            loader.innerHTML = `<strong>Result:</strong><br><img class="hair-img" src="${data.url}" alt="Salon Style" loading="lazy">`;
          } else {
            loader.innerHTML = "Image generation me dikkat aayi. Phir se try karein.";
          }
        } else {
          const res = await fetch('/ask-formulation', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ prompt: text })
          });
          const data = await res.json();
          loader.innerHTML = data.reply ? data.reply.replace(/\\n/g, '<br>') : "Technical response receive nahi hua.";
        }
      } catch (err) {
        loader.innerHTML = "Connection error. Ek baar fir send karein.";
      }
      chatBox.scrollTop = chatBox.scrollHeight;
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/ask-formulation", methods=["POST"])
def ask_formulation():
    user_prompt = request.json.get("prompt", "")
    if not user_prompt:
        return jsonify({"reply": "Kuch sawal type karein."})

    # Primary Request (OpenAI model via POST)
    try:
        payload = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "model": "openai",
            "seed": random.randint(10, 99999)
        }
        res = requests.post("https://text.pollinations.ai/", json=payload, headers={"Content-Type": "application/json"}, timeout=30)
        if res.status_code == 200 and res.text.strip():
            return jsonify({"reply": res.text.strip()})
    except Exception:
        pass

    # Fallback 1: Mistral Model via POST
    try:
        payload["model"] = "mistral"
        res = requests.post("https://text.pollinations.ai/", json=payload, headers={"Content-Type": "application/json"}, timeout=25)
        if res.status_code == 200 and res.text.strip():
            return jsonify({"reply": res.text.strip()})
    except Exception:
        pass

    # Fallback 2: URL Encoded Direct Stream
    try:
        safe_q = urllib.parse.quote(f"System: {SYSTEM_PROMPT}\nUser: {user_prompt}")
        res = requests.get(f"https://text.pollinations.ai/{safe_q}", timeout=25)
        if res.status_code == 200 and res.text.strip():
            return jsonify({"reply": res.text.strip()})
    except Exception:
        pass

    return jsonify({"reply": "Server busy hai, 5 second baad dobara Send karein."})

@app.route("/generate-image", methods=["POST"])
def gen_image():
    user_prompt = request.json.get("prompt", "caramel balayage hair")
    clean_prompt = f"professional female hair salon photography, beautiful hair model showing {user_prompt}, perfect glossy hair color, cinematic lighting, 8k resolution portrait"
    safe_query = urllib.parse.quote(clean_prompt)
    seed = random.randint(1, 999999)
    img_url = f"https://image.pollinations.ai/prompt/{safe_query}?width=768&height=1024&seed={seed}&nologo=true"
    return jsonify({"url": img_url})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
