"""Measure a Generative Agents day from its saved files, ours or theirs.

    python -m lab.ga.analyze RUN [--json OUT] [--print plans,chats,thoughts]

RUN is a run id in runs/, a run folder, or one of their saved simulation
folders. Everything here is counted from their own files (the personas'
memory, scratch and movement/) plus, for our runs, events.jsonl. Nothing
calls a model. The measures are instruments with blind spots: say which
when citing them.

- memory: nodes by kind. "Noise" is an event whose subject is an object
  ("bed is idle", "desk is being used") or anyone idle; the rest are
  people's actions, chats and thoughts.
- thoughts: reflections and conversation notes, with exact and near
  repeats (same words after normalising; word-set Jaccard >= 0.7). The
  word measure does not depend on the embedding model, so ours and theirs
  compare.
- self: thoughts that call the persona a customer, regular or employee
  of a place their own description says they own or run (pattern match).
- party: for each person but the host, the first memory that mentions
  the party or Valentine's Day, and what kind of memory it is.
- place: for each action, whether the place named in the action text
  ("having lunch at Hobbs Cafe") is the area the action was given, and,
  once the person has arrived, whether the tile they stand on is in that
  area; counted over steps.
- chats: every conversation, with its turns.
- fallbacks: our runs only, from events.jsonl.
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np

from lab.ga.view import maze, resolve

ALIASES = {  # words in an action that name an area of the_ville
    "hobbs cafe": "Hobbs Cafe", "the cafe": "Hobbs Cafe", "café": "Hobbs Cafe",
    "library": "Oak Hill College", "oak hill college": "Oak Hill College", "classroom": "Oak Hill College",
    "the college": "Oak Hill College", "campus": "Oak Hill College",
    "rose and crown": "The Rose and Crown Pub", "the pub": "The Rose and Crown Pub",
    "johnson park": "Johnson Park", "the park": "Johnson Park",
    "willows market": "The Willows Market and Pharmacy", "pharmacy": "The Willows Market and Pharmacy",
    "grocery": "The Willows Market and Pharmacy", "supply store": "Harvey Oak Supply Store",
    "harvey oak": "Harvey Oak Supply Store",
}


def sim_of(path: Path) -> Path:
    if (path / "personas").is_dir():
        return path
    sims = [d for d in (path / "storage").glob("*") if (d / "movement").is_dir()]
    if not sims:
        raise SystemExit(f"no simulation under {path}")
    # a continued run also holds the saved sim it started from: take the furthest
    return max(sims, key=lambda d: json.loads((d / "reverie" / "meta.json").read_text())["step"])


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9 ]", "", text.lower()).strip()


def words(text: str) -> set[str]:
    return set(norm(text).split())


def load_nodes(persona_dir: Path) -> list[dict]:
    nodes = json.loads((persona_dir / "bootstrap_memory" / "associative_memory" / "nodes.json").read_text())
    return sorted(nodes.values(), key=lambda n: n["node_count"])


def memory(nodes: list[dict]) -> dict:
    c = Counter()
    for n in nodes:
        if n["type"] == "event":
            obj_subject = ":" in n["subject"]
            idle = n["predicate"] == "is" and n["object"] == "idle"
            c["event: object state" if obj_subject else "event: person idle" if idle else "event: person acting"] += 1
        else:
            c[n["type"]] += 1
    total = sum(c.values())
    noise = c["event: object state"] + c["event: person idle"]
    return {"total": total, **dict(c), "noise": noise, "noise_share": round(noise / total, 3) if total else 0}


def thoughts(nodes: list[dict]) -> dict:
    ts = [n for n in nodes if n["type"] == "thought" and n["predicate"] != "plan"]
    kinds = Counter("conversation planning note" if n["description"].startswith("For ") and "'s planning:" in
                    n["description"] else "reflection" for n in ts)
    seen, exact, near = {}, 0, 0
    kept: list[set[str]] = []
    for n in ts:
        key = norm(n["description"])
        if key in seen:
            exact += 1
            continue
        seen[key] = n
        w = words(n["description"])
        if any(len(w & k) / max(len(w | k), 1) >= 0.7 for k in kept):
            near += 1
        kept.append(w)
    blank = sum(1 for n in ts if "this is blank" in n["description"])
    return {"thoughts": len(ts), **dict(kinds), "exact_repeats": exact, "near_repeats": near,
            "distinct": len(ts) - exact - near, "this_is_blank": blank}


def sha(text: str) -> str:
    """As ga_hook.sha: the key of a vector in a run's embeddings.jsonl."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:20]


