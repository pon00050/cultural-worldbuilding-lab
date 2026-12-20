"""Upload the v0.1 deposit to Zenodo as a DRAFT. It never publishes: the owner presses publish on Zenodo after reading the draft.

Run:  python -B -I dossier/tools/upload_zenodo.py --dry-run                 build the bundle and zip, print the metadata, touch no network
      python -B -I dossier/tools/upload_zenodo.py --sandbox                 create a draft on sandbox.zenodo.org (practice; needs a sandbox token)
      python -B -I dossier/tools/upload_zenodo.py                           create a draft on zenodo.org (needs a real token)

The token is read from ZENODO_TOKEN (or ZENODO_SANDBOX_TOKEN with --sandbox) in the project's `.env`, which is git-ignored. It is sent in an
Authorization header and never printed. The bundle comes from build_deposit.py --final, so this refuses unless every gate passes. A DOI is
reserved on the draft but is not minted (and is not public) until the owner publishes. Uploading creates a private draft only.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def env(key):
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.startswith(key + "="):
                return line.split("=", 1)[1].strip().strip('"')
    return None


def call(method, url, token, body=None, data=None, ctype="application/json"):
    req = urllib.request.Request(url, method=method, data=(json.dumps(body).encode() if body is not None else data),
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"Zenodo refused the call ({e.code}): {e.read().decode('utf-8', 'replace')[:600]}")


def main(argv):
    dry, sandbox = "--dry-run" in argv, "--sandbox" in argv
    tmp = Path(tempfile.mkdtemp(prefix="cwl_deposit_"))
    bundle = tmp / "bundle"
    r = subprocess.run([sys.executable, "-B", "-I", str(ROOT / "dossier" / "tools" / "build_deposit.py"), str(bundle), "--final"],
                       capture_output=True, text=True, encoding="utf-8")
    print(r.stdout.strip() or r.stderr.strip())
    if r.returncode != 0:
        return 1
    meta = json.loads((bundle / ".zenodo.json").read_text(encoding="utf-8"))
    version = meta.get("version", "0.1.0")
    zip_path = shutil.make_archive(str(tmp / f"cultural-worldbuilding-lab-dossier-v{version}"), "zip", bundle)
    print(f"bundle zipped: {Path(zip_path).name} ({Path(zip_path).stat().st_size:,} bytes)")
    print("metadata:", json.dumps(meta, ensure_ascii=False)[:600])
    if dry:
        print("dry run: nothing was sent. The zip is in", tmp)
        return 0
    key = "ZENODO_SANDBOX_TOKEN" if sandbox else "ZENODO_TOKEN"
    token = env(key)
    if not token:
        print(f"{key} is not set in {ROOT / '.env'}. Create the token on Zenodo (Account > Applications > Personal access tokens, scopes "
              "deposit:write and deposit:actions) and add the line to .env; do not paste it in chat.")
        return 2
    base = "https://sandbox.zenodo.org" if sandbox else "https://zenodo.org"
    dep = call("POST", f"{base}/api/deposit/depositions", token, body={})
    bucket = dep["links"]["bucket"]
    with open(zip_path, "rb") as fh:
        call("PUT", f"{bucket}/{Path(zip_path).name}", token, data=fh.read(), ctype="application/octet-stream")
    call("PUT", f"{base}/api/deposit/depositions/{dep['id']}", token, body={"metadata": meta})
    print(f"DRAFT created (not published). Read and edit it here, then press Publish yourself: {dep['links'].get('html', base + '/deposit/' + str(dep['id']))}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
