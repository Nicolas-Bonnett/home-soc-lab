#!/usr/bin/env python3
"""Block private details and malformed XML from being committed.

  python tools/check.py            check staged changes (used by the git hook)
  python tools/check.py --tracked  check every tracked file (used by CI)

Extra words to block go in .private-terms, one per line. Git ignores that file.
This can't read text inside images, so review screenshots by eye.
"""
import ipaddress
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# Example ranges used in this repository, plus loopback and documentation ranges.
ALLOWED = [ipaddress.ip_network(n) for n in (
    "10.10.0.0/16", "127.0.0.0/8", "0.0.0.0/32",
    "192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24",
)]
IPV4 = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")
PATTERNS = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY"),
    "MAC address": re.compile(r"\b(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}\b", re.I),
    "possible credential": re.compile(
        r"(?:password|passwd|secret|token|api[_-]?key)[\"']?\s*[:=]\s*[\"']?[^\s\"'<$]{8,}", re.I),
    "GitHub or AWS key": re.compile(r"\b(?:gh[pousr]_\w{30,}|github_pat_\w{30,}|AKIA[0-9A-Z]{16})"),
}
BLOCKED_NAMES = re.compile(r"(^|/)(\.env|\.private-terms|id_\w+|[^/]+\.(pem|key|pfx|p12|kdbx))$")
IMAGES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf")


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def problems_in(name, data, terms):
    if BLOCKED_NAMES.search(name):
        yield 0, "this file type should never be committed"
    text = data.decode("utf-8", errors="replace")
    for number, line in enumerate(text.splitlines(), 1):
        for match in IPV4.findall(line):
            try:
                address = ipaddress.ip_address(match)
            except ValueError:
                continue
            if not any(address in network for network in ALLOWED):
                yield number, "IP address outside the example ranges"
        for label, pattern in PATTERNS.items():
            if pattern.search(line):
                yield number, label
        if any(term in line.lower() for term in terms):
            yield number, "word listed in .private-terms"
    if name.endswith(".xml"):
        try:
            ET.fromstring(data)
        except ET.ParseError as error:
            yield error.position[0], f"malformed XML: {error}"


def main():
    root = Path(git("rev-parse", "--show-toplevel").decode().strip())
    if "--tracked" in sys.argv:
        listing = git("-C", str(root), "ls-files", "-z")
    else:
        listing = git("-C", str(root), "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
    names = [n for n in listing.decode().split("\0") if n]

    terms_file = root / ".private-terms"
    terms = []
    if terms_file.exists():
        lines = terms_file.read_text(encoding="utf-8").splitlines()
        terms = [t.strip().lower() for t in lines if t.strip() and not t.startswith("#")]
    elif "--tracked" not in sys.argv:
        print("Note: .private-terms is missing, so your own word list was not checked.")

    failed = False
    for name in names:
        if name.lower().endswith(IMAGES):
            print(f"Check by eye: {name}")
            continue
        # Read the staged version, which is what will actually be committed.
        for number, reason in problems_in(name, git("-C", str(root), "show", f":{name}"), terms):
            print(f"BLOCKED {name}:{number}: {reason}")
            failed = True
    print("Fix the lines above, then git add and commit again." if failed
          else f"Check passed ({len(names)} files).")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
