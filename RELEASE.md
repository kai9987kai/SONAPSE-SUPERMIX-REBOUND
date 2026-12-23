# SONAPSE × SUPERMIX · REBOUND

What can a controller learn from seeing the same junction again? A simulated courier has 60 commands to collect five crystals. Its wall sensor can be wrong, and it cannot tell whether the last command moved it. The controller can change **one** command during the whole mission, even if that change hits a wall.

[Download the offline lab](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/releases/download/v1.0.0/REBOUND-Late-Offline.html) · [Complete study ZIP](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/releases/download/v1.0.0/SONAPSE-SUPERMIX-REBOUND-LATE.zip) · [Post-build checks](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/releases/download/v1.0.0/SONAPSE-SUPERMIX-REBOUND-LATE-checks.zip) · [Release files and digests](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/releases/tag/v1.0.0)

Save the HTML and open it locally. No installation, login, model download or network connection is needed for playback. The 821 recorded cases include every late-search decision in the two final test panels. The examples emphasize interventions. Use the complete panels to measure performance.

## Try a rescue and a loss

In **All turns**, select the panel and search for the group number. Choose **Pickup 4**, then **Guard turn**. Compare the issued command with the proposal. Select **Outcome** to examine the alternatives. The true map and alternate outcomes are available only to the reviewer.

| Case | What happened |
| --- | --- |
| Confirmation 5201 | On move 19 the controller changed north to east. Only east finished, on move 26. |
| Repeat 2897 | Two different cells looked the same. West hit a wall. The original south command would have finished on move 60. |

## Evidence across three studies

| Study | State | Required comparisons passed, confirmation / repeat |
| --- | ---: | ---: |
| [Four matching observations](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/VERDICT.md) | 10 bytes | 3 of 8 / 3 of 8 |
| [Two observations and two commands alternating](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/cycle/VERDICT.md) | 19 bytes | 5 of 12 / 5 of 12 |
| [Search for the fifth crystal](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/late/VERDICT.md) | 32 bytes | 5 of 14 / 4 of 14 |

**The original mapper remains the reference.** The last study kept both earlier rules and added a search opportunity after four observed pickups. The candidate and its immediate predecessor ran on the same 8,192 primary missions in each panel.

| Panel | Earlier rules | Late search | Rescues | Losses | Net gain | Required gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Confirmation | 5,817 | 5,819 | 4 | 2 | +2 | 82 |
| Internal repeat | 5,869 | 5,878 | 13 | 4 | +9 | 82 |

Testing all four directions at the recorded late turns gave an upper limit of 7 and 14 additional wins, even with hindsight and the option to defer. The mapper without advice also rescued every mission saved by the new rule. These results apply to the simulated tasks and the recorded timing. The internal repeat used fresh assignments on the same machine. There is no external replication or physical robot trial.

[All comparisons](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/late/reports/RESULTS.md) · [Protocol](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/late/PROTOCOL.md) · [Data dictionary](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/late/DATA.md) · [Reproduction](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/late/REPRODUCE.md) · [Native guard](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/late/native/README.md)

## Check the files

Download the combined ZIP and its [SHA-256 file](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/releases/download/v1.0.0/SONAPSE-SUPERMIX-REBOUND-LATE.zip.sha256). Extract into a new folder. From the extracted root, run the following commands. Python 3.12 with its standard library verifies all three inventories. The optional Node command tests the 4,075-byte standalone WebAssembly guard.

```sh
python -I -B late/verify.py
node late/native/test_portable.mjs
```

The earlier studies remain in the root and `cycle/`. The newest study is in `late/`. Original reports retain the publication status and local paths relative to the project as recorded at build time. The release tag identifies this public export. The public history starts from the verified inventories. Local development commit IDs inside receipts identify the original research checkout.

The [engineering record](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/late/ENGINEERING.md) covers 122 passing tests, platform checks and the power-interruption recovery. A fresh offline extraction reproduced all 18 checked outputs across 482,759 receiver episodes and 21,740,055 commands in the late-search study, including smoke and development. Re-running the complete policy requires the pinned external dependency.

Research lead **Kai William Piper**. See [sources](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/SOURCES.md) and [component notices](https://github.com/kai9987kai/SONAPSE-SUPERMIX-REBOUND/blob/v1.0.0/NOTICES.md). Upstream model weights, private live builds, machine-specific logs and working caches are excluded. This release adds no blanket license.

## Release asset digests

```text
516f966f4b7709dc915d88d9c0a52440208aeae1160729ffcac84cefed1fcc0e  SONAPSE-SUPERMIX-REBOUND-LATE.zip
a54f7eda49fffd9146903dceeaefd51a747b891adce99f8b32b27b05187bd998  SONAPSE-SUPERMIX-REBOUND-LATE.zip.sha256
22770acbb45d880b3f1a6aee5294382499b50f6865eb878df565ca4dc369e040  SONAPSE-SUPERMIX-REBOUND-LATE-checks.zip
afed1add15275aa5444e130de1d8da0530c1f2f9b42c7588fae552ba5252da3f  SONAPSE-SUPERMIX-REBOUND-LATE-checks.zip.sha256
23a4a27b1ee701cea0cfdf45ca2fa6220063ee01ca5d4c07ac20cf6a6b453fa9  REBOUND-Late-Offline.html
5b30653ba2915fbe93e02dbdf0f3928b12406b4cdcf1cd44c91cb41c50d9b5ba  REBOUND-Late-Offline.html.sha256
```
