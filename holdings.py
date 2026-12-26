#!/usr/bin/env python3
"""Independent cross-check for Blood Holdings.

A second implementation in Python of the walk and the render. It
runs the Blood binary against the court's Blood Mock twice (a
one-page recorded set, and a hand-built looping page whose
marker never advances) and against the live XRPL testnet node
with a control walker this script drives itself at the same
page size.

The looping fixture is hand-built from the recorded response by
adding a constant marker, and is labeled as such wherever it
appears. It proves the walker's stuck law: the second page
carries the first page's marker, and the spell must stop with
walk_stuck stop=marker_repeat and print no partial set.

Usage: python3 holdings.py check
Every line must read AGREE.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

for _k in list(os.environ):
    if "proxy" in _k.lower():
        del os.environ[_k]
os.environ["NO_PROXY"] = "*"

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
SPELL = os.path.join(HERE, "blood_holdings")
PORT = 8915
NODE = "http://s.altnet.rippletest.net:51234/"
HOLDER = "rx1M3XPrzog4bcyo3ENdgCmDL27r6HZiT"


def rows_of(result):
    return [f"HOLDINGS type={o['LedgerEntryType']} index={o['index']}"
            for o in result["account_objects"]]


def rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def walk_control(account, limit):
    rows, pages, marker = [], 0, None
    while True:
        params = {"account": account, "ledger_index": "validated", "limit": limit}
        if marker:
            params["marker"] = marker
        r = rpc({"method": "account_objects", "params": [params]})["result"]
        rows += rows_of(r)
        pages += 1
        marker = r.get("marker")
        if not marker or pages > 50:
            return rows, pages


def run_spell(args):
    return subprocess.run([SPELL] + args, capture_output=True, text=True, timeout=90)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def kv(line):
    return dict(p.split("=", 1) for p in line.split(" ") if "=" in p)


def start_mock(fixture):
    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", fixture), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    line = server.stdout.readline().strip()
    assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
    time.sleep(0.2)
    return server


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 holdings.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-objects.json")))
    want_rows = rows_of(recorded["result"])
    lab_url = f"http://127.0.0.1:{PORT}/"

    server = start_mock("mock-objects.json")
    try:
        proc = run_spell(["fixtures/policy-lab.txt", HOLDER, "10", lab_url])
        lines = proc.stdout.splitlines()
        total = kv(lines[-2]) if len(lines) >= 2 else {}
        rec_idx = recorded["result"].get("ledger_current_index") or recorded["result"].get("ledger_index")
        ok = (proc.returncode == 0 and lines[:-2] == want_rows
              and total.get("objects") == str(len(want_rows))
              and total.get("pages") == "1"
              and kv(lines[-1]).get("ledger_index") == str(rec_idx))
        results.append(report("lab one-page walk", ok, f"stdout={proc.stdout!r}"))
    finally:
        server.kill()

    server = start_mock("mock-objects-loop.json")
    try:
        proc = run_spell(["fixtures/policy-lab.txt", HOLDER, "2", lab_url])
        ok = (proc.returncode == 1
              and proc.stdout == f"HOLDINGS_ERROR error=walk_stuck stop=marker_repeat pages=2 node={lab_url}\n")
        results.append(report("lab looping marker refused", ok,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
        proc = run_spell(["fixtures/policy-deny.txt", HOLDER, "2", lab_url])
        results.append(report("deny before wire",
                              proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1,
                              f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    want_rows, want_pages = walk_control(HOLDER, 2)
    proc = run_spell(["fixtures/policy-testnet.txt", HOLDER, "2"])
    lines = proc.stdout.splitlines()
    total = kv(lines[-2]) if len(lines) >= 2 else {}
    ok = (proc.returncode == 0 and lines[:-2] == want_rows
          and total.get("objects") == str(len(want_rows))
          and total.get("pages") == str(want_pages) and want_pages >= 2)
    results.append(report("live testnet walk at page size 2", ok,
                          f"stdout={proc.stdout!r} control_pages={want_pages}"))

    want_rows, want_pages = walk_control(HOLDER, 100)
    proc = run_spell(["fixtures/policy-testnet.txt", HOLDER])
    lines = proc.stdout.splitlines()
    ok = proc.returncode == 0 and lines[:-2] == want_rows
    results.append(report("live testnet walk at default page size", ok,
                          f"stdout={proc.stdout!r}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
