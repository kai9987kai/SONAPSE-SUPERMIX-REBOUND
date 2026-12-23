# Local kit and distribution plan

This edition is for local review by Kai William Piper. There was no publication, account change or upstream merge. Keep the [verdict](VERDICT.md) and the scope of the simulated study visible wherever the kit is reviewed.

## Local inventory

The combined ZIP retains the release candidate and the two-command cycle study. Their manifests and archived contents stay unchanged. The third inventory covers `late/` including the original evidence for this experiment, the recorded HTML, the model-free 32-byte guard and its vectors. The parent kit still contains its earlier selector. The late experiment fits no model. The private full receiver, live HTML with checkpoint, upstream checkout, replay streams and compiler work directories are excluded.

From a clean source checkout with the matching cycle ZIP in `dist`, run `python -B -m late.package --zip .work/repacked/SONAPSE-SUPERMIX-REBOUND-LATE.zip` to recreate this edition. The manifest records the source commit before the inventory commit. `--check` tests a proposed manifest, and `--manifest` is the one-time authoring command for an unindexed candidate. Never replace existing evidence to regenerate an index.

```powershell
$Archive = (Resolve-Path -LiteralPath "dist/SONAPSE-SUPERMIX-REBOUND-LATE.zip").Path
$Staging = Join-Path $env:TEMP ("REBOUND-late-" + [guid]::NewGuid().ToString("N"))
python -B late/verify.py --zip $Archive
if ($LASTEXITCODE) { throw "Archive check failed" }
Expand-Archive -LiteralPath $Archive -DestinationPath $Staging
python -B late/verify.py --folder $Staging
if ($LASTEXITCODE) { throw "Extracted inventory mismatch" }
```

Check the full [offline reproduction](REPRODUCE.md) from a new extraction. Compare the digest with a separately obtained trusted value. A local file hash attests only to matching contents.

## If distribution is authorized later

Review [upstream sources and rights](../SOURCES.md) and the [original publishing guide](../release/PUBLISH.md). No blanket licence or redistribution permission is assumed. The account, repository names, visibility, rights to source and derived records, date, tag and final inventory require approval before any transfer. If inventory or licensing changes, build and verify a distinct version. Preserve the research finding.

Use the verified staging tree and a new export history. Avoid publishing the working repository, logs or development history. For separately approved **empty** GitHub and GitLab targets, set `$GitHubUrl` and `$GitLabUrl` to the approved clone URLs. Set `$GitHubProject`, `$GitLabProject` and `$HFProject` to the corresponding owner/project identifiers, and `$Tag` to the approved new tag. Use only the sections for authorized destinations. Existing repositories require an upstream review first. The commands below are a draft for an authorized publisher and were not run.

```powershell
Set-Location -LiteralPath $Staging
python -B late/verify.py
if ($LASTEXITCODE) { throw "Wrong staging tree" }
git init -b main
git config core.autocrlf false
git add --all
git diff --cached --stat
git commit -m "Export reviewed REBOUND late-search study and prior evidence"
git tag -a $Tag -m "REBOUND late search after four pickups"
git remote add github $GitHubUrl
git push github main $Tag
gh release create $Tag $Archive "$Archive.sha256" --repo $GitHubProject --notes-file late/VERDICT.md
git ls-remote github refs/heads/main "refs/tags/$Tag^{}"
git remote add gitlab $GitLabUrl
git push gitlab main $Tag
glab release create $Tag $Archive "$Archive.sha256" --repo $GitLabProject --notes-file late/VERDICT.md
git ls-remote gitlab refs/heads/main "refs/tags/$Tag^{}"
```

For an approved Hugging Face research repository using the parent project's model-repository convention, upload the combined ZIP, detached digest and [card](HF_CARD.md) to the approved empty repository. Label the kit as experiment evidence. There is no new learned checkpoint to deploy.

```powershell
$Leaf = [IO.Path]::GetFileName($Archive)
hf upload $HFProject $Archive "dist/$Leaf" --repo-type model
hf upload $HFProject "$Archive.sha256" "dist/$Leaf.sha256" --repo-type model
hf upload $HFProject late/HF_CARD.md README.md --repo-type model
```

Compare both source branch and peeled tag revisions against `git rev-parse HEAD`. Pin the Hub revision separately. Download each ZIP and digest into a new directory from each approved destination. Compare with the original digest, repeat `late/verify.py --zip` on each copy, test its extracted recording offline and verify links and intended access. A successful local build provides no evidence of a remote release.
