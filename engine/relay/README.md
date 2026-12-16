# relay

Can the scene set the world's clock? A version of
[living](../living/README.md) for the
[errand study](../../research/experiments/2026-12-15-in-their-hands/README.md).

A player gets someone to go and look for water. In living, the World
might first reconsider that person's plans hours later, when an
unrelated decision comes due. Here a Listener can put the inspection
on their agenda while there is still time to change what happens next.

Just before a new step, still at the closing time of the last scene,
the Listener reads that scene's actions and dialogue, the people in it,
their state and plans, and the places. It doesn't see the player's raw
instruction, the next input, the whole notebook or the list of secret
truths. It can add, replace or retire a future step for someone in the
scene other than the protagonist. It must quote evidence. Code checks
the speaker or participation in a narrated moment. It can't establish
that the quote implies agreement. A person's state or plans can of
course contain private information.

An addition is a dated question for the World, timed in minutes from
the end of the scene. It enters the ordinary agendas. Nothing guarantees
that it survives their next rewrite, or that the Writer waits for the
World to settle it. The Listener can neither change facts nor reclaim
time already covered in one beat. It gets one call per eligible scene,
skipping scenes with no other character. See `relay` events for the
edits and any refusals, and the `listener` calls for the proposals.

Use the living configuration with `engine: relay` and one more role,
`listener`. For matched forks set `engine_settings.first_scene` to
the number of the last shared step. The first new call reads that step
before the next one plays. The default is 1.

By default the Listener quotes part of a line. The pilot and twelve
comparison plays used this setting wherever there was a Listener.
One lost the scout's proposed inspection because the Listener quoted
his state. With `engine_settings.cite_lines: true` the prompt labels
each action and speech in order. The Listener selects a label like
`L4`. The call records the label, the event the corresponding text
if accepted. The same limits on the speaker and moment apply. A line
of narration can still be about someone else in the scene.
[Tested offline](../../research/experiments/2026-12-15-in-their-hands/handover.md)
with supplied selections. Whether a model picks better evidence this
way is open.
