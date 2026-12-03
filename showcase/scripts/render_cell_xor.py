import http.server
import os
import socketserver
import subprocess
import threading
import time
from playwright.sync_api import sync_playwright

DIR = r"C:\Users\maat\.gemini\antigravity\brain\7d039952-6d33-43df-8564-525364f61dc7\scratch\xor_cellgemma"
AUDIO = os.path.join(DIR, "xor_53tet_48k.wav")
OUT_MP4 = r"c:\Users\maat\Documents\antigravity\wonderful-raman\fns_xor_cellgemma_hero.mp4"

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{port}/cell_xor.html"
print("CellGemma XOR server:", url)

N_FRAMES = 600  # 20.0s @ 30fps

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto(url, wait_until="networkidle", timeout=30000)
    page.wait_for_function("window.__READY__ === true", timeout=20000)

    cmd = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", "30", "-i", "-",
        "-i", AUDIO,
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-shortest", "-movflags", "+faststart",
        OUT_MP4,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t0 = time.time()
    for f_idx in range(N_FRAMES):
        page.evaluate(f"window.renderAt({f_idx})")
        jpg = page.screenshot(type="jpeg", quality=92)
        proc.stdin.write(jpg)
        if (f_idx + 1) % 150 == 0:
            print(f"Rendered {f_idx+1}/{N_FRAMES} frames ({time.time()-t0:.1f}s)", flush=True)
    proc.stdin.close()
    ret = proc.wait()
    print(f"DONE rc={ret} in {time.time()-t0:.1f}s -> {OUT_MP4}")
    browser.close()
httpd.shutdown()
