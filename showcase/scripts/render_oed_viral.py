import http.server
import os
import socketserver
import subprocess
import sys
import threading
import time
from playwright.sync_api import sync_playwright

DIR = r"C:\Users\maat\.gemini\antigravity\brain\7d039952-6d33-43df-8564-525364f61dc7\scratch\oed_viral"
AUDIO = os.path.join(DIR, "oed_sound_48k.wav")
OUT_MP4 = r"c:\Users\maat\Documents\antigravity\wonderful-raman\oed_v4_viral_crash_test.mp4"
PREV = os.path.join(DIR, "previews")
os.makedirs(PREV, exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else "full"

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)
    def log_message(self, format, *args):
        pass

httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
port = httpd.server_address[1]
threading.Thread(target=httpd.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{port}/oed_viral.html"
print("OED Viral server:", url, "| mode:", MODE)

N_FRAMES = 720  # 24.0s @ 30fps

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": 1920, "height": 1080})
    page.goto(url, wait_until="networkidle", timeout=30000)
    page.wait_for_function("window.__READY__ === true", timeout=20000)

    if MODE == "preview":
        for f_idx, name in [(75, "b1_impact.png"), (280, "b2_cauchy_race.png"), (495, "b3_real_curves.png"), (615, "b4_661x_snap.png"), (685, "b5_finale.png")]:
            page.evaluate(f"window.renderAt({f_idx})")
            p_out = os.path.join(PREV, name)
            page.screenshot(path=p_out, type="png")
            print("Saved preview:", p_out)
    else:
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
            if (f_idx + 1) % 180 == 0:
                print(f"Rendered {f_idx+1}/{N_FRAMES} frames ({time.time()-t0:.1f}s)", flush=True)
        proc.stdin.close()
        ret = proc.wait()
        print(f"DONE rc={ret} in {time.time()-t0:.1f}s -> {OUT_MP4}")
    browser.close()
httpd.shutdown()
