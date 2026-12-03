# Grok Mod Bot

**Made by Lochlan Nulk**

A website you can open on Chromebook, iPhone, or any phone/computer.

You fill in:
- Recipient email
- Mod description
- Version
- Type (Fabric / Forge / NeoForge)
- The `.jar` file

It emails the mod with the message:

> Thank you for choosing Grok Mod Bot made by Lochlan Nulk

---

## Deploy on Render (recommended)

1. Go to [https://render.com](https://render.com) and sign up (free)
2. Click **New +** → **Web Service**
3. Connect this GitHub repository
4. Settings:
   - **Runtime**: Python
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app --bind 0.0.0.0:$PORT`
5. Add these **Environment Variables**:
   ```
   SMTP_HOST = smtp.gmail.com
   SMTP_PORT = 587
   SMTP_USER = your-email@gmail.com
   SMTP_PASS = your-gmail-app-password
   FROM_EMAIL = your-email@gmail.com
   SECRET_KEY = any-random-long-string
   ```
6. Click **Create Web Service**

After a minute you’ll get a real link like:

`https://grok-mod-bot.onrender.com`

Open that on your Chromebook or iPhone — it’s a real website.

---

## Run it locally (for testing)

```bash
pip install -r requirements.txt
python app.py
```

Then open `http://localhost:5000`

---

## Important notes

- You need a **Gmail App Password** (not your normal password).  
  Google Account → Security → 2-Step Verification → App passwords.
- The website needs those email settings in the Environment Variables on Render.
- Free Render sites sleep after 15 minutes of no use — the first load can take ~30 seconds.
