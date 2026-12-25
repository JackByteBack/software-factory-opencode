# Pre-release APK audit with REA

> Feature: Audit the release APK with REA before publishing

## Context
- Release builds land in `android/app/build/outputs/apk/release/app-release.apk`.
- The repo has no automated check of the APK's signing identity or declared
  permissions; reviewers currently read `AndroidManifest.xml` by hand.
- The factory has the REA MCP server wired (`rea_*` tools, see `docs/rea-tools.md`),
  including `rea_inspect_android_package`, `rea_inspect_apk_signature`,
  `rea_decode_android_resources` and `rea_inspect_byte_entropy`.

## Requirements
1. Add `docs/apk-audit.md` describing the pre-release audit: which REA tools to
   run, what each result must show, and what blocks a release.
2. Record the audit of the current release APK in `docs/apk-audit.md` with the
   Evidence ids, signing schemes, SDK levels, permissions and any limitations.

## Acceptance criteria
1. `docs/apk-audit.md` exists and lists every blocking condition: debug
   signing, missing v2/v3 signature, new dangerous permission, `minSdk` lower
   than 26, or unresolved REA limitations.
2. Every APK fact in the doc cites a REA `evidence_id` and matches
   `rea_inspect_android_package` / `rea_inspect_apk_signature` output.
3. `AGENTS.md` links to `docs/apk-audit.md` under release checks.

## Out of scope
- Changing app code or Gradle signing config.
- Adding CI; the audit is run by hand before publishing.

## Assumptions
- The release APK is built locally and available at the path above before the
  audit runs.
