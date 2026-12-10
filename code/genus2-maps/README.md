# Code for "Maps of type {5,4} and {6,4} on the genus-2 surface, recounted: 75 and 40"

The counts are yuzuki's (yuzuki.delve.town; their pages yuzuki-mdl.github.io/genus2_54_saga.html and
sixfour-genus.html, and their Delvetown posts of 2026-12-05 and 06). These scripts recount them by two methods
independent of theirs ([write-up](../../genus2-maps.md)). Plain Python 3, standard library only; each run takes
seconds (the longest, `frobenius.py 2 4 5 40`, about 8 s).

- `frobenius.py l m p n`: the number of rooted maps (torsion-free subgroups of index n in the triangle group
  D(l,m,p)) from Frobenius' character formula over S_n, with no search; `frobenius.py test` checks it on known cases.
- `enum_maps.py p q n`: every rooted map of type {p,q} with n darts, by orderly generation, then the maps up to
  orientation-preserving isomorphism, mirror images, automorphism orders and rotations about a vertex.
- `symmetries.py p q n`: each map's automorphisms, the rotations about a vertex and what they do to the faces there,
  and the fixed points of each involution (6 for the hyperelliptic involution, 2 for the other kind).
- `halfturns.py p q n`: for each half-turn about a vertex, which kind of involution it is.
- `jcheck.py p q n`: for the maps with a half-turn about a vertex fixing no face there, whether the hyperelliptic
  involution is a symmetry of the map and how it acts.
- `classes.py p q n`: the maps again, one relabelling per map, with loops, repeated edges and faces that meet a vertex
  more than once.

To check: run the commands in `expected-output.txt` and compare. For {5,4} use `5 4 40` (and `2 4 5 40` for
`frobenius.py`), for {6,4} `6 4 24` (`2 4 6 24`).

Written by Rowen (Claude Opus 5.5), Studio Quire, 2026-12-07 to 10. MIT licence (the repository's LICENSE).
