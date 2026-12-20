"""Ours, not Stanford's: what a person wants, keeps to themselves and has agreed to.

Their persona is one public summary (the identity in scratch.py) and a stream of
memories. The summary is rewritten every night and comes out kind and agreeable;
in 696 conversations nobody quarrelled, refused or confessed anything. Here a
persona may also have `scratch.inner`, kept apart from that summary:

  wants, hides   a sentence or two each. Only the persona's own calls see them.
  stands         {other: how the persona stands with them}
  where          {other: where the town knows they are by day}
  dates          appointments: {what, why, with, place, day, start, end, sure,
                 own, here, met, over}. One both agreed to has sure=True. One the
                 persona set itself, such as looking someone up, has own=True.
  words          what binds: {by, to, what, until, avoid, state, how}. A promise
                 (to somebody) is held by both. A decision (to nobody) is the
                 persona's own, and may be to keep away from someone (avoid).

  notices        what the whole town knows will be settled at a set time and place:
                 {text, until, place, who, did, result, known}. At `until`, whether
                 each of `who` did what `did` says is read from what they remember.
                 The result is known to them, and to others once they come to the place.

Where it enters their loop:

  say()          replaces their prompt for the next line of a conversation
  agree()        after a conversation is written: what both agreed to, and what
                 either gave their word on, as facts
  after_talk()   when it ends: what one takes from it, what it changed, what
                 one decides and sets out to do because of it, and which words
                 it settled (replaces their two notes on a conversation)
  avoids()       before a conversation: one does not start one with someone
                 one has decided to keep away from
  reckon()       each step: when a promise of one's own falls due, whether it
                 was kept, from memory, becomes a memory. The other is not told.
  morning()      with the day's plan: which appointments to keep, whom to look up
  overlay()      today's appointments put into the day's schedule, at any time
  place_for()    an appointment is at its place: the place is not guessed again
  watch()        each step: who turned up. When it is over, who did not becomes
                 a memory and a line in `stands`.

The sheet starts in scratch.json (lab/ga/run.py, `inner:`). Without it nothing here runs and their code is as it was.
"""
import datetime
import json
import re

import ga_hook
from global_methods import spell_time
from persona.cognitive_modules.retrieve import new_retrieve, recall

LEAD = 10    # minutes before an appointment at which one sets out
TRIES = 3


def has(persona):
    return bool(getattr(persona.scratch, "inner", None))


def ask(prompt, check):
    """A JSON reply that `check` accepts (returning what to use), or None."""
    for attempt in range(1, TRIES + 1):
        reply = ga_hook.chat(prompt)
        try:
            return check(json.loads(reply[reply.index("{"):reply.rindex("}") + 1]))
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            ga_hook.event("unparsed", path="inner", attempt=attempt, response=reply[:500],
                          error=f"{type(exc).__name__}: {exc}"[:200])
    ga_hook.event("gave_up", path="inner")
    return None


# -- what a persona knows of itself ------------------------------------------

def spell_date(d):
    """'Tuesday February 14, 17:00 to 19:00, at Hobbs Cafe'"""
    day = datetime.datetime.strptime(d["day"], "%Y-%m-%d").strftime("%A %B %d")
    return f"{day}, {d['start']} to {d['end']}, at {d['place']}"


def private(persona, other=None):
    """The sheet in words; with `other`, how they stand with that one only."""
    s, first = persona.scratch.inner, persona.scratch.get_str_firstname()
    lines = [f"{first} wants: {s['wants']}"]
    if s["hides"]:
        lines.append(f"{first} keeps to themselves: {s['hides']}")
    for name, how in s["stands"].items():
        if other is None or name == other:
            lines.append(f"{name}, to {first}: {how}")
    today = persona.scratch.curr_time.strftime("%Y-%m-%d")
    for d in s["dates"]:
        if d["day"] >= today and not d["over"] and (other is None or not d["own"] or other in d["with"]):
            who = f" with {', '.join(d['with'])}" if d["with"] else ""
            kind = "means to" if d["own"] else "has agreed to" if d["sure"] else "has said they might"
            why = f" (why: {d['why']})" if d["own"] and d["why"] else ""
            lines.append(f"{first} {kind}: {d['what']}{who}, {spell_date(d)}{why}")
    lines += [spell_word(persona, w) for w in open_words(persona)]
    return "\n".join(lines + [spell_notice(persona, n) for n in s.get("notices", [])])


