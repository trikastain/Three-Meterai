#!/usr/bin/env python3
"""Render a manifest through Pixelorama using batch_commands.

Each asset: create canvas -> draw opaque pixels (batches of 12k) -> export to
/tmp -> palette snap -> verify -> copy into place. Progress is logged.
"""

import argparse
import json
import os
import shutil
import time
import urllib.request

from PIL import Image

BATCH_PX = 12000
TMP = "/tmp/po100"


def cmd(tool, params=None, timeout=300):
    body = json.dumps({"tool": tool, "params": params or {}}).encode()
    req = urllib.request.Request("http://127.0.0.1:7373/command", data=body,
                                headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def snap_palette(path, src):
    im = Image.open(path).convert("RGBA")
    src_all = [c for _n, c in src.getcolors(1000000)]
    opaque = [c for c in src_all if c[3] == 255]
    mapping = {}
    for _n, col in im.getcolors(1000000) or []:
        if col[3] == 0:
            mapping[col] = (0, 0, 0, 0)
        elif col in src_all:
            mapping[col] = col
        else:
            pool = [c for c in src_all if c[3] == col[3]] or opaque
            mapping[col] = min(pool, key=lambda c: sum((col[i] - c[i]) ** 2 for i in range(3)))
    data = im.tobytes()
    out = bytearray(data)
    for i in range(0, len(data), 4):
        col = tuple(data[i:i + 4])
        if col in mapping:
            out[i:i + 4] = mapping[col]
    Image.frombytes("RGBA", im.size, bytes(out)).save(path)


def verify(path, src):
    if not os.path.exists(path):
        return False, "missing export"
    out = Image.open(path).convert("RGBA")
    if out.size != src.size:
        return False, f"size {out.size} != {src.size}"
    a, b = src.tobytes(), out.tobytes()
    if a == b:
        return True, "ok"
    diff = maxd = 0
    for i in range(0, len(a), 4):
        pa, pb = a[i:i + 4], b[i:i + 4]
        if pa == pb:
            continue
        if pa[3] == 0 and pb[3] == 0:
            continue
        diff += 1
        maxd = max(maxd, max(abs(pa[k] - pb[k]) for k in range(4)))
    if diff == 0:
        return True, "ok (transparent normalized)"
    if maxd <= 2:
        return True, f"ok (max {maxd}/255, {diff} px)"
    return False, f"{diff} differing px, max {maxd}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--chunk", type=int, default=30)
    args = ap.parse_args()

    os.makedirs(TMP, exist_ok=True)
    for _ in range(120):
        try:
            cmd("get_canvas_info", timeout=3)
            break
        except Exception:
            time.sleep(1)
    else:
        print("NO BRIDGE", flush=True)
        return
    root = os.path.dirname(os.path.abspath(args.manifest))
    doc = json.load(open(args.manifest))
    assets = doc["assets"][args.start:]
    if args.limit:
        assets = assets[:args.limit]

    report_path = os.path.join(root, "render_report.json")
    report = json.load(open(report_path)) if os.path.exists(report_path) else {}
    t0 = time.time()
    done = 0

    for ci in range(0, len(assets), args.chunk):
        chunk = assets[ci:ci + args.chunk]
        ops = []
        index_map = []
        for e in chunk:
            src_path = os.path.join(root, e["file"])
            im = Image.open(src_path).convert("RGBA")
            w, h = im.size
            name = f"{os.path.splitext(os.path.basename(e['file']))[0]}_{os.getpid()}_{ci}"
            tmp = os.path.join(TMP, name + ".png")
            flat = []
            px = im.load()
            for y in range(h):
                for x in range(w):
                    r, g, b, a = px[x, y]
                    if a > 0:
                        flat.extend([x, y, r, g, b, a])
            ops.append({"tool": "create_canvas",
                        "params": {"width": w, "height": h, "name": name}})
            for i in range(0, len(flat), BATCH_PX * 6):
                ops.append({"tool": "draw_pixels",
                            "params": {"flat_pixels": flat[i:i + BATCH_PX * 6]}})
            ops.append({"tool": "export_image",
                        "params": {"path": tmp, "frame": 0, "scale": 1}})
            index_map.append((e, tmp, im))

        # split ops into <=200-op batches
        for bi in range(0, len(ops), 200):
            sub = ops[bi:bi + 200]
            res = cmd("batch_commands", {"operations": sub, "stop_on_error": False},
                      timeout=600)
            if not res.get("success"):
                print(f"BATCH FAIL chunk={ci} bi={bi}: {str(res)[:300]}", flush=True)

        # verify/copy every asset in this chunk
        for e, tmp, im in index_map:
            src_path = os.path.join(root, e["file"])
            good = False
            msg = "no export"
            if os.path.exists(tmp):
                snap_palette(tmp, im)
                good, msg = verify(tmp, im)
                if good:
                    shutil.copyfile(tmp, src_path)
            report[e["file"]] = {"ok": good, "msg": msg, "ts": time.time()}
            done += 1
            if not good:
                print(f"FAIL {e['file']}: {msg}", flush=True)

        print(f"chunk {ci}-{ci+len(chunk)}/{len(assets)} ok={sum(1 for v in report.values() if v.get('ok'))} "
              f"elapsed={time.time()-t0:.0f}s", flush=True)
        json.dump(report, open(report_path, "w"), indent=1)

    ok = sum(1 for v in report.values() if v.get("ok"))
    print(f"DONE {ok}/{len(assets)} elapsed={time.time()-t0:.0f}s", flush=True)
    json.dump(report, open(report_path, "w"), indent=1)
    os.system("pkill -x pixelorama 2>/dev/null")


if __name__ == "__main__":
    try:
        main()
    finally:
        os.system("pkill -x pixelorama 2>/dev/null")