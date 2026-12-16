"""Paid with --live. From root, PYTHONPATH=. python .../forks.py --live."""
import asyncio
import json
import sys

from dotenv import load_dotenv

from lab.config import RunConfig
from lab.record import find_run, main_checkout, message_text
from lab.run import run

PARENT = "20261216-141124-past-people-roof-ada"


async def trial(parent, name, number):
    cfg = RunConfig(**json.loads((parent / "run.json").read_text())["config"])
    cfg.name = f"debt-{number:02}-{name.lower()}"
    cfg.steps = 10
    notes = cfg.engine_settings["histories"]
    notes["Kit"] = notes["Kit"].replace("Bram", name)
    folder = await run(cfg, kind="fork", parent=parent, live_from=9, quiet=True)
    print(folder.name, flush=True)


async def live():
    load_dotenv(main_checkout() / ".env")
    parent = find_run(PARENT)
    for start in (1, 5, 9):
        await asyncio.gather(*(trial(parent, name, n) for n in range(start, start + 4) for name in ("Ada", "Bram")))


def state(folder, step):
    return json.loads((folder / "states.jsonl").read_text().splitlines()[step - 1])["state"]


def prompt(folder, step):
    call, = [c for c in map(json.loads, (folder / "calls.jsonl").read_text().splitlines())
             if c["step"] == step and c["final"]]
    return [message_text(folder, m) for m in call["messages"]]


def check(folders):
    parent = find_run(PARENT)
    for ref in folders:
        folder = find_run(ref)
        assert state(folder, 8) == state(parent, 8)
        name = folder.name.split("-")[-1].title()
        expected = [s.replace("father died Bram", f"father died {name}") for s in prompt(parent, 9)]
        assert prompt(folder, 9) == expected
        ada = json.loads(prompt(folder, 10)[-1])
        assert set(ada["histories"]) == set(ada["memories"]) == {"Ada"}
        assert "father died" not in str(ada)
        assert "failed_reply" not in (folder / "events.jsonl").read_text()
        print(folder.name, *state(folder, 10)["log"][-2:])


if __name__ == "__main__":
    if sys.argv[1:] == ["--live"]:
        asyncio.run(live())
    else:
        check(sys.argv[1:])
