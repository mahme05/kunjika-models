"""Host every model in models.json on this repo's GitHub Releases.

For each entry whose file URLs don't already point at this repo: download each file,
check (or, if "sha256" is empty, fill in) its SHA-256 and size, upload it to the release
"<id>-<version>", and rewrite the URL. Then commit and push models.json.

  python3 publish.py              # all entries
  python3 publish.py parakeet-tdt-0.6b-v2

Needs: gh (logged in as the repo owner). Files over 2 GB can't be release assets; those
entries keep their original URLs.
"""
import hashlib, json, os, subprocess, sys, tempfile, urllib.request

REPO = "mahme05/kunjika-models"
BASE = f"https://github.com/{REPO}/releases/download/"
LIMIT = 2 * 1024**3 - 1
HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "models.json")

def gh(*args): subprocess.run(["gh", *args], check=True, cwd=HERE)

def fetch(url, dest):
    h, n = hashlib.sha256(), 0
    with urllib.request.urlopen(url) as r, open(dest, "wb") as out:
        while chunk := r.read(1 << 20):
            out.write(chunk); h.update(chunk); n += len(chunk)
    return h.hexdigest(), n

manifest = json.load(open(PATH))
only = set(sys.argv[1:])
for m in manifest["models"]:
    if only and m["id"] not in only: continue
    if all(f["url"].startswith(BASE) for f in m["files"]):
        print(f"{m['id']}: already hosted"); continue
    if any(f.get("sizeBytes", 0) > LIMIT for f in m["files"]):
        print(f"{m['id']}: a file is over 2 GB, keeping original URLs"); continue
    tag = f"{m['id']}-{m['version']}"
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for f in m["files"]:
            p = os.path.join(tmp, f["name"])
            print(f"{m['id']}: downloading {f['name']}")
            digest, size = fetch(f["url"], p)
            if f.get("sha256") and f["sha256"] != digest:
                sys.exit(f"{m['id']}/{f['name']}: sha256 mismatch ({digest}), source changed? Nothing uploaded.")
            f["sha256"], f["sizeBytes"] = digest, size
            paths.append(p)
        notes = f"{m['id']} {m['version']} ({m['role']}, {m['engine']}). Mirrored unchanged from the original source; see README for licence."
        if subprocess.run(["gh", "release", "view", tag, "-R", REPO], cwd=HERE, capture_output=True).returncode != 0:
            gh("release", "create", tag, "-R", REPO, "--title", tag, "--notes", notes)
        gh("release", "upload", tag, "-R", REPO, "--clobber", *paths)
    for f in m["files"]:
        f["url"] = BASE + f"{tag}/{f['name']}"
    json.dump(manifest, open(PATH, "w"), indent=2); open(PATH, "a").write("\n")
    print(f"{m['id']}: hosted at release {tag}")

subprocess.run(["git", "add", "models.json"], check=True, cwd=HERE)
if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=HERE).returncode:
    subprocess.run(["git", "commit", "-qm", "Publish models: " + (", ".join(sorted(only)) or "all")], check=True, cwd=HERE)
    subprocess.run(["git", "push", "-q"], check=True, cwd=HERE)
