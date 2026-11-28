"""The app: the catalog of quests, the film page, and a film each time the
player begins or continues a quest.

`python main.py play` opens the player's saves and serves the page.
Nothing renders and no model is called until the player opens a quest
and presses Begin (a new playthrough) or Continue (the one they stopped).
The film plays until the player stops it, the quest's epilogue has
played, nobody has steered for a while (the idle pause: typing continues
it), no page has been open for PAGELESS_STOP_S seconds, it has played
`--clips` clips or it fails. A finished playthrough shows its end card;
Restart or Play again begins a new one. Ctrl+C ends the session; the
playthrough is saved as of the clip on air.

One player per session, as the first version runs on the player's own
computer; the session is one object, so serving several later means one
of these each.
"""

from __future__ import annotations

import asyncio
import logging
import mimetypes
from pathlib import Path

from src import intro
from src.agents.writer import WriterFailed
from src.i2v.ltxv import ReferenceRefused
from src.i2v.shape import ClipShape, RendererNotReady
from src.models.config import Config
from src.models.quest import Quest, QuestError, Reality, span
from src.playthrough import Playthrough, SavesError
from src.preflight import check_quest, check_setup
from src.runner import run_live
from src.saves import Saves
from src.story.scoreboard import overlay
from src.story.world import WorldModel
from src.util.media import last_frame_png
from src.web import WebScreen

logger = logging.getLogger(__name__)

# A film nobody is watching stops after this long without a page open, so
# a closed tab does not keep it running (and calling Writer). It says nothing
# about the player: nothing of it reaches the story or their memory.
PAGELESS_STOP_S = 60.0
ON_FILM = ("starting", "playing")


