"""Generate the parameterized Containerlab topology for one or more scales.

Examples:
    python scripts/build_scale_lab.py                     # n10, n70, n150 into lab/scales/
    python scripts/build_scale_lab.py --routers 10 --out-dir lab
    python scripts/build_scale_lab.py --routers 6 10 70 150 --summary
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.topology_gen import build_topology, render_topology_digest, write_lab


def main() -> None:
    parser = argparse.ArgumentParser(description="Build NT539 D3 network topology for N routers")
    parser.add_argument("--routers", nargs="+", type=int, default=[10, 70, 150])
    parser.add_argument("--out-dir", type=str, default=None,
                        help="Output directory (only valid with a single --routers value)")
    parser.add_argument("--summary", action="store_true", help="Print topology + digest size summary")
    args = parser.parse_args()

    if args.out_dir and len(args.routers) != 1:
        parser.error("--out-dir requires exactly one router count")

    for n in args.routers:
        out_dir = Path(args.out_dir) if args.out_dir else ROOT / "lab" / "scales" / f"n{n}"
        if not out_dir.is_absolute():
            out_dir = (ROOT / out_dir).resolve()
        topo = write_lab(str(out_dir), n)
        meta = topo["metadata"]
        digest = render_topology_digest(meta)
        print(f"[OK] N={n}: {len(meta['routers'])} routers, {len(topo['links'])} links "
              f"({topo['extra_links']} extra), {len(topo['extra_sites'])} extra sites -> {out_dir}")
        if args.summary:
            print(f"     prompt digest: {len(digest)} chars (~{len(digest)//4} tokens)")
            print(f"     metadata JSON: {len(json.dumps(meta, ensure_ascii=False))} chars")
            for site in topo["extra_sites"]:
                print(f"     Site {site['site']}: agg {site['aggregation_router']} -> {site['anchor']}; "
                      f"{len(site['access_routers'])} access leaves")
            print("     --- digest preview ---")
            print(digest[:2500])
            print("     ----------------------")


if __name__ == "__main__":
    main()
