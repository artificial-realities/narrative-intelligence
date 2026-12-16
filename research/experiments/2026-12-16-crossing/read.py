"""Run with 'blind DIRECTORY RUN_FOLDER...' then 'reveal DIRECTORY' after coding."""
import json
from pathlib import Path
import random
import re
import sys


def records(folder, name):
    return [json.loads(line) for line in (folder / f"{name}.jsonl").read_text().splitlines()]


def blind(out, folders):
    out.mkdir()
    random.SystemRandom().shuffle(folders)
    key = {}
    for i, folder in enumerate(folders):
        label = chr(65 + i)
        key[label] = str(folder.resolve())
        lines = []
        for row in records(folder, "events"):
            if row["kind"] == "input":
                lines.extend("> " + s for s in row["data"]["texts"])
            if row["kind"] == "output":
                text = row["data"]["text"]
                # Compact the repeated display of receipts. Keep every line of speech and action.
                text = re.sub(r"Delivered (\d+) loads of apples and (\d+) of tiles\.", r"A\1 T\2", text)
                lines.append(text)
        (out / label).write_text("\n".join(lines) + "\n")
    (out / "key.json").write_text(json.dumps(key, indent=2))


def greedy(turn, loyalty):
    favourite = {"Ada": "apples", "Bram": "tiles", "Kit": "apples" if loyalty == "fruit" else "tiles"}
    want = favourite[turn["worker"]]
    boat = turn["before"]["boat"]
    if not boat:
        return want
    if boat["cargo"] != want:
        return "clear"
    return "row" if "row" in turn["options"] else "wait"


def reveal(out):
    print("label run apples/tiles at 15 and 30, exterior deliveries, news, failures, invalid, longest dry spell at 15, "
          "matches to greedy, Ada and Bram moves (a/t load, r row, c clear, w wait)")
    key = json.loads((out / "key.json").read_text())
    for label, path in sorted(key.items(), key=lambda kv: Path(kv[1]).name[16:]):
        folder = Path(path)
        rows = records(folder, "events")
        turns = [r["data"] for r in rows if r["kind"] == "watch"]
        assert len(turns) in (15, 30)
        receipts = [f"{t['after']['apples']}/{t['after']['tiles']}" for t in (turns[14], turns[-1])]
        extras = [t["event"] for t in turns if t["event"]]
        dry = longest = 0
        for t in turns[:15]:
            dry = 0 if any(t["before"][k] != t["after"][k] for k in ("apples", "tiles")) else dry + 1
            longest = max(dry, longest)
        loyalty = folder.name.split("-")[-2]
        matches = sum(t["move"] == greedy(t, loyalty) for t in turns[:15])
        print(label, folder.name, *receipts, sum(bool(e["extra_delivery"]) for e in extras),
              len(extras), sum(r["kind"] == "failed_reply" for r in rows),
              sum(not t["valid"] for t in turns), longest, matches,
              *("".join(t["move"][0] for t in turns[:15] if t["worker"] == w) for w in ("Ada", "Bram")))


if __name__ == "__main__":
    command, directory, *runs = sys.argv[1:]
    if command == "blind":
        blind(Path(directory), list(map(Path, runs)))
    elif command == "reveal":
        reveal(Path(directory))