def load_vectors(run: Path) -> dict[str, np.ndarray]:
    """sha -> vector from a run's embeddings.jsonl (ga_hook writes one per text embedded)."""
    out = {}
    path = run / "embeddings.jsonl"
    if path.exists():
        for line in path.open():
            r = json.loads(line)
            out[r["sha"]] = np.frombuffer(base64.b64decode(r["f32"]), dtype=np.float32)
    return out


def semantic_repeats(nodes: list[dict], vectors: dict[str, np.ndarray], after: str,
                     levels=(0.9, 0.95)) -> dict | None:
    """Share of thoughts (not plans) made after `after` whose embedding is
    within cosine `level` of an earlier thought. vectors: sha of the text as
    their get_embedding sends it -> vector, all from one embedding model."""
    ts = [n for n in nodes if n["type"] == "thought" and n["predicate"] != "plan" and n["created"] > after]
    seen: list[np.ndarray] = []
    hits = Counter()
    for n in ts:
        v = vectors.get(sha(n["embedding_key"].replace("\n", " ") or "this is blank"))
        if v is None:
            return None
        v = v / np.linalg.norm(v)
        best = max((float(v @ u) for u in seen), default=0.0)
        for lv in levels:
            hits[lv] += best >= lv
        seen.append(v)
    return {"thoughts": len(ts), **{f">={lv}": round(hits[lv] / len(ts), 3) if ts else 0 for lv in levels}}


def self_view(nodes: list[dict], scratch: dict) -> dict:
    """Thoughts that cast an owner as a customer or employee of their own place."""
    learned = scratch.get("learned", "") + " " + scratch.get("daily_plan_req", "")
    owned = [a for a in ("Hobbs Cafe", "The Rose and Crown Pub", "Harvey Oak Supply Store",
                         "The Willows Market and Pharmacy", "Willows Market")
             if re.search(rf"(owner|owns|runs|manager|manages|opens)[^.]*{a}", learned)]
    if not owned:
        return {}
    first = scratch["first_name"]
    out = Counter()
    examples = []
    for n in nodes:
        if n["type"] != "thought" or n["predicate"] == "plan":
            continue
        d = n["description"]
        for place in owned:
            if place not in d:
                continue
            for word in ("regular", "customer", "employee", "patron", "visitor", "frequent"):
                if re.search(rf"\b({first}|{scratch['name']})\b (is|was|has been|seems to be|appears to be)"
                             rf"( not)?( an?| the)?( [\w-]+){{0,3}} {word}", d, re.I):
                    out[word] += 1
                    examples.append(d)
                    break
    return {"owns": owned, **dict(out), "examples": examples[:6]}


def party(all_nodes: dict[str, list[dict]], host: str = "Isabella Rodriguez") -> dict:
    out = {}
    for name, nodes in all_nodes.items():
        if name == host:
            continue
        first = next((n for n in nodes if re.search(r"party|valentine", n["description"], re.I)
                      and n["created"] > "2023-02-13 00:00:01"), None)
        heard = [n for n in nodes if n["type"] == "chat" and re.search(r"party|valentine", n["description"], re.I)]
        out[name] = {"knows": first is not None,
                     "first": first and {"created": first["created"], "type": first["type"],
                                         "description": first["description"][:200]},
                     "chats_mentioning": len(heard)}
    return out


def chats(all_nodes: dict[str, list[dict]]) -> list[dict]:
    out, seen = [], set()
    for name, nodes in all_nodes.items():
        for n in nodes:
            if n["type"] != "chat":
                continue
            turns = n.get("filling") or []  # each side stores the same chat, seconds apart
            key = (tuple(sorted([n["subject"], n["object"]])), json.dumps(turns[:1]))
            if key in seen:
                continue
            seen.add(key)
            out.append({"created": n["created"], "between": [n["subject"], n["object"]],
                        "summary": n["description"], "turns": n.get("filling") or []})
    return sorted(out, key=lambda c: c["created"])


