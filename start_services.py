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
    print("[Flask] Starting SkillMatch AI 3.0 server on 127.0.0.1:5050...", flush=True)
    server_proc = subprocess.Popen(
        [PYTHON_EXE, RUN_PY],
        cwd=PROJECT_DIR,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )
    return server_proc

def run_cloudflare_loop():
    url_pattern = re.compile(r"https://[a-zA-Z0-9-]+\.trycloudflare\.com")
    while True:
        try:
            print("[Cloudflare] Spawning quick tunnel...", flush=True)
            proc = subprocess.Popen(
                [CLOUDFLARED_EXE, "tunnel", "--url", "http://127.0.0.1:5050"],
                cwd=PROJECT_DIR,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )
            for line in iter(proc.stdout.readline, ''):
                line_clean = line.strip()
                if line_clean:
                    match = url_pattern.search(line_clean)
                    if match:
                        url = match.group(0)
                        print(f"\n>>> CLOUDFLARE_URL: {url} <<<\n", flush=True)
                        with open(PUBLIC_URL_FILE, "w", encoding="utf-8") as f:
                            f.write(url)
                    if "Unauthorized: Tunnel not found" in line_clean:
                        print("[Cloudflare] Session expired, terminating to renew...", flush=True)
                        proc.terminate()
                        break
            proc.wait()
        except Exception as e:
            print(f"[Cloudflare Error] {e}", flush=True)
        time.sleep(3)

def run_ssh_loop():
    url_pattern = re.compile(r"https://[a-zA-Z0-9-]+\.lhr\.life")
    while True:
        try:
            print("[SSH Cloud] Spawning persistent localhost.run tunnel...", flush=True)
            cmd = [
                "ssh",
                "-o", "StrictHostKeyChecking=no",
                "-o", "ServerAliveInterval=15",
                "-o", "ServerAliveCountMax=4",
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
                line_clean = line.strip()
                if line_clean:
                    match = url_pattern.search(line_clean)
                    if match:
                        url = match.group(0)
                        print(f"\n>>> SSH_CLOUD_URL: {url} <<<\n", flush=True)
                        with open(SSH_URL_FILE, "w", encoding="utf-8") as f:
                            f.write(url)
            proc.wait()
        except Exception as e:
            print(f"[SSH Cloud Error] {e}", flush=True)
        time.sleep(3)

def main():
    flask_proc = start_flask()
    time.sleep(2)
    
    t_cf = threading.Thread(target=run_cloudflare_loop, daemon=True)
    t_ssh = threading.Thread(target=run_ssh_loop, daemon=True)
    
    t_cf.start()
    t_ssh.start()
    
    try:
        while True:
            time.sleep(1)
            if flask_proc.poll() is not None:
                print("[Flask] Server exited, restarting...", flush=True)
                flask_proc = start_flask()
    except KeyboardInterrupt:
        flask_proc.terminate()

if __name__ == "__main__":
    main()
