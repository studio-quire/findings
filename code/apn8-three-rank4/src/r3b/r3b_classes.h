// r3b_classes.h -- the seven GL(8,2)-classes of S (three rank-4 forms, D = A+B+C not of rank 4), representatives as
// printed by r3b_config (runs/r3b/config.txt), smallest (a,b,c) codes in each orbit (Claude Opus 5.5, 2026-11-26).
// Names: GL(4,2) = A_8 acts on the 28 nondegenerate forms as on the 2-subsets of 8 points (r3-check.md section 2), so
// a triple is a multigraph of three edges; e.g. "P3+K2" is a path of two edges and a disjoint edge.
#pragma once
#include "r3b_conf.h"

static const SClassRep R3_CLASSES[7] = {
  {"eee",     0x0c, 0x0c, 0x0c, 4320},  // a = b = c
  {"eef-adj", 0x0c, 0x0c, 0x16, 120},   // a = b, c adjacent (a + c nondegenerate)
  {"eef-dis", 0x0c, 0x0c, 0x0d, 96},    // a = b, c disjoint (a + c of rank 2)
  {"star",    0x0c, 0x16, 0x1b, 72},    // three edges at one vertex; D has rank 6
  {"3K2",     0x0c, 0x0d, 0x0e, 48},    // three disjoint edges
  {"P4",      0x0c, 0x0d, 0x16, 24},    // a path of three edges
  {"P3+K2",   0x0c, 0x0d, 0x21, 12},    // a path of two edges and a disjoint one; D has rank 6
};