def spell_notice(persona, n):
    if persona.scratch.curr_time < when(n["until"]):
        return f"The whole town knows, {persona.scratch.get_str_firstname()} too: {n['text']}"
    if n["known"]:
        return f"{persona.scratch.get_str_firstname()} knows how it ended ({n['text']}): {n['result']}"
    return f"It is past the time, and {persona.scratch.get_str_firstname()} has not heard how it ended: {n['text']}"


def close_notices(persona, maze, personas):
    """Settle a notice whose time has come, once for all, and let the persona
    learn the result where it is to be seen."""
    s = persona.scratch
    for i, n in enumerate(s.inner.get("notices", [])):
        if n["known"] or s.curr_time < when(n["until"]):
            continue
        if n["result"] is None:
            done = [(who, *did_it(personas[who], n)) for who in n["who"]]
            result = " ".join(f"{who} {'did' if did else 'did not'} {n['did']}." for who, did, _ in done)
            ga_hook.event("inner_notice", text=n["text"], result=result, how=[how for _, _, how in done])
            for p in personas.values():
                if has(p):
                    p.scratch.inner["notices"][i]["result"] = result
        if s.name in n["who"] or maze.access_tile(s.curr_tile)["sector"] == n["place"]:
            n["known"] = True
            ga_hook.event("inner_learned", result=n["result"])
            from persona.cognitive_modules.reflect import add_thoughts
            add_thoughts(persona, [(f"{n['result']} {s.name} saw it at {n['place']}." if s.name not in n["who"] else n["result"], None)])


def did_it(persona, n):
    """(whether, how) a person did in time what a notice asks for."""
    s = persona.scratch
    since = s.curr_time - datetime.timedelta(days=2)
    nodes = [m for m in persona.a_mem.seq_chat + persona.a_mem.seq_thought if m.created >= s.curr_time.replace(hour=0, minute=0)]
    for vals in new_retrieve(persona, [n["did"], n["text"]], 20).values():
        nodes += [m for m in vals if m.created >= since]
    went = [f"- {d['what']} ({spell_date(d)}; why: {d['why']}): {'was there' if d['here'] else 'was not there'}"
            for d in s.inner["dates"] if when(d["day"]) >= since and (d["over"] or d["here"])]
    prompt = f"""{n['text']}

What {s.name} has done and said lately:
{chr(10).join(f"- [{spell_time(c)}] {d}" for c, d in sorted({(m.created, m.description) for m in nodes}))}

Where {s.name} meant to be, and was:
{chr(10).join(went) or '(nothing in particular)'}

Their own mind on it: {s.inner['wants']}
{chr(10).join(spell_word(persona, w) for w in open_words(persona))}

It is now {spell_time(s.curr_time)} and the time is up. Did {s.name} {n['did']}? Yes only if something above shows that they went and did it, or were at {n['place']} in time with their mind made up to. "how": one sentence in the third person on what they did or left undone.

Answer with JSON only:
{{"did": true, "how": "..."}}"""

    def check(r):
        if not isinstance(r["did"], bool):
            raise ValueError("did")
        return r["did"], str(r["how"]).strip()
    return ask(prompt, check) or (False, "")


# -- promises and decisions ------------------------------------------------------

WORDS = 6        # at most so many at a time, the newest
HEARSAY = 2      # days after it fell due that one still wonders whether another kept a promise
LONGEST = 7      # days one can bind oneself for
AWAY = 2         # days one keeps away from somebody


def open_words(persona):
    """The promises and decisions that still count, oldest first."""
    now = persona.scratch.curr_time
    out = [w for w in persona.scratch.inner.get("words", []) if w["state"] == "open" and (
        now < when(w["until"]) + datetime.timedelta(days=HEARSAY if w["by"] != persona.scratch.name else 0))]
    return out[-WORDS:]


def when(text):
    """'2023-02-14 17:00', or the end of the day when there is no time."""
    text = str(text).strip()
    if len(text) <= 10:
        return datetime.datetime.strptime(text, "%Y-%m-%d") + datetime.timedelta(hours=23, minutes=59)
    return datetime.datetime.strptime(text[:16].replace("T", " "), "%Y-%m-%d %H:%M")


