"""Entry point.

    python main.py check                     # the setup, the quests and your saves, without paid calls
    python main.py play                      # the catalog in the browser: pick a quest, Begin or
                                             # Continue
    python main.py adopt saves.incoming      # take back a copy of your saves (from the GPU box)
    python main.py intro status              # a quest's intro: show its prompts, render takes of a
                                             # clip on the LTX-2.5 server, keep the best (src/intro.py)

`--config configs/text.yaml` is a testing tool, not for players: the
quests as text, no GPU, in their own test saves (logs/test-saves), never
the player's.
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import sys
from pathlib import Path

from dotenv import load_dotenv

from src import intro
from src.app import App
from src.i2v.shape import DEFAULT_FPS
from src.models.config import Config
from src.models.quest import QuestError, catalog, load_quest
from src.playthrough import SavesError
from src.preflight import check_quest, check_setup
from src.saves import Saves, adopt, describe_saves

DEFAULT_CONFIG = Path("configs/video.yaml")
DEFAULT_REALITIES = Path("realities")
DEFAULT_LOG_DIR = Path("logs")
DEFAULT_SAVES = Path("saves")
TEST_SAVES = DEFAULT_LOG_DIR / "test-saves"
SAVES_HELP = f"the saves folder (default {DEFAULT_SAVES}; text mode: {TEST_SAVES})"
REALITIES_HELP = f"the folder of reality folders, each with its quests (default {DEFAULT_REALITIES})"


def setup_logging(verbose: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if not verbose:
        for noisy in ("httpx", "httpcore", "openai"):
            logging.getLogger(noisy).setLevel(logging.WARNING)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Artificial Realities: worlds and their quests, each a film made "
                                                 "while you play")
    sub = parser.add_subparsers(dest="command", required=True)

    play = sub.add_parser("play", help="Open the catalog in the browser: pick a quest, Begin or Continue")
    play.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    play.add_argument("--saves", type=Path, default=None, help=SAVES_HELP)
    play.add_argument("--realities", type=Path, default=DEFAULT_REALITIES, help=REALITIES_HELP)
    play.add_argument("--quest", default=None, help="open this quest (its id, REALITY/QUEST) instead of the catalog")
    play.add_argument("--log-dir", type=Path, default=DEFAULT_LOG_DIR)
    play.add_argument("--host", default="127.0.0.1",
                      help="The page's bind address (default 127.0.0.1: this computer only; the page has no login)")
    play.add_argument("--port", type=int, default=8765, help="The page's port (0 = any free port)")
    play.add_argument("--clips", type=int, default=None,
                      help="End each film after this many clips (default: when you stop it)")
    play.add_argument("-v", "--verbose", action="store_true")

    check = sub.add_parser("check", help="Check the setup, the quests and your saves without paid calls")
    check.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    check.add_argument("--saves", type=Path, default=None, help=SAVES_HELP)
    check.add_argument("--realities", type=Path, default=DEFAULT_REALITIES, help=REALITIES_HELP)
    check.add_argument("-v", "--verbose", action="store_true")

    take = sub.add_parser("adopt", help="Make a copy of your saves brought back from another machine yours, "
                                        "if they are the same saves and behind in no quest")
    take.add_argument("incoming", type=Path, help="the copy, next to the saves folder (saves.incoming)")
    take.add_argument("--saves", type=Path, default=DEFAULT_SAVES)
    take.add_argument("-v", "--verbose", action="store_true")

    made = sub.add_parser("intro", help="Make a quest's intro: show its prompts, render takes of a clip on the "
                                        "LTX-2.5 server, keep the best")
    made.add_argument("action", choices=("status", "show", "render", "keep"),
                      help="status: what is kept; show: each clip's prompt; render: --takes more takes of "
                           "--clip; keep: keep --take of --clip")
    made.add_argument("--quest", type=Path, default=DEFAULT_REALITIES / "bramblemoor" / "quests" / "dragon",
                      help="the quest's folder (realities/REALITY/quests/QUEST)")
    made.add_argument("--clip", type=int, default=1)
    made.add_argument("--takes", type=int, default=3)
    made.add_argument("--take", type=int, default=None)
    made.add_argument("--config", type=Path, default=DEFAULT_CONFIG,
                      help="the video config whose server, clip length and settings the intro is rendered with")
    made.add_argument("-v", "--verbose", action="store_true")

    return parser


def load_config(args: argparse.Namespace) -> Config:
    """The run's config, or SystemExit with what is wrong."""
    try:
        return Config.from_yaml(args.config)
    except Exception as exc:
        raise SystemExit(f"Cannot load the config {args.config}: {exc}") from None


def saves_path(args: argparse.Namespace, config: Config) -> Path:
    """The saves a config plays: the player's for video; for text, a testing
    tool, test saves that are never the player's."""
    if config.video_enabled:
        return args.saves or DEFAULT_SAVES
    path = args.saves or TEST_SAVES
    if path.resolve() == DEFAULT_SAVES.resolve():
        raise SystemExit(f"Text mode is a testing tool and never plays the player's saves; "
                         f"it uses {TEST_SAVES} (or another --saves)")
    return path


