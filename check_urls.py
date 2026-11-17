import urllib.request

urls = [
    ('Localhost', 'http://127.0.0.1:5050/'),
    ('Cloudflare Tunnel', 'https://mary-drive-frank-fast.trycloudflare.com/'),
    ('SSH Cloud Tunnel', 'https://538ce4d56835c1.lhr.life/')
]

for name, u in urls:
    try:
        req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=8) as r:
            body = r.read().decode('utf-8')
            print(f"[{name}] {u} => Status: {r.status} (SkillMatch found: {'SkillMatch' in body})")
    except Exception as e:
        print(f"[{name}] {u} => Error: {e}")
