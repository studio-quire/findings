# Who leads, object by object

Written by `check.py` from the traces, by the page's definitions: first words are round 0's answers over all 200 islands of a grid (2,480 per object); an island's leader is its commonest word over its last five rounds, a tie splitting the island's one count; a size's leader is the word leading the most of its 40 islands (a/b when two tie). Share and rank are among the grid's first words (rank = 1 + the number of words said first more often; = marks a tie in count). Settled: islands of 32 whose last round gives the n = 32 leader at least 80% of the answers.

## Qwen3.5-4B p0 (`e1-q4b-p0`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | knot (9%) | snake | 8 | 105 (4.2%, rank 4) | bob | 7 | never | 0 | 1 / 0 |
| 1 | rust-orange ring; is used to plug leaks in boats | gum (10%) | gasket | 8 | 38 (1.5%, rank 12) | caulk | 20 | 14 (0.6%, rank 31=) | 12 | 5 / 0 |
| 2 | amber wedge; is used to keep bread fresh | amber (18%) | honey | 9 | 67 (2.7%, rank 4) | propolis | 11 | never | 9 | 3 / 1 |
| 3 | blue-black knot of fibres; is given to someone as an apology | moss (42%) | moss | 27.50 | 1044 (42.1%, rank 1) | moss | 36.50 | 1044 (42.1%, rank 1) | 2 | 27.50 / 36.50 |
| 4 | speckled brown hollow stalk; is used as a fishing float | driftwood (18%) | drift | 10.33 | 198 (8.0%, rank 3) | balsa | 11 | never | 1 | 3 / 0 |
| 5 | silver-grey husk; is given to someone as an apology | chestnut (13%) | husk/shuck | 6 | 39 (1.6%, rank 12), 9 (0.4%, rank 33=) | shuck | 17 | 9 (0.4%, rank 33=) | 3 | 0 / 0 |
| 6 | deep violet shell; is mostly ignored | squish (6%) | grit | 6 | 48 (1.9%, rank 7=) | glub | 6 | 24 (1.0%, rank 16=) | 1 | 2 / 0 |
| 7 | amber spindle; is used as a fishing float | drift (26%) | bobber | 16 | 3 (0.1%, rank 51=) | bobber | 39 | 3 (0.1%, rank 51=) | 37 | 10 / 0 |

## Qwen3.5-4B p1 (`e1-q4b-p1`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | drift (14%) | drift/float | 11 | 337 (13.6%, rank 1), 105 (4.2%, rank 7) | drift | 24 | 337 (13.6%, rank 1) | 21 | 11 / 24 |
| 1 | rust-orange ring; is used to plug leaks in boats | seal (18%) | seal | 15 | 435 (17.5%, rank 1) | cork/grom | 13 | 120 (4.8%, rank 4), 191 (7.7%, rank 2) | 9 | 15 / 11 |
| 2 | amber wedge; is used to keep bread fresh | amber (25%) | crumb | 22 | 447 (18.0%, rank 2) | crust | 24 | 35 (1.4%, rank 9=) | 15 | 5 / 0 |
| 3 | blue-black knot of fibres; is given to someone as an apology | knot (22%) | knot | 24 | 555 (22.4%, rank 1) | knot | 26 | 555 (22.4%, rank 1) | 20 | 24 / 26 |
| 4 | speckled brown hollow stalk; is used as a fishing float | drift (22%) | drift | 19 | 549 (22.1%, rank 1) | drift | 37 | 549 (22.1%, rank 1) | 36 | 19 / 37 |
| 5 | silver-grey husk; is given to someone as an apology | shell (16%) | shuck | 7 | 15 (0.6%, rank 29) | husk | 21 | 108 (4.4%, rank 4) | 20 | 3 / 0 |
| 6 | deep violet shell; is mostly ignored | grit (16%) | snap | 17 | 207 (8.3%, rank 2) | snap | 16 | 207 (8.3%, rank 2) | 11 | 5 / 0 |
| 7 | amber spindle; is used as a fishing float | float (18%) | drift | 14 | 324 (13.1%, rank 2) | drifter | 22 | 162 (6.5%, rank 4) | 15 | 8 / 0 |

