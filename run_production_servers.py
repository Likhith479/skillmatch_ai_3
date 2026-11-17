import os
import sys
import time
import re
import threading
import subprocess

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"
PYTHON_EXE = os.path.join(PROJECT_DIR, "venv", "Scripts", "python.exe")
RUN_PY = os.path.join(PROJECT_DIR, "run.py")
CLOUDFLARED_EXE = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai\cloudflared.exe"
PUBLIC_URL_FILE = os.path.join(PROJECT_DIR, "public_url.txt")
SSH_URL_FILE = os.path.join(PROJECT_DIR, "ssh_public_url.txt")

def start_flask():
    print("[Flask Core] Starting SkillMatch AI original full web application on http://127.0.0.1:5050 ...", flush=True)
    server_proc = subprocess.Popen(
        [PYTHON_EXE, RUN_PY],
        cwd=PROJECT_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return server_proc

def run_cloudflare_supervisor():
    url_pattern = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
    while True:
        try:
            print("[Cloudflare Tunnel] Spawning fresh high-speed public tunnel...", flush=True)
            cmd = [CLOUDFLARED_EXE, "tunnel", "--url", "http://127.0.0.1:5050"]
            proc = subprocess.Popen(
                cmd,
                cwd=PROJECT_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            for line in iter(proc.stdout.readline, ''):
                line_str = line.strip()
                if line_str:
                    match = url_pattern.search(line_str)
                    if match:
                        url = match.group(0)
                        print(f"\n>>> ACTIVE_CLOUDFLARE_URL: {url} <<<\n", flush=True)
                        with open(PUBLIC_URL_FILE, "w", encoding="utf-8") as f:
                            f.write(url)
                    if "Unauthorized: Tunnel not found" in line_str:
                        print("[Cloudflare] Session expired, renewing...", flush=True)
                        proc.terminate()
                        break
            proc.wait()
        except Exception as e:
            print(f"[Cloudflare Error] {e}", flush=True)
        time.sleep(3)

def run_ssh_supervisor():
    url_pattern = re.compile(r"https://[a-zA-Z0-9-]+\.lhr\.life")
    while True:
        try:
            print("[SSH Cloud Tunnel] Spawning localhost.run tunnel...", flush=True)
            cmd = [
                "ssh",
                "-o", "StrictHostKeyChecking=no",
                "-o", "ServerAliveInterval=15",
                "-o", "ServerAliveCountMax=3",
                "-R", "80:127.0.0.1:5050",
                "nokey@localhost.run"
            ]
            proc = subprocess.Popen(
                cmd,
                cwd=PROJECT_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            for line in iter(proc.stdout.readline, ''):
                line_str = line.strip()
                if line_str:
                    match = url_pattern.search(line_str)
                    if match:
                        url = match.group(0)
                        print(f"\n>>> ACTIVE_SSH_CLOUD_URL: {url} <<<\n", flush=True)
                        with open(SSH_URL_FILE, "w", encoding="utf-8") as f:
                            f.write(url)
            proc.wait()
        except Exception as e:
            print(f"[SSH Cloud Error] {e}", flush=True)
        time.sleep(3)

def main():
    flask_proc = start_flask()
    time.sleep(3)

    t_cf = threading.Thread(target=run_cloudflare_supervisor, daemon=True)
    t_ssh = threading.Thread(target=run_ssh_supervisor, daemon=True)

    t_cf.start()
    t_ssh.start()

    print("\n>>> All servers and public tunnels initiated! Monitoring status... <<<\n", flush=True)
    try:
        while True:
            time.sleep(2)
            if flask_proc.poll() is not None:
                print("[Flask Core] Server exited, restarting...", flush=True)
                flask_proc = start_flask()
    except KeyboardInterrupt:
        flask_proc.terminate()

if __name__ == "__main__":
    main()
