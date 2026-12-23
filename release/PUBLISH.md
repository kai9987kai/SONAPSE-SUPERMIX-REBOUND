# Local release candidate · no upload performed

No remote is configured by this project. A release candidate is a package for review. The research decision and the decision to distribute it are independent. Stay local until Kai explicitly approves each service, account, project name, visibility, terms and file inventory. Obtain permission for any upstream-derived material, including recorded data and previews. No new blanket license was applied. For now the original REBOUND additions are supplied for local review with no public redistribution grant. Rebuild the manifest after approved licensing or content changes.

## Review the archive

Use only the verified ZIP inventory. It omits external checkouts, local DLLs, the complete private live HTML containing upstream code and model weights, temporary lock files, and the original log with local user paths. A path-redacted copy preserves the original failures. Review the list of all files and the rendered model card. The only optional learned parameters are selector coefficients in configs/selector.json. Never claim a new base model, upstream merger, external replication or endorsed result.

## Example commands after explicit approval

The following shell variables must be set to the confirmed values by the publisher. Use absolute paths and an empty staging directory outside the checkout. Prepare a clean export history so ignored assets and old diagnostic paths stay local. The proposed project name is SONAPSE-SUPERMIX-REBOUND. Replace the visibility flags if the approved target is private. The local machine has gh and hf. The GitLab example follows the documented [repository](https://docs.gitlab.com/cli/repo/create/) and [release](https://docs.gitlab.com/cli/release/create/) commands and requires glab.

```powershell
python -B release/verify.py --zip $Archive
Expand-Archive -LiteralPath $Archive -DestinationPath $Staging
Set-Location -LiteralPath $Staging
python -B release/verify.py
git init -b main
git config core.autocrlf false
git add --all
git commit -m "Release reviewed REBOUND research artifacts"
git tag -a $Tag -m "REBOUND research candidate"
gh repo create "$GitHubOwner/$Name" --public --source . --remote github
git push github main $Tag
gh release create $Tag $Archive "$Archive.sha256" --repo "$GitHubOwner/$Name" --notes-file VERDICT.md
git ls-remote github refs/heads/main
glab repo create "$GitLabOwner/$Name" --public --skipGitInit
git remote add gitlab "https://gitlab.com/$GitLabOwner/$Name.git"
git push gitlab main $Tag
glab release create $Tag $Archive "$Archive.sha256" --repo "$GitLabOwner/$Name" --notes-file VERDICT.md
git ls-remote gitlab refs/heads/main
hf repos create "$HFOwner/$Name" --repo-type model
hf upload "$HFOwner/$Name" $Archive "dist/$([IO.Path]::GetFileName($Archive))" --repo-type model
hf upload "$HFOwner/$Name" "$Archive.sha256" "dist/$([IO.Path]::GetFileName($Archive)).sha256" --repo-type model
hf upload "$HFOwner/$Name" release/HF_CARD.md README.md --repo-type model
```

Use empty repositories only. If a project already exists, fetch and review its current history first. Verify the GitHub and GitLab main and peeled tag hashes against git rev-parse HEAD. Download the published ZIP and sidecar from each service in a clean session. Pin the Hugging Face revision, verify each file hash and rerun release/verify.py. Check links, visible limitations, anonymous access for public resources and the offline viewer before announcing anything. Preserve negative findings on every platform.
