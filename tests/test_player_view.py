"""The research transcript carries a header. The player view comes from events."""

import pytest

from lab import __main__ as cli
from lab.record import Recorder, new_run_dir, player_steps, player_view


def test_show_player_view_keeps_completed_steps_only(runs, monkeypatch, capsys):
    run = new_run_dir("private-condition")
    rec = Recorder(run)
    rec.manifest({"id": run.name})
    rec.transcript("# Private experiment\n")
    rec.step = 1
    rec.event("genesis", truth="Private detail.")
    rec.event("output", text="You are at the gate.")
    rec.step = 2
    rec.event("input", texts=["Look.", "Ask about the packet."])
    rec.event("output", text="It holds saffron.")
    rec.step = 3
    rec.event("input", texts=["Wait."])
    rec.summary({"steps": 2, "stop": "interrupted"})

    monkeypatch.setattr(cli, "load_dotenv", lambda *_: None)
    monkeypatch.setattr("sys.argv", ["lab", "show", run.name, "--player-view"])
    cli.main()
    assert capsys.readouterr().out == (
        "## Step 1\n\nYou are at the gate.\n\n## Step 2\n\n"
        "> **Player:** Look.\n\n> **Player:** Ask about the packet.\n\nIt holds saffron.\n"
    )
    monkeypatch.setattr("sys.argv", ["lab", "show", run.name])
    cli.main()
    full = capsys.readouterr().out
    assert "Private experiment" in full and "interrupted" in full


@pytest.mark.parametrize("missing", ["input", "output"])
def test_gaps_leave_an_earlier_prefix_readable(runs, missing):
    run = new_run_dir("damaged")
    rec = Recorder(run)
    rec.step = 1
    rec.event("output", text="A stranger waves.")
    rec.step = 2
    rec.event("input", texts=["Wave back."])
    rec.event("output", text="She smiles.")
    rec.summary({"steps": 2})
    log = run / "events.jsonl"
    first, typed, shown = log.read_bytes().splitlines(keepends=True)
    log.write_bytes(first + (shown if missing == "input" else typed))
    with pytest.raises(SystemExit, match="gap|missing"):
        player_view(run)
    assert player_steps(run, through=1) == [{"step": 1, "typed": [], "text": "A stranger waves."}]