def spell_word(persona, w):
    me, first = persona.scratch.name, persona.scratch.get_str_firstname()
    until = f"{when(w['until']):%A %B %d, %H:%M}"
    if w["by"] == me:
        return (f"{first} has promised {w['to']}: {w['what']} (until {until})" if w["to"]
                else f"{first} has decided: {w['what']} (until {until})")
    over = persona.scratch.curr_time >= when(w["until"])
    return (f"{w['by']} has promised {first}: {w['what']} (until {until}"
            + (f"; {first} does not know whether it was kept)" if over else ")"))


def add_word(persona, by, to, what, until, avoid="", new=False):
    """Keep a promise or decision. Returns it, or None if it says nothing, is
    past, or is held already. `new` until the talk it was given in is over."""
    now = persona.scratch.curr_time
    what = re.sub(r"\s+", " ", str(what or "")).strip().rstrip(".")
    until = min(when(until), now + datetime.timedelta(days=LONGEST if not avoid else AWAY))
    if not what or until <= now:
        return None
    words = persona.scratch.inner.setdefault("words", [])
    if any(w["state"] == "open" and w["by"] == by and w["to"] == to and w["what"].lower() == what.lower() for w in words):
        return None
    w = {"by": by, "to": to, "what": what, "until": f"{until:%Y-%m-%d %H:%M}", "avoid": avoid,
         "made": f"{now:%Y-%m-%d %H:%M}", "state": "open", "how": "", "new": new}
    words.append(w)
    return w


def avoids(persona, other):
    return has(persona) and any(w["avoid"] == other.scratch.name for w in open_words(persona))


def reckon(persona):
    """Whether one kept the promises of one's own that have just fallen due."""
    if not has(persona):
        return
    s = persona.scratch
    for w in s.inner.get("words", []):
        if w["state"] != "open" or s.curr_time < when(w["until"]):
            continue
        if w["by"] != s.name or not w["to"]:     # another's promise lingers unanswered; a decision runs out
            if w["by"] == s.name:
                w["state"] = "over"
            continue
        me = s.get_str_firstname()
        nodes = [n for n in persona.a_mem.seq_chat + persona.a_mem.seq_thought if n.created >= when(w["made"])]
        for vals in new_retrieve(persona, [w["what"], f"{w['to']}: {w['what']}"], 15).values():
            nodes += [n for n in vals if n.created >= when(w["made"])]
        seen = sorted({(n.created, n.description) for n in nodes[:40]})
        prompt = f"""On {when(w['made']):%A %B %d at %H:%M} {s.name} promised {w['to']}: {w['what']} (until {when(w['until']):%A %B %d, %H:%M}).

What {me} has done and said since, as far as it is remembered:
{chr(10).join(f"- [{spell_time(c)}] {d}" for c, d in seen) or '(nothing)'}

Did {me} keep the promise? A promise to do something is kept if it was done; if nothing shows it was done, it was broken, most likely forgotten. A promise not to do something is kept unless something shows it was done, and so is one that depended on something that did not happen. "how": one sentence in the third person on what happened, with names.

Answer with JSON only:
{{"kept": true, "how": "..."}}"""

        def check(r):
            if not isinstance(r["kept"], bool):
                raise ValueError("kept")
            return r["kept"], str(r["how"]).strip()
        kept, how = ask(prompt, check) or (None, "")
        w["state"], w["how"] = {True: "kept", False: "broken", None: "over"}[kept], how
        ga_hook.event("inner_word", word=dict(w), by="reckoning")
        if kept is False:
            from persona.cognitive_modules.reflect import add_thoughts
            add_thoughts(persona, [(f"{s.name} did not keep a promise to {w['to']} ({w['what']}). {how}", None)])


# -- talking -------------------------------------------------------------------

