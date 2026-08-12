#!/usr/bin/env python3
# Created by MH-Ghanabri
"""
Outreach Studio — local backend server
---------------------------------------
Run this next to outreach_studio.html:

    python server.py

It does two things:

1. Sends/drafts emails through Gmail SMTP/IMAP using an App Password
   (no Google Cloud project or OAuth needed) — same as before.

2. Stores your professors list + profile on THIS computer's disk
   (outreach_data.json) and serves it over a small JSON API, AND serves
   outreach_studio.html itself. That means: open this same address from
   ANY device on your network (phone, another laptop, etc.) and you will
   see the exact same data — because everyone is talking to this one
   server instead of each browser's own local storage.

No pip install needed — everything here is Python's standard library.

USAGE
-----
1. python server.py
2. On THIS computer, open:      http://127.0.0.1:8787/
3. On OTHER devices on the same Wi-Fi/LAN, open the address printed
   in the terminal when the server starts, e.g. http://192.168.1.23:8787/
   (NOT 127.0.0.1 — that only means "this computer").
4. In the app's "ارسال با Gmail" section, set the server address to
   match whichever of the two you used to open the page.
"""

import base64
import json
import mimetypes
import os
import smtplib
import socket
import ssl
import sys
import threading
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formatdate
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

HOST = "0.0.0.0"          # listen on all network interfaces so other devices can reach it
PORT = 8787

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "outreach_data.json")
HTML_CANDIDATES = ["outreach_studio.html", "index.html"]

data_lock = threading.Lock()


# ---------------------------------------------------------------------------
# Shared data storage (professors + profile) — this is what makes the data
# the same across every device that opens this server's address.
# ---------------------------------------------------------------------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {"professors": [], "profile": ""}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if not isinstance(data, dict):
                return {"professors": [], "profile": ""}
            data.setdefault("professors", [])
            data.setdefault("profile", "")
            return data
    except Exception:
        return {"professors": [], "profile": ""}


def save_data(data):
    tmp_path = DATA_FILE + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp_path, DATA_FILE)


# ---------------------------------------------------------------------------
# Email sending (SMTP) and drafts (IMAP APPEND to the Drafts folder)
# ---------------------------------------------------------------------------
def build_message(user, to_addr, subject, body, attachments):
    msg = MIMEMultipart()
    msg["From"] = user
    msg["To"] = to_addr
    msg["Subject"] = subject or "(no subject)"
    msg["Date"] = formatdate(localtime=True)
    msg.attach(MIMEText(body or "", "plain", "utf-8"))

    for att in attachments or []:
        name = att.get("name") or "attachment"
        b64data = att.get("data") or ""
        try:
            raw = base64.b64decode(b64data)
        except Exception:
            continue
        ctype, _ = mimetypes.guess_type(name)
        maintype, subtype = (ctype.split("/", 1) if ctype else ("application", "octet-stream"))
        part = MIMEApplication(raw, _subtype=subtype)
        part.add_header("Content-Disposition", "attachment", filename=name)
        msg.attach(part)

    return msg


def send_email(user, app_password, to_addr, subject, body, attachments):
    if not to_addr:
        raise ValueError("گیرنده (to) خالی است.")
    msg = build_message(user, to_addr, subject, body, attachments)
    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context, timeout=30) as server:
        server.login(user, app_password)
        server.sendmail(user, [to_addr], msg.as_string())


def save_draft(user, app_password, to_addr, subject, body, attachments):
    import imaplib

    msg = build_message(user, to_addr, subject, body, attachments)
    with imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=30) as imap:
        imap.login(user, app_password)
        # Gmail's Drafts folder is usually "[Gmail]/Drafts", but can be localized.
        folder = '"[Gmail]/Drafts"'
        typ, _ = imap.select(folder)
        if typ != "OK":
            # Fall back: find any folder with "Draft" in its name
            typ, folders = imap.list()
            folder = None
            if typ == "OK":
                for line in folders:
                    line = line.decode(errors="ignore")
                    if "draft" in line.lower():
                        folder = '"' + line.split('"')[-2] + '"' if '"' in line else line.split()[-1]
                        break
            if not folder:
                raise RuntimeError("پوشهٔ Drafts در جیمیل پیدا نشد.")
            imap.select(folder)
        imap.append(folder, "", None, msg.as_bytes())


# ---------------------------------------------------------------------------
# HTTP handler
# ---------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    server_version = "OutreachStudio/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", 0) or 0)
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/api/data":
            with data_lock:
                data = load_data()
            self._send_json(200, data)
            return

        if path == "/api/ping":
            self._send_json(200, {"ok": True})
            return

        # Serve the app itself (and any other static file next to server.py)
        if path == "/":
            path = "/" + next(
                (f for f in HTML_CANDIDATES if os.path.exists(os.path.join(BASE_DIR, f))),
                HTML_CANDIDATES[0],
            )

        local_path = os.path.normpath(os.path.join(BASE_DIR, path.lstrip("/")))
        if not local_path.startswith(BASE_DIR) or not os.path.isfile(local_path):
            self._send_json(404, {"error": "not found"})
            return

        ctype, _ = mimetypes.guess_type(local_path)
        with open(local_path, "rb") as f:
            body = f.read()
        self.send_response(200)
        self._send_cors_headers()
        self.send_header("Content-Type", ctype or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            body = self._read_json_body()
        except Exception as e:
            self._send_json(400, {"error": f"بدنهٔ درخواست نامعتبر است: {e}"})
            return

        if path == "/api/data":
            professors = body.get("professors")
            profile = body.get("profile")
            with data_lock:
                data = load_data()
                if isinstance(professors, list):
                    data["professors"] = professors
                if isinstance(profile, str):
                    data["profile"] = profile
                save_data(data)
            self._send_json(200, {"ok": True})
            return

        if path in ("/api/send", "/api/draft"):
            user = body.get("user", "")
            app_password = (body.get("pass", "") or "").replace(" ", "")
            to_addr = body.get("to", "")
            subject = body.get("subject", "")
            email_body = body.get("body", "")
            attachments = body.get("attachments", [])
            is_draft = path == "/api/draft" or body.get("is_draft", False)

            if not user or not app_password:
                self._send_json(400, {"error": "ایمیل جیمیل یا App Password وارد نشده است."})
                return

            try:
                if is_draft:
                    save_draft(user, app_password, to_addr, subject, email_body, attachments)
                else:
                    send_email(user, app_password, to_addr, subject, email_body, attachments)
                self._send_json(200, {"success": True})
            except smtplib.SMTPAuthenticationError:
                self._send_json(401, {"error": "احراز هویت جیمیل ناموفق بود — App Password را بررسی کن."})
            except Exception as e:
                self._send_json(500, {"error": str(e)})
            return

        self._send_json(404, {"error": "not found"})


def local_ip_guess():
    """Best-effort guess at this machine's LAN IP, for the startup banner."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "192.168.x.x"


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    ip = local_ip_guess()
    print("=" * 60)
    print(" Outreach Studio server is running")
    print("=" * 60)
    print(f" On this computer:   http://127.0.0.1:{PORT}/")
    print(f" On other devices:   http://{ip}:{PORT}/   (same Wi-Fi/LAN)")
    print()
    print(" Give that second address to any other device to share")
    print(" the same professors list, profile, and Gmail sending.")
    print()
    print(" Press Ctrl+C to stop.")
    print("=" * 60)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping...")
        server.shutdown()


if __name__ == "__main__":
    main()
