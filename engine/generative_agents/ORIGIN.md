# Origin

Everything in this folder except this file is copied unchanged from
Generative Agents: Interactive Simulacra of Human Behavior
(Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai, Meredith Ringel Morris,
Percy Liang, Michael S. Bernstein; UIST 2023, arXiv 2304.03442),
https://github.com/joonspk-research/generative_agents at commit
fe05a71d3e4ed7d10bf68aa4eda6dd995ec070f4 (2023-08-11), licensed under
the Apache License 2.0 (LICENSE here).

Copied: `reverie/` (the simulation server), the map's collision and
place matrices and the agents' history files
(`environment/frontend_server/static_dirs/assets/the_ville/`), and the
two base simulations (`environment/frontend_server/storage/base_*`).
Left out: the Django front end and its 39 MB of art, the saved runs
(1.1 GB), `cover.png`. Their saved one-day run of the 3-person town
(`July1_the_ville_isabella_maria_klaus-step-3-20`) is kept locally in
`runs/ga-reference/`, not in git.

Every later change to these files is a separate commit, so
`git log -p engine/generative_agents` shows what we changed and why.