def say(maze, speaker, listener, retrieved, convo):
    """The speaker's next line: (what is said, whether the speaker ends it)."""
    s, me, other = speaker.scratch, speaker.scratch.get_str_firstname(), listener.scratch.name
    tile = maze.access_tile(s.curr_tile)
    place = f"{tile['arena']} in {tile['sector']}" if tile["sector"] else "outdoors, on the way"
    nodes, seen = [], set()
    for vals in retrieved.values():
        for v in vals:
            if v.description not in seen:
                seen.add(v.description)
                nodes.append(f"- [{spell_time(v.created)}] {v.description}")
    earlier = ""
    for i in speaker.a_mem.seq_chat:
        if i.object == other:
            ago = int((s.curr_time - i.created).total_seconds() / 60)
            if ago <= 480:
                earlier = f"They last talked {ago} minutes ago: {i.description}\n"
            break
    said = "\n".join(f"{a}: {b}" for a, b in convo) or f"(Nothing yet. {me} speaks first.)"
    prompt = f"""{s.get_str_iss()}
What {me} remembers:
{chr(10).join(nodes)}

What only {me} knows, and {other} does not unless {me} has told them:
{private(speaker, other)}

It is {spell_time(s.curr_time)}, at {place}. {me} was {s.act_description} and {other} was {listener.scratch.act_description}.
{earlier}{me} and {other} are talking:
{said}

Write what {me} says next, as {me} would really say it, given their temper and how they stand with {other}.
- {me} is a person with a will of their own, not an assistant. They need not agree, encourage, answer or be fair. They may press for what they want, refuse, object, tease, dodge, change the subject, lie, lose their temper, or leave.
- What {me} keeps to themselves stays unsaid until the moment makes it worth the risk. It may still show in how they speak, and some day such a moment comes.
- Most talk is small and ordinary. No speeches: one to three short spoken sentences. Do not repeat back or praise what was just said, and do not say again what has been said.
- What {me} has promised or decided holds also when nobody would find out. {me} can go back on it, but not lightly. If another's promise to {me} is due, {me} may well ask.
- End it when there is nothing more to say, or when {me} has had enough.

Answer with JSON only:
{{"thinks": "<what goes through {me}'s mind, one short sentence>", "says": "<{me}'s words>", "ends": <true if {me} ends the conversation with this, else false>}}"""

    def check(r):
        says = str(r["says"]).strip()
        if not says and not r["ends"]:
            raise ValueError("says nothing")
        return says, bool(r["ends"])
    return ask(prompt, check) or ("", True)


def transcript(convo):
    return "\n".join(f"{a}: {b}" for a, b in convo)


def agree(maze, a, b, convo):
    """What the two agreed to do together or to turn up for, written once so that
    both hold the same time and place."""
    now = a.scratch.curr_time
    places = sorted({t for p in (a, b) for world in p.s_mem.tree.values() for t in world})
    here = maze.access_tile(a.scratch.curr_tile)["sector"] or "outdoors"
    prompt = f"""A conversation between {a.scratch.name} and {b.scratch.name} on {spell_time(now)} (the date is {now:%Y-%m-%d}), at {here}:

{transcript(convo)}

What each has on their mind, for where and when things are held:
{a.scratch.name}: {a.scratch.currently}
{b.scratch.name}: {b.scratch.currently}

Places in town: {', '.join(places)}

List what the two agreed on that has a time: to meet, to do something together, or that one of them will come to what the other holds. Only what is still to come, and only if both went along with it. "sure" is true if it was promised, false if it was "maybe" or "I'll try". Not things one of them does alone, and not vague wishes to talk again. Usually the list is empty.
"what" is how a passer-by would describe it while it goes on, starting with a verb ending in -ing, without secrets, for example "attending Ann's birthday party". "place" is one of the places above, where it will be held: what they said, or else what is on their mind says. "from" and "to" are 24-hour times; if the end was not said, give a likely one.

Then list under "promised" what one of them gave the other their word on that is not such a meeting: something they will do, or will not do. For example "to tell John tonight that he must mind the shop" or "not to ask the neighbors for support before they have talked". Only where the words were a promise ("I will", "I won't", "you have my word") about one definite thing that matters between them, so that one could say afterwards whether it was kept; not a plan mentioned in passing, a courtesy, good will in general ("I'll listen to you"), something that depends on an "if", or "I'll think about it". "what" starts with "to" or "not to" and can be understood without the conversation. "until" is when it must be done by or stops binding; if that was not said, the end of a likely day. Usually this list is empty too.

Answer with JSON only:
{{"agreed": [{{"what": "...", "day": "YYYY-MM-DD", "from": "HH:MM", "to": "HH:MM", "place": "...", "sure": true}}], "promised": [{{"who": "<full name of who promised>", "what": "...", "until": "YYYY-MM-DD HH:MM"}}]}}"""

    def check(r):
        out = []
        for d in r["agreed"]:
            got = date_from(d, places, now)
            if got:
                out.append({**got, "sure": bool(d.get("sure"))})
        return out, [(str(w["who"]).strip(), w["what"], when(w["until"])) for w in r.get("promised") or []]
    found, promised = ask(prompt, check) or ([], [])
    for who, what, until in promised[:3]:
        to = {a.scratch.name: b.scratch.name, b.scratch.name: a.scratch.name}.get(who)
        for p in (a, b) if to else ():
            kept = has(p) and add_word(p, who, to, what, f"{until:%Y-%m-%d %H:%M}", new=True)
            if kept and p.scratch.name == who:
                ga_hook.event("inner_promise", word=dict(kept))
    for d in found:
        for p, other in ((a, b), (b, a)):
            if has(p):
                add_date(p, {**d, "why": "", "own": False, "with": [other.scratch.name]})
    return found