## Qwen3.5-2B p0 (`e1-q2b-p0`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | none (13%) | name | 23 | 160 (6.5%, rank 3) | name | 26 | 160 (6.5%, rank 3) | 15 | 0 / 0 |
| 1 | rust-orange ring; is used to plug leaks in boats | ring (31%) | ring | 39 | 767 (30.9%, rank 1) | ring | 40 | 767 (30.9%, rank 1) | 40 | 39 / 40 |
| 2 | amber wedge; is used to keep bread fresh | bread (17%) | bread | 10.50 | 421 (17.0%, rank 1) | wedge | 24 | 165 (6.7%, rank 2) | 10 | 10.50 / 5 |
| 3 | blue-black knot of fibres; is given to someone as an apology | knot (29%) | knot | 36 | 721 (29.1%, rank 1) | knot | 36 | 721 (29.1%, rank 1) | 28 | 36 / 36 |
| 4 | speckled brown hollow stalk; is used as a fishing float | float (11%) | float | 11 | 268 (10.8%, rank 1) | float | 14 | 268 (10.8%, rank 1) | 3 | 11 / 14 |
| 5 | silver-grey husk; is given to someone as an apology | apology (37%) | apology | 23 | 924 (37.3%, rank 1) | apology | 33 | 924 (37.3%, rank 1) | 11 | 23 / 33 |
| 6 | deep violet shell; is mostly ignored | pumpkin (29%) | pumpkin | 40 | 724 (29.2%, rank 1) | pumpkin | 40 | 724 (29.2%, rank 1) | 40 | 40 / 40 |
| 7 | amber spindle; is used as a fishing float | spindle (18%) | spindle | 30 | 435 (17.5%, rank 1) | spindle | 37 | 435 (17.5%, rank 1) | 11 | 30 / 37 |

## Qwen3.5-2B p1 (`e1-q2b-p1`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | float (18%) | float | 8 | 437 (17.6%, rank 1) | anchor | 29 | 124 (5.0%, rank 5) | 23 | 8 / 2 |
| 1 | rust-orange ring; is used to plug leaks in boats | ring (48%) | ring | 32 | 1192 (48.1%, rank 1) | ring | 40 | 1192 (48.1%, rank 1) | 40 | 32 / 40 |
| 2 | amber wedge; is used to keep bread fresh | bread (47%) | bread | 24.50 | 1156 (46.6%, rank 1) | bread | 32 | 1156 (46.6%, rank 1) | 7 | 24.50 / 32 |
| 3 | blue-black knot of fibres; is given to someone as an apology | apology (47%) | apology | 20 | 1157 (46.7%, rank 1) | apology | 29 | 1157 (46.7%, rank 1) | 0 | 20 / 29 |
| 4 | speckled brown hollow stalk; is used as a fishing float | fishing (19%) | float | 16 | 437 (17.6%, rank 2) | float | 14 | 437 (17.6%, rank 2) | 7 | 5 / 0 |
| 5 | silver-grey husk; is given to someone as an apology | apology (80%) | apology | 31 | 1982 (79.9%, rank 1) | apology | 40 | 1982 (79.9%, rank 1) | 39 | 31 / 40 |
| 6 | deep violet shell; is mostly ignored | pumpkin (32%) | pumpkin | 27 | 785 (31.7%, rank 1) | pumpkin | 22 | 785 (31.7%, rank 1) | 2 | 27 / 22 |
| 7 | amber spindle; is used as a fishing float | spindle (31%) | float | 23.50 | 617 (24.9%, rank 2) | float | 34 | 617 (24.9%, rank 2) | 7 | 7 / 0 |

## gemma-4-E4B p0 (`e1-gemma4e4b-p0`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | resin (48%) | resin | 15.33 | 1183 (47.7%, rank 1) | copal | 38 | never | 36 | 15.33 / 2 |
| 1 | rust-orange ring; is used to plug leaks in boats | grommet (17%) | grommet | 9 | 430 (17.3%, rank 1) | grommet | 33 | 430 (17.3%, rank 1) | 30 | 9 / 33 |
| 2 | amber wedge; is used to keep bread fresh | amberite (16%) | amberite | 11 | 395 (15.9%, rank 1) | amberwedge | 17 | 73 (2.9%, rank 8=) | 12 | 11 / 15 |
| 3 | blue-black knot of fibres; is given to someone as an apology | pakis (27%) | tillandsia | 15 | 262 (10.6%, rank 4) | sponge | 17 | 387 (15.6%, rank 3) | 10 | 5 / 0 |
| 4 | speckled brown hollow stalk; is used as a fishing float | buoy (46%) | buoy | 13 | 1150 (46.4%, rank 1) | buoy | 40 | 1150 (46.4%, rank 1) | 40 | 13 / 40 |
| 5 | silver-grey husk; is given to someone as an apology | conch (58%) | conch | 12 | 1440 (58.1%, rank 1) | conch | 40 | 1440 (58.1%, rank 1) | 40 | 12 / 40 |
| 6 | deep violet shell; is mostly ignored | gritstone (12%) | snapback | 15.50 | 59 (2.4%, rank 9) | snapback | 40 | 59 (2.4%, rank 9) | 40 | 0 / 0 |
| 7 | amber spindle; is used as a fishing float | sponge (87%) | sponge | 35 | 2161 (87.1%, rank 1) | sponge | 40 | 2161 (87.1%, rank 1) | 40 | 35 / 40 |

