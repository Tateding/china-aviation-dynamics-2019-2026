import base64
import os
import ssl
import urllib.request

ctx = ssl._create_unverified_context()
base = "https://unpkg.com/three-globe@2.35.1/example/img/"
files = [
    ("EARTH_NIGHT_URL", "earth-night.jpg", "image/jpeg"),
    ("EARTH_BLUE_URL", "earth-blue-marble.jpg", "image/jpeg"),
    ("EARTH_BUMP_URL", "earth-topology.png", "image/png"),
]
lines = []
for var, fn, mime in files:
    req = urllib.request.Request(base + fn, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=25, context=ctx).read()
    b64 = base64.b64encode(data).decode("ascii")
    lines.append(f'window.{var} = "data:{mime};base64,{b64}";')
    print(f"Downloaded {fn}: {len(data)/1024:.1f} KB")

out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web", "vendor", "earth_textures.js")
with open(out_path, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")
print(f"Saved {out_path} ({os.path.getsize(out_path)/1024:.1f} KB)")