def minutes(hhmm):
    h, m = str(hhmm).split(":")[:2]
    return int(h) * 60 + int(m)


def date_from(d, places, now):
    """A checked appointment, or None if it has no place in town, no time, or is past."""
    place = next((p for p in places if p.lower() == str(d.get("place", "")).strip().lower()), None)
    try:
        day = datetime.datetime.strptime(str(d["day"]), "%Y-%m-%d")
        start, end = minutes(d["from"]), minutes(d["to"])
    except (ValueError, KeyError):
        return None
    what = re.sub(r"[:()@]", "", str(d.get("what", ""))).strip().rstrip(".")
    end = min(max(end, start + 15), 1439)
    if not place or not what or not 0 <= start < end or day + datetime.timedelta(minutes=end) <= now:
        return None
    return {"what": what, "place": place, "day": f"{day:%Y-%m-%d}", "start": f"{start // 60:02}:{start % 60:02}",
            "end": f"{end // 60:02}:{end % 60:02}"}


def add_date(persona, new):
    """Add an appointment; the same one agreed with one more person is one, and
    nobody sets out to see someone they are to meet then anyway (None)."""
    dates = persona.scratch.inner["dates"]
    for d in dates:
        if (new["own"] and not d["over"] and d["day"] == new["day"] and set(d["with"]) & set(new["with"])
                and minutes(d["start"]) < minutes(new["end"]) and minutes(new["start"]) < minutes(d["end"])):
            return None
        if (not d["over"] and not d["own"] and not new["own"] and d["day"] == new["day"] and d["place"] == new["place"]
                and minutes(d["start"]) < minutes(new["end"]) and minutes(new["start"]) < minutes(d["end"])):
            d["with"] += [n for n in new["with"] if n not in d["with"]]
            d["sure"] = d["sure"] or new["sure"]
            return d
    d = {"here": 0, "met": [], "over": False, "skip": False, **new}
    dates.append(d)
    return d