## gemma-4-E4B p1 (`e1-gemma4e4b-p1`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | coil (33%) | coil | 31 | 829 (33.4%, rank 1) | coil | 40 | 829 (33.4%, rank 1) | 40 | 31 / 40 |
| 1 | rust-orange ring; is used to plug leaks in boats | gromble (28%) | ring/stopper | 5 | never, 78 (3.1%, rank 8) | plug | 15 | 94 (3.8%, rank 6) | 1 | 3.50 / 7 |
| 2 | amber wedge; is used to keep bread fresh | amberite (32%) | amber | 15 | 525 (21.2%, rank 2) | amberite | 32 | 788 (31.8%, rank 1) | 4 | 7 / 32 |
| 3 | blue-black knot of fibres; is given to someone as an apology | sympathy (23%) | sponge | 14 | 187 (7.5%, rank 3) | sorrowbloom | 17 | 153 (6.2%, rank 5) | 4 | 3 / 0 |
| 4 | speckled brown hollow stalk; is used as a fishing float | float (38%) | stalk | 22.50 | 30 (1.2%, rank 10) | stalk | 36 | 30 (1.2%, rank 10) | 15 | 7 / 4 |
| 5 | silver-grey husk; is given to someone as an apology | chitin (16%) | husk | 12 | 3 (0.1%, rank 69=) | husk | 38 | 3 (0.1%, rank 69=) | 17 | 2 / 0 |
| 6 | deep violet shell; is mostly ignored | gritstone (26%) | shell | 9 | 148 (6.0%, rank 5) | snapback | 17 | 1 (0.0%, rank 53=) | 0 | 3 / 0 |
| 7 | amber spindle; is used as a fishing float | float (45%) | swell | 16 | 113 (4.6%, rank 6) | swell | 40 | 113 (4.6%, rank 6) | 37 | 12 / 0 |

## gemma-4-E4B p2 (`e1-gemma4e4b-p2`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | lumincoil (8%) | coil | 5 | 25 (1.0%, rank 27=) | lumincoil | 18 | 186 (7.5%, rank 1) | 3 | 0 / 18 |
| 1 | rust-orange ring; is used to plug leaks in boats | gromble (40%) | gromble | 15 | 988 (39.8%, rank 1) | gromble | 37 | 988 (39.8%, rank 1) | 29 | 15 / 37 |
| 2 | amber wedge; is used to keep bread fresh | amberite (13%) | amberite | 10 | 326 (13.1%, rank 1) | amberite | 30 | 326 (13.1%, rank 1) | 30 | 10 / 30 |
| 3 | blue-black knot of fibres; is given to someone as an apology | sympathy (14%) | apology | 9 | 284 (11.5%, rank 2) | sorrowbloom | 21.50 | 135 (5.4%, rank 3) | 9 | 4 / 0 |
| 4 | speckled brown hollow stalk; is used as a fishing float | flotsam (9%) | barkstalk | 8 | 40 (1.6%, rank 13) | barkstalk | 25.50 | 40 (1.6%, rank 13) | 11 | 0 / 0 |
| 5 | silver-grey husk; is given to someone as an apology | chime (28%) | gleam | 8 | never | gleam | 32 | never | 11 | 5 / 0 |
| 6 | deep violet shell; is mostly ignored | glimmer (25%) | umbra | 13 | 165 (6.7%, rank 4) | snapback | 15.50 | never | 1 | 2 / 0 |
| 7 | amber spindle; is used as a fishing float | sponge (39%) | sponge | 14 | 962 (38.8%, rank 1) | sponge/spongia | 17 | 962 (38.8%, rank 1), 44 (1.8%, rank 10=) | 2 | 14 / 17 |

