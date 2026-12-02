#!/usr/bin/env python3
"""Utilisation mémoire pour le popup eww `mem` (deflisten) : RAM, swap et
processus qui occupent le plus de mémoire (RSS), toutes les 2 secondes.
Les totaux sont lus sur la machine (/proc/meminfo) : rien en dur.
"""
import json
import time

import procs

TOP_PROCS = 8


def meminfo():
    info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, value = line.split(":", 1)
            info[key] = int(value.split()[0]) * 1024  # kB → octets
    return info


def main():
    while True:
        m = meminfo()
        total = m["MemTotal"]
        used = total - m["MemAvailable"]  # comme free/htop : sans le cache récupérable
        swap_total = m.get("SwapTotal", 0)
        swap_used = swap_total - m.get("SwapFree", 0)

        top = sorted(((procs.rss_bytes(p), p) for p in procs.pids()), reverse=True)[:TOP_PROCS]
        rows = []
        for rss, pid in top:
            if rss <= 0:
                break
            name, cmd = procs.describe(pid)
            rows.append({"pid": pid, "name": name, "cmd": cmd, "rss": procs.human(rss),
                         "pct": round(100 * rss / total, 1)})

        print(json.dumps({
            "used": procs.human(used),
            "total": procs.human(total),
            "pct": round(100 * used / total),
            "swap_used": procs.human(swap_used),
            "swap_total": procs.human(swap_total),
            "swap_pct": round(100 * swap_used / swap_total) if swap_total else 0,
            "procs": rows,
        }), flush=True)
        time.sleep(2)


if __name__ == "__main__":
    main()