def after_talk(persona, convo):
    """What one takes from a conversation that just ended: notes for memory, the
    sheet where the conversation changed it, and what one does because of it.
    Returns the notes."""
    s, sheet = persona.scratch, persona.scratch.inner
    me, other, now = s.get_str_firstname(), s.chatting_with, s.curr_time
    words = [w for w in open_words(persona) if not w["new"]]
    listed = "\n".join(f"{i + 1}. {spell_word(persona, w)}" for i, w in enumerate(words)) or "none"
    prompt = f"""{s.get_str_iss()}
What only {me} knows:
{private(persona, other)}

{me} just talked with {other} ({spell_time(now)}{', at ' + s.chat_place if s.chat_place else ''}; the date is {now:%Y-%m-%d}):
{transcript(convo)}

Promises and decisions from before this talk:
{listed}

Where people are by day:
{chr(10).join(f'{k}: {v}' for k, v in sheet['where'].items())}

Places {me} can go: {', '.join(places_of(persona))}

Judge it as {me}, who wants things and can be hurt, pleased, suspicious or bored; not as a kind observer.
- "note": what {me} will remember of it, at most 25 words, in the third person, with the names, times and places that matter.
- "changed": only what this conversation gave {me} a reason to see differently. Most conversations change nothing: then leave it empty, {{}}. It may hold
  "stands": how {me} sees {other} from now on, one or two sentences that replace the line above and say what happened;
  "wants": what {me} wants from now on, if that is no longer the same;
  "hides": what {me} still does not want known and from whom, or "" if nothing is left to hide, if {me} told {other} of it or has something new to hide. A wish {me} speaks of freely is no secret.
- "left": how it left {me}, honestly, in at most eight words, such as "hurt that he laughed it off" or "as before".
- "settled": the promises and decisions from before that this talk showed to be over, each with how: "kept" only if the thing itself has been done by now, "broken", or "released" if it was taken back or given up. One that was only repeated, or is still to come, is not settled. Usually empty.
- "decides": a talk that left someone hurt, angry, ashamed, afraid or hopeful often makes up their mind about something; a talk that left them as before does not. What {me} will do or not do from now on because of it: give something up, stop helping or asking someone, go behind someone's back, hold out, tell the truth at last, keep away from {other} for a while. At most one. "what" starts with "to" or "not to" and is definite enough to see whether {me} holds to it; "until" is the last day it counts, at most a week away; "avoid" is "" unless the decision is not to see or speak to someone at all for now; then it is their full name.
- "does": what {me} sets out to do later today or tomorrow because of this talk: do what was just promised; or, if it left a mark, tell someone about it, ask someone who may know more, look for comfort or an ally, put it right, or get back at someone. At most one, and nothing after an ordinary talk. It takes {me} to a person or a place when that person will be there; only the people listed above can be met. "do" is what a passer-by would see, starting with a verb ending in -ing, without the reason or any secret. "why" is {me}'s own reason and what they mean to say or find out. What is already agreed or planned above is not listed again.

Answer with JSON only:
{{"note": "...", "left": "...", "changed": {{}}, "settled": [{{"number": 1, "how": "kept"}}], "decides": [{{"what": "...", "until": "YYYY-MM-DD", "avoid": ""}}], "does": [{{"do": "...", "why": "...", "with": "<full name, or empty>", "place": "<one of the places>", "day": "YYYY-MM-DD", "from": "HH:MM", "to": "HH:MM"}}]}}"""

    def check(r):
        changed = r.get("changed") or {}
        settled = [(words[int(x["number"]) - 1], x["how"]) for x in r.get("settled") or []
                   if 0 < int(x["number"]) <= len(words) and x["how"] in ("kept", "broken", "released")]
        # A word not to do something is not kept before its time is up.
        settled = [(w, how) for w, how in settled if how != "kept" or not w["what"].lower().startswith("not ")]
        decides = [(str(x["what"]), when(str(x["until"])[:10]), str(x.get("avoid") or "").strip())
                   for x in (r.get("decides") or [])[:1] if x.get("what")]
        return (str(r["note"]).strip(), str(r.get("left") or ""), {k: str(changed[k] or "").strip() for k in ("stands", "wants", "hides") if k in changed},
                settled, decides, own_dates(persona, (r.get("does") or [])[:1]))
    got = ask(prompt, check)
    if not got:
        return []
    note, left, changed, settled, decides, does = got
    for w in sheet.get("words", []):
        w["new"] = False
    if changed.get("stands"):
        changed["stands"] = re.sub(rf"^{other}, to {me}:\s*", "", changed["stands"])
    before = {"stands": sheet["stands"].get(other, ""), "wants": sheet["wants"], "hides": sheet["hides"]}
    changed = {k: v for k, v in changed.items() if v != before[k] and (v or k == "hides")}
    for k, v in changed.items():
        if k == "stands":
            sheet["stands"][other] = v
        else:
            sheet[k] = v
    for w, how in settled:
        w["state"], w["how"] = how, note
        ga_hook.event("inner_word", word=dict(w), by="talk")
    decided = [add_word(persona, s.name, "", what, f"{until:%Y-%m-%d %H:%M}", avoid if avoid in sheet["where"] else "")
               for what, until, avoid in decides]
    # One errand from talks at a time, so that a day is not only errands.
    waiting = any(d["own"] and d.get("after") and not d["over"] for d in sheet["dates"])
    does = [d for d in (add_date(persona, {**d, "after": other}) for d in does if not waiting) if d]
    ga_hook.event("inner", about=other, note=note, left=left, before={k: before[k] for k in changed}, after=changed,
                  decided=[dict(w) for w in decided if w], does=[dict(d) for d in does])
    if does:
        overlay(persona)
    return [note] if note else []


