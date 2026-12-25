STATUS: READY

# Build: Pre-release APK audit with REA

## Summary
Added `docs/apk-audit.md` with the blocking conditions and the audit of the
current release APK, and linked it from `AGENTS.md`.

Files changed:
- `docs/apk-audit.md` (new)
- `AGENTS.md`

Commit: `4f2a9c1 Document REA APK audit before release`

## Acceptance criteria
1. [x] `docs/apk-audit.md` lists debug signing, missing v2/v3 signature, new
   dangerous permission, `minSdk < 26` and unresolved limitations as blockers.
2. [x] Facts cite Evidence:
   - `rea_inspect_android_package` (`evidence_id: ev_003_pkg`, confidence
     observed): package `com.example.app`, minSdk 26, targetSdk 35, 7 permissions.
   - `rea_inspect_apk_signature` (`evidence_id: ev_003_sig`, confidence
     observed): v1 false, v2 true, v3 true, one signer certificate.
   - `rea_decode_android_resources` (`evidence_id: ev_003_res`): manifest and
     default strings decoded; limit `locales=default` noted.
3. [x] `AGENTS.md` has a Release section linking `docs/apk-audit.md`.

## Validation
- `rea_inspect_android_package` / `rea_inspect_apk_signature` /
  `rea_decode_android_resources` ran on `app-release.apk`; Evidence ids recorded.
- `rea_close_binary` called; provider released (`binary_session` reports none).
- `python3 factory/doctor.py`: OK.

## Log
### Round 1
Ran the REA audit, wrote the doc and linked it from `AGENTS.md`.
