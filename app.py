import os
import random
from flask import Flask, render_template_string

app = Flask(__name__)

HTML_PAGE = """<!DOCTYPE html>
<html lang="en" translate="no" class="notranslate">
<head>
  <meta charset="UTF-8">
  <meta name="google" content="notranslate">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
  <title>HAIR PRO AI | Salon Studio</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; -webkit-tap-highlight-color: transparent; }
    body { background-color: #0c0e12; color: #f0f2f5; display: flex; flex-direction: column; height: 100vh; height: 100dvh; overflow: hidden; }
    header { background: #141822; border-bottom: 1px solid #283042; padding: 12px 16px; display: flex; align-items: center; justify-content: space-between; }
    .logo { font-size: 1.1rem; font-weight: 800; color: #d4af37; letter-spacing: 0.5px; }
    .badge { font-size: 0.65rem; background: #202636; color: #d4af37; padding: 4px 8px; border-radius: 12px; border: 1px solid #d4af37; text-transform: uppercase; font-weight: bold; }
    #chat-container { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 12px; -webkit-overflow-scrolling: touch; }
    .msg { max-width: 88%; padding: 12px 14px; border-radius: 14px; line-height: 1.45; font-size: 0.92rem; word-break: break-word; white-space: pre-wrap; }
    .user-msg { background: #d4af37; color: #000; align-self: flex-end; font-weight: 600; border-bottom-right-radius: 2px; }
    .ai-msg { background: #161b24; color: #e8eaee; align-self: flex-start; border: 1px solid #262f40; border-bottom-left-radius: 2px; }
    .ai-msg strong { color: #d4af37; }
    .hair-img { width: 100%; max-width: 320px; border-radius: 10px; margin-top: 10px; border: 1px solid #d4af37; display: block; }
    #controls { background: #141822; border-top: 1px solid #283042; padding: 10px 12px; display: flex; flex-direction: column; gap: 8px; }
    .quick-bar { display: flex; gap: 8px; overflow-x: auto; padding-bottom: 4px; scrollbar-width: none; }
    .quick-bar::-webkit-scrollbar { display: none; }
    .pill { background: #1c2230; color: #c5cad6; border: 1px solid #2d364a; border-radius: 16px; padding: 6px 12px; font-size: 0.75rem; white-space: nowrap; cursor: pointer; }
    .pill:active { background: #d4af37; color: #000; }
    .input-row { display: flex; gap: 8px; align-items: center; }
    #user-input { flex: 1; background: #0c0e12; border: 1px solid #2d364a; border-radius: 22px; color: #fff; padding: 12px 16px; font-size: 0.95rem; outline: none; }
    #user-input:focus { border-color: #d4af37; }
    .btn { background: #d4af37; border: none; border-radius: 22px; padding: 12px 18px; color: #000; font-weight: 700; cursor: pointer; font-size: 0.9rem; touch-action: manipulation; }
    .btn:active { opacity: 0.7; transform: scale(0.96); }
    .btn-img { background: #1e2536; color: #d4af37; border: 1px solid #d4af37; padding: 12px 14px; }
    .loading-dots { font-weight: bold; color: #d4af37; }
  </style>
</head>
<body>
  <header>
    <div class="logo">✂️ HAIR PRO AI</div>
    <div class="badge">Master Studio</div>
  </header>

  <div id="chat-container">
    <div class="msg ai-msg"><strong>Hair Pro AI Active.</strong><br>Salon formulation, haircuts, Botox/Keratin aur HD hair styling photography ready. Apna technical sawaal puchiye!</div>
  </div>

  <div id="controls">
    <div class="quick-bar">
      <div class="pill" onclick="sendQuick('Base 5 se level 8 Balayage caramel formula do')">🎨 Balayage</div>
      <div class="pill" onclick="sendQuick('100% Grey Coverage formula for 6 level base')">👵 Grey Coverage</div>
      <div class="pill" onclick="sendQuick('Botox vs Nanoplastia comparison aur procedure')">🧪 Treatments</div>
      <div class="pill" onclick="generateHairPhoto('caramel blonde balayage waves professional salon')">📸 Generate Photo</div>
    </div>
    <div class="input-row">
      <input type="text" id="user-input" placeholder="Formulation ya sawaal likhein..." autocomplete="off">
      <button type="button" class="btn btn-img" id="img-btn" title="Photo Banayein">📷</button>
      <button type="button" class="btn" id="send-btn">Send</button>
    </div>
  </div>

  <script>
    const chatBox = document.getElementById('chat-container');
    const inputField = document.getElementById('user-input');
    const sendBtn = document.getElementById('send-btn');
    const imgBtn = document.getElementById('img-btn');

    const SYS_INSTRUCTION = "You are 'Hair Pro AI', elite master salon educator and technical hair colorist. DIRECT TECHNICAL SALON FORMULAS ONLY. No greetings, no pleasantries like 'Namaste' or 'Bhai'. Always use professional English salon terms: Sections, Strands, Parting, Foils, Pre-lighten, Undercoat, Level, Developer Vol (10/20/30/40), Mixing Ratios. Structure clear step-by-step salon process.";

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

      const loader = appendMsg('<span class="loading-dots">Master Colorist Formulating...</span>', 'ai');

      if (isImage) {
        loader.innerHTML = 'Generating 4K Salon Hairstyle Image...';
        const cleanPrompt = encodeURIComponent('professional female hair salon photography, beautiful hair model showing ' + text + ', 8k resolution, cinematic studio lighting');
        const seed = Math.floor(Math.random() * 999999);
        const imgUrl = 'https://image.pollinations.ai/prompt/' + cleanPrompt + '?width=768&height=1024&seed=' + seed + '&nologo=true';
        loader.innerHTML = '<strong>Result:</strong><br><img class="hair-img" src="' + imgUrl + '" alt="Salon Hairstyle" loading="lazy">';
        chatBox.scrollTop = chatBox.scrollHeight;
        return;
      }

      // Fast-Track Direct AI Stream (Bypasses all Cloudflare & Server blocks)
      const promptParam = encodeURIComponent(SYS_INSTRUCTION + "\\n\\nStylist Question: " + text);

      try {
        const res = await fetch('https://text.pollinations.ai/' + promptParam + '?model=openai');
        if (res.ok) {
          const answer = await res.text();
          if (answer && answer.trim().length > 5) {
            loader.innerHTML = answer.trim().replace(/\\n/g, '<br>');
            chatBox.scrollTop = chatBox.scrollHeight;
            return;
          }
        }
      } catch (e) {}

      // Fallback Model
      try {
        const res2 = await fetch('https://text.pollinations.ai/' + promptParam + '?model=mistral');
        if (res2.ok) {
          const answer2 = await res2.text();
          if (answer2 && answer2.trim().length > 5) {
            loader.innerHTML = answer2.trim().replace(/\\n/g, '<br>');
            chatBox.scrollTop = chatBox.scrollHeight;
            return;
          }
        }
      } catch (e) {}

      loader.innerHTML = "Technical response aane me thodi der lag rahi hai. Ek baar Send dobara dabayein.";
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

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
