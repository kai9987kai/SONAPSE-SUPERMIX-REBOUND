# REBOUND · Finding the fifth crystal

A robot in a simulated maze has 60 commands to collect five crystals. Its wall sensor can lie. After the fourth pickup, should it spend its one recovery move trying a less recently attempted exit at a familiar junction?

[Read the verdict](VERDICT.md) · [Open the offline lab](studio/index.html) · [View all comparisons](reports/RESULTS.md) · [Reproduce the run](REPRODUCE.md)

## Try one route in a minute

1. Open `late/studio/index.html` in a browser. The recorded edition works offline. On the first case, select **Pickup 4**. The pickup bit reports the last move. Look for the crystal in the current 5 × 5 view.
2. Choose **Guard turn**. Click the marked earlier view and compare the exits. Return to the turn and compare the proposed arrow with the issued one. One change uses the only recovery move even if it hits a wall.
3. Choose **First split** and **Outcome**. Compare the same case with **Earlier rules** and **Fixed left**. The four alternate continuations use hindsight. Hide the evaluator maps to see the evidence the controller had.
4. Use **All turns** to look for both successes and failures. Some cases contain a turn only for the mapper. Switch **Controller** to examine both policies. The case library emphasizes interventions. For population rates, use the complete results underneath it.

The optional private live edition runs the receiver from observation bytes. A shuffle or opened wall is a local experiment using the same sender packet. It never edits the recorded study. Save and load preserve the case, playback position, edits and checked reconstruction. The integrated model stays local.

## What the comparison holds fixed

The [earlier detector](../cycle/VERDICT.md) can change a command on a repeated observation and proposal, or on a two-observation, two-command cycle. Both triggers retain priority. The [new guard](guard.py) records three 5 × 5 wall patterns and the order of issued exits. It can act after the fourth observed pickup when the last crystal is out of view, at least three exits appear open, the pattern returns after a different one, and the proposed command was already tried there.

All three reasons compete for one intervention. The entire guard occupies 32 bytes. There are no extra commands, sensor inputs, network calls or probe allowances. The four-byte sender packet and the original base models are unchanged. The new rule has no trained parameters.

| Comparison | Question |
| --- | --- |
| CL against CX | Does adding the late opportunity help the advised receiver? |
| CL against CF | Does exit recency help beyond turning left at the same time? |
| ML against MX | Does the same change help a mapper without advice? |
| (CL − CX) − (ML − MX) | Is the added benefit larger with advice? |
| CL against C0 and M0 | How does it compare with the original advised receiver and the reference mapper? |

The confirmation and internal repeat each contain 8,192 primary missions on 1,024 simulated device pairs. Each uses an additional transfer layout per device, 4,096 healthy maps and 1,536 ordinary devices with matched controls. All assignments are retired for future comparisons. The experiment ran on one CPU laptop. It provides no physical robot validation or external replication.

## Review trail

| What to inspect | Files |
| --- | --- |
| Hypothesis, eligibility and lock | [Protocol](PROTOCOL.md) · [Development grid](DEVELOPMENT.md) · [Numeric design](design.json) · [Frozen inputs](configs/freeze.json) |
| New populations | [Mask audit](reports/devices.json) · [Board audit](reports/layouts.json) · [Assignments](configs/) |
| Outcome evidence | [Raw batches](reports/runs/) · [Data dictionary](DATA.md) · [Paired table](reports/comparisons.csv) · [All late turns](reports/late-turns.csv) |
| Reviewer checks | [Separate physics](independent.py) · [Timing and visibility](diagnostic.py) · [Eligibility](coverage.py) · [Four continuations](directions.py) · [Decision audit](reports/review.json) |
| Portability | [Engineering](ENGINEERING.md) · [C99 and standalone WebAssembly](native/README.md) · [Browser check](reports/browser.json) |
| Provenance | [Inherited sources](../SOURCES.md) · [Original experiment](../VERDICT.md) · [Local distribution](DISTRIBUTION.md) |

Run `python -B late/verify.py` in the extracted root for an inventory check. The [reproduction guide](REPRODUCE.md) distinguishes an offline review, a full physical recount and a fresh deployment using the pinned external model.
