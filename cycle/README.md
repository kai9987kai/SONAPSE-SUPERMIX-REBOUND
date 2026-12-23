# REBOUND · Does a second view reveal a loop?

This is the follow-up to [REBOUND RC1](../VERDICT.md). The experiment gives the receiver one extra way to recognize a stalled route while keeping exactly the same allowance of at most one changed command in 60 moves.

**[Read the verdict](VERDICT.md) · [See the paired results](reports/RESULTS.md) · [Open the offline comparison](studio/index.html)**

**Keep the original mapper as the reference.** The extra trigger rescued 13 of 8,192 primary missions on confirmation and 3 of 8,192 on the internal repeat. Neither panel lost a primary win to the change. The one-point target required 82 net wins per panel. Even a perfect choice at every newly reached failure could only have helped on 22 and 6 missions. The mapper without advice also rescued every one of the same missions.

## What changed

Imagine a receiver that sees a passage, proposes north, sees a second patch, proposes south, and repeats. A guard that waits for four identical views might never act. The new guard compares the raw sensor patches **and** the proposed commands. It needs two distinct patches and two distinct proposals in the order A, B, A, B. The previous command is a separate input to the existing receiver. Neither the guard nor the receiver gets the true position or a collision flag.

The fourth proposal can be replaced immediately. A pickup interrupts the alternating pattern. A missing wall reading clears both histories. A left turn spends the whole shared allowance, even if a wall blocks it. After that the original controller continues from the actual command issued. There is no additional model evaluation or donor message. The state is 19 serialized bytes, nine more than the original 10-byte guard.

| Compare | What the comparison isolates |
|---|---|
| CX versus C2 | Add alternating detection to the cooperative receiver, keeping the same left turn. This is the primary timing test. |
| MX versus M1 | Make the identical change to the mapper without donor advice. |
| CX versus MX | Compare the two controllers with the same two triggers and turn. |
| CY versus C0 and MY versus M0 | Use alternating detection alone. |
| CX versus C1 | Compare the proposed policy with RC1's shadow-mapper fallback. The choice of command also differs. |

## Try it in a minute

1. Open the [single-file recorded lab](studio/index.html). Start with confirmation #282. The case label distinguishes historical, confirmation and repeat routes.
2. Select **First split** to find the first command that differs between the two boards. **Guard turn** jumps to the first substitution on the right. A comparison can have a turn with no split when both rules choose the same command.
3. Clear **Evaluator maps**. The boards now show sensor readings before each command. The four tiles show the recent patches and proposed actions. A repeat in the sensor does not guarantee a physical return.
4. Restore the evaluator maps and select **Outcome**. Compare the finish, cost and, for eligible examples, all four possible continuations from the decision. The receiver cannot see this future information.
5. Use **All turns → Lost win** to inspect repeat #1178 on a healthy sensor. Then open **Results** for the full populations. The tables include every scored mission, even when both methods time out.

The browser includes all 123 decisions where the alternating rule fired first in CX or MX, including transfer and control conditions. These decisions occurred in 84 distinct tasks. Four identical-frame examples and three historical fixtures bring the [verified library](reports/recorded-cases.json) to 91 cases and 42,897 decisions across nine arms. This is a deliberately selected collection. The success rates come from the full scored cohorts.

The optional local live file recomputes the receiver with WebAssembly, retaining the exact sender packet. It supports wall openings and resource shuffles. These edits are demonstrations only. Loading a snapshot reconstructs the trajectory and verifies its visible prefix. The recorded edition in the ZIP does not include the model.

## Study boundaries

A device here is a paired simulated corruption mask on the 5 × 5 sensor. No new physical hardware was tested. The confirmation panel uses pinwheel layouts and three fault lines with 4, 3 and 1 changed cells. The internal repeat uses courtyard layouts and 3, 3 and 2 changed cells. Previous whole-line and two-line families did not have enough distinct eligible pairs. Use matched differences within each panel. The raw success rates across RC1 and this study do not isolate the effect of the detector.

The policy, seeds, allocation files, score, thresholds and sample sizes were frozen locally at commitment `e128dfc01a3267968d86bcbef6ef0f38c22e8d60c7adba16cf2c99b0ff63da70` before opening either panel. Both are spent for further tuning. No model fitting or checkpoint selection was performed. An internal repeat on a single host is limited evidence about these generators.

## Inspect and reproduce

| Start here | Contents |
|---|---|
| [Protocol](PROTOCOL.md) and [design](design.json) | Matched controls, allocation, the one-point timing target, guardrails and inference rules. |
| [Device audit](reports/devices.json) and [layout audit](reports/layouts.json) | Separation from known assignments and between the new cohorts. |
| [Python](guard.py), [adapter](policy.py) and [C99](native/cycle.h) | The pure transition and the state surrounding the unmodified controller. |
| [Standalone WebAssembly guard](native/README.md) | A worked four-command example, the 1,867-byte module, JavaScript API and model-free parity tests. |
| [State checks](reports/automaton.json) and [native checks](reports/conformance.json) | Representative equality classes, malformed inputs, integrated traces and round trips. |
| [Data dictionary](DATA.md) and [raw results](reports/runs/) | Assignment keys, costs, outcomes and checksummed batches. |
| [Engineering notes](ENGINEERING.md) | Inherited and new components, compute costs, run interruptions and verification scope. |
| [Reproduction guide](REPRODUCE.md) | Model-free review, CPU replay, two-laptop collection, native checks and live browser build. |
| [Source inventory](../SOURCES.md) and [distribution notes](DISTRIBUTION.md) | Exact model sources, attribution and publication boundary. |

The package is local. The RC1 index still describes the original release. Use `python -B cycle/verify.py` to verify both inventories together. Keep the build containing the separately acquired model private. Do not treat the combined ZIP as a new upstream release.
