"""Live check: a local server that accepts and never answers. Which clients give up on their own within 20 s?"""
import socket, threading, time, urllib.request, subprocess, sys
s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(16); port = s.getsockname()[1]
keep = []; threading.Thread(target=lambda: [keep.append(s.accept()) for _ in range(9)], daemon=True).start()
snip = {"requests.get": "import requests; requests.get(U)", "requests.get timeout=3": "import requests; requests.get(U, timeout=3)",
        "urllib urlopen": "import urllib.request as r; r.urlopen(U)", "httpx.get": "import httpx; httpx.get(U)"}
P = {k: (time.time(), subprocess.Popen([sys.executable, "-c", f"U='http://127.0.0.1:{port}/';" + c], stderr=subprocess.PIPE, text=True)) for k, c in snip.items()}
time.sleep(20)
for k, (t, p) in P.items():
    if p.poll() is None: p.kill(); print(f"{k}: still waiting after 20 s")
    else: print(f"{k}: {p.stderr.read().strip().splitlines()[-1][:90]}")
