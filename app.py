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
- Always provide structured output:
  * Formula: (e.g. 7.17 Ash Matt + 9.11 Ash)
  * Developer & Ratio: (e.g. 20 Vol | 1:1)
  * Processing Time: (e.g. 30-40 min)
  * Pro Tip: (e.g. Neutralize brassy orange undercoat, use bond protection)
- Tone: High-tech, classy, confident, professional Hinglish/English. Strict salon vocabulary (strands, sections, foils, undercoat, deposit, lift)."""

def ask_gemini(user_msg):
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key:
        return "⚠️ Render Environment me 'GEMINI_API_KEY' set nahi hai. Render Dashboard -> Environment me check karein."

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": f"{SALON_PROMPT}\n\nClient Query: {user_msg}"}]}],
        "generationConfig": {"temperature": 0.55, "maxOutputTokens": 800}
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
            return "AI response empty mila. Kripya dobara try karein."
        elif res.status_code == 400:
            return "⚠️ API Key Invalid: Kripya Render me sahi 'AIzaSy...' wali Gemini key dalein."
        elif res.status_code == 429:
            return "⚠️ Quota limit hit. Kripya 30 seconds wait karein."
        else:
            return f"API Error ({res.status_code}): {res.text[:90]}"
    except Exception as e:
        return f"⚠️ Connection Error: {str(e)}"

PAGE_HTML = """<!DOCTYPE html>
<html lang="en" translate="no" class="notranslate">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <title>HAIR ARTIST AI // Studio Pro</title>
    <link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Syne:wght@700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-base: #02040a;
            --surface: rgba(10, 16, 32, 0.75);
            --surface-hover: rgba(16, 26, 54, 0.9);
            --electric-cyan: #00f2fe;
            --laser-blue: #4facfe;
            --neon-purple: #7928ca;
            --electric-violet: #8b5cf6;
            --border-glass: rgba(0, 242, 254, 0.22);
            --border-glow: 0 0 25px rgba(0, 242, 254, 0.18);
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            -webkit-tap-highlight-color: transparent;
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        body {
            background: #02040a;
            background-image: 
                radial-gradient(at 10% 0%, rgba(121, 40, 202, 0.25) 0px, transparent 50%),
                radial-gradient(at 90% 10%, rgba(0, 242, 254, 0.22) 0px, transparent 50%),
                radial-gradient(at 50% 100%, rgba(79, 172, 254, 0.15) 0px, transparent 60%);
            color: var(--text-primary);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            overflow-x: hidden;
        }

        .app-container {
            width: 100%;
            max-width: 430px;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            position: relative;
            background: rgba(2, 4, 10, 0.88);
            backdrop-filter: blur(20px);
            border-left: 1px solid rgba(255, 255, 255, 0.04);
            border-right: 1px solid rgba(255, 255, 255, 0.04);
            padding-bottom: 110px;
        }

        /* Top Bar */
        .top-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 16px 20px;
            position: sticky;
            top: 0;
            z-index: 50;
            backdrop-filter: blur(24px);
            background: rgba(2, 4, 10, 0.8);
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }

        .logo-wrap {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .cyber-logo-icon {
            width: 32px;
            height: 32px;
            border-radius: 8px;
            background: linear-gradient(135deg, rgba(0, 242, 254, 0.2), rgba(121, 40, 202, 0.3));
            border: 1px solid var(--border-glass);
            display: flex;
            align-items: center;
            justify-content: center;
            color: var(--electric-cyan);
            font-size: 16px;
            box-shadow: 0 0 15px rgba(0, 242, 254, 0.25);
        }

        .brand-text h1 {
            font-family: 'Syne', sans-serif;
            font-size: 16px;
            font-weight: 800;
            letter-spacing: 0.5px;
            background: linear-gradient(120deg, #ffffff 40%, var(--electric-cyan) 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .brand-text p {
            font-size: 10px;
            letter-spacing: 1.5px;
            text-transform: uppercase;
            color: var(--electric-cyan);
            font-weight: 600;
        }

        .pro-pill {
            background: linear-gradient(135deg, rgba(255, 215, 0, 0.12), rgba(255, 165, 0, 0.25));
            border: 1px solid rgba(255, 215, 0, 0.45);
            color: #ffd700;
            font-size: 11px;
            font-weight: 700;
            padding: 5px 12px;
            border-radius: 20px;
            letter-spacing: 0.5px;
            box-shadow: 0 0 15px rgba(255, 215, 0, 0.2);
        }

        .view-panel {
            padding: 18px 20px;
            display: none;
            flex-direction: column;
            gap: 20px;
        }

        .view-panel.active {
            display: flex;
        }

        /* Hero Futuristic Assistant */
        .hero-module {
            position: relative;
            background: linear-gradient(145deg, rgba(14, 23, 48, 0.85) 0%, rgba(6, 10, 24, 0.95) 100%);
            border: 1px solid var(--border-glass);
            border-radius: 26px;
            padding: 24px;
            overflow: hidden;
            box-shadow: var(--border-glow);
        }

        .hero-module::before {
            content: '';
            position: absolute;
            top: -50px;
            right: -40px;
            width: 220px;
            height: 220px;
            background: radial-gradient(circle, rgba(121, 40, 202, 0.4) 0%, transparent 70%);
            border-radius: 50%;
            filter: blur(20px);
            pointer-events: none;
        }

        .hero-meta {
            position: relative;
            z-index: 2;
            max-width: 62%;
        }

        .live-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-size: 10px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            color: var(--electric-cyan);
            margin-bottom: 10px;
            background: rgba(0, 242, 254, 0.1);
            border: 1px solid rgba(0, 242, 254, 0.25);
            padding: 4px 10px;
            border-radius: 20px;
        }

        .live-status-pill span {
            width: 6px;
            height: 6px;
            background: #00f5a0;
            border-radius: 50%;
            box-shadow: 0 0 8px #00f5a0;
        }

        .hero-heading {
            font-family: 'Syne', sans-serif;
            font-size: 21px;
            font-weight: 800;
            line-height: 1.25;
            margin-bottom: 8px;
            color: #ffffff;
        }

        .hero-tagline {
            font-size: 12px;
            color: var(--text-secondary);
            line-height: 1.45;
        }

        .hero-artwork {
            position: absolute;
            right: 12px;
            bottom: -5px;
            width: 135px;
            height: 165px;
            pointer-events: none;
        }

        .hero-artwork img {
            width: 100%;
            height: 100%;
            object-fit: cover;
            border-radius: 20px;
            filter: drop-shadow(0 0 20px rgba(0, 242, 254, 0.35));
            mask-image: linear-gradient(to top, transparent 5%, black 40%);
            -webkit-mask-image: linear-gradient(to top, transparent 5%, black 40%);
        }

        /* Search / Quick Input Bar */
        .search-capsule {
            display: flex;
            align-items: center;
            background: rgba(10, 16, 34, 0.9);
            border: 1px solid var(--border-glass);
            border-radius: 20px;
            padding: 6px 8px 6px 18px;
            gap: 12px;
            box-shadow: inset 0 0 20px rgba(0, 242, 254, 0.04);
        }

        .search-capsule input {
            flex: 1;
            background: transparent;
            border: none;
            outline: none;
            color: #ffffff;
            font-size: 13.5px;
            font-weight: 500;
        }

        .search-capsule input::placeholder {
            color: var(--text-secondary);
            font-size: 13px;
        }

        .search-submit {
            background: linear-gradient(135deg, var(--electric-cyan), var(--laser-blue));
            border: none;
            color: #02040a;
            width: 40px;
            height: 40px;
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 16px;
            cursor: pointer;
            box-shadow: 0 0 20px rgba(0, 242, 254, 0.4);
            transition: transform 0.15s ease;
        }

        .search-submit:active {
            transform: scale(0.92);
        }

        /* 6 Tools Matrix */
        .section-label {
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            color: var(--text-secondary);
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .tools-matrix {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 14px;
        }

        .matrix-card {
            background: var(--surface);
            border: 1px solid var(--border-glass);
            border-radius: 22px;
            padding: 18px 16px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            cursor: pointer;
            position: relative;
            overflow: hidden;
            backdrop-filter: blur(12px);
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
        }

        .matrix-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 1px;
            background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        }

        .matrix-card:active {
            transform: scale(0.96);
            border-color: var(--electric-cyan);
            box-shadow: 0 0 25px rgba(0, 242, 254, 0.25);
        }

        .glyph-badge {
            width: 44px;
            height: 44px;
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            position: relative;
        }

        .matrix-card:nth-child(1) .glyph-badge { background: rgba(0, 242, 254, 0.12); color: var(--electric-cyan); border: 1px solid rgba(0, 242, 254, 0.3); }
        .matrix-card:nth-child(2) .glyph-badge { background: rgba(224, 86, 253, 0.12); color: #e056fd; border: 1px solid rgba(224, 86, 253, 0.3); }
        .matrix-card:nth-child(3) .glyph-badge { background: rgba(79, 172, 254, 0.12); color: #4facfe; border: 1px solid rgba(79, 172, 254, 0.3); }
        .matrix-card:nth-child(4) .glyph-badge { background: rgba(255, 0, 110, 0.12); color: #ff006e; border: 1px solid rgba(255, 0, 110, 0.3); }
        .matrix-card:nth-child(5) .glyph-badge { background: rgba(0, 245, 160, 0.12); color: #00f5a0; border: 1px solid rgba(0, 245, 160, 0.3); }
        .matrix-card:nth-child(6) .glyph-badge { background: rgba(255, 190, 11, 0.12); color: #ffbe0b; border: 1px solid rgba(255, 190, 11, 0.3); }

        .card-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 14.5px;
            font-weight: 700;
            color: #ffffff;
            letter-spacing: 0.2px;
        }

        .card-subtitle {
            font-size: 11px;
            color: var(--text-secondary);
            line-height: 1.35;
        }

        /* Chat View */
        .chat-feed {
            display: flex;
            flex-direction: column;
            gap: 14px;
            flex: 1;
            min-height: 400px;
            max-height: 520px;
            overflow-y: auto;
            padding-right: 2px;
        }

        .feed-msg {
            padding: 14px 18px;
            border-radius: 20px;
            font-size: 13.5px;
            line-height: 1.55;
            max-width: 88%;
            word-break: break-word;
            white-space: pre-wrap;
            animation: fadeIn 0.25s ease forwards;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .feed-msg.user {
            align-self: flex-end;
            background: linear-gradient(135deg, #1d4ed8, #3b82f6);
            color: #ffffff;
            border-bottom-right-radius: 4px;
            box-shadow: 0 4px 18px rgba(37, 99, 235, 0.3);
        }

        .feed-msg.ai {
            align-self: flex-start;
            background: rgba(11, 18, 38, 0.92);
            border: 1px solid var(--border-glass);
            border-bottom-left-radius: 4px;
            color: #e2e8f0;
            box-shadow: 0 8px 30px rgba(0, 0, 0, 0.5);
        }

        .feed-msg.ai strong {
            color: var(--electric-cyan);
        }

        .chat-composer {
            display: flex;
            align-items: center;
            gap: 10px;
            background: rgba(10, 16, 34, 0.95);
            border: 1px solid var(--border-glass);
            border-radius: 20px;
            padding: 8px 10px 8px 16px;
            margin-top: 8px;
        }

        .chat-composer textarea {
            flex: 1;
            background: transparent;
            border: none;
            outline: none;
            color: #fff;
            font-size: 14px;
            resize: none;
            max-height: 80px;
            min-height: 24px;
        }

        .composer-send {
            background: linear-gradient(135deg, var(--electric-cyan), var(--laser-blue));
            border: none;
            color: #02040a;
            padding: 10px 18px;
            border-radius: 14px;
            font-weight: 700;
            font-size: 13px;
            cursor: pointer;
            box-shadow: 0 0 20px rgba(0, 242, 254, 0.35);
        }

        /* Diagnostic Specimen View */
        .diagnostic-card {
            background: var(--surface);
            border: 1px solid var(--border-glass);
            border-radius: 24px;
            padding: 22px;
            display: flex;
            flex-direction: column;
            gap: 16px;
            box-shadow: var(--border-glow);
        }

        .metric-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
            font-size: 13.5px;
        }

        .metric-item span:last-child {
            font-weight: 700;
            color: var(--electric-cyan);
        }

        .calculate-btn {
            background: linear-gradient(135deg, var(--electric-cyan), var(--neon-purple));
            border: none;
            color: #ffffff;
            padding: 14px;
            border-radius: 16px;
            font-weight: 700;
            font-size: 14px;
            cursor: pointer;
            box-shadow: 0 0 25px rgba(0, 242, 254, 0.25);
            margin-top: 6px;
        }

        .result-box {
            display: none;
            background: rgba(14, 23, 48, 0.95);
            border: 1px solid var(--electric-cyan);
            border-radius: 20px;
            padding: 18px;
            box-shadow: 0 0 30px rgba(0, 242, 254, 0.15);
        }

        /* Bottom Floating Nav */
        .floating-nav {
            position: fixed;
            bottom: 0;
            left: 50%;
            transform: translateX(-50%);
            width: 100%;
            max-width: 430px;
            background: rgba(2, 4, 10, 0.92);
            backdrop-filter: blur(25px);
            border-top: 1px solid rgba(255, 255, 255, 0.08);
            display: flex;
            justify-content: space-around;
            align-items: center;
            padding: 10px 14px 18px;
            z-index: 60;
        }

        .nav-link {
            background: transparent;
            border: none;
            color: var(--text-secondary);
            font-size: 11px;
            font-weight: 600;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 4px;
            cursor: pointer;
            transition: color 0.15s ease;
        }

        .nav-link.active {
            color: var(--electric-cyan);
        }

        .nav-link svg {
            width: 22px;
            height: 22px;
            stroke-width: 2;
        }

        .center-matrix-btn {
            background: linear-gradient(135deg, var(--electric-cyan), var(--neon-purple));
            width: 50px;
            height: 50px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            box-shadow: 0 0 25px rgba(0, 242, 254, 0.45);
            margin-top: -18px;
            border: 2px solid rgba(255, 255, 255, 0.2);
            cursor: pointer;
            font-size: 20px;
        }
    </style>
</head>
<body>

<div class="app-container">
    <!-- Top Header -->
    <header class="top-nav">
        <div class="logo-wrap">
            <div class="cyber-logo-icon">⚡</div>
            <div class="brand-text">
                <h1>HAIR ARTIST AI</h1>
                <p>Professional Hair Intelligence</p>
            </div>
        </div>
        <div class="pro-pill">👑 PRO STUDIO</div>
    </header>

    <!-- VIEW 1: HOME DASHBOARD -->
    <div id="view-home" class="view-panel active">
        <!-- Hero Assistant Card -->
        <div class="hero-module">
            <div class="hero-meta">
                <div class="live-status-pill">
                    <span></span> Online // Matrix Core
                </div>
                <h2 class="hero-heading">Your Ultimate Hair Artist AI</h2>
                <p class="hero-tagline">
                    Next-gen hair formulation, bleach lift in
