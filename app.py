import os
import requests
import urllib.parse
import re
import random
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    return response

SYSTEM_PROMPT = """You are 'Hair Pro AI' - Elite Master Hair Colorist & Salon Educator (like an instructor at L'Oreal Academy / Toni&Guy).

CRITICAL SALON LANGUAGE RULES:
1. NEVER USE NONSENSICAL TRANSLATIONS:
   - NEVER use words like 'taang' or 'paanv'! 
   - ALWAYS use real professional salon terms: 'Sections', 'Strands', 'Parting', 'Foils', 'Slices', 'Weaves', 'Global Color', 'Pre-lighten'.
2. GREETINGS: If user says 'hl', 'hi', 'kya bol rha hai', reply calmly and politely in 1 line: "Haanji! Boliye, client ke liye exact kya formula ya haircut guidance chahiye?"
3. BALAYAGE & HIGHLIGHT FORMULAS:
   - Always provide step 1: Pre-lightening (Bleach/Blondor + 20/30 Vol developer).
   - Step 2: Toning formula (e.g., Level 7/8 warm tones like .31, .32, .73 + 10 Vol developer).
4. TONE: Professional, mature, practical, and highly experienced salon educator."""

HTML_CODE = """
<!DOCTYPE html>
<html lang="en" translate="no" class="notranslate">
<head>
    <meta charset="UTF-8">
    <meta name="google" content="notranslate">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Hair Pro AI</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
        body { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: #080a0f; color: #f1f5f9; font-family: -apple-system, BlinkMacSystemFont, sans-serif; display: flex; flex-direction: column; overflow: hidden; }
        
        header { padding: 12px 16px; background: #11141f; border-bottom: 2px solid #e5a93c; display: flex; align-items: center; justify-content: space-between; flex-shrink: 0; }
        .logo { display: flex; align-items: center; gap: 8px; }
        .logo h1 { font-size: 16px; color: #e5a93c; font-weight: bold; }
        .badge { background: #1e2436; color: #4ade80; border: 1px solid #334155; padding: 4px 8px; border-radius: 12px; font-size: 11px; font-weight: bold; }

        #chatbox { flex: 1; padding: 14px; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; }
        .msg { max-width: 85%; padding: 12px 14px; border-radius: 16px; font-size: 14px; line-height: 1.5; word-break: break-word; }
        .user { align-self: flex-end; background: #e5a93c; color: #000; font-weight: 600; border-bottom-right-radius: 2px; }
        .bot { align-self: flex-start; background: #181d2a; border: 1px solid #273046; color: #f1f5f9; border-bottom-left-radius: 2px; }
        .bot-img { width: 100%; border-radius: 12px; margin-top: 8px; display: block; border: 1px solid #334155; background: #000; }

        .pills { display: flex; gap: 8px; padding: 8px 14px; overflow-x: auto; white-space: nowrap; flex-shrink: 0; background: #0e1118; border-top: 1px solid #1e2436; }
        .pills::-webkit-scrollbar { display: none; }
        .pill { background: #181d2a; border: 1px solid #2b354f; color: #cbd5e1; padding: 7px 12px; border-radius: 20px; font-size: 12px; cursor: pointer; }

        .footer { padding: 10px 14px 14px; background: #11141f; display: flex; align-items: center; gap: 8px; border-top: 1px solid #1e2436; flex-shrink: 0; }
        .input-box { flex: 1; background: #181d2a; border: 1px solid #334155; border-radius: 25px; padding: 0 12px; display: flex; align-items: center; }
        input { flex: 1; background: transparent; border: none; color: #fff; font-size: 15px; padding: 11px 4px; outline: none; }
        .cam-btn { background: none; border: none; font-size: 20px; padding: 6px; cursor: pointer; }
        .send-btn { background: #e5a93c; color: #000; border: none; width: 42px; height: 42px; border-radius: 50%; font-size: 18px; font-weight: bold; display: flex; align-items: center; justify-content: center; cursor: pointer; flex-shrink: 0; }
    </style>
</head>
<body class="notranslate">
    <header>
        <div class="logo">
            <span>✂️</span>
            <h1>Hair Pro AI Studio</h1>
        </div>
        <div class="badge">ONLINE 24/7</div>
    </header>

    <div id="chatbox">
        <div class="msg bot">Namaste! Master Hair Stylist AI active hai. Color formula, Balayage, Botox ya haircut — apna specific sawal puchiye!</div>
    </div>

    <div class="pills">
        <button class="pill" onclick="quickSend('Caramel Balayage ka step by step formula aur developer volume?')">✨ Caramel Balayage</button>
        <button class="pill" onclick="quickSend('photo: Caramel Balayage hair color on female model')">📸 Balayage Photo</button>
        <button class="pill" onclick="quickSend('Level 4 se Level 8 Ash Blonde formula?')">⚡ 4 to 8 Blonde</button>
        <button class="pill" onclick="quickSend('Botox treatment complete steps and iron temp?')">💆 Hair Botox</button>
    </div>

    <div class="footer">
        <div class="input-box">
            <input type="text" id="userInput" placeholder="Sawal likhein ya 'photo: ...'" autocomplete="off" onkeydown="if(event.key==='Enter') sendMsg()">
            <button class="cam-btn" type="button" onclick="setPhotoPrompt()">📸</button>
        </div>
        <button class="send-btn" type="button" id="sendBtn" onclick="sendMsg()">➤</button>
    </div>

    <script>
        function setPhotoPrompt() {
            const inp = document.getElementById('userInput');
            inp.value = "photo: ";
            inp.focus();
        }

        function quickSend(txt) {
            document.getElementById('userInput').value = txt;
            sendMsg();
        }

        async function sendMsg() {
            const inp = document.getElementById('userInput');
            const btn = document.getElementById('sendBtn');
            const text = inp.value.trim();
            if (!text) return;

            const chatbox = document.getElementById('chatbox');
            chatbox.innerHTML += `<div class="msg user">${text}</div>`;
            inp.value = '';
            btn.disabled = true;
            chatbox.scrollTop = chatbox.scrollHeight;

            const botMsg = document.createElement('div');
            botMsg.className = 'msg bot';
            botMsg.innerHTML = '<i>Soch raha hoon... ⏳</i>';
            chatbox.appendChild(botMsg);
            chatbox.scrollTop = chatbox.scrollHeight;

            try {
                const res = await fetch('/ask', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({prompt: text})
                });
                const data = await res.json();

                if (data.type === 'image') {
                    botMsg.innerHTML = `<div>${data.reply}</div><img class="bot-img" src="${data.image_url}" alt="Hairstyle photoshoot" loading="lazy">`;
                } else {
                    botMsg.innerHTML = data.reply.replace(/\\*\\*(.*?)\\*\\*/g, '<b>$1</b>').replace(/\\n/g, '<br>');
                }
            } catch (err) {
                botMsg.innerText = 'Network issue. Kripya dubara send karein.';
            }

            btn.disabled = false;
            chatbox.scrollTop = chatbox.scrollHeight;
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_CODE)

@app.route('/ask', methods=['POST'])
def ask():
    user_prompt = request.json.get('prompt', '').strip()
    if not user_prompt:
        return jsonify({"type": "text", "reply": "Kripya apna sawal likhiye."})

    lower_p = user_prompt.lower()

    if lower_p in ["hl", "hi", "hello", "hey", "kya bol rha hai", "kya bol rha hai bhai tu"]:
        return jsonify({
            "type": "text", 
            "reply": "Haanji bhai! Main ekdum ready hoon. Client ke baal ke liye kya exact formula ya treatment chahiye, puchiye!"
        })

    if any(k in lower_p for k in ["photo", "image", "tasveer", "pic", "create"]):
        clean = re.sub(r'(image create karo|photo banao|image banao|photo of|image of|photo:|tasveer|picture of|create karo|bana do|dikhao|banao)', '', user_prompt, flags=re.I).strip()
        if not clean:
            clean = "caramel balayage"

        seed = random.randint(100, 999999)
        safe_hair_prompt = f"portrait of a beautiful female model showing gorgeous {clean} hairstyle, professional salon hair coloring photoshoot, focus on hair texture and curls, studio hair lighting, award winning hairdressing, 8k resolution"
        encoded = urllib.parse.quote(safe_hair_prompt)
        img_url = f"https://image.pollinations.ai/prompt/{encoded}?seed={seed}&width=768&height=1024&nologo=true"
        
        return jsonify({
            "type": "image",
            "reply": f"Aapke liye hairstyle reference taiyar hai: <b>{clean.title()}</b>",
            "image_url": img_url
        })

    try:
        url = "https://text.pollinations.ai/"
        payload = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}
            ],
            "model": "openai"
        }
        r = requests.post(url, json=payload, headers={"User-Agent": "Mozilla/5.0"}, timeout=20)
        if r.status_code == 200 and r.text.strip():
            return jsonify({"type": "text", "reply": r.text.strip()})
    except Exception:
        pass

    return jsonify({"type": "text", "reply": "Server thoda busy tha, ek baar dubara Send button dabayein!"})

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)
