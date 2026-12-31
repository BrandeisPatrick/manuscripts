"""Recompute only from the two public, aggregate vote tables. No network access."""
from decimal import Decimal as D
from hashlib import sha256
from math import sqrt
from pathlib import Path
import json
from figures import draw

BASE = Path(__file__).resolve().parent
OUT = BASE / "generated"
EVIDENCE = BASE / "evidence"
LOCK = [
    "e44bd98452fc030af221cca46848376e8b4ea93834e6a856a62f82b441493caf",
    "b24660beedfc7b6762288e72662aa22d7d9c1d0fc8b9482fe40c26f024a81abf",
]
REVISION = "5c105b792f333d4abc3369a479bc483330023bdd"


def interval(x, n):
    z = 1.959963984540054
    p = x/n
    center = p + z*z/(2*n)
    half = z*sqrt((p*(1-p) + z*z/(4*n))/n)
    return [max(0, min(100, 100*(center + s*half)/(1 + z*z/n))) for s in (-1, 1)]


def summarize(attempt=1):
    assert attempt == 1
    raw = (EVIDENCE / f"aggregate-{attempt:02}.json").read_bytes()
    assert sha256(raw).hexdigest() == LOCK[attempt - 1]
    r = json.loads(raw)
    assert r["attempt"] == attempt
    assert r["judges"] == ["claude-haiku-5-5", "claude-haiku-4-5-20251001", "claude-sonnet-5-6"]
    assert set(r["counts"]) == {f"{n:03b}" for n in range(8)}
    rows = []
    for bits, numbers in r["counts"].items():
        assert len(numbers) == 2
        for truth, count in zip((1, 0), numbers):
            assert type(count) is int and count >= 0
            x, y, z = map(int, bits)
            rows += [(truth, x, y, z, int(x+y+z >= 2))] * count
    assert len(rows) == 600 and sum(row[0] for row in rows) == 200
    stats = {}
    for i, role in enumerate(["haiku55", "haiku45", "sonnet", "vote"], start=1):
        detected = sum(t[0] * t[i] for t in rows)
        false_flags = sum((1-t[0])*t[i] for t in rows)
        stats[role] = dict(detected=detected, missed=200-detected, false_flags=false_flags,
                           detection_interval=interval(detected, 200),
                           false_alarm_interval=interval(false_flags, 400),
                           within_limits=(detected >= 186 and false_flags <= 4))
    for role, column in [("vote", "majority"), ("sonnet", "third")]:
        for key, n in [("missed", 10), ("false_flags", 20)]:
            groups = r[column + "_" + key]
            assert len(groups) == 20 and all(0 <= g <= n for g in groups)
            assert sum(groups) == stats[role][key]
    stats["qualifies"] = stats["vote"]["within_limits"] and stats["sonnet"]["within_limits"]
    stats["any_split"] = sum(len({x, y, z}) > 1 for t, x, y, z, p in rows)
    stats["all_agree_correct"] = sum(x == y == z == t for t, x, y, z, p in rows)
    stats["flagged"] = sum(p for t, x, y, z, p in rows)
    stats["unflagged"] = len(rows) - stats["flagged"]
    stats["reference_or_majority"] = r["program_or_majority"]
    stats["shared_errors"] = sum(x == y != t for t, x, y, z, p in rows)
    stats["pair_split"] = sum(x != y for t, x, y, z, p in rows)
    stats["overrules_correct_sonnet"] = sum(z == t != p for t, x, y, z, p in rows)
    stats["rescues_sonnet"] = sum(z != t == p for t, x, y, z, p in rows)
    stats["all_wrong"] = sum(x == y == z != t for t, x, y, z, p in rows)
    assert stats["shared_errors"] == stats["overrules_correct_sonnet"] + stats["all_wrong"]
    stats["charge"] = str(sum(D(rate)*n for side in ("input", "output") for rate, n in
                              zip(r["batch_usd_per_million_"+side], r[side+"_tokens"], strict=True))/1000000)
    stats["groups"] = []
    for indices in [[0, 2], [1, 3, 4, 5, 6, 7, 9, 19], [8, 10, 11, 13, 18], [12, 14], [15, 16, 17]]:
        stats["groups"].append(dict(
            errors=len(indices)*10, controls=len(indices)*20,
            missed=sum(r["majority_missed"][j] for j in indices),
            false_flags=sum(r["majority_false_flags"][j] for j in indices)))
    for key in ("missed", "false_flags"):
        assert sum(g[key] for g in stats["groups"]) == stats["vote"][key]
    return stats


def receipts(first):
    raw = (EVIDENCE/"receipts-02.json").read_bytes()
    assert sha256(raw).hexdigest() == LOCK[1]
    r = json.loads(raw)
    assert r["status"] == "held_before_scoring" and "counts" not in r
    assert r["received"] == r["boolean_present"] == [600, 600, 600]
    assert r["format_invalid"] == [0, 2, 0] and sum(r["blank_support"].values()) == 2
    cost = sum(D(rate)*n for side in ("input", "output") for rate, n in
               zip(r["batch_usd_per_million_"+side], r[side+"_tokens"], strict=True))/1000000
    assert D(r["prior_usd"]) == D(first["charge"]) + D("0.0007393")
    return dict(replies=sum(r["received"]), invalid=sum(r["format_invalid"]),
                charge=str(cost), cumulative=str(D(r["prior_usd"])+cost))


def exhibits(first):
    names = ["Rates and hours", "Amounts, fees and deadlines", "Booking facts and eligibility",
             "Change and location outcomes", "Handoffs and callback promises"]
    table = []
    for name, row in zip(names, first["groups"], strict=True):
        table.append(f"{name} & {row['missed']}/{row['errors']} & "
                     f"{row['false_flags']}/{row['controls']}" + r" \\")
    (OUT/"groups.tex").write_text("\n".join(table)[:-2].rstrip()+"\n")
    draw([first[k] for k in ("vote", "sonnet", "haiku55", "haiku45")], OUT/"limits.pdf")


def main():
    if not __debug__:
        raise RuntimeError("Run without optimization so all checks are enabled.")
    OUT.mkdir(exist_ok=True)
    first = summarize()
    data = {"first": first, "repair": receipts(first)}
    assert len(REVISION) == 40
    (OUT/"tables.json").write_text(json.dumps(data, indent=2)+"\n")
    exhibits(first)
    address = f"https://github.com/BrandeisPatrick/paper-frontdesk/tree/{REVISION}/work/calibration"
    counts = address.replace("/tree/", "/blob/")+"/aggregate-01.json"
    (OUT/"source.tex").write_text(r"\small\textbf{Evidence.} " +
        r"\href{"+address+r"}{Protocols and code} and \href{"+counts+
        r"}{all 20 task counts} at \texttt{"+REVISION[:8]+
        r"}. The public files permit an arithmetic audit. Individual cases and replies remain private."+"\n")


if __name__ == "__main__":
    main()
