VERDICT: PASS

## Findings
1. None.

## Notes
- REA Evidence confirms the release is signed with v2+v3 and one signer; no
  debug signature. No dangerous permission was added compared with the
  previous audit. `decode_android_resources` was limited to default locale and
  the doc says so.
