import os
import json
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# System Prompt for Hair Artist AI
SALON_SYSTEM_PROMPT = """
You are "HAIR ARTIST AI" - an elite, next-generation Cybernetic Hair Colorist & Salon Educator.
You assist professional hairstylists and colorists worldwide with accurate technical formulations.

TECHNICAL SALON RULES YOU MUST FOLLOW:
1. Use strict salon terminology:
   - Hair Levels: 1 (Black) to 10 (Lightest Platinum Blonde).
   - Undertones/Undercoats: Red (1-4), Red-Orange (5), Orange (6), Yellow-Orange (7), Yellow (8), Pale Yellow (9-10).
   - Developers: 10 Vol (3%), 20 Vol (6%), 30 Vol (9%), 40 Vol (12%).
   - Ratios: 1:1, 1:1.5, or 1:2.
   - Terms: Pre-lighten, developer, undercoat, deposit, lift, toning, foils, weaves, slices, porosity, elasticity.
   - Chemical Services: Botox, Keratin, Nanoplastia, Cysteine, Bond Builders (Plex).
2. For Color Formulas, always provide:
   - Target Shade & Base Level
   - Exact Formula (e.g., 7.17 + 9.11)
   - Mixing Ratio & Developer Volume
   - Processing Time (e.g., 30-40 min)
   - Professional Pro Tip (strand test, neutralizer, bond protection)
3. Language: Clear Hinglish / English suited for modern salon artists. Crisp, robotic, confident, and professional. Never make nonsensical translations (e.g., do not translate strands into 'taang').
"""

