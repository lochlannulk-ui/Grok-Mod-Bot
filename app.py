#!/usr/bin/env python3
"""
Grok Mod Bot – Mod Sender (Web Version)
Works on Chromebook, iPhone, and any device with a browser.
"""

import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path

from flask import Flask, flash, redirect, render_template_string, request, url_for
from werkzeug.utils import secure_filename

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "grok-mod-bot-secret-change-me")

# Temporary folder for uploaded jars
UPLOAD_FOLDER = Path(__file__).parent / "uploads"
UPLOAD_FOLDER.mkdir(exist_ok=True)
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024  # 50 MB max

THANK_YOU_MESSAGE = "Thank you for choosing Grok Mod Bot made by Lochlan Nulk"
MOD_TYPES = ["Fabric", "Forge", "NeoForge"]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>Grok Mod Bot</title>
    <style>
        :root {
            --bg: #0f0f13;
            --card: #1a1a24;
            --accent: #7c9cff;
            --text: #e4e4ef;
            --muted: #9a9ab0;
            --border: #2a2a3a;
            --success: #4ade80;
            --error: #f87171;
        }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background: var(--bg);
            color: var(--text);
            min-height: 100vh;
            padding: 20px;
            line-height: 1.5;
        }
        .container {
            max-width: 480px;
            margin: 0 auto;
        }
        header {
            text-align: center;
            margin-bottom: 28px;
            padding-top: 10px;
        }
        header h1 {
            font-size: 1.8rem;
            font-weight: 700;
            color: var(--accent);
            letter-spacing: -0.5px;
        }
        header p {
            color: var(--muted);
            font-size: 0.95rem;
            margin-top: 4px;
        }
        .card {
            background: var(--card);
            border-radius: 16px;
            padding: 24px;
            border: 1px solid var(--border);
            box-shadow: 0 8px 30px rgba(0,0,0,0.3);
        }
        label {
            display: block;
            font-size: 0.85rem;
            font-weight: 600;
            color: var(--muted);
            margin-bottom: 6px;
            margin-top: 16px;
        }
        label:first-of-type { margin-top: 0; }
        input[type="email"],
        input[type="text"],
        select,
        textarea {
            width: 100%;
            padding: 14px 16px;
            border-radius: 10px;
            border: 1px solid var(--border);
            background: #12121a;
            color: var(--text);
            font-size: 16px; /* prevents zoom on iOS */
            outline: none;
            transition: border-color 0.2s;
        }
        input:focus, select:focus, textarea:focus {
            border-color: var(--accent);
        }
        textarea {
            min-height: 90px;
            resize: vertical;
        }
        .file-row {
            display: flex;
            gap: 10px;
            align-items: center;
        }
        .file-name {
            flex: 1;
            font-size: 0.9rem;
            color: var(--muted);
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
        }
        input[type="file"] {
            display: none;
        }
        .browse-btn {
            background: #2a2a3a;
            color: var(--text);
            border: none;
            padding: 12px 16px;
            border-radius: 10px;
            font-size: 0.9rem;
            font-weight: 600;
            cursor: pointer;
            white-space: nowrap;
        }
        .send-btn {
            width: 100%;
            margin-top: 28px;
            padding: 16px;
            background: var(--accent);
            color: #0f0f13;
            border: none;
            border-radius: 12px;
            font-size: 1.05rem;
            font-weight: 700;
            cursor: pointer;
            transition: opacity 0.2s;
        }
        .send-btn:active { opacity: 0.85; }
        .flash {
            padding: 14px 16px;
            border-radius: 10px;
            margin-bottom: 20px;
            font-size: 0.95rem;
            font-weight: 500;
        }
        .flash.success {
            background: rgba(74, 222, 128, 0.15);
            color: var(--success);
            border: 1px solid rgba(74, 222, 128, 0.3);
        }
        .flash.error {
            background: rgba(248, 113, 113, 0.15);
            color: var(--error);
            border: 1px solid rgba(248, 113, 113, 0.3);
        }
        footer {
            text-align: center;
            margin-top: 30px;
            color: var(--muted);
            font-size: 0.8rem;
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>Grok Mod Bot</h1>
            <p>Made by Lochlan Nulk</p>
        </header>

        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="flash {{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}

        <div class="card">
            <form method="POST" enctype="multipart/form-data" id="modForm">
                <label for="email">Recipient Email</label>
                <input type="email" id="email" name="email" required
                       placeholder="person@example.com" value="{{ email or '' }}">

                <label for="description">Mod Description</label>
                <textarea id="description" name="description" required
                          placeholder="What does this mod do?">{{ description or '' }}</textarea>

                <label for="version">Version</label>
                <input type="text" id="version" name="version" required
                       placeholder="1.0.0" value="{{ version or '1.0.0' }}">

                <label for="mod_type">Mod Type</label>
                <select id="mod_type" name="mod_type" required>
                    {% for t in mod_types %}
                        <option value="{{ t }}" {% if t == mod_type %}selected{% endif %}>{{ t }}</option>
                    {% endfor %}
                </select>

                <label>Mod .jar File</label>
                <div class="file-row">
                    <span class="file-name" id="fileName">No file chosen</span>
                    <button type="button" class="browse-btn" onclick="document.getElementById('jar').click()">Browse</button>
                </div>
                <input type="file" id="jar" name="jar" accept=".jar" required
                       onchange="document.getElementById('fileName').textContent = this.files[0]?.name || 'No file chosen'">

                <button type="submit" class="send-btn">Send Mod</button>
            </form>
        </div>

        <footer>
            Grok Mod Bot • Works on Chromebook &amp; iPhone
        </footer>
    </div>
</body>
</html>
"""


def send_email(to_email: str, jar_path: Path, description: str, version: str, mod_type: str) -> None:
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    from_email = os.getenv("FROM_EMAIL", smtp_user)

    if not all([smtp_user, smtp_pass, from_email]):
        raise ValueError(
            "Missing SMTP credentials. Set SMTP_USER and SMTP_PASS in the .env file."
        )

    msg = MIMEMultipart()
    msg["From"] = from_email
    msg["To"] = to_email
    msg["Subject"] = f"Grok Mod Bot Delivery – {mod_type} v{version}"

    body = f"""{THANK_YOU_MESSAGE}

────────────────────────────────────
Mod Details
────────────────────────────────────
Type:        {mod_type}
Version:     {version}
Description: {description}
────────────────────────────────────

Your mod is attached to this email.

— Grok Mod Bot
Made by Lochlan Nulk
"""
    msg.attach(MIMEText(body, "plain"))

    with open(jar_path, "rb") as f:
        attachment = MIMEApplication(f.read(), Name=jar_path.name)
    attachment["Content-Disposition"] = f'attachment; filename="{jar_path.name}"'
    msg.attach(attachment)

    with smtplib.SMTP(smtp_host, smtp_port) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        description = request.form.get("description", "").strip()
        version = request.form.get("version", "").strip()
        mod_type = request.form.get("mod_type", "Fabric")
        jar_file = request.files.get("jar")

        # Basic validation
        if not email or "@" not in email:
            flash("Please enter a valid email address.", "error")
            return redirect(url_for("index"))
        if not description:
            flash("Please enter a mod description.", "error")
            return redirect(url_for("index"))
        if not version:
            flash("Please enter a version.", "error")
            return redirect(url_for("index"))
        if not jar_file or jar_file.filename == "":
            flash("Please select a .jar file.", "error")
            return redirect(url_for("index"))

        # Save uploaded file temporarily
        filename = secure_filename(jar_file.filename)
        if not filename.lower().endswith(".jar"):
            flash("Only .jar files are allowed.", "error")
            return redirect(url_for("index"))

        save_path = UPLOAD_FOLDER / filename
        jar_file.save(save_path)

        try:
            send_email(
                to_email=email,
                jar_path=save_path,
                description=description,
                version=version,
                mod_type=mod_type,
            )
            flash(f"✅ Mod sent successfully to {email}!", "success")
        except Exception as e:
            flash(f"❌ Failed to send: {str(e)}", "error")
        finally:
            # Clean up the temporary file
            if save_path.exists():
                save_path.unlink()

        return redirect(url_for("index"))

    return render_template_string(
        HTML_TEMPLATE,
        mod_types=MOD_TYPES,
        email="",
        description="",
        version="1.0.0",
        mod_type="Fabric",
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    print(f"\n🚀 Grok Mod Bot is running!")
    print(f"   Open this on your Chromebook or iPhone:\n")
    print(f"   →  http://localhost:{port}")
    print(f"   →  or use your computer's local IP if on another device\n")
    app.run(host="0.0.0.0", port=port, debug=False)
