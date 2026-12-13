#!/usr/bin/env python3
"""Edit the Equipment Licenses question banks.

The LICENSES list (study sections, questions, answer keys) is stored in index.html as base64 JSON so the
answer key isn't readable with View Source. This script turns it into a readable file and back.

  python3 tools/licenses.py decode     # index.html -> licenses.json (readable; edit this)
  python3 tools/licenses.py encode     # licenses.json -> index.html (then commit index.html only)

licenses.json is in .gitignore on purpose: the repo is public, so committing it would publish the answer key.
"""
import base64, json, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
HTML, JSONF = ROOT / "index.html", ROOT / "licenses.json"
PAT = re.compile(r'(const LICENSES = JSON\.parse\(new TextDecoder\(\)\.decode\(Uint8Array\.from\(atob\(")([A-Za-z0-9+/=]+)(")')


def main(cmd):
    html = HTML.read_text(encoding="utf-8")
    m = PAT.search(html)
    if not m:
        sys.exit("Couldn't find the LICENSES line in index.html.")
    if cmd == "decode":
        data = json.loads(base64.b64decode(m.group(2)).decode("utf-8"))
        JSONF.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Wrote {JSONF.name}: {len(data)} licenses. Edit it, then run: python3 tools/licenses.py encode")
    elif cmd == "encode":
        data = json.loads(JSONF.read_text(encoding="utf-8"))
        b64 = base64.b64encode(json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).decode("ascii")
        HTML.write_text(html[:m.start(2)] + b64 + html[m.end(2):], encoding="utf-8")
        print(f"Updated index.html with {len(data)} licenses.")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
