---
language:
- en
tags:
- navigation
- simulation
- reproducibility
- evaluation
- webassembly
---

# SONAPSE × SUPERMIX · REBOUND late search

Research evidence and a small fixed guard for a simulated navigation task. This is a draft for review by Kai William Piper. Distribution and licensing decisions remain open. The kit contains no new trained weights.

A controller has 60 moves to collect five items with imperfect wall readings. After four pickups it can reuse a familiar junction to try a different exit. A single 32-byte state carries the earlier identical-frame and alternating-cycle rules and the new history. One substitution exhausts the shared allowance.

## Result

**The candidate failed the promotion rule.** Keep the original mapper as the reference. The selected controller earned 5,819 and 5,878 wins on two panels of 8,192 structured missions. The previous controller earned 5,817 and 5,869. The new timing gained two and nine net wins against a target of 82 on each panel. The one-sided adjusted lower limits for these gains were negative. Fourteen tests were required per panel. Five passed on confirmation and four on the internal repeat.

The no-advice mapper with the same change rescued every structured case the advised receiver rescued. Compared with its own parent, the advised receiver lost three and four net healthy wins on 4,096 layouts per panel. The retrospective four-direction review allowed at most seven and fourteen extra structured wins at the observed opportunities. Those ceilings use outcome information unavailable to any controller.

## Local use

Verify the combined `dist/SONAPSE-SUPERMIX-REBOUND-LATE.zip` and detached digest against a trusted copy. Extract to a clean directory. From the extracted root, run `python -B late/verify.py` and open `late/studio/index.html` offline. Start with `late/VERDICT.md`, `late/PROTOCOL.md`, `late/DATA.md` and `late/REPRODUCE.md`. The earlier studies have their own instructions and manifests.

The standalone Wasm guard uses no model. Test with `node late/native/test_portable.mjs`. Independent physics and scoring require Python 3.12 and NumPy 2.3.5. A complete policy deployment needs the original pinned PARALLAX source and checkpoints obtained separately. The private live lab is excluded.

## Intended use and limits

Use for studying observation ambiguity, comparing recovery decisions, auditing matched controls and teaching simulation. The results depend on procedural sensor faults and layouts. All assignments are retired for future claims. The internal repeat ran on the same Windows ARM64 laptop. There is no external replication, safety certification or physical robot evidence. Read `SOURCES.md` for the upstream sources and rights review.
