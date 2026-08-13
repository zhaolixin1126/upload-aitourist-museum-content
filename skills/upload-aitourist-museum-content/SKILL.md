---
name: upload-aitourist-museum-content
description: Inspect local museum content folders and safely create, update, or audit museums, halls, exhibits, images, codes, introductions, and exhibit narrations in the 小苏伴你游 online-guide backend. Use when asked to upload museum materials to online-guide.aitourist.net, avoid duplicate uploads, repair exhibit images or four-digit numbering, confirm narration associations after renumbering, or reconcile local museum folders with existing backend records.
---

# Upload Aitourist Museum Content

Operate the authenticated 小苏伴你游后台 conservatively. Build a local inventory first, inspect the live form before writing, run one pilot record, then batch only after the pilot is verified.

## Respect the authorization boundary

- Treat “检查、研究、看看” as read-only. Do not create or edit records unless the user authorizes the upload or correction.
- Use the currently authenticated browser session. Never inspect cookies, passwords, local storage, or tokens.
- Preserve unrelated existing records. Prefer editing a known record over deleting and recreating it.
- Stop and ask when a required mapping is ambiguous, a save would overwrite a different record, or the current form differs materially from this workflow.

## Load the relevant guidance

- Read [references/backend-rules.md](references/backend-rules.md) before creating or editing records.
- Read [references/browser-workflow.md](references/browser-workflow.md) before controlling the backend UI.
- Run `scripts/audit_materials.py` before a nontrivial batch. Use its inventory as the upload ledger.

## Execute the workflow

1. Locate every user-specified source folder. Include additional folders named later in the conversation.
2. Run the material audit. Prefer optimized narrations; do not silently substitute a plain narration when an optimized file was requested.
3. Inspect the backend hierarchy and all relevant pagination. Record existing halls, exhibit names, exhibit codes, image state, and explanation rows.
4. Produce an exact plan per museum: hall creation, exhibit creation or update, code, image path, narration path, and duplicate disposition.
5. Resolve missing assets before writing:
   - Use the museum or hall `简介/图片` material for a hall with no separately supplied hall image.
   - If no suitable image exists, search current official or authoritative sources and select an unwatermarked image.
   - If the museum introduction is absent, obtain a current official introduction and keep a source note.
6. Run one complete pilot: hall if needed, one exhibit, both image fields, exhibit narration, save, reopen, and verify.
7. Upload the remaining records one by one. Re-check museum, hall, exhibit name, and code immediately before each save.
8. Reconcile the finished backend against the local ledger. Verify set equality, counts, codes, images, and explanation associations.
9. Report completed counts, skipped duplicates, corrected records, unresolved items, and the evidence used for verification.

## Enforce core data rules

- Treat the pre-existing backend 景区 record as the museum.
- Treat 景点 as the exhibition hall. When no hall exists in the source, create one named exactly after the museum.
- Put each exhibit in its matching hall.
- Format exhibit codes as four digits, beginning with `0001`, with no gaps or duplicates in the agreed scope.
- Use `讲解词_优化版.txt` or another clearly marked optimized version when present and requested.
- Upload the exhibit image to both `缩略图URL` and `图片URL` unless the user explicitly supplies separate files.
- Create the museum introduction under 讲解内容管理 with type `景点介绍` and no exhibit selected.
- Create exhibit narrations with type `展品介绍`, the exact exhibit selected, and `普通话` unless the source or user specifies another dialect.
- Do not fabricate audio. Upload audio only when provided or explicitly requested.

## Handle corrections safely

- Before renumbering, capture an old-to-new mapping and confirm each row by museum, hall, and exact exhibit name.
- Update the existing exhibit record; do not delete and recreate it merely to change the code.
- After renumbering, verify that every explanation still shows the correct exhibit name. The observed backend linked explanations through the exhibit selection rather than an editable code field, but re-check the live form because implementations can change.
- For an image correction, replace both thumbnail and full-image fields, save, reopen the record, and confirm both now have persistent server URLs.

## Define completion by evidence

Do not call the task complete merely because clicks succeeded. Confirm all of the following:

- Backend exhibit names exactly equal the intended local exhibit-name set.
- Codes are unique, four digits, and sequential from `0001` in the agreed scope.
- Every exhibit has one thumbnail and one full image, both persistent after reopening.
- Every exhibit has exactly the intended `展品介绍` row.
- Each museum has the intended `景点介绍` row.
- Expected and actual counts match across all pages.
- No duplicate museum, hall, exhibit, or narration was created.

Keep the verified backend tab open for the user and summarize any limitations directly.