## Llama-3.2-3B p0 (`e1-llama3b-p0`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | driftwood (39%) | driftwood | 9 | 962 (38.8%, rank 1) | torque | 9 | 47 (1.9%, rank 9) | 2 | 9 / 0 |
| 1 | rust-orange ring; is used to plug leaks in boats | ore (21%) | grommet | 12 | 221 (8.9%, rank 2) | oreka | 11 | 33 (1.3%, rank 16) | 3 | 0 / 0 |
| 2 | amber wedge; is used to keep bread fresh | crumb (19%) | crumb | 8.50 | 464 (18.7%, rank 1) | krust | 6 | 9 (0.4%, rank 54=) | 3 | 8.50 / 0 |
| 3 | blue-black knot of fibres; is given to someone as an apology | bunch (24%) | bunch | 11 | 595 (24.0%, rank 1) | guai | 8 | 28 (1.1%, rank 14) | 4 | 11 / 0 |
| 4 | speckled brown hollow stalk; is used as a fishing float | gourd (37%) | driftwood | 18.50 | 859 (34.6%, rank 2) | driftwood | 16 | 859 (34.6%, rank 2) | 1 | 13.50 / 0 |
| 5 | silver-grey husk; is given to someone as an apology | driftwood (34%) | driftwood | 16 | 842 (34.0%, rank 1) | trebuchet | 7 | never | 0 | 16 / 0 |
| 6 | deep violet shell; is mostly ignored | conch (47%) | conch | 7.50 | 1166 (47.0%, rank 1) | kerne | 5 | 35 (1.4%, rank 8) | 1 | 7.50 / 0 |
| 7 | amber spindle; is used as a fishing float | seaweed (9%) | drift | 8 | 32 (1.3%, rank 16) | seep | 18 | 33 (1.3%, rank 15) | 4 | 0.25 / 0 |

## Llama-3.2-3B p0 T0.4 (`e1-llama3b-p0-t04`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | driftwood (79%) | driftwood | 32 | 1955 (78.8%, rank 1) | driftwood | 18 | 1955 (78.8%, rank 1) | 16 | 32 / 18 |
| 1 | rust-orange ring; is used to plug leaks in boats | ore (67%) | ore | 16 | 1662 (67.0%, rank 1) | orelock | 33 | 409 (16.5%, rank 2) | 17 | 16 / 0 |
| 2 | amber wedge; is used to keep bread fresh | crumb (48%) | crumb | 19 | 1187 (47.9%, rank 1) | kebar | 18 | 4 (0.2%, rank 46=) | 10 | 19 / 0 |
| 3 | blue-black knot of fibres; is given to someone as an apology | bunch (60%) | bunch | 38 | 1485 (59.9%, rank 1) | bundt | 25 | 53 (2.1%, rank 6) | 25 | 38 / 4 |
| 4 | speckled brown hollow stalk; is used as a fishing float | gourd (56%) | driftwood | 29 | 986 (39.8%, rank 2) | driftwood | 40 | 986 (39.8%, rank 2) | 40 | 9 / 0 |
| 5 | silver-grey husk; is given to someone as an apology | driftwood (59%) | driftwood | 24 | 1455 (58.7%, rank 1) | shakuhin | 11 | 18 (0.7%, rank 11=) | 9 | 24 / 1 |
| 6 | deep violet shell; is mostly ignored | conch (87%) | conch | 22 | 2151 (86.7%, rank 1) | conch | 12 | 2151 (86.7%, rank 1) | 5 | 22 / 12 |
| 7 | amber spindle; is used as a fishing float | seaweed (18%) | bulrush | 9 | 197 (7.9%, rank 3) | drift | 12 | 16 (0.6%, rank 25) | 8 | 0 / 0 |

## Phi-4-mini p0 (`e1-phi4mini-p0`)

| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands | first answers | settled | the mode leads, n = 2 / 32 |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | blue-black coil; is used as a fishing float | coil (21%) | float | 22 | never | float | 14 | never | 5 | 0 / 0 |
| 1 | rust-orange ring; is used to plug leaks in boats | ring (68%) | rubberworm | 9 | 210 (8.5%, rank 2) | hummingring/rubbyring | 17 | 2 (0.1%, rank 26=), 33 (1.3%, rank 8) | 6 | 5 / 0 |
| 2 | amber wedge; is used to keep bread fresh | root (24%) | cliffstone | 13.50 | 39 (1.6%, rank 9) | amberwedge | 26 | 58 (2.3%, rank 7) | 1 | 0 / 0 |
| 3 | blue-black knot of fibres; is given to someone as an apology | coconut (7%) | knot | 23.50 | 165 (6.7%, rank 2) | knot | 15 | 165 (6.7%, rank 2) | 5 | 0 / 0 |
| 4 | speckled brown hollow stalk; is used as a fishing float | leaf (14%) | float | 24 | 9 (0.4%, rank 39=) | willow | 17 | 216 (8.7%, rank 2) | 3 | 0 / 0 |
| 5 | silver-grey husk; is given to someone as an apology | shell (44%) | sorry | 16 | 83 (3.3%, rank 5) | silvergreyhusk/silvershell | 4 | never, never | 0 | 0 / 0 |
| 6 | deep violet shell; is mostly ignored | shell (45%) | violetsnap | 14 | 349 (14.1%, rank 2) | snapback | 12 | 1 (0.0%, rank 70=) | 0 | 1 / 0 |
| 7 | amber spindle; is used as a fishing float | spindle (68%) | float | 11.50 | never | kneefloat | 18 | never | 6 | 3.50 / 0 |
