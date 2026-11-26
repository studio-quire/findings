"""Invented objects: things with no English name, so a population has to coin one.

objects(seed, k) -> list of k descriptions, deterministic in seed. Feature lists are kept plain and concrete so
descriptions read like real things, and combined so that no single feature gives the whole name away.
"""
import random

SIZE = ["thumb-sized", "fist-sized", "palm-sized", "knee-high", "head-sized", "arm-long", "pebble-sized",
        "pumpkin-sized"]
FORM = ["pod", "coil", "husk", "disc", "knot of fibres", "hollow stalk", "bulb", "shell", "lump", "spindle",
        "net-like mesh", "cluster of beads", "wedge", "ring", "bladder", "flat leaf"]
TEXTURE = ["waxy", "felt-soft", "glassy", "rubbery", "papery", "gritty", "slick", "spongy", "bark-rough", "chalky",
           "velvety", "brittle"]
COLOUR = ["pale green", "rust-orange", "slate grey", "milky white", "deep violet", "ochre", "blue-black", "pink",
          "olive", "amber", "speckled brown", "silver-grey"]
TRAIT = ["hums faintly when shaken", "turns warm when held", "smells of pepper", "floats in salt water",
         "glows dimly at night", "curls up when touched", "rattles inside", "leaks a sticky sap",
         "drinks up water and swells", "clicks open in sunlight", "sinks slowly in fresh water",
         "stains fingers yellow", "snaps back into shape when bent", "is cold even in the sun"]
FOUND = ["washes up on the beach after storms", "grows on the trunks of old trees", "is dug out of wet sand",
         "falls from the cliffs in spring", "is found in tide pools", "grows in the reeds by the stream",
         "is left behind by the grazing animals", "hangs in clusters under rock ledges"]
USE = ["is used to keep bread fresh", "is burned to keep insects away", "is worn by children for luck",
       "is used to plug leaks in boats", "is ground into a dye", "is used as a fishing float",
       "is chewed to ease toothache", "is strung up to tell when rain is coming", "is used to scrub pots",
       "is given to someone as an apology", "is used to stuff pillows", "is mostly ignored"]


def objects(seed, k=8):
    r = random.Random(seed)
    out, seen = [], set()
    while len(out) < k:
        f = (r.choice(SIZE), r.choice(TEXTURE), r.choice(COLOUR), r.choice(FORM), r.choice(TRAIT), r.choice(FOUND),
             r.choice(USE))
        if f[3] in seen:          # distinct forms within one world, so objects are easy to tell apart
            continue
        seen.add(f[3])
        size, tex, col, form, trait, found, use = f
        art = "an" if size[0] in "aeiou" else "a"
        out.append(f"{art} {size}, {tex}, {col} {form} that {trait}. It {found} and {use}.")
    return out


if __name__ == "__main__":
    for d in objects(1):
        print(d)