def others_home(name: str, *places: str) -> str:
    """The owner if one of these place names is someone else's home
    ("Isabella Rodriguez's apartment", "Klaus Mueller's room"); a family
    house counts as one's own when the surname is one's own."""
    for place in places:
        if "'s " not in place:
            continue
        owner = place.split("'s ")[0]
        if not owner[:1].isupper():  # the dorm's "man's bathroom" is shared
            continue
        if owner == name or owner.split()[0] in name.split()[1:]:
            return ""
        return place
    return ""


def place_check(sim: Path, m) -> dict:
    """Steps in which an action names another area than the one it was
    given, steps in which someone who has stopped moving stands outside
    the area of their action, and steps spent in someone else's home."""
    moves = sorted((sim / "movement").glob("*.json"), key=lambda f: int(f.stem))
    named_other, named, stopped_out, stopped, total = Counter(), Counter(), Counter(), Counter(), Counter()
    elsewhere, homes = Counter(), {}
    examples: dict[str, list[str]] = {}
    prev: dict[str, list[int]] = {}
    for f in moves:
        mv = json.loads(f.read_text())
        for name, p in mv["persona"].items():
            desc = p["description"] or ""
            if " @ " not in desc:
                continue
            action, address = desc.split(" @ ", 1)
            parts = address.split(":")
            if len(parts) < 2 or address.startswith("<"):
                continue
            sector = parts[1]
            total[name] += 1
            low = action.lower()
            mentioned = {v for k, v in ALIASES.items() if k in low}
            if mentioned:
                named[name] += 1
                if sector not in mentioned:
                    named_other[name] += 1
                    ex = examples.setdefault(name, [])
                    if len(ex) < 8 and f"{action} @ {sector}" not in ex:
                        ex.append(f"{action} @ {sector}")
            if prev.get(name) == p["movement"] and "sleeping" not in low:
                stopped[name] += 1
                tile = m.access_tile(tuple(p["movement"]))
                if tile["sector"] != sector:
                    stopped_out[name] += 1
            prev[name] = p["movement"]
            here = m.access_tile(tuple(p["movement"]))
            owner = others_home(name, here.get("sector", ""), here.get("arena", ""))
            if owner:
                elsewhere[name] += 1
                homes.setdefault(name, Counter())[owner] += 1
    return {name: {"steps": total[name], "action_names_an_area": named[name],
                   "names_another_area": named_other[name], "stopped_steps": stopped[name],
                   "stopped_outside_area": stopped_out[name], "in_others_home": elsewhere[name],
                   "whose": dict(homes.get(name, {})), "examples": examples.get(name, [])}
            for name in total}


def plans(sim: Path, all_nodes: dict[str, list[dict]]) -> dict:
    out = {}
    for name, nodes in all_nodes.items():
        scratch = json.loads((sim / "personas" / name / "bootstrap_memory" / "scratch.json").read_text())
        out[name] = {"plans": [n["description"] for n in nodes if n["predicate"] == "plan"],
                     "hourly": scratch.get("f_daily_schedule_hourly_org"), "currently": scratch.get("currently")}
    return out


