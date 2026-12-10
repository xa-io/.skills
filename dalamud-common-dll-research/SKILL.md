---
name: dalamud-common-dll-research
description: Check the integrity and assembly identity of supplied XIVLauncher.Common.dll copies using static hashes and metadata, and compare them with a trusted release.
---

# Dalamud Common DLL Research

Use this workflow to investigate an unexpected launcher DLL, check a vendor release baseline, or identify which copy changed. Identify the installed launcher version and independently verify the origin of a known-good copy or its SHA-256 digest. A matching digest proves byte identity with that reference. A difference can result from an update, packaging, corruption, or tampering and needs corroboration.

Read [the output contract](references/output-contract.md) when sharing the results. Pass explicit local paths and keep the originals intact.

```powershell
pwsh -NoProfile -File "<skill-root>/scripts/Get-XivLauncherCommonStatus.ps1" -ArtifactPath "<current-dll>" -ExpectedSha256 "<trusted-sha256>"
pwsh -NoProfile -File "<skill-root>/scripts/Compare-XivLauncherCommon.ps1" -ReferencePath "<trusted-dll>" -CandidatePath "<current-dll>"
```

Record the file roles, source provenance, exact SHA-256 digests, assembly identities, and availability. The scripts read filesystem and assembly metadata without loading the target assembly for execution. If the candidate differs, confirm the expected launcher version and compare with a separately obtained vendor copy before proposing an official reinstall or other recovery. Keep any incident evidence private until the user authorizes sharing.
