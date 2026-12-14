"""Offline intervention on departure updates. Run next to measure.py."""

import asyncio
import hashlib
import json
import random
from unittest.mock import patch

from measure import RETURN, RUNS

from engine.baseline import create, engine
from engine.baseline.validator import apply_moment, resolve_location
from engine.interface import Context
from lab.config import RunConfig
from lab.llm import Client, Recording
from lab.record import find_run, message_text, read_jsonl


class Audit:
    def __init__(self, run, honor_exit):
        self.recording = Recording.load(run)
        self.honor_exit = honor_exit
        self.exits = []
        self.returns = set()
        self.hashes = []
        self.changed = set()

    def blob(self, text):
        return None

    def event(self, kind, **data):
        pass

    def call(self, row):
        self.hashes.append(row["prompt_sha"])
        key = row["key"]
        live = self.recording.calls[key]
        user = row["messages"][1]["content"]
        if not self.honor_exit:
            assert RETURN.findall(user) == RETURN.findall(message_text(self.recording.run, live["messages"][1]))
        self.returns.update((key, span) for span in RETURN.findall(user))
        if not row["prompt_matches"]:
            self.changed.add(key)

    def apply(self, beat, index, world, *, step):
        moment = beat.moments[index]
        report = apply_moment(beat, index, world, step=step)
        for op in moment.ops:
            if op.op != "update" or op.present is not False:
                continue
            entity = world.resolve(op.entity)
            assert entity.id in moment.in_scene and entity.present and entity.id != world.protagonist
            assert sum(world.resolve(other.entity) is entity for other in moment.ops) == 1
            dest = resolve_location(world, op.location) if op.location else None
            self.exits.append((step, index, entity.id, bool(dest and dest.id != entity.location)))
            if self.honor_exit:
                # Preserve participation, last_seen, the prose, and the history index.
                entity.present = False
                if dest:
                    entity.location = dest.id
        return report

    async def replay(self):
        run = self.recording.run
        cfg = RunConfig.model_validate(json.loads((run / "run.json").read_text())["config"])
        client = Client(roles=cfg.roles, prices=cfg.prices, budget=None, recorder=self, replay=self.recording)
        story = create(cfg.seed, cfg.engine_settings, Context(client, self, random.Random(cfg.rng_seed)))
        inputs = {e["step"]: e["data"]["texts"] for e in read_jsonl(run / "events.jsonl") if e["kind"] == "input"}
        with patch.object(engine, "apply_moment", self.apply):
            for row in read_jsonl(run / "states.jsonl"):
                self.step = row["step"]
                await story.step(inputs.get(self.step, []))
                assert story.history.dump() == row["state"]["history"]
                if not self.honor_exit:
                    assert story.state() == row["state"]


async def main():
    print("History               exits  lost moves  returns  lost  gained")
    hashes = []
    for ref in RUNS:
        base, changed = (Audit(find_run(ref), flag) for flag in (False, True))
        await base.replay()
        hashes.extend(base.hashes)
        await changed.replay()
        assert base.exits == changed.exits
        print(
            f"{ref.split('chair-')[1]:21} {len(base.exits):5} {sum(x[-1] for x in base.exits):11}"
            f" {len(base.returns):8} {len(base.returns - changed.returns):5} {len(changed.returns - base.returns):7}"
        )
        if base.changed:
            print(f"Baseline differs from recording on {len(base.changed)} prompt hashes")
    print(len(hashes), "baseline prompts:", hashlib.sha256("".join(hashes).encode("ascii")).hexdigest())


if __name__ == "__main__":
    asyncio.run(main())
