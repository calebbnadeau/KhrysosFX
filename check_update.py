"""Check the December 29 release from the public summaries, not the private price data.

Run with Python 3.10+. All amounts are simulated. No network or trading APIs.
SHA-256 covers each published table after normalizing Windows line endings.
"""
import csv
import hashlib
import io
import json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HASHES = {
    "calendar_summary.csv": "2fad50639913940552c01332c506393f0a75604ebc6b9f9008a3e940ad61f31a",
    "data_needs.csv": "e8eefc665723c08809d593a81b94dec97da3898b16e93fa4ca5a1182fb658829",
    "eight_inputs.csv": "69a336e324eff55dd52d5b55f9bab9cf8f96208c78d01657250d8976e07d52c9",
    "fee_scenarios.csv": "1d04e06f68aca0ec9ba66b3b13cefb7f6e12fde4f2dc46c66119a64e0c780605",
    "fusion_stages.csv": "8013f905732ca71d13a30459181ccd78adfc193864d6abeb92b3dd111ccd6d81",
    "futures_screen.csv": "cfdb569ca9c7db4eefc3ebfedfc8c115bf578dec8ec8c53e760a740a16cc3cf8",
    "indicator_correction.csv": "a33aff157cff7d2e1db391dd7abbd25006ea0d2cc275f5a2ea4ba71db07f75fc",
    "indicator_guide.csv": "452c22d8f93f37d737924e889335ff9dc690a085edec4055f5d13e68eb2efcde",
    "paired_checks.csv": "a7e1c22e55e47cc2b3d8c2afbe5b7d3c8b54bbb04a5d38fd491b413d16add8b4",
    "paper_snapshot.json": "4f487fdb8f2d7facda09eb54e9db452d903110a10b330816ddc827d9a48736c7",
    "replay_results.csv": "6518971745f3821269f3d426f2d6fc32135932178e92f3f3676cccb774df569b",
    "research_methods.csv": "6ca76cff4efeb1b9344566f0d13565fa669970e5368f99ebc322a58d64814324",
    "single_rules.csv": "401cfc912b5066e5828ff6645e383016c3535c5190bdcbec158887985148ec87",
    "trigger_review.csv": "cf6b7a7b2a07f62f40f9399d96565a19543fa5a87b362660464667d77a3fb97b"
}


def check(condition, label):
    if not condition:
        raise ValueError(label)


def load(name):
    text = (ROOT / name).read_text(encoding="utf-8")
    check(hashlib.sha256(text.encode()).hexdigest() == HASHES[name], name + ": changed")
    if name.endswith(".json"):
        return json.loads(text)
    rows = list(csv.DictReader(io.StringIO(text)))
    check(rows and all(None not in r and None not in r.values() for r in rows), name)
    return rows


def totals(rows, fields):
    return [sum(int(row[field]) for row in rows) for field in fields.split()]


