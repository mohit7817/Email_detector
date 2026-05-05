# ==============================
# 📦 Required Imports
# ==============================

from imapclient import IMAPClient
import email
import ssl
import time
import sys
import re

# ==============================
# 🔐 ENTER YOUR DETAILS
# ==============================

EMAIL = "ghaziabadpublicschool.ghz@gmail.com"
PASSWORD = "abatmiciuxkctrxg"
IMAP_SERVER = "imap.gmail.com"

# ==============================
# 🚨 Suspicious Keyword List
# ==============================

SUSPICIOUS_KEYWORDS = [
    "urgent", "lottery", "winner",
    "verify", "bank", "account suspended",
    "click here", "free money",
    "password reset", "limited offer",
    "claim now", "crypto", "investment"
]

SUSPICIOUS_DOMAINS = [
    ".xyz", ".top", ".ru", ".tk"
]

# ==============================
# 🔎 Suspicious Detection Logic
# ==============================

def is_suspicious(subject, sender, body):

    text = f"{subject} {sender} {body}".lower()
    score = 0

    # 1️⃣ Keyword Check
    for word in SUSPICIOUS_KEYWORDS:
        if word in text:
            score += 1

    # 2️⃣ Link Detection
    links = re.findall(r'https?://\S+', text)
    if len(links) >= 2:
        score += 1

    # 3️⃣ Suspicious Domain Check
    for domain in SUSPICIOUS_DOMAINS:
        if domain in text:
            score += 1

    # 4️⃣ ALL CAPS Subject Check
    if subject and subject.isupper():
        score += 1

    return score >= 2


# ==============================
# 📧 Extract Email Body
# ==============================

def extract_body(msg):

    body = ""

    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                try:
                    body = part.get_payload(decode=True).decode(errors="ignore")
                except:
                    pass
    else:
        try:
            body = msg.get_payload(decode=True).decode(errors="ignore")
        except:
            pass

    return body


# ==============================
# 📩 Check Unseen Emails
# ==============================

def check_unseen(server):

    messages = server.search(["UNSEEN"])

    for uid in messages:
        response = server.fetch(uid, ["RFC822"])
        raw_message = response[uid][b"RFC822"]

        msg = email.message_from_bytes(raw_message)

        subject = msg.get("subject", "")
        sender = msg.get("from", "")
        body = extract_body(msg)

        print("\n📩 New Email Detected")
        print("From:", sender)
        print("Subject:", subject)

        if is_suspicious(subject, sender, body):
            print("🚨 Suspicious Email Detected!")
        else:
            print("✅ Safe Email")


# ==============================
# 🔄 Live Monitoring (Stable Hybrid)
# ==============================

def start_monitoring():

    context = ssl.create_default_context()

    try:
        with IMAPClient(IMAP_SERVER, ssl=True, ssl_context=context) as server:

            server.login(EMAIL, PASSWORD)
            server.select_folder("INBOX")

            print("🚀 Live Email Monitoring Started (Press CTRL+C to stop)")

            while True:
                try:
                    # Short IDLE
                    server.idle()
                    server.idle_check(timeout=15)
                    server.idle_done()

                    # Always check unseen after idle
                    check_unseen(server)

                except KeyboardInterrupt:
                    print("\n🛑 Monitoring Stopped.")
                    server.logout()
                    sys.exit()

    except Exception as e:
        print("❌ Error:", e)


# ==============================
# ▶️ Run
# ==============================

if __name__ == "__main__":
    start_monitoring()