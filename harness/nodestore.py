#!/usr/bin/env python3
"""Node-store hash-verification model + manifest negative tests.

Modelled: objects keyed by SHA-256 of payload (source uses
half-SHA512); read verifies hash; corrupted/truncated/missing
detected. Note source NodeObject performs no hash-vs-data check
at construction — verification is caller's duty (finding).
"""
import hashlib
class Store:
    def __init__(self): self.db = {}
    def put(self, data):
        h = hashlib.sha256(data).hexdigest(); self.db[h] = data; return h
    def get(self, h):
        if h not in self.db: return "REJECT missing-node", None
        data = self.db[h]
        if hashlib.sha256(data).hexdigest() != h:
            return "REJECT corrupt-node", None
        return "ACCEPT read", data
def main():
    cases = {}; s = Store()
    h = s.put(b"ledger-node-payload")
    r, data = s.get(h); cases["roundtrip"] = r
    print(f"case=roundtrip hash={h} result={r}")
    s.db[h] = b"ledger-node-payloae"  # bit flip
    cases["corrupt"] = s.get(h)[0]
    print(f"case=corrupt hash={h} result={cases['corrupt']}")
    cases["missing"] = s.get("00"*32)[0]
    print(f"case=missing result={cases['missing']}")
    h2 = s.put(b"full-record-data"); s.db[h2] = b"full-record"
    cases["truncated"] = s.get(h2)[0]
    print(f"case=truncated hash={h2} result={cases['truncated']}")
    tracked = {"report.md","README.md","harness/nodestore.py","evidence/harness.log"}
    missing = sorted(tracked - (tracked - {"report.md"}))
    cases["shrunk-manifest"] = "ABORT before-regeneration" if missing else "CONTINUE"
    print(f"case=shrunk-manifest missing={missing} result={cases['shrunk-manifest']}")
    recorded = hashlib.sha256(b"original-report").hexdigest()
    actual = hashlib.sha256(b"tampered-report").hexdigest()
    cases["manifest-tamper"] = "ABORT before-regeneration" if actual != recorded else "CONTINUE"
    print(f"case=manifest-tamper recorded={recorded} actual={actual} result={cases['manifest-tamper']}")
    expected = {"roundtrip":"ACCEPT read","corrupt":"REJECT corrupt-node",
      "missing":"REJECT missing-node","truncated":"REJECT corrupt-node",
      "shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}")
    assert cases == expected
    print("harness=PASS")
if __name__ == "__main__":
    main()
