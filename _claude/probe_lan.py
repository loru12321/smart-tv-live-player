# -*- coding: utf-8 -*-
"""Probe playlist URLs through the home Wi-Fi, not the VPN."""
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

CURL = "curl.exe"
IFACE = "192.168.1.6"


def check(name, url):
    try:
        result = subprocess.run(
            [
                CURL, "--interface", IFACE, "-sS", "-m", "6", "-L",
                "-o", "NUL", "-w", "%{http_code}",
                "-A", "Mytv.Android", url,
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        code = (result.stdout or "").strip()
        err = (result.stderr or "").strip().splitlines()
        err = err[-1][:80] if err else ""
        return name, url, code, err
    except Exception as e:
        return name, url, "ERR", type(e).__name__


def main():
    text = Path(r"C:\Users\loru\AppData\Local\Temp\ipv4.m3u").read_text(encoding="utf-8").splitlines()
    items = []
    name = None
    group = ""
    for line in text:
        if line.startswith("#EXTINF"):
            group = ""
            if 'group-title="' in line:
                group = line.split('group-title="', 1)[1].split('"', 1)[0]
            name = line.split(",", 1)[-1].strip()
        elif line.startswith("http") and name and group == "港澳台频道":
            items.append((name, line.strip()))
            name = None
        elif not line.startswith("#"):
            name = None
    print("testing", len(items), flush=True)
    ok = []
    with ThreadPoolExecutor(8) as pool:
        futs = [pool.submit(check, n, u) for n, u in items]
        for fut in as_completed(futs):
            name, url, code, err = fut.result()
            good = code.startswith("2") or code.startswith("3")
            if good or "TVBS" in name.upper():
                print(f"{'OK' if good else 'NO'} {code} {name} {url[:90]} {err}", flush=True)
            if good:
                ok.append((name, url))
    Path(r"C:\Users\loru\AppData\Local\Temp\lan-ok.txt").write_text(
        "\n".join(f"{n}\t{u}" for n, u in ok), encoding="utf-8"
    )
    print("playable", len(ok), flush=True)


if __name__ == "__main__":
    main()
