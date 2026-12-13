"""The engine: two LLM roles on two clocks, everything else deterministic.

- **Writer** — one structured call per **beat**: one action or state of
  the story that lasts one to a few clips. Reads the assembled context
  and returns a `BeatPlan`; the engine then emits its clips one at a
  time with no LLM on the way, applying each clip's world changes as it
  goes. Writer is called again when the beat's last clip has been emitted,
  or at once when the player types: the rest of the beat is dropped and
  the next call is told where the picture actually ends.
- **Editor** — once before the story's first clip (`open`), then an async
  task on a slow clock: every `editor_every` clips, spawned when the beat's first
  clip has been applied, so its snapshot and the clips it reads include
  the clip that caused it. At most one is in flight and runs are at
  least `editor_min_gap` clips apart. Its update lands at the start of the
  first plan that finds it finished; nothing ever waits for it.
  Summarises the clips since its last run, rewrites the notebook,
  rewrites its understanding of the player, and may name a checkpoint
  where the story turned.

When a clip wins or loses the quest, the rest of its beat is dropped and
the next plan is the quest's **epilogue**: one beat, no input taken, no
claims counted; once its last clip is emitted the playthrough is
finished, and the film ends when that clip has aired.

Code owns the rest: the typed `WorldModel`, validation and apply, the
prompt compiler, the player's memory (each input as it arrives, and what
the story did with it once that clip is on air, never rolled back with
the world), and the playthrough: it is saved as of each clip the player
sees (`commit`) and resumed from the last one.
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
from pathlib import Path

from pydantic import BaseModel, Field

from src.agents import writer as writer_agent
from src.agents import editor as editor_agent
from src.i2v.shape import ClipShape
from src.llm import OpenAIBackend
from src.models.config import Config
from src.story.compiler import compile_clip
from src.story.schemas import BeatPlan, EditorUpdate
from src.story.scoreboard import Overlay, overlay
from src.story.validator import Report, apply_clip, apply_editor
from src.story.player_memory import Input, Outcome
from src.story.history import History
from src.story.world import ClipRecord, WorldModel
from src.playthrough import Playthrough
from src.util.timing_log import TimingLog

logger = logging.getLogger(__name__)


class EmitFailed(RuntimeError):
    """Emitting a clip raised; the engine restored the world and cut the beat,
    and the loop replans the clip. `carry` is the player's input the beat
    was answering, for the next plan."""

    def __init__(self, message: str, carry: str = "") -> None:
        super().__init__(message)
        self.carry = carry


class Emitted(BaseModel):
    """A clip the engine has just emitted: what the loop renders and plays,
    and what the transcript shows. `input` is the player's input the beat
    answers, on its first clip; `notes` the world as the transcript reads
    it."""

    clip: int
    clip_id: int
    parent_clip_id: int
    prompt: str
    action: str
    end_state: str
    dialogue: list[str] = Field(default_factory=list)
    on_screen: list[str] = Field(default_factory=list)
    camera: str = ""
    motion: str = ""
    duration: float
    input: str = ""
    notes: str = ""
    overlay: Overlay = Field(default_factory=Overlay)


class Engine:
    def __init__(
        self,
        *,
        config: Config,
        playthrough: Playthrough,
        film_dir: Path | str | None = None,
        timing: TimingLog | None = None,
        shape: ClipShape | None = None,
    ) -> None:
        self.config = config
        self.shape = shape or ClipShape.from_config(config)
        self.film_dir = Path(film_dir) if film_dir else None
        self.timing = timing or TimingLog(None)
        self.playthrough = playthrough
        self.world = playthrough.world
        self.history = playthrough.history
        self.quest = playthrough.quest
        self.memory = playthrough.memory
        # Writer's own attempts are its retries (`writer_agent.ATTEMPTS`); Editor
        # is off the critical path, so the SDK may retry it.
        self.llm_writer = OpenAIBackend(model=config.writer_model, reasoning_effort=config.writer_reasoning_effort,
                                     timeout_s=config.writer_timeout_s, retries=0)
        self.llm_editor = OpenAIBackend(model=config.editor_model, reasoning_effort=config.editor_reasoning_effort,
                                      timeout_s=config.editor_timeout_s, retries=config.editor_retries)
        # Each emitted clip until it goes on air: the world as of it, its
        # record, what it did with the player's inputs, which of those were
        # staged before it, and how many history records its world has
        # seen. Committed then, dropped if it never airs.
        self._on_air: dict[int, tuple[str, str, list[Outcome], list[Outcome], int]] = {}
        # What the player's memory is owed before anything new happened:
        # the inputs found unanswered at resume, deferred, written with
        # the first clip that airs (so a film that never gets that far
        # leaves them unanswered, and the next resume finds them again).
        self._staged: list[Outcome] = []
        self._editor_task: asyncio.Task | None = None
        # (at_clip, reason, records read)
        self._editor_meta: tuple[int, str, int] | None = None
        self._editor_notes: list[str] = []
        self._last_spawn: int = 0
        # How many records of the player's memory the last Editor run read: an
        # input after them calls the next run early (`_trigger`).
        self._editor_upto: int = len(self.memory.records)
        self._pending_spawn: str | None = None
        self._emit_snapshot: dict | None = None
        # The world as of the last clip emitted, as the JSON its commit
        # saves, and the Editor updates landed since: together what a clip
        # that never airs rolls back to, so the world is written out once
        # per clip and never deep-copied.
        self._base_json = ""
        self._base_landed: list[tuple[EditorUpdate, int]] = []
        self._beat: BeatPlan | None = None
        self._clip_index: int = 0
        self._beat_no: int = 0
        self._beat_input: str = ""
        self._plan_notes: list[str] = []
        self._plan_meta: dict = {}
        self._last_end_state: str = ""
        self._last_beat: tuple[str, int, int] | None = None
        self._pending_note: str = ""
        self._reseed_note: str = ""
        # The next clip opens on the quest's first picture, which the
        # renderer seeds it from: the story's first clip, or the first
        # after a resume with no frames to continue from.
        self._opening = not self.world.clips
        # The current beat is the quest's epilogue.
        self._epilogue = False
        self._last_spawn = self.world.last_editor
        self._resume()
        self._base_json = self.world.model_dump_json()

    def _resume(self) -> None:
        """Pick up where the player left off: the picture ends on the last
        clip they saw, and inputs they typed after the story last answered
        them are owed."""
        world = self.world
        if not world.clips:
            return
        last = world.clips[-1]
        self._last_end_state = last.end_state
        self._last_beat = (last.beat_intent, last.beat_clip, last.beat_clips)
        if last.beat_clip < last.beat_clips:
            self._pending_note = (f'The beat "{last.beat_intent}" was cut short after clip {last.beat_clip} of '
                                  f"{last.beat_clips}; its remaining clips were never shown. "
                                  f"The picture ends on: {last.end_state}")
        unanswered = self.memory.unanswered()
        if unanswered:
            ids = [line.id for line in unanswered]
            item = world.add_input(world.clip, " ".join(line.text for line in unanswered), inputs=ids)
            item.owed, item.reason = True, "typed just before the story stopped, not answered yet"
            self._staged.append(Outcome(inputs=ids, clip=world.clip + 1, outcome="deferred", reason=item.reason))

    async def open(self) -> None:
        """Before the story's first clip: Editor's opening run, once, so the
        first beat has a notebook. If it fails the story begins without
        one, and Editor runs again on its usual clock."""
        if self.world.clip or self.world.editor_runs:
            return
        await self._run_editor_now(reason="the story opens", at_clip=0)

    def has_next_clip(self) -> bool:
        return self._beat is not None and self._clip_index < len(self._beat.clips)

    @property
    def ending(self) -> bool:
        """The quest is won or lost: what is left is its epilogue, and the
        player's input is closed."""
        return self.world.scoreboard.ended

    @property
    def finished(self) -> bool:
        """The epilogue's last clip has been emitted: nothing comes after it."""
        return self.world.scoreboard.finished

    def beat_unplayed(self) -> bool:
        return self._beat is not None and self._clip_index == 0

    # ── Plan: the Writer call ──────────────────────────────────────────

    async def plan(self, clip_no: int, text: str = "", inputs: list[int] = ()) -> None:
        """Ask Writer for the beat that starts at clip `clip_no`, answering
        `text`, the player's input (`inputs`: the ids of its lines in the
        player's memory), or none. Raises `writer_agent.WriterFailed` when Writer
        could not write it."""
        text = (text or "").strip()
        started = time.monotonic()
        spent = dict(self.llm_writer.usage)
        self.timing.write("writer_start", clip=clip_no, input=bool(text))
        try:
            cost = await self._plan(clip_no, text, list(inputs))
        except BaseException as exc:
            cancelled = isinstance(exc, asyncio.CancelledError)
            self.timing.write("writer_end", clip=clip_no, input=bool(text), cancelled=cancelled,
                              plan_s=round(time.monotonic() - started, 4),
                              **({} if cancelled else {"error": type(exc).__name__}))
            raise
        tokens = {f"tokens_{k}": v - spent[k] for k, v in self.llm_writer.usage.items() if k != "calls"}
        self.timing.write("writer_end", clip=clip_no, input=bool(text),
                          plan_s=round(time.monotonic() - started, 4), **cost, **tokens)

    async def _plan(self, clip_no: int, text: str, inputs: list[int]) -> dict:
        world = self.world

        self._land_if_done(clip_no)
        notes: list[str] = list(self._editor_notes)
        self._editor_notes = []

        world.clip = clip_no
        # Once the quest is won or lost, the next beat is its epilogue: the
        # player's input is closed (what they typed stays in their memory).
        epilogue = world.scoreboard.ended
        if epilogue and text:
            notes.append(f"player input during the ending, not taken: {text!r}")
            text = ""
        if text:
            world.add_input(clip_no, text, inputs=inputs)

        called = time.monotonic()
        try:
            beat, dnotes, calls = await writer_agent.run(
                world=world, history=self.history, memory=self.memory, quest=self.quest, text=text,
                llm=self.llm_writer,
                config=self.config, epilogue=epilogue,
                beat_status=self._beat_status(text), clip_seconds=self.shape.delivered_seconds,
            )
        except BaseException:
            # The input stays in the player's memory, unanswered: owed at
            # the next resume.
            world.drop_pending_inputs(clip_no)
            raise
        writer_s = time.monotonic() - called
        self._reseed_note = ""
        notes.extend(dnotes)
        beat.clips = beat.clips[: writer_agent.clip_cap(self.config, text)]

        world.beats += 1
        self._beat, self._clip_index, self._beat_no = beat, 0, world.beats
        self._beat_input = text
        self._epilogue = epilogue
        self._pending_note = ""

        # A run that finished during the Writer call lands before the clock is
        # read, so it counts from the clips that run summarised.
        if self._editor_task is not None and self._editor_task.done():
            self._land_if_done(clip_no)
        reason = self._trigger()
        self._pending_spawn = None
        spawning: str | None = None
        if reason:
            held = self._hold_reason(clip_no)
            if held:
                notes.append(f"editor trigger held ({reason}): {held}")
            else:
                self._pending_spawn = reason
                spawning = reason
        self._plan_notes = notes
        self._plan_meta = {"trigger": spawning}
        cost = {"beat": world.beats, "clips": len(beat.clips), "writer_s": round(writer_s, 4), "calls": calls}
        self._record_plan(clip_no, beat, {"calls": calls})
        return cost

    def discard_pending_input(self, clip_no: int) -> None:
        self.world.drop_pending_inputs(clip_no)

    def abort_beat(self, reason: str) -> int:
        beat = self._beat
        if beat is None:
            return 0
        done, total = self._clip_index, len(beat.clips)
        dropped = max(0, total - done)
        if done == 0:
            self._pending_note = (
                f'The beat "{beat.intent}" was dropped before any of it played ({reason}). '
                + (f"The picture still ends on: {self._last_end_state}" if self._last_end_state
                   else self._unplayed())
            )
        else:
            self._pending_note = (
                f'The previous beat "{beat.intent}" was cut short after clip {done} of {total} ({reason}); '
                f"its remaining clips were never rendered. The picture ends on: {self._last_end_state}"
            )
        self._last_beat = (beat.intent, done, total)
        self._beat = None
        self._clip_index = 0
        if done == 0 and self._pending_spawn is not None:
            self._editor_notes.append(
                f"editor ({self._pending_spawn}): not spawned, the beat was cut before its first clip",
            )
            self._pending_spawn = None
        if done == 0 and self._plan_notes:
            self._editor_notes = self._plan_notes + self._editor_notes
            self._plan_notes = []
        self._editor_notes.append(
            f'beat "{beat.intent}" cut short after clip {done} of {total} ({reason}); {dropped} clip(s) dropped',
        )
        return dropped

    def from_start(self) -> None:
        """The film resumes with no frames to continue the picture from: its
        first clip opens on the quest's first picture again, and Writer
        hears so."""
        self._opening = True
        self.note_reseed(self.world.clip + 1)

    def note_reseed(self, clip_no: int) -> None:
        self._reseed_note = (f"At clip {clip_no} the renderer restarted and the picture was re-seeded from "
                             f"the first frame ({self._scene()}). Nothing from before is in the picture. "
                             "Bring back in this beat whatever the story needs on screen. ")

    def _scene(self) -> str:
        """What the quest's first picture shows. Writer hears it only when
        the picture is that frame: at the opening, or after a re-seed."""
        return " ".join(self.quest.start.scene.split()).rstrip(".")

    def _unplayed(self) -> str:
        return f"The picture is still the first frame: {self._scene()}."

    def _beat_status(self, text: str = "") -> str:
        status = self._reseed_note + self._beat_status_plain()
        board = self.world.scoreboard
        if board.ended:
            status = (f"The quest is over: it was {board.outcome} at clip {board.outcome_clip}. "
                      f"{board.outcome_why} ".replace("  ", " ") + status)
        elif not text:
            status += self._waited()
        if self.world.shot:
            status += (f" The picture was last framed as {self.world.shot}; any camera move in the recent clips "
                       "since then has changed it.")
        return status

    def _waited(self) -> str:
        """How long the protagonist has waited for the player. Writer needs it
        to let a question wait for its answer, and can't read it off the
        recent clips: they are few, and their clock is to the minute. The
        wait began when the first of the beats that end the story, each
        ending in a wait, ended; a beat that answered the player is the
        earliest that can be."""
        row: list[ClipRecord] = []
        for c in reversed(self.world.clips):
            if not c.waits:
                break
            row.append(c)
            if c.input:
                break
        waited = [c for c in row if c.beat != row[-1].beat]
        if not waited:
            return ""
        return (f" The protagonist has waited for the player since clip {waited[-1].clip}: "
                f"{round(sum(c.duration for c in waited))} seconds.")

    def _beat_status_plain(self) -> str:
        if self._pending_note:
            return self._pending_note
        if self._last_beat is not None:
            intent, done, total = self._last_beat
            # A beat that answers the player is kept short for speed and was
            # told the next beat continues it; this is that beat.
            answer = (f' It answered the player\'s instruction, "{self._beat_input}", and was kept short so it '
                      "reached the screen quickly; this beat carries on with it: the protagonist does what of it "
                      "the screen has not shown yet, until it is all done or needs the player's decision."
                      if self._beat_input else "")
            return (f'The previous beat "{intent}" ({done} clip{"s" if done != 1 else ""}) was written in full; '
                    f"its last clip ends on: {self._last_end_state.rstrip('.')}.{answer}")
        return (f"The playthrough opens: the player takes over on this picture: {self._scene()}. Open from exactly "
                "that picture; anyone it does not show enters it. Until the player says something, the protagonist waits "
                "in the moment, as a person waits.")

    # ── Emit: one clip of the beat ──────────────────────────────────

    async def emit(self, clip_no: int) -> Emitted:
        snapshot = self._snapshot(clip_no)
        try:
            emitted = await self._emit(clip_no)
        except Exception as exc:
            logger.exception("Emitting clip %s failed; rolling back", clip_no)
            carry = self._roll_back(snapshot, f"emitting it failed ({type(exc).__name__})")
            raise EmitFailed(f"clip {clip_no}: {type(exc).__name__}: {exc}", carry=carry) from exc
        self._emit_snapshot = snapshot
        return emitted

    def rollback_clip(self, clip_no: int, reason: str) -> str:
        """Clip `clip_no`, the last emitted, never reached the player: the
        world goes back to before it, the beat is dropped, and the player's
        input it answered is returned for the next plan."""
        snap = self._emit_snapshot
        if snap is None or snap["clip"] != clip_no:
            logger.warning("No snapshot for clip %s; cannot roll back", clip_no)
            return ""
        self._emit_snapshot = None
        return self._roll_back(snap, reason)

    def _roll_back(self, snap: dict, reason: str) -> str:
        carry = []
        if snap["clip_index"] == 0 and snap["beat_input"]:
            carry.append(snap["beat_input"])
        if self._beat is not None and self._clip_index == 0 and self._beat_input and self._beat is not snap["beat_ref"]:
            carry.append(self._beat_input)
        self._take_back(snap["clip"])
        self._restore(snap)
        self._cut_after_failure(snap, reason)
        return " ".join(carry)

    def _take_back(self, clip_no: int) -> None:
        """Clip `clip_no` will never air: what it was to tell the player's
        memory first goes with the next clip instead."""
        pending = self._on_air.pop(clip_no, None)
        if pending is not None:
            self._staged = pending[3] + self._staged

    def _snapshot(self, clip_no: int) -> dict:
        return {
            "clip": clip_no,
            "world_json": self._base_json, "landed": list(self._base_landed),
            "beat": self._beat.model_copy(deep=True) if self._beat is not None else None,
            "beat_ref": self._beat,
            "clip_index": self._clip_index, "beat_no": self._beat_no, "beat_input": self._beat_input,
            "plan_notes": list(self._plan_notes), "plan_meta": dict(self._plan_meta),
            "last_end_state": self._last_end_state, "last_beat": self._last_beat,
            "pending_note": self._pending_note, "pending_spawn": self._pending_spawn,
            "opening": self._opening, "epilogue": self._epilogue,
        }

    def _record_plan(self, clip_no: int, beat: BeatPlan, meta: dict) -> None:
        if self.film_dir is None:
            return
        path = self.film_dir / "plans.jsonl"
        record = {"clip": clip_no, "beat_no": self._beat_no,
                  "beat": beat.model_dump(mode="json"),
                  "input": self._beat_input or None, **meta}
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        except OSError:
            logger.exception("Could not write plan record to %s", path)

    def _record_editor(self, update, *, reason: str, at_clip: int, landed_at: int | None = None) -> None:
        if self.film_dir is None or update is None:
            return
        path = self.film_dir / "editor.jsonl"
        record = {"at_clip": at_clip, "reason": reason,
                  "update": update.model_dump(mode="json")}
        if landed_at is not None:
            record["landed_at"] = landed_at
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        except OSError:
            logger.exception("Could not write then record to %s", path)

    def _restore(self, snap: dict) -> None:
        """The world as of the clip before `snap`'s, with every Editor update
        landed since applied again (their player part landed once, and
        stays), and the beat as it was."""
        # Clip ids are never reused, not even a rolled-back clip's.
        clip_counter = self.world.clip_counter
        self.world = WorldModel.model_validate_json(snap["world_json"])
        self.world.clip_counter = max(clip_counter, self.world.clip_counter)
        self.history.truncate(self.world.history_count)
        landed = snap["landed"] + (self._base_landed if self._base_json is not snap["world_json"] else [])
        for update, at_clip in landed:
            apply_editor(self.world, self.history, update, at_clip=at_clip, quest=self.quest)
        self._base_json, self._base_landed = snap["world_json"], landed
        self._beat, self._clip_index, self._beat_no = snap["beat"], snap["clip_index"], snap["beat_no"]
        self._beat_input, self._plan_notes, self._plan_meta = snap["beat_input"], snap["plan_notes"], snap["plan_meta"]
        self._last_end_state, self._last_beat = snap["last_end_state"], snap["last_beat"]
        self._pending_note, self._pending_spawn = snap["pending_note"], snap["pending_spawn"]
        self._opening, self._epilogue = snap["opening"], snap["epilogue"]

    def _cut_after_failure(self, snap: dict, reason: str) -> None:
        beat = self._beat
        where = (f"The picture ends on: {self._last_end_state}" if self._last_end_state
                 else self._unplayed())
        if beat is not None:
            done, total = self._clip_index, len(beat.clips)
            self._pending_note = (
                f'Clip {done + 1} of the beat "{beat.intent}" never reached the player ({reason}); '
                f"it and the rest of the beat were dropped and the world is as it was before it. {where}"
            )
            self._last_beat = (beat.intent, done, total)
        self._beat, self._clip_index, self._pending_spawn = None, 0, None
        self._editor_notes.append(f"clip {snap['clip']}: {reason}; rolled back to before it and replanned")

    async def _emit(self, clip_no: int) -> Emitted:
        world = self.world
        beat = self._beat
        assert beat is not None and self._clip_index < len(beat.clips)
        i = self._clip_index
        spec = beat.clips[i]
        world.clip = clip_no
        first = i == 0
        text = self._beat_input if first else ""

        parent_clip_id = world.last_clip_id
        clip_id = world.next_clip_id()

        report = apply_clip(beat, i, world, clip_no=clip_no, quest=self.quest,
                            clip_seconds=self.shape.delivered_seconds)
        if self._epilogue and i == len(beat.clips) - 1:
            # The epilogue's last clip: once it airs, the playthrough is over.
            world.scoreboard.finished = True
            report.applied.append("the epilogue ends: the playthrough is finished")
        staged = [o.model_copy(update={"clip": clip_no}) for o in self._staged]
        heard = staged + [Outcome(inputs=ids, clip=clip_no, outcome=how, reason=why, beat=beat.intent)
                          for ids, how, why in report.outcomes if ids]
        prompt = compile_clip(beat, i, world, scene=self.quest.start.scene, opening=self._opening, clip_no=clip_no)
        self._opening = False
        duration = self.shape.delivered_seconds
        said = [f"{world.resolve(d.speaker).name}: {d.line}" for d in spec.dialogue]

        here = world.current_location()
        world.clips.append(ClipRecord(
            clip=clip_no,
            clip_id=clip_id,
            beat=self._beat_no,
            beat_intent=beat.intent,
            beat_clip=i + 1,
            beat_clips=len(beat.clips),
            input=text,
            taken=beat.input if first else "none",
            taken_why=beat.input_reason if first and text else "",
            ruling=beat.ruling.text() if first else "",
            waits=beat.ruling.waits_for_player,
            action=spec.action_text(),
            changes=list(report.applied),
            on_screen=list(spec.on_screen),
            end_state=spec.end_state,
            camera=" ".join(spec.camera_motion.split()) or "static",
            frame={f.entity: f.place() for f in spec.in_frame} or None,
            dialogue=said,
            location=here.id if here else "",
            duration=duration,
            time=world.scoreboard.seconds,
        ))
        world.trim_clips()
        world_json = world.model_dump_json()
        self._on_air[clip_no] = (world_json, world.clips[-1].model_dump_json(), heard, staged, world.history_count,
                                 world.scoreboard.finished)
        self._staged = []
        self._base_json, self._base_landed = world_json, []
        if first and self._pending_spawn is not None:
            reason, self._pending_spawn = self._pending_spawn, None
            self._spawn_editor(reason=reason, at_clip=clip_no)

        notes = self._plan_notes if first else []
        self._plan_notes = [] if first else self._plan_notes
        emitted = Emitted(
            clip=clip_no, clip_id=clip_id, parent_clip_id=parent_clip_id, prompt=prompt,
            action=spec.action_text(), end_state=spec.end_state, dialogue=said,
            on_screen=[e.name if (e := world.resolve(eid)) else eid for eid in spec.on_screen],
            camera=world.shot or beat.framing, motion=spec.camera_motion, duration=duration, input=text,
            notes=self._format_notes(beat, i, report, notes, first=first),
            overlay=overlay(world.scoreboard, self.quest, report.deeds),
        )

        self._last_end_state = spec.end_state
        self._clip_index += 1
        if self._clip_index >= len(beat.clips):
            self._last_beat = (beat.intent, len(beat.clips), len(beat.clips))
            self._beat = None
            self._clip_index = 0
        elif report.ended:
            # The quest ended mid-beat: what the beat planned after it is
            # dropped, and the epilogue starts from this clip's image.
            self._pending_note = (f'The beat "{beat.intent}" ended the quest in its clip {i + 1} of '
                                  f"{len(beat.clips)}; the rest of it was dropped. The picture ends on: "
                                  f"{spec.end_state}")
            self._last_beat = (beat.intent, i + 1, len(beat.clips))
            self._beat = None
            self._clip_index = 0
        return emitted

    # ── The player's memory ─────────────────────────────────────────

    def heard(self, text: str, on_air: int | None) -> int:
        """Record a player input as it arrives, with the clip on air then:
        what it showed, and who and what was in it or named by the input.
        Returns the input's id in the player's memory."""
        world = self.world
        shown = next((c for c in reversed(world.clips) if c.clip == on_air), None) if on_air else None
        entities = set(shown.on_screen) if shown is not None else set()
        entities |= world.mentions(text)
        line = self.memory.hear(text, clip=on_air or 0, during=shown.action if shown is not None else "",
                                entities=entities)
        return line.id

    async def commit(self, clip_no: int, last_frames: Path | None) -> bool:
        """Clip `clip_no` is on air: save the story as of it (with
        `last_frames`, the frames that continue it, for video), then record
        what it did with the player's inputs. False when there was nothing
        to commit (a clip rolled back, or one this engine did not emit)."""
        pending = self._on_air.pop(clip_no, None)
        if pending is None:
            return False
        world_json, clip_json, heard, _, history_count, finished = pending
        await asyncio.to_thread(self.playthrough.commit, clip_no, world_json, clip_json, last_frames,
                                history_upto=history_count, finished=finished)
        for record in heard:
            self.memory.add(record)
        return True

    def close(self) -> None:
        """The film stopped. An Editor run in flight is dropped: its work is
        redone after resuming, since nothing past the last aired clip is
        saved."""
        if self._editor_task is not None:
            self._editor_task.cancel()
            self._editor_task, self._editor_meta = None, None
        self.timing.write("llm_usage", writer=dict(self.llm_writer.usage), editor=dict(self.llm_editor.usage))

    # ── Editor clock ─────────────────────────────────────────────────

    def _trigger(self) -> str | None:
        if self.world.scoreboard.ended:
            return None     # the epilogue needs no more memory
        if self.world.clip - self.world.last_summary >= self.config.editor_every:
            return f"every {self.config.editor_every} clips"
        # The notebook was written before the player's latest input, and Writer
        # reads it at every beat: Editor rewrites it as soon as it may.
        if any(isinstance(r, Input) for r in self.memory.records[self._editor_upto:]):
            return "the player spoke"
        return None

    def _spawn_editor(self, *, reason: str, at_clip: int) -> None:
        snapshot = WorldModel.model_validate_json(self._on_air[at_clip][0]) if at_clip in self._on_air \
            else self.world.model_copy(deep=True)
        history = self.history.view(snapshot.history_count)
        upto = len(self.memory.records)
        self._editor_upto = upto

        async def _task():
            return await self._editor(at_clip, world=snapshot, history=history, upto=upto, mode="summary")

        self._editor_meta = (at_clip, reason, upto)
        self._editor_task = asyncio.create_task(_task())
        self._last_spawn = at_clip

    async def _run_editor_now(self, *, reason: str, at_clip: int) -> None:
        """The opening run: the only synchronous one."""
        self._last_spawn = at_clip
        upto = len(self.memory.records)
        self._editor_upto = upto
        update = await self._editor(at_clip, world=self.world, history=self.history.view(self.world.history_count),
                                  upto=upto, mode="opening")
        self._land(update, at_clip=at_clip, reason=reason, upto=upto)

    async def _editor(self, at_clip: int, *, world: WorldModel, history: History, upto: int,
                    mode: str) -> EditorUpdate | None:
        """One Editor run, its time and tokens in the timing log."""
        started, spent = time.monotonic(), dict(self.llm_editor.usage)
        update = None
        try:
            update = await editor_agent.run(
                world=world, history=history, memory=self.memory, quest=self.quest, upto=upto,
                llm=self.llm_editor, config=self.config, mode=mode, clip_seconds=self.shape.delivered_seconds,
            )
            return update
        finally:
            self.timing.write("editor_end", at_clip=at_clip, mode=mode, ok=update is not None,
                              editor_s=round(time.monotonic() - started, 4),
                              reply_chars=len(update.model_dump_json()) if update is not None else 0,
                              **{f"tokens_{k}": v - spent[k] for k, v in self.llm_editor.usage.items()})

    def _hold_reason(self, clip_no: int) -> str | None:
        task = self._editor_task
        if task is not None:
            spawned_at = self._editor_meta[0] if self._editor_meta else "?"
            return f"a run spawned at clip {spawned_at} is still in flight"
        gap = clip_no - self._last_spawn
        if gap < self.config.editor_min_gap:
            return f"{gap} clip(s) since the last run, minimum {self.config.editor_min_gap}"
        return None

    def _land_if_done(self, clip_no: int) -> None:
        task, meta = self._editor_task, self._editor_meta
        if task is None:
            return
        at_clip, reason, upto = meta or (self.world.clip, "?", 0)
        if not task.done():
            self._editor_notes.append(
                f"editor ({reason}, spawned at clip {at_clip}): still running; continuing with the current notebook",
            )
            return
        self._editor_task, self._editor_meta = None, None
        try:
            update = task.result()
        except Exception:
            logger.exception("Editor task failed; continuing with the current notebook")
            self._editor_notes.append("editor: task failed; notebook unchanged")
            return
        self._land(update, at_clip=at_clip, reason=reason, upto=upto, landed_at=clip_no)

    def _land(self, update: EditorUpdate | None, *, at_clip: int, reason: str, upto: int,
              landed_at: int | None = None) -> None:
        """Land an Editor update: the world's part (re-applied if the world is
        rolled back) and the player's part (landed once: their memory is
        never rolled back)."""
        if update is None:
            self._editor_notes.append(f"editor ({reason}): no update (parse failure)")
            return
        landed = apply_editor(self.world, self.history, update, at_clip=at_clip, quest=self.quest)
        landed += self.memory.land(update, self.world, at_clip=at_clip, seen=upto)
        self._base_landed.append((update, at_clip))
        self._record_editor(update, reason=reason, at_clip=at_clip, landed_at=landed_at)
        line = f"editor ({reason}): " + ("; ".join(landed) if landed else "nothing to land")
        if landed_at is not None and landed_at > at_clip + 1:
            line += f" · landed at clip {landed_at} (spawned at {at_clip})"
        if update.rationale.strip():
            line += f" · rationale: {update.rationale.strip()}"
        self._editor_notes.append(line)

    # ── The transcript ─────────────────────────────────────────────

    def _format_notes(self, beat: BeatPlan, index: int, report: Report, notes: list[str], *, first: bool) -> str:
        world = self.world
        meta = self._plan_meta
        out = ["**World**\n"]
        out.append(f"- Beat {self._beat_no} \"{beat.intent}\" · clip {index + 1} of {len(beat.clips)}")
        if first:
            out.append(f"- Ruling: {beat.ruling.text()}")
        board = world.scoreboard
        out.append(f"- Quest: {self.quest.clock.label(board.seconds)} · {self.quest.scoring.name} "
                   f"{board.score(self.quest)} · {board.outcome}"
                   + (f" ({board.outcome_why})" if board.ended and board.outcome_clip == world.clip else ""))
        if report.applied:
            out.append("- Applied: " + "; ".join(report.applied))
        else:
            out.append("- Applied: (no world change)")
        if report.warnings:
            out.append("- Warnings: " + "; ".join(report.warnings))
        present = ", ".join(e.line() for e in world.present_entities()) or "(nothing)"
        out.append(f"- Present: {present}")
        dormant = world.dormant_props()
        if dormant:
            out.append("- Dormant: " + ", ".join(f"{e.id} (clip {e.last_seen})" for e in dormant))
        if first and beat.input != "none":
            out.append(f"- Player: {beat.input}" + (f" ({beat.input_reason})" if beat.input_reason else ""))
        spec = beat.clips[index]
        if spec.dialogue:
            out.append("- Dialogue: " + " / ".join(f"{d.speaker}: {d.line}" for d in spec.dialogue))
        if first and meta.get("trigger"):
            out.append(f"- Editor spawned: {meta['trigger']}")
        for n in notes:
            out.append(f"- {n}")
        return "\n".join(out) + "\n"
