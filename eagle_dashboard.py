import hashlib
import os
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import HTMLResponse, JSONResponse, Response
import uvicorn

app = FastAPI(title="Eagle Antivirus Mobile App")

DB_FILE = "eagle_signatures.db"
QUARANTINE_DIR = "Eagle_Quarantine"

if not os.path.exists(QUARANTINE_DIR):
    os.makedirs(QUARANTINE_DIR)
if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w") as f:
        f.write("275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f\n")

def get_signatures():
    with open(DB_FILE, "r") as f:
        return [line.strip() for line in f if line.strip()]

@app.get("/manifest.json")
async def manifest():
    return JSONResponse({
        "name": "Eagle Antivirus - Mahid Belim",
        "short_name": "Eagle AV",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#0b1120",
        "theme_color": "#0284c7",
        "icons": [
            {
                "src": "https://flaticon.com",
                "sizes": "512x512",
                "type": "image/png"
            }
        ]
    })

@app.get("/sw.js")
async def service_worker():
    js = "self.addEventListener('fetch', function(event) {});"
    return Response(content=js, media_type="application/javascript")

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="hi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <meta name="theme-color" content="#0284c7">
    <link rel="manifest" href="/manifest.json">
    <link rel="apple-touch-icon" href="https://flaticon.com">
    <title>Eagle Antivirus — Mahid Belim</title>
    <style>
        body { font-family: 'Segoe UI', sans-serif; background-color: #0b1120; color: #e2e8f0; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
        .header { background: linear-gradient(135deg, #0f172a, #1e293b); padding: 22px 15px; text-align: center; border-bottom: 2px solid #06b6d4; position: sticky; top: 0; z-index: 100; }
        .header h1 { margin: 0; color: #38bdf8; font-size: 22px; letter-spacing: 0.5px; }
        .header p { margin: 4px 0 0; color: #94a3b8; font-size: 13px; }
        .container { max-width: 600px; margin: 20px auto; padding: 0 15px 40px; }
        .stats { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 20px; }
        .card { background: #1e293b; padding: 14px 10px; border-radius: 12px; border: 1px solid #334155; text-align: center; }
        .card h3 { margin: 0 0 6px; font-size: 11px; color: #94a3b8; text-transform: uppercase; }
        .card .val { font-size: 16px; font-weight: bold; color: #10b981; }
        .box { background: #1e293b; padding: 20px; border-radius: 14px; border: 1px solid #334155; margin-bottom: 18px; }
        .box h2 { margin-top: 0; color: #38bdf8; font-size: 18px; }
        input[type="file"], input[type="text"] { width: 100%; padding: 14px; margin: 10px 0; background: #0f172a; border: 1px solid #475569; color: white; border-radius: 10px; box-sizing: border-box; font-size: 15px; }
        button { width: 100%; padding: 14px; background: #0284c7; color: white; border: none; border-radius: 10px; font-size: 16px; font-weight: bold; cursor: pointer; }
        button:active { transform: scale(0.98); }
        .alert-safe { background: #064e3b; border: 1px solid #10b981; color: #a7f3d0; padding: 15px; border-radius: 10px; margin-bottom: 18px; font-size: 14px; word-break: break-all; }
        .alert-danger { background: #7f1d1d; border: 1px solid #ef4444; color: #fecaca; padding: 15px; border-radius: 10px; margin-bottom: 18px; font-size: 14px; word-break: break-all; }
        .footer { text-align: center; color: #64748b; font-size: 12px; margin-top: 25px; }
    </style>
</head>
<body>
    <div class="header">
        <h1>🦅 EAGLE ANTIVIRUS</h1>
        <p>Developed by: <strong>Mahid Belim</strong></p>
    </div>
    <div class="container">
        <div class="stats">
            <div class="card">
                <h3>Status</h3>
                <div class="val">🛡️ ACTIVE</div>
            </div>
            <div class="card">
                <h3>Signatures</h3>
                <div class="val" style="color:#38bdf8;">__SIG_COUNT__</div>
            </div>
            <div class="card">
                <h3>Vault</h3>
                <div class="val" style="color:#f59e0b;">__QUAR_COUNT__</div>
            </div>
        </div>

        __RESULT_BANNER__

        <div class="box">
            <h2>📂 Mobile File Scanner</h2>
            <p style="color:#94a3b8; font-size:13px;">फोन की किसी भी संदिग्ध फाइल (.apk, .pdf, .zip) को चुनकर वायरस जांचें।</p>
            <form action="/scan-file" method="post" enctype="multipart/form-data">
                <input type="file" name="file" required>
                <button type="submit">🔍 Scan File Now</button>
            </form>
        </div>

        <div class="box">
            <h2>🔗 Scam & Phishing Link Checker</h2>
            <p style="color:#94a3b8; font-size:13px;">WhatsApp या SMS पर आए संदिग्ध लिंक को पेस्ट करके चेक करें।</p>
            <form action="/scan-url" method="post">
                <input type="text" name="url" placeholder="https://example.com" required>
                <button type="submit" style="background:#0d9488;">🛡️ Check Link Safety</button>
            </form>
        </div>

        <div class="footer">
            Eagle Antivirus Mobile App v4.0 • Mahid Belim
        </div>
    </div>
    <script>
        if ('serviceWorker' in navigator) {
            navigator.serviceWorker.register('/sw.js');
        }
    </script>
</body>
</html>
"""

def render_page(result_html=""):
    sig_count = len(get_signatures())
    quar_count = len(os.listdir(QUARANTINE_DIR))
    page = HTML_TEMPLATE.replace("__SIG_COUNT__", str(sig_count))
    page = page.replace("__QUAR_COUNT__", str(quar_count))
    page = page.replace("__RESULT_BANNER__", result_html)
    return HTMLResponse(content=page)

@app.get("/", response_class=HTMLResponse)
async def home():
    return render_page()

@app.post("/scan-file", response_class=HTMLResponse)
async def scan_file(file: UploadFile = File(...)):
    content = await file.read()
    file_hash = hashlib.sha256(content).hexdigest()
    signatures = get_signatures()
    _, ext = os.path.splitext(file.filename)
    dangerous_exts = [".vbs", ".scr", ".pif", ".cmd", ".bat"]

    if file_hash in signatures or ext.lower() in dangerous_exts:
        res = f"""<div class="alert-danger">🚨 <strong>खतरा पकड़ा गया!</strong> फाइल <b>{file.filename}</b> में वायरस या संदिग्ध कोड है।<br><small>SHA-256: {file_hash}</small></div>"""
    else:
        res = f"""<div class="alert-safe">✅ <strong>फाइल सुरक्षित है!</strong> <b>{file.filename}</b> में कोई ज्ञात वायरस नहीं मिला।<br><small>SHA-256: {file_hash}</small></div>"""
    return render_page(res)

@app.post("/scan-url", response_class=HTMLResponse)
async def scan_url(url: str = Form(...)):
    scam_keywords = ["free-gift", "kyc-update", "login-verify", "bit.ly", "win-prize", "bank-alert", "apk-download", "http://"]
    url_lower = url.lower()
    if any(word in url_lower for word in scam_keywords):
        res = f"""<div class="alert-danger">⚠️ <strong>असुरक्षित लिंक!</strong> यह लिंक (<b>{url}</b>) फ़िशिंग या बिना HTTPS के हो सकता है। इसे न खोलें।</div>"""
    else:
        res = f"""<div class="alert-safe">✅ <strong>लिंक सुरक्षित दिख रहा है:</strong> {url}</div>"""
    return render_page(res)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