def query_gemini(user_message):
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "⚠️ Gemini API Key Render me nahi mili. Kripya Render Dashboard -> Environment me 'GEMINI_API_KEY' set karein."

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
    
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": f"{SALON_SYSTEM_PROMPT}\n\nClient/Stylist Query: {user_message}"}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.65,
            "maxOutputTokens": 850
        }
    }

    try:
        response = requests.post(url, json=payload, headers={"Content-Type": "application/json"}, timeout=25)
        if response.status_code == 200:
            data = response.json()
            candidates = data.get("candidates", [])
            if candidates:
                text = candidates[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                return text.strip()
            return "AI response empty mila. Kripya query dobara bhejein."
        elif response.status_code == 400:
            return f"⚠️ API Key Error (400): Kripya check karein ki key sahi 'AIzaSy...' format me hai ya nahi."
        elif response.status_code == 429:
            return "⚠️ Gemini Free Quota temporarily full hai. 30 seconds baad dobara try karein."
        else:
            return f"Server Error ({response.status_code}): {response.text[:120]}"
    except requests.exceptions.Timeout:
        return "⚠️ Request timeout ho gayi. Connection check karke dobara try karein."
    except Exception as e:
        return f"⚠️ Connection error: {str(e)}"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en" translate="no" class="notranslate">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no, viewport-fit=cover">
    <meta name="google" content="notranslate">
    <title>Hair Artist AI | Pro Intelligence</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-dark: #030712;
            --card-bg: rgba(11, 20, 44, 0.72);
            --card-border: rgba(0, 240, 255, 0.22);
            --neon-cyan: #00f0ff;
            --neon-purple: #b5179e;
            --neon-blue: #3a86ff;
            --text-main: #f1f5f9;
            --text-muted: #94a3b8;
            --glow-cyan: 0 0 20px rgba(0, 240, 255, 0.28);
            --glow-purple: 0 0 25px rgba(181, 23, 158, 0.35);
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            -webkit-tap-highlight-color: transparent;
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        body {
            background: radial-gradient(circle at 50% 0%, #0d1b3e 0%, #030712 60%);
            color: var(--text-main);
            min-height: 100vh;
            display: flex;
            justify-content: center;
            overflow-x: hidden;
        }

        .app-shell {
            width: 100%;
            max-width: 440px;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            position: relative;
            padding-bottom: 85px;
            background: rgba(3, 7, 18, 0.95);
            box-shadow: 0 0 40px rgba(0, 240, 255, 0.08);
        }

        /* Top Header */
        .app-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 16px 20px;
            position: sticky;
            top: 0;
            z-index: 50;
            backdrop-filter: blur(16px);
            background: rgba(3, 7, 18, 0.85);
            border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        }

        .header-left {
            display: flex;
            align-items: center;
            gap: 12px;
        }

        .menu-btn {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            color: var(--text-main);
            width: 38px;
            height: 38px;
            border-radius: 10px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
            gap: 4px;
            cursor: pointer;
        }

        .menu-btn span {
            width: 18px;
            height: 2px;
            background: var(--neon-cyan);
            border-radius: 2px;
        }

        .brand-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 17px;
            font-weight: 700;
            letter-spacing: 0.5px;
            display: flex;
            flex-direction: column;
        }

        .brand-title span:first-child {
            color: #fff;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .brand-title span:last-child {
            font-size: 10px;
            color: var(--neon-cyan);
            font-weight: 500;
            letter-spacing: 1px;
            text-transform: uppercase;
        }

        .pro-badge {
            background: linear-gradient(135deg, rgba(255, 215, 0, 0.15), rgba(255, 170, 0, 0.25));
            border: 1px solid rgba(255, 215, 0, 0.5);
            color: #ffd700;
            font-size: 11px;
            font-weight: 700;
            padding: 5px 10px;
            border-radius: 20px;
            display: flex;
            align-items: center;
            gap: 4px;
        }

        /* Views */
        .view-content {
            padding: 16px 20px;
            flex: 1;
            display: flex;
            flex-direction: column;
            gap: 20px;
        }

        .view-panel {
            display: none;
            flex-direction: column;
            gap: 16px;
        }

        .view-panel.active {
            display: flex;
        }

        /* Hero Card with Cyber Avatar */
        .hero-banner {
            position: relative;
            background: linear-gradient(145deg, rgba(16, 29, 66, 0.8), rgba(7, 12, 30, 0.95));
            border: 1px solid var(--card-border);
            border-radius: 22px;
            padding: 22px;
            overflow: hidden;
            box-shadow: var(--glow-cyan);
        }

        .hero-banner::before {
            content: '';
            position: absolute;
            top: -40%;
            right: -20%;
            width: 220px;
            height: 220px;
            background: radial-gradient(circle, rgba(181, 23, 158, 0.35) 0%, transparent 70%);
            border-radius: 50%;
            pointer-events: none;
        }

        .hero-content {
            position: relative;
            z-index: 2;
            max-width: 65%;
        }

        .hero-subtitle {
            font-size: 11px;
            text-transform: uppercase;
            letter-spacing: 1.5px;
            color: var(--neon-cyan);
            font-weight: 700;
            margin-bottom: 6px;
        }

        .hero-title {
            font-family: 'Space Grotesk', sans-serif;
            font-size: 20px;
            font-weight: 700;
            line-height: 1.25;
            color: #ffffff;
            margin-bottom: 12px;
        }

        .hero-avatar {
            position: absolute;
            right: 8px;
            bottom: 0px;
            width: 125px;
            height: 155px;
            pointer-events: none;
            display: flex;
            align-items: flex-end;
            justify-content: center;
        }

        .hero-avatar svg {
            width: 100%;
            height: 100%;
            filter: drop-shadow(0 0 15px rgba(0, 240, 255, 0.45));
        }

        /* Ask Bar Quick input */
        .quick-ask-box {
            display: flex;
            align-items: center;
            background: rgba(13, 22, 48, 0.9);
            border: 1px solid rgba(0, 240, 255, 0.3);
            border-radius: 16px;
            padding: 6px 8px 6px 16px;
            gap: 10px;
            box-shadow: inset 0 0 15px rgba(0, 240, 255, 0.05);
        }

        .quick-ask-box input {
            flex: 1;
            background: transparent;
            border: none;
            outline: none;
            color: #fff;
            font-size: 14px;
        }

        .quick-ask-box input::placeholder {
            color: var(--text-muted);
            font-size: 13px;
        }

        .ask-submit-btn {
            background: linear-gradient(135deg, var(--neon-cyan), var(--neon-blue));
            border: none;
            color: #030712;
            width: 40px;
            height: 40px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            font-weight: bold;
            box-shadow: var(--glow-cyan);
            transition: transform 0.15s ease;
        }

        .ask-submit-btn:active {
            transform: scale(0.92);
        }

        /* 6 Pro Tools Grid */
        .tools-section-title {
            font-size: 13px;
            font-weight: 700;
            letter-spacing: 1px;
            text-transform: uppercase;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 8px;
            margin-top: 4px;
        }

        .tools-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 12px;
        }

        .tool-card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 18px;
            padding: 16px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            cursor: pointer;
            transition: all 0.2s ease;
            position: relative;
            overflow: hidden;
            backdrop-filter: blur(10px);
        }

        .tool-card:active {
            transform: scale(0.96);
            border-color: var(--neon-cyan);
        }

        .tool-icon {
            width: 42px;
            height: 42px;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
        }

        .tool-card:nth-child(1) .tool-icon { background: rgba(0, 240, 255, 0.15); color: var(--neon-cyan); }
        .tool-card:nth-child(2) .tool-icon { background: rgba(181, 23, 158, 0.15); color: #e056fd; }
        .tool-card:nth-child(3) .tool-icon { background: rgba(58, 134, 255, 0.15); color: #68b0ff; }
        .tool-card:nth-child(4) .tool-icon { background: rgba(255, 0, 110, 0.15); color: #ff3385; }
        .tool-card:nth-child(5) .tool-icon { background: rgba(0, 245, 160, 0.15); color: #00f5a0; }
        .tool-card:nth-child(6) .tool-icon { background: rgba(255, 190, 11, 0.15); color: #ffbe0b; }

        .tool-name {
            font-size: 14px;
            font-weight: 700;
            color: #fff;
        }

        .tool-desc {
            font-size: 11px;
            color: var(--text-muted);
            line-height: 1.3;
        }

        /* Chat View */
        .chat-container {
            display: flex;
            flex-direction: column;
            gap: 14px;
            flex: 1;
            min-height: 380px;
            max-height: 520px;
            overflow-y: auto;
            padding-right: 4px;
        }

        .chat-bubble {
            padding: 14px 16px;
            border-radius: 18px;
            font-size: 14px;
            line-height: 1.5;
            max-width: 92%;
            animation: fadeIn 0.25s ease forwards;
            white-space: pre-wrap;
            word-break: break-word;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(6px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .user-bubble {
            align-self: flex-end;
            background: linear-gradient(135deg, #1e3a8a, #2563eb);
            color: #fff;
            border-bottom-right-radius: 4px;
            border: 1px solid rgba(255, 255, 255, 0.15);
        }

        .ai-bubble {
            align-self: flex-start;
            background: rgba(11, 20, 44, 0.85);
            border: 1px solid var(--card-border);
            color: #e2e8f0;
            border-bottom-left-radius: 4px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.35);
        }

        .ai-bubble strong {
            color: var(--neon-cyan);
        }

        /* Chat Input Bar */
        .chat-input-bar {
            display: flex;
            align-items: center;
            gap: 8px;
            background: rgba(11, 20, 44, 0.95);
            border: 1px solid rgba(0, 240, 255, 0.3);
            border-radius: 18px;
            padding: 8px 10px;
            margin-top: 10px;
        }

        .chat-input-bar textarea {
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

        .send-action-btn {
            background: linear-gradient(135deg, var(--neon-cyan), #0284c7);
            border: none;
            color: #020617;
            padding: 10px 16px;
            border-radius: 12px;
            font-weight: 700;
            font-size: 13px;
            display: flex;
            align-items: center;
            gap: 6px;
            cursor: pointer;
            box-shadow: var(--glow-cyan);
        }

        .send-action-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        /* Hair Analysis Screen Specimen */
        .analysis-card {
            background: var(--card-bg);
            border: 1px solid var(--card-border);
            border-radius: 20px;
            padding: 18px;
            display: flex;
            flex-direction: column;
            gap: 14px;
        }

        .metric-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 8px 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.05);
        }

        .metric-label {
            font-size: 13px;
            color: var(--text-muted);
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .metric-value {
            font-size: 14px;
            font-weight: 700;
            color: var(--neon-cyan);
        }

        /* Formula Card Inside Chat/Studio */
        .formula-card {
            background: rgba(15, 23, 42, 0.95);
            border: 1px solid rgba(0, 240, 255, 0.4);
            border-radius: 16px;
            padding: 14px;
            margin-top: 10px;
            box-shadow: inset 0 0 15px rgba(0, 240, 255, 0.08);
        }

        .formula-title {
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
            color: var(--neon-cyan);
            font-weight: 700;
            margin-bottom: 8px;
            display: flex;
            justify-content: space-between;
        }

        .formula-main {
            font-size: 17px;
            font-weight: 800;
            color: #fff;
            letter-spacing: 0.5px;
            margin-bottom: 6px;
        }

        .save-btn {
            background: transparent;
            border: 1px solid rgba(0, 240, 255, 0.3);
            color: var(--neon-cyan);
            border-radius: 10px;
            padding: 8px 12px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 6px;
            width: 100%;
            margin-top: 10px;
        }

        /* Bottom Nav Bar */
        .bottom-nav {
            position: fixed;
            bottom: 0;
            left: 50%;
            transform: translateX(-50%);
            width: 100%;
            max-width: 440px;
            background: rgba(3, 7, 18, 0.92);
            backdrop-filter: blur(20px);
            border-top: 1px solid rgba(255, 255, 255, 0.08);
            display: flex;
            justify-content: space-around;
            align-items: center;
            padding: 10px 12px 14px 12px;
            z-index: 60;
        }

        .nav-item {
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 4px;
            color: var(--text-muted);
            background: transparent;
            border: none;
            cursor: pointer;
            font-size: 11px;
            font-weight: 600;
            transition: color 0.15s ease;
        }

        .nav-item svg {
            width: 22px;
            height: 22px;
            stroke-width: 2;
        }

        .nav-item.active {
            color: var(--neon-cyan);
        }

        .nav-center-btn {
            background: linear-gradient(135deg, var(--neon-cyan), var(--neon-purple));
            width: 48px;
            height: 48px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
            box-shadow: var(--glow-cyan);
            margin-top: -16px;
            border: 2px solid rgba(255, 255, 255, 0.2);
            cursor: pointer;
        }

        /* Modal / Toast Notification */
        .toast {
            position: fixed;
            top: 75px;
            left: 50%;
            transform: translateX(-50%);
            background: rgba(0, 240, 255, 0.9);
            color: #030712;
            font-weight: 700;
            font-size: 12px;
            padding: 8px 16px;
            border-radius: 20px;
            box-shadow: var(--glow-cyan);
            z-index: 100;
            display: none;
        }
    </style>
</head>
<body>

<div class="app-shell">
    <div id="toast" class="toast">Formula Saved in History!</div>

    <!-- Header -->
    <header class="app-header">
        <div class="header-left">
            <button class="menu-btn" onclick="switchView('tools')">
                <span></span>
                <span></s