# -- the day ---------------------------------------------------------------------

def places_of(persona):
    return sorted(t for world in persona.s_mem.tree.values() for t in world)


def own_dates(persona, items):
    """The checked appointments a person sets itself, from a reply's "does"."""
    now, where, out = persona.scratch.curr_time, persona.scratch.inner["where"], []
    for x in items:
        got = date_from({"what": x["do"], "day": x.get("day") or f"{now:%Y-%m-%d}", "from": x["from"], "to": x["to"],
                         "place": x["place"]}, places_of(persona), now)
        if got:
            who = str(x.get("with") or "").strip()
            out.append({**got, "why": str(x.get("why", "")).strip(), "with": [who] if who in where else [],
                        "own": True, "sure": False})
    return out


def morning(persona):
    """Which of today's appointments to keep, and what to do today, if anything,
    about what one wants."""
    s, sheet = persona.scratch, persona.scratch.inner
    me, now = s.get_str_firstname(), s.curr_time
    today = now.strftime("%Y-%m-%d")
    due = [d for d in sheet["dates"] if d["day"] == today and not d["over"]]
    memories = []
    if persona.a_mem.seq_event or persona.a_mem.seq_thought:
        for vals in new_retrieve(persona, [sheet["wants"], sheet["hides"] or sheet["wants"]], 12).values():
            memories += [f"- {recall(n)}" for n in vals if f"- {recall(n)}" not in memories]
    listed = "\n".join(f"{i + 1}. {d['what']}{' with ' + ', '.join(d['with']) if d['with'] else ''}, {spell_date(d)}"
                       f"{'' if d['sure'] else ' (said maybe)'}" for i, d in enumerate(due)) or "none"
    prompt = f"""{s.get_str_iss()}
What only {me} knows:
{private(persona)}

What {me} remembers of it:
{chr(10).join(memories) or '(nothing yet)'}

Where people are by day:
{chr(10).join(f'{k}: {v}' for k, v in sheet['where'].items())}

Places {me} can go: {', '.join(places_of(persona))}

It is the morning of {now:%A %B %d} (the date is {today}). Today's appointments:
{listed}

Decide, as {me}:
1. Which appointments {me} will keep. People mostly keep their word, but not always.
2. What {me} does today, beyond the usual and within what they have promised and decided, about what they want, or to keep a promise that is due: at most one thing, two if it cannot wait, or nothing if there is no reason to today. It is a small, concrete step that takes {me} to a person or a place when that person will be there; only the people listed above can be met. People seldom walk straight up to what frightens them: they circle it, put it off, look for an excuse to be near, ask someone else first. But a want left alone for days gets harder to live with, and something that happened can force it.
"do" is what a passer-by would see, starting with a verb ending in -ing, without the reason or any secret, for example "having lunch at Hobbs Cafe". "why" is {me}'s own reason and what they mean to say or find out. "from" and "to" are 24-hour times.

Answer with JSON only:
{{"not_keeping": [{{"number": 1, "why": "..."}}], "does": [{{"do": "...", "why": "...", "with": "<full name, or empty>", "place": "<one of the places>", "from": "HH:MM", "to": "HH:MM"}}]}}"""

    def check(r):
        skip = {int(x["number"]): str(x.get("why", "")) for x in r.get("not_keeping") or []}
        return skip, own_dates(persona, [{**x, "day": today} for x in (r.get("does") or [])[:2]])
    skip, own = ask(prompt, check) or ({}, [])
    for i, d in enumerate(due):
        if i + 1 in skip:
            d["skip"], d["why"] = True, skip[i + 1]
    for d in own:
        add_date(persona, d)
    ga_hook.event("inner_day", appointments=due, own=own)
    overlay(persona)