def cmd_check(args: argparse.Namespace) -> int:
    config = load_config(args)
    root = saves_path(args, config)
    kind = "video" if config.video_enabled else "text"
    print(f"Setup check for {args.config} (no paid calls):")
    _, quests, problems = catalog(args.realities)
    found: list[tuple[str, str]] = [("error", p) for p in problems]
    if not quests:
        found.append(("error", f"no quest in {args.realities}"))
    try:
        saves = describe_saves(root)
    except (SavesError, QuestError, OSError) as exc:
        saves = None
        found.append(("error", f"the saves in {root} cannot be read: {exc}"))
    else:
        if saves is None:
            found.append(("ok", f"no saves in {root} yet: the first Begin makes them"))
        elif saves[0].kind != kind:
            found.append(("error", f"{root} holds {saves[0].kind} saves; {args.config} plays {kind}"))
        else:
            found.append(("ok", f"saves in {root}: " + (", ".join(
                f"{q} ({s.scores} finished" + (f", best {s.best}" if s.best is not None else "")
                + (f", playthrough {s.current.number} at clip {s.current.clip}" if s.current else "") + ")"
                for q, s in saves[1].items()) or "no quest played yet")))
    setup = check_setup(config, probe_server=True)
    found += [(f.level, f.message) for f in setup]
    ready = not any(f.level == "error" and "LTX-2.5 server" in f.message for f in setup)
    for quest in quests.values():
        found += [(f.level, f.message) for f in check_quest(config, quest, probe_server=ready)]
    for level, message in found:
        print(f"  {level:<8}{message}")
    errors = sum(level == "error" for level, _ in found)
    print(f"{errors} problem(s) to fix before `python main.py play`." if errors else "Ready to play.")
    return 1 if errors else 0


async def cmd_play(args: argparse.Namespace) -> int:
    config = load_config(args)
    root = saves_path(args, config)
    realities, quests, problems = catalog(args.realities)
    for problem in problems:
        print(f"Left out: {problem}", file=sys.stderr)
    if not quests:
        print(f"No quest to play in {args.realities}.", file=sys.stderr)
        return 1
    if args.quest is not None and args.quest not in quests:
        print(f"No quest {args.quest!r} in {args.realities} (there are: {', '.join(quests)}).", file=sys.stderr)
        return 1
    try:
        saves = Saves.open(root, kind="video" if config.video_enabled else "text")
    except (SavesError, OSError) as exc:
        print(f"Cannot open the saves in {root}: {exc}", file=sys.stderr)
        return 1
    try:
        # The page needs none of this; a film does, and is refused without it.
        findings = check_setup(config, probe_server=False)
        findings += [f for q in quests.values() for f in check_quest(config, q)]
        errors = {f.message for f in findings if f.level == "error"}
        if errors:
            print("The page opens, but these keep a film from playing until they are fixed:",
                  *(f"  - {e}" for e in sorted(errors)), sep="\n", file=sys.stderr)
            print(f"`python main.py check --config {args.config}` checks the whole setup.", file=sys.stderr)
        app = App(config=config, saves=saves, realities=realities, log_dir=args.log_dir, host=args.host,
                  port=args.port, max_clips=args.clips)
        if args.quest is not None:
            app.open_quest(args.quest)
        await app.run()
    finally:
        saves.close()
    return 0


def cmd_adopt(args: argparse.Namespace) -> int:
    try:
        print(adopt(args.incoming, args.saves))
    except (SavesError, QuestError, OSError) as exc:
        print(f"Kept your saves as they were: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_intro(args: argparse.Namespace) -> int:
    try:
        quest = load_quest(args.quest)
        if quest.intro is None:
            print(f"Quest {quest.id} has no `intro` in its quest file.", file=sys.stderr)
            return 1
        if args.action == "status":
            print(*intro.status(quest), sep="\n")
        elif args.action == "show":
            for n, prompt in enumerate(intro.prompts(quest), start=1):
                print(f"── clip {n}\n{prompt}\n")
        else:
            config = load_config(args)
            if not config.video_enabled:
                print(f"{args.config} renders no video; the intro is made with the video config.", file=sys.stderr)
                return 1
            if args.action == "render":
                intro.render_takes(quest, config, args.clip, max(1, args.takes))
            else:
                if args.take is None:
                    print("Say which take to keep: --take N.", file=sys.stderr)
                    return 1
                print(*intro.keep(quest, args.clip, args.take, fps=DEFAULT_FPS), sep="\n")
    except (QuestError, intro.IntroError, OSError) as exc:
        print(f"The intro: {exc}", file=sys.stderr)
        return 1
    return 0


def main() -> None:
    # .env fills in what the shell has not set; the shell's values win.
    load_dotenv(override=False)
    args = build_parser().parse_args()
    setup_logging(args.verbose)
    if args.command == "check":
        sys.exit(cmd_check(args))
    if args.command == "adopt":
        sys.exit(cmd_adopt(args))
    if args.command == "intro":
        sys.exit(cmd_intro(args))
    try:
        sys.exit(asyncio.run(cmd_play(args)))
    except KeyboardInterrupt:
        print("\nThe session ended; your playthrough is saved as of the last clip you saw.")


if __name__ == "__main__":
    main()
