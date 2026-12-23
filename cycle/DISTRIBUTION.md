# Local distribution notes

The deliverable is an offline research kit for Kai William Piper. It combines the complete RC1 payload with the cycle study under `cycle/`. The new detector failed the promotion criteria. The contents are suitable for review of the experiment. The public release, licence and account decisions remain open.

## Verify the local kit

Run the following in the source checkout with Python 3.12. Use a new staging directory. Check the ZIP before extraction, then check the extracted files. To reproduce the score without the upstream model see the [offline commands](REPRODUCE.md).

```powershell
$Archive = (Resolve-Path -LiteralPath "dist/SONAPSE-SUPERMIX-REBOUND-CYCLES.zip").Path
$Staging = Join-Path $env:TEMP ("REBOUND-review-" + [guid]::NewGuid().ToString("N"))
python -B cycle/verify.py --zip $Archive
if ($LASTEXITCODE) { throw "Archive verification failed" }
Expand-Archive -LiteralPath $Archive -DestinationPath $Staging
python -B cycle/verify.py --folder $Staging
if ($LASTEXITCODE) { throw "Extracted inventory mismatch" }
```

The two manifests have separate scopes. The parent verifier checks RC1. The cycle verifier covers both sets of files, their exact ZIP membership and the prospective lock. The detached digest allows a recipient to compare a separately obtained value. It is a local integrity check. An independently archived copy is required for external provenance.

## Review before any upload

* Review the [sources and rights](../SOURCES.md) for all inherited code, outputs and recordings. Obtain approval for each target account, repository name, licence, visibility and final file list. If the reviewed inventory changes, rebuild and verify a new package under its own version.
* Keep the live HTML, models, local upstream checkout, integrated receiver binaries, replay streams, working logs, local paths and caches private. The package includes the recorded lab and one compiled component, the [model-free guard](native/README.md) with its source and test vectors. The parent RC1 kit retains its own development selector. The cycle study adds no trainable parameters.
* For a separately authorized release use the GitHub, GitLab and Hugging Face commands in the [parent publishing guide](../release/PUBLISH.md) from the verified, empty export history. Use the combined ZIP and its matching sidecar. Use the cycle verifier above in place of the parent ZIP command. Use a new reviewed tag and `cycle/VERDICT.md` as the notes file on both source hosts. Use [the cycle card](HF_CARD.md) in place of `release/HF_CARD.md` on the Hub. These are instructions for a future publisher only.
* Verify remote branch and peeled tag identities, then independently download the ZIP and sidecar from each approved destination. Compare to the local SHA-256, run the cycle verifier, and open the recorded lab offline. Keep the failed decision and single-host scope visible on every service.

There is no upstream merge or public upload in this study.