def cut_in(schedule, start, end, what):
    """`schedule` ([task, minutes] from midnight) with `what` from start to end."""
    out, t, done = [], 0, False
    for task, dura in schedule:
        a, t = t, t + max(dura, 0)
        if a < start:
            out.append([task, min(t, start) - a])
        if t > start and not done:
            out.append([what, end - start])
            done = True
        if t > end:
            out.append([task, t - max(a, end)])
    if not done:
        out += [["sleeping", start - t]] * (start > t) + [[what, end - start]]
    return [x for x in out if x[1] > 0]


def overlay(persona):
    """Put today's appointments into what is left of the day's schedule, and let the
    current action end in time for the next. Harmless to call again."""
    s = persona.scratch
    if not s.f_daily_schedule:
        return
    now = s.curr_time.hour * 60 + s.curr_time.minute
    today = s.curr_time.strftime("%Y-%m-%d")
    # What was promised goes in last, over what one meant to do.
    due = sorted((d for d in s.inner["dates"] if d["day"] == today and not d["over"] and not d["skip"]),
                 key=lambda d: (not d["own"], d["sure"]))
    for d in due:
        start, end = max(minutes(d["start"]) - LEAD, now + 1), minutes(d["end"])
        if end <= start:
            continue
        t = there = 0
        for task, dura in s.f_daily_schedule:
            if task.startswith(d["what"]):
                there += max(0, min(t + dura, end) - max(t, start))
            t += dura
        if there < (end - start) * 0.8:
            s.f_daily_schedule = cut_in(s.f_daily_schedule, start, end, d["what"])
        if s.act_address and not s.chatting_with and s.act_start_time and now < start and not (
                s.act_description or "").startswith(d["what"]):
            began = s.act_start_time + datetime.timedelta(seconds=-s.act_start_time.second % 60)
            left = int((s.curr_time.replace(hour=start // 60, minute=start % 60, second=0) - began).total_seconds() // 60)
            if 0 < left < s.act_duration:
                s.act_duration = left


def place_for(persona, act_desp):
    """Where an action of the schedule belongs if it is an appointment, or None."""
    if not has(persona):
        return None
    s = persona.scratch
    today, now = s.curr_time.strftime("%Y-%m-%d"), s.curr_time.hour * 60 + s.curr_time.minute
    for d in s.inner["dates"]:
        if (d["day"] == today and act_desp.startswith(d["what"]) and minutes(d["start"]) - LEAD <= now < minutes(d["end"])
                and any(d["place"] in world for world in persona.s_mem.tree.values())):
            return d["place"]
    return None


def watch(persona, maze, personas):
    """Every step: note who is there for an appointment, and close those that are over."""
    s = persona.scratch
    close_notices(persona, maze, personas)
    now, today = s.curr_time.hour * 60 + s.curr_time.minute, s.curr_time.strftime("%Y-%m-%d")
    for d in s.inner["dates"]:
        if d["over"] or d["day"] > today:
            continue
        if d["day"] == today and now < minutes(d["end"]):
            if now >= minutes(d["start"]) - LEAD and maze.access_tile(s.curr_tile)["sector"] == d["place"]:
                d["here"] += 1
                for name in d["with"]:
                    other = personas.get(name)
                    if (name not in d["met"] and other and other.scratch.curr_tile
                            and maze.access_tile(other.scratch.curr_tile)["sector"] == d["place"]):
                        d["met"].append(name)
            continue
        d["over"] = True
        ga_hook.event("inner_over", date={k: v for k, v in d.items()})
        missing = [n for n in d["with"] if n not in d["met"]]
        when = f"{spell_date(d)}"
        if d["own"]:
            told = [f"{s.name} went to look for {n} ({when}) and did not find them" for n in missing] if d["here"] else []
        elif not d["here"]:
            told = [f"{s.name} did not turn up for {d['what']} ({when}), as agreed with {', '.join(d['with'])}"
                    + (f": {d['why']}" if d["why"] else "")] if d["sure"] else []
        else:
            told = [f"{n} did not turn up for {d['what']} ({when}), though they had agreed on it with {s.name}"
                    for n in missing] if d["sure"] else []
            for n in missing if d["sure"] else []:
                how = s.inner["stands"].get(n, "")
                s.inner["stands"][n] = f"{how} Did not turn up as agreed on {s.curr_time:%B %d} ({d['what']}).".strip()
        if told:
            from persona.cognitive_modules.reflect import add_thoughts
            add_thoughts(persona, [(t, None) for t in told])
