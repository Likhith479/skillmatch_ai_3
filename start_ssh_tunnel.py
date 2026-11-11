import os
import sys
import time
import re
import subprocess

PROJECT_DIR = r"C:\Users\Likhith.N\.gemini\antigravity\scratch\skillmatch_ai_3"
URL_FILE = os.path.join(PROJECT_DIR, "ssh_public_url.txt")

def run_tunnel():
    print("Launching persistent SSH Cloud Tunnel (localhost.run)...", flush=True)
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
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    url_found = False
    for line in iter(proc.stdout.readline, ''):
        line_clean = line.strip()
        if line_clean:
            print(f"[SSH Cloud] {line_clean}", flush=True)
            match = re.search(r"https://[a-zA-Z0-9-]+\.lhr\.life", line_clean)
            if match and not url_found:
                url_found = True
                url = match.group(0)
                print("\n" + "="*70, flush=True)
                print(f"ALTERNATIVE_CLOUD_URL_ACTIVE: {url}", flush=True)
                print("="*70 + "\n", flush=True)
                with open(URL_FILE, "w", encoding="utf-8") as f:
                    f.write(url)

    proc.wait()
    print("SSH Tunnel connection closed. Auto-reconnecting in 2 seconds...", flush=True)

def main():
    while True:
        try:
            run_tunnel()
        except Exception as e:
            print(f"Error in tunnel loop: {e}", flush=True)
        time.sleep(2)

if __name__ == "__main__":
    main()