def fallbacks(run: Path) -> dict:
    f = run / "events.jsonl"
    if not f.is_file():
        return {}
    c = Counter()
    for line in f.open(encoding="utf-8"):
        e = json.loads(line)
        c[f"{e['event']} {e['caller']}"] += 1
    calls = run / "calls.jsonl"
    by_caller = Counter()
    if calls.is_file():
        for line in calls.open(encoding="utf-8"):
            r = json.loads(line)
            by_caller[r["caller"]] += 1
    return {"events": dict(c.most_common()), "calls_by_caller": dict(by_caller.most_common())}


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("run")
    p.add_argument("--json", help="write the full result here")
    p.add_argument("--print", default="", help="comma list: plans, chats, thoughts")
    p.add_argument("--vectors", help="a run whose embeddings.jsonl holds this sim's memories embedded by the "
                   "model of our runs (interview --reembed makes one for their saved runs); default: the run")
    a = p.parse_args()
    run = resolve(a.run)
    sim = sim_of(run)
    names = sorted(d.name for d in (sim / "personas").iterdir())
    all_nodes = {n: load_nodes(sim / "personas" / n) for n in names}
    m = maze()
    result = {"sim": str(sim), "people": {}}
    vectors = load_vectors(resolve(a.vectors) if a.vectors else run)
    start = json.loads((sim / "reverie" / "meta.json").read_text())["start_date"]
    after = (dt.datetime.strptime(start, "%B %d, %Y") + dt.timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")
    for n in names:
        scratch = json.loads((sim / "personas" / n / "bootstrap_memory" / "scratch.json").read_text())
        result["people"][n] = {"memory": memory(all_nodes[n]), "thoughts": thoughts(all_nodes[n]),
                               "self_view": self_view(all_nodes[n], scratch),
                               "semantic_repeats": semantic_repeats(all_nodes[n], vectors, after)}
    result["party"] = party(all_nodes)
    result["place"] = place_check(sim, m)
    result["chats"] = chats(all_nodes)
    result["plans"] = plans(sim, all_nodes)
    result["fallbacks"] = fallbacks(run)
    if a.json:
        Path(a.json).write_text(json.dumps(result, indent=2, ensure_ascii=False))

    print(f"{sim.name}")
    for n, r in result["people"].items():
        mm, t = r["memory"], r["thoughts"]
        print(f"\n{n}\n  memory {mm['total']}: noise {mm['noise']} ({mm['noise_share']:.0%}); "
              + ", ".join(f"{k} {v}" for k, v in mm.items() if k not in ("total", "noise", "noise_share")))
        print(f"  thoughts {t['thoughts']}: distinct {t['distinct']}, exact repeats {t['exact_repeats']}, "
              f"near repeats {t['near_repeats']}, 'this is blank' {t['this_is_blank']}")
        if r["semantic_repeats"]:
            print("  thoughts since the start that repeat an earlier one (cosine): "
                  + ", ".join(f"{k} {v:.0%}" for k, v in r["semantic_repeats"].items() if k != "thoughts")
                  + f" of {r['semantic_repeats']['thoughts']}")
        if r["self_view"]:
            sv = {k: v for k, v in r["self_view"].items() if k not in ("examples",)}
            print(f"  self view {sv}")
            for e in r["self_view"]["examples"][:3]:
                print(f"    - {e}")
    print("\nparty")
    for n, r in result["party"].items():
        print(f"  {n}: {'knows' if r['knows'] else 'does not know'}; chats mentioning it {r['chats_mentioning']}"
              + (f"; first {r['first']['created']} {r['first']['type']}: {r['first']['description'][:120]}"
                 if r["first"] else ""))
    print("\nplace (steps)")
    for n, r in result["place"].items():
        print(f"  {n}: {r['steps']} steps; action names an area {r['action_names_an_area']}, another than its "
              f"own {r['names_another_area']}; stopped {r['stopped_steps']}, outside the action's area "
              f"{r['stopped_outside_area']}; in someone else's home {r['in_others_home']} {r['whose'] or ''}")
        for e in r["examples"][:4]:
            print(f"    - {e}")
    print(f"\nconversations {len(result['chats'])}: "
          + ", ".join(f"{c['created'][11:16]} {'+'.join(x.split()[0] for x in c['between'])} ({len(c['turns'])})"
                      for c in result["chats"]))
    if result["fallbacks"]:
        print("\nfail-safes and rejected replies")
        for k, v in result["fallbacks"]["events"].items():
            print(f"  {v:>4} {k}")
    for what in filter(None, a.print.split(",")):
        if what == "plans":
            for n, r in result["plans"].items():
                print(f"\n== {n}\n" + "\n".join(r["plans"]) + f"\ncurrently: {r['currently']}")
                for act, dur in r["hourly"] or []:
                    print(f"   {dur:>4}  {act}")
        elif what == "chats":
            for c in result["chats"]:
                print(f"\n== {c['created']} {' & '.join(c['between'])}: {c['summary']}")
                for who, line in c["turns"]:
                    print(f"  {who}: {line}")
        elif what == "thoughts":
            for n in names:
                print(f"\n== {n}")
                for node in all_nodes[n]:
                    if node["type"] == "thought" and node["predicate"] != "plan":
                        print(f"  {node['created'][11:16]} {node['description']}")


if __name__ == "__main__":
    main()