def main():
    data = {k.split(".")[0]: load(k) for k in HASHES}
    guide = data["indicator_guide"]
    ids = {f"{p}{i:02}" for p, n in [("O", 64), ("N", 64), ("F", 16)] for i in range(1, n+1)}
    check(len(guide) == len(ids) and {r["id"] for r in guide} == ids, "guide IDs")
    check(all((r["type"] == "filter") == r["id"].startswith("F") for r in guide), "filters")
    methods = Counter(r["expansion_status"] for r in data["research_methods"])
    check(methods == {"Run": 12, "Partial": 2, "Not run": 8, "Needs data": 1,
                      "Separate approval": 1} and len(data["data_needs"]) == 18, "methods")
    fields = ("registered enough fully_priced positive positive_all_four "
              "profit_factor year_test concentration search_adjusted")
    rows = data["fusion_stages"]
    for r in rows:
        values = totals([r], fields)
        check(values == sorted(values, reverse=True) and min(values) >= 0, r["family"])
        check(values[1] - values[2] == int(r["missing_after_sample"]), "missing prices")
    old = [r for r in rows if r["study"] == "64 corrected"]
    new = [r for r in rows if r["study"] == "Expansion"]
    controls = [r for r in new if "control" in r["family"]]
    study = [r for r in new if r not in controls]
    check(len(rows) == len(old) + len(new) == 33, "families")
    repairs = data["indicator_correction"]
    check(all(int(r["corrected"]) - int(r["superseded"]) == int(r["change"])
              for r in repairs), "correction deltas")
    check(totals(old, fields) == [int(r["corrected"]) for r in repairs[:9]], "corrected totals")
    check(totals(study, fields) == [53380, 44392, 41188, 923, 20, 6, 5, 1, 0], "study")
    check(totals(controls, fields) == [1440, 1170, 932, 6, 0, 0, 0, 0, 0], "controls")
    check(totals(new, "registered missing_after_sample") == [54820, 3442], "gaps")
    for p, name in [("N", "New single"), ("O", "Old control")]:
        singles = [r for r in data["single_rules"] if r["tag"].startswith(p)]
        check(len(singles) == len({r["tag"] for r in singles}) == 64, "single inputs")
        block = [r for r in new if r["family"] == name]
        check(totals(singles, "all adequate priced profitable all_four") ==
              totals(block, fields)[:5], "single totals")
    pairs = [r for r in data["paired_checks"] if r["type"] == "Primary"]
    check(len(pairs) == 6 and all(r["passes"] == "no" for r in pairs), "contrasts")
    for row in data["paired_checks"]:
        net = D(row["net_difference_both"])
        check(abs(D(row["A_both"]) - D(row["B_both"]) - net) <= D("0.000002"), "net")
        check(abs(D(row["gross_difference_delay"]) + D(row["costs_avoided_double"])
                  - net) <= D("0.000002"), "cost bridge")
    m = next(r for r in pairs if r["question"].startswith("Mixed confirmation"))
    share = 100 * D(m["costs_avoided_double"]) / D(m["net_difference_both"])
    check(round(share, 1) == D("99.4"), "cost share")
    print(f"128 direction rules + 16 filters. 0 qualified. Mixed confirmation: {share:.1f}% cost savings.")

    fut = data["futures_screen"]
    check(len({r["family"] for r in fut if r["type"] == "screen"}) == 25, "futures families")
    check(totals(fut, "settings priced_200_clean stable advanced") ==
          [1152000, 140521, 29, 0], "futures")
    check(totals([r for r in fut if r["type"] == "screen"],
                 "settings priced_200_clean profitable doubled_positive") ==
          [1008000, 123243, 4853, 716], "futures without controls")
    check(totals(data["eight_inputs"], "settings enough positive_robust positive_robust_no_gaps advanced")
          == [3792, 2142, 265, 19, 0], "eight inputs")
    fees = data["fee_scenarios"]
    check(totals(fees, "variants positive_mean_variants") == [504, 0] and
          all(D(r["high_mean_USD"]) < 0 for r in fees), "simulated fees")
    cal = data["calendar_summary"]
    check(len(cal) == 827 and all((int(r["periods"]) < 10) == (not r["mean_pct"]) for r in cal),
          "calendar coverage")
    third = {r["market"]: D(r["mean_pct"]) for r in cal
             if r["group"] == "Week of month" and r["bucket"] == "3"}
    check(third["SPY"] < 0 < third["^GSPC"], "week three")
    replay = data["replay_results"]
    check(len(replay) == 22 and sum(int(r["sample_days"]) >= 100 for r in replay) == 18,
          "replay size")
    check(all(int(r["sample_days"]) < 100 or D(r["net"]) < 0 for r in replay), "replay losses")
    trig = data["trigger_review"]
    check(totals(trig, "fills closed unresolved gap_exits") == [188, 187, 1, 37], "triggers")
    check(round(sum(D(r["net_USD"]) for r in trig), 2) == D("-1466.53"), "trigger net")
    check(round(sum(D(r["adverse_gap_USD"]) for r in trig), 2) == D("-2921.03"), "gap scenario")
    print("Futures, eight-input tests, fee scenarios, calendar and replay summaries match.")

    paper = data["paper_snapshot"]
    books = paper["books"]
    for b in books:
        check(b["fills"] == b["closed"] + b["open"], "open fills")
        check(b["positive"] + b["negative"] == b["closed"] == b["time_exit"] + b["stopped"],
              "closed fills")
    check(len(books) == 6 and totals(books, "decisions fills closed open positive negative")
          == [60, 12, 9, 3, 1, 8], "books")
    check(totals(paper["separate_grid"], "settings open closed") == [1000, 23, 237], "grid")
    print(f"{paper['books_as_of']}: 9 paper exits, 3 open. No pooled account return.")
    print(f"Verified {len(data)} public tables/snapshots. No raw prices or strategy replay required.")


if __name__ == "__main__":
    main()