class App:
    """One session of the player's saves. `quest` is the quest the page has
    open (None: the catalog) and `playthrough` its current playthrough (None
    until the first Begin). `film` is where it is: `stopped` (the page
    offers Begin or Continue), `starting` (set up, checked), `playing`,
    `paused` (the film paused itself because nobody was steering; typing
    continues it) or `ended` (the epilogue has played: the playthrough is
    over); `notice` what the page says about the last film (empty: nothing
    to say)."""

    def __init__(self, *, config: Config, saves: Saves, realities: dict[str, Reality], log_dir: Path | str,
                 host: str, port: int, max_clips: int | None = None) -> None:
        self.config = config
        self.saves = saves
        self.realities = realities
        self.quests = {qid: q for r in realities.values() for qid, q in r.quests.items()}
        self.log_dir = Path(log_dir)
        self.max_clips = max_clips
        self.screen = WebScreen(host=host, port=port, app=self)
        self.quest: Quest | None = None
        self.playthrough: Playthrough | None = None
        self.film = "stopped"
        self.notice = ""
        self._requests: asyncio.Queue[str] = asyncio.Queue()
        self._film: asyncio.Task | None = None
        self._stop_asked = False
        self._pageless: asyncio.TimerHandle | None = None
        self._pageless_stop = False
        # The still last drawn from the saved frames, by their file and time.
        self._still: tuple[tuple[str, float], bytes] | None = None

    async def run(self) -> None:
        await self.screen.serve()
        print("Pick a quest on that page and press Begin. Ctrl+C ends the session.", flush=True)
        try:
            while True:
                first_input = await self._requests.get()
                await self._play(first_input)
        finally:
            await self.screen.close()

    # ── What the page asks ──────────────────────────────────────────

    def catalog(self) -> list[dict]:
        """One card per reality (its title, premise and picture), each with a
        card per quest in it: its title, premise and picture, the player's
        best score and how many playthroughs they finished, and whether one
        is under way."""
        out = []
        for reality in self.realities.values():
            cards = []
            for quest in reality.quests.values():
                standing = self.saves.standing(quest.id)
                current = standing.current
                cards.append({"id": quest.id, "title": quest.title, "premise": quest.premise,
                              "still": quest.still_image() is not None, "score_name": quest.scoring.name,
                              "best": standing.best, "finished": standing.scores,
                              "under_way": current is not None and current.clip > 0 and not current.finished})
            out.append({"id": reality.id, "title": reality.title, "premise": reality.premise,
                        "still": reality.still_image() is not None, "quests": cards})
        return out

    def reality_still(self, reality_id: str) -> tuple[Path, str] | None:
        """A reality's card picture."""
        reality = self.realities.get(reality_id)
        path = reality.still_image() if reality is not None else None
        return (path, _image_type(path)) if path is not None and path.exists() else None

    def status(self) -> dict:
        """Where the session is, for the page: the open quest (None: the
        catalog), the film, the picture or words the playthrough stopped on,
        what is shown over it, and the end card once it is over."""
        out: dict = {"quest": None, "film": self.film, "notice": self.notice}
        quest = self.quest
        if quest is None:
            return out
        p = self.playthrough
        world = p.world if p is not None else WorldModel.from_quest(quest)
        last = p.last if p is not None else None
        out.update({
            "quest": quest.id, "title": quest.title, "reality": quest.reality, "reality_id": quest.id.split("/")[0],
            "briefing": quest.briefing, "protagonist": quest.protagonist.name,
            "intro": bool(self._intro(quest, p)), "intro_skippable": self.saves.intro_seen(quest.id),
            "clip": last.clip if last else 0, "still": self.config.video_enabled,
            "last": last.action if last else "",
            "overlay": overlay(world.scoreboard, quest).model_dump(),
            "best": self.saves.standing(quest.id).best,
            "end": self._end_card(p) if p is not None and p.finished else None,
        })
        return out

    def _end_card(self, p: Playthrough) -> dict:
        """The end card: won or lost and why, the final score with every
        deed, and the story time taken."""
        record = p.score()
        board = p.world.scoreboard
        deeds = record.deeds if record is not None else board.deeds
        return {"outcome": board.outcome, "why": board.outcome_why, "score_name": p.quest.scoring.name,
                "score": record.score if record is not None else board.score(p.quest),
                "win": p.quest.scoring.win if board.outcome == "won" else 0,
                "deeds": [d.label() for d in deeds], "time": span(board.outcome_at),
                "number": p.manifest.number}

    def still(self, quest_id: str | None = None) -> tuple[Path | bytes, str] | None:
        """A picture for the page: the catalog card of quest `quest_id`, or
        else the picture the open playthrough stopped on (the last of the
        frames saved with the last clip seen, or the quest's first picture
        before the first)."""
        if quest_id is not None:
            quest = self.quests.get(quest_id)
            path = quest.still_image() if quest is not None else None
            return (path, _image_type(path)) if path is not None and path.exists() else None
        if not self.config.video_enabled or self.quest is None:
            return None
        frames = self.playthrough.last_frames if self.playthrough is not None else None
        if frames is None:
            path = self.playthrough.start_image() if self.playthrough is not None else self.quest.reference_image()
            path = path or self.quest.still_image()
            return (path, _image_type(path)) if path is not None and path.exists() else None
        try:
            key = (str(frames), frames.stat().st_mtime)
        except OSError:
            return None
        if self._still is None or self._still[0] != key:
            try:
                self._still = (key, last_frame_png(frames))
            except Exception as exc:
                logger.warning("No still of the saved frames: %s", exc)
                return None
        return self._still[1], "image/png"

    def open_quest(self, quest_id: str | None) -> tuple[int, str] | None:
        """The page opens a quest (None: back to the catalog): refused while
        a film is on."""
        if self.film in ON_FILM:
            return 409, "a film is playing; stop it first"
        if quest_id is not None and quest_id not in self.quests:
            return 404, "no such quest"
        self.quest, self.playthrough, self.notice = None, None, ""
        self.film = "stopped"
        if quest_id is not None:
            self.quest = self.quests[quest_id]
            try:
                self.playthrough = self.saves.playthrough(quest_id)
            except (SavesError, QuestError, OSError) as exc:
                self.notice = f"Your playthrough of this quest cannot be read: {exc}. Restart begins a new one."
            if self.playthrough is not None and self.playthrough.finished:
                self.film = "ended"
        self.screen.status_changed()
        return None

    def play(self, first_input: str = "") -> tuple[int, str] | None:
        """The player pressed Begin or Continue, or typed `first_input` into
        a paused film: refused (a status and why) with no quest open, while
        a film is already on, or once the playthrough is over."""
        if self.quest is None:
            return 409, "no quest is open"
        if self.film == "ended":
            return 409, "this playthrough is over; Play again begins a new one"
        if self.film not in ("stopped", "paused"):
            return 409, "the film is already playing"
        self.film, self.notice, self._stop_asked, self._pageless_stop = "starting", "", False, False
        self._requests.put_nowait(first_input)
        self.screen.status_changed()
        return None

    def restart(self) -> tuple[int, str] | None:
        """Restart, or Play again after the end card: a new playthrough of
        the open quest replaces the current one. Refused while a film is on."""
        if self.quest is None:
            return 409, "no quest is open"
        if self.film in ON_FILM:
            return 409, "a film is playing; stop it first"
        try:
            self.playthrough = self.saves.begin(self.quest)
        except (SavesError, QuestError, OSError) as exc:
            return 500, f"a new playthrough could not begin: {exc}"
        self.film, self.notice = "stopped", ""
        self.screen.status_changed()
        return None

    def skip_intro(self) -> tuple[int, str] | None:
        """The player skips the rest of the intro: only once they have
        watched it to its end before."""
        if self.film not in ON_FILM or self.quest is None:
            return 409, "no film is playing"
        if not self.saves.intro_seen(self.quest.id):
            return 409, "the intro can be skipped once it has been watched"
        self.screen.skip_intro()
        return None

    def stop(self) -> None:
        """The film ends, saved as of the clip on air."""
        self._stop_asked = True
        if self._film is not None:
            self._film.cancel()

    def pages_changed(self, pages: int) -> None:
        """A page connected or went away. With none left a film stops after
        PAGELESS_STOP_S, unless one comes back first."""
        if pages > 0 or self.film not in ON_FILM:
            if self._pageless is not None:
                self._pageless.cancel()
                self._pageless = None
            return
        if self._pageless is None:
            self._pageless = asyncio.get_running_loop().call_later(PAGELESS_STOP_S, self._nobody_watching)

    def _nobody_watching(self) -> None:
        self._pageless = None
        if self.film in ON_FILM:
            logger.info("No page has been open for %.0f s; stopping the film", PAGELESS_STOP_S)
            self._pageless_stop = True
            self.stop()

    # ── A film ──────────────────────────────────────────────────────

    async def _play(self, first_input: str = "") -> None:
        quest = self.quest
        assert quest is not None
        try:
            if self.playthrough is None:
                self.playthrough = self.saves.begin(quest)
            else:
                # From disk: nothing a film prepared beyond the screen carries over.
                self.playthrough.reload()
        except (SavesError, QuestError, OSError, ValueError) as exc:
            self._back(f"Could not open your playthrough: {exc}")
            return
        playthrough = self.playthrough
        findings = check_setup(self.config, probe_server=False) + check_quest(
            self.config, playthrough.quest,
            continues=playthrough.intro_frames() is not None or playthrough.last_frames is not None)
        errors = [f.message for f in findings if f.level == "error"]
        if errors:
            self._back("The film cannot start: " + " ".join(errors))
            return
        if self._stop_asked:
            self._back("")
            return
        self.film = "playing"
        self.screen.status_changed()
        self.pages_changed(self.screen.pages)
        opening = self._intro(quest, playthrough)

        def intro_end(completed: bool) -> None:
            if completed:
                self.saves.mark_intro_seen(quest.id)
                self.screen.status_changed()

        film = asyncio.create_task(run_live(config=self.config, playthrough=playthrough, log_dir=self.log_dir,
                                            screen=self.screen, max_clips=self.max_clips, first_input=first_input,
                                            intro=opening, on_intro_end=intro_end))
        self._film = film
        try:
            await asyncio.wait({film})
        except asyncio.CancelledError:
            # The session ends (Ctrl+C): the film saves as of the clip on air first.
            film.cancel()
            await asyncio.gather(film, return_exceptions=True)
            raise
        finally:
            self._film = None
        exc = None if film.cancelled() else film.exception()
        ended = film.result() if not film.cancelled() and exc is None else ""
        self._reload()
        if playthrough.finished:
            # The epilogue's last clip aired and was saved.
            self._back("", film="ended")
        elif ended == "paused" and not self._stop_asked and self.screen.has_input():
            # The player typed while the pause was settling: the film goes on
            # at once, and what they typed is owed to it.
            self._back("", film="paused")
            self.play()
        elif ended == "paused" and not self._stop_asked:
            self._back("Paused: nobody was steering. Type to continue.", film="paused")
        elif isinstance(exc, (RendererNotReady, ReferenceRefused)):
            self._back(f"The film cannot start: {exc}")
        elif isinstance(exc, WriterFailed):
            self._back(f"The film stopped. {exc}. Your playthrough is saved as of the clip on screen; "
                       "Continue goes on from there.")
        elif exc is not None:
            logger.error("The film stopped", exc_info=exc)
            self._back(f"The film stopped: {exc}")
        elif self._pageless_stop:
            self._back(f"The film stopped after {PAGELESS_STOP_S:.0f} s with no page open; "
                       "your playthrough is saved as of the clip on air.")
        else:
            self._back("")

    def _intro(self, quest: Quest, playthrough: Playthrough | None) -> list:
        """What a playthrough's first film plays before live play: the
        quest's rendered intro, when the playthrough began from it (video),
        or its words (text); nothing once the playthrough has a clip."""
        if quest.intro is None or (playthrough is not None and playthrough.last is not None):
            return []
        shape = ClipShape.from_config(self.config)
        if not self.config.video_enabled:
            return intro.playables(quest, video=False, seconds=shape.delivered_seconds)
        made = intro.frames(quest)
        # Before the first Begin, what a playthrough beginning now would play.
        began = playthrough.intro_frames() if playthrough is not None else made
        if began is None or made is None or began.read_bytes() != made.read_bytes():
            return []
        return intro.playables(quest, video=True, seconds=shape.delivered_seconds,
                               overlap_seconds=shape.overlap_seconds)

    def _reload(self) -> None:
        """The playthrough as saved, for what the page shows between films."""
        if self.playthrough is None:
            return
        try:
            self.playthrough.reload()
        except (SavesError, OSError, ValueError) as exc:
            logger.warning("Could not read the playthrough back: %s", exc)

    def _back(self, notice: str, *, film: str = "stopped") -> None:
        self.film, self.notice = film, notice
        if notice:
            print(notice, flush=True)
        self.pages_changed(self.screen.pages)
        self.screen.status_changed()


def _image_type(path: Path) -> str:
    return mimetypes.guess_type(path.name)[0] or "image/png"
