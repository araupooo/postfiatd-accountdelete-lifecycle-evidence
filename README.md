# Postfiatd AccountDelete lifecycle evidence pack

AccountDelete preflight and preclaim validation,
destination validation with no destination creation,
sequence-age and NFToken-remint guards, one-owner-reserve
fee, obligation types versus deletable non-obligations,
deletable entry cap and directory traversal, destination
transfer of balance minus fee, deposit authorization and
credential checks, feature gates, generic transactor order,
signer and regular-key interaction, exact result codes and
branch order, and negative cases, at a pinned commit.
Evidence: `evidence/2026-12-24-accountdelete/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs, MANIFEST.sha256,
transcript archived in repo; the genuine clean-clone check
runs in CI at the final commit). CI: harness, upstream pin,
manifest, tamper detection, clean clone; separate
tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and hosted CI run
evidence for the final commit.
