# Backend field and content rules

## Hierarchy mapping

| Local concept | Backend area | Required mapping |
| --- | --- | --- |
| Museum | 景区 | Select the existing museum record; do not recreate it |
| Exhibition hall | 景点管理 / 景点 | Create the real hall name; if no hall is supplied, use the museum name |
| Exhibit | 展品管理 | Select the museum and exact hall |
| Museum introduction | 讲解内容管理 | Type `景点介绍`; museum and hall selected; exhibit empty |
| Exhibit narration | 讲解内容管理 | Type `展品介绍`; museum, hall, and exact exhibit selected |

## Local source precedence

Use this order for narration text:

1. An explicitly user-designated optimized file.
2. `讲解词_优化版.txt`.
3. Another text file whose name clearly contains `优化版`.
4. A plain `讲解词.txt` only when the user has authorized non-optimized fallback.

Treat `简介` as the museum-introduction source. Do not upload the introduction as an exhibit narration.

For an exhibit `图片` directory containing one supported image, use that image even when its filename is a hash rather than `001.jpg`. When several images exist and no rule identifies the primary one, stop and resolve the choice instead of guessing.

## Hall creation

Create missing halls in 景点管理 before exhibits.

- Use the supplied hall name when present.
- For `未标注展厅` or a museum with no real hall division, create a hall named exactly after the museum.
- Prefer an image under `简介/图片` when no hall image is supplied separately.
- If both introduction and image are missing, research an official or authoritative source. Use a current, relevant, unwatermarked image and record its source.

## Exhibit creation and numbering

Create or update these fields:

- 所属景区: museum
- 所属景点: hall
- 展品名称: exact local exhibit name after the numeric prefix
- 展品编码: four digits such as `0001`
- 缩略图URL: selected exhibit image
- 图片URL: selected exhibit image, unless a separate full image is supplied

Determine the intended ordering before the first write. If source folders restart at `001` in multiple halls, do not create duplicate backend codes. Establish a museum-wide or user-approved ordering and generate one unique sequence.

When correcting a batch that accidentally starts at `0002`, renumber it from `0001` while preserving name-to-content mapping. Record old code, new code, exhibit name, and save result.

## Images

The observed form accepted PNG/JPG/JPEG and displayed a 1 MB limit. Verify the current live form before each batch because limits can change.

- Reject or preprocess files that exceed the current limit before opening the upload dialog.
- Manually check content, orientation, relevance, and watermarks.
- For corrections, remove the existing item from both image groups and wait for the removal animation to finish.
- Upload to both groups independently; one successful field does not populate the other.
- A local `blob:` preview proves only that the browser loaded the file. Save, reopen, and require persistent server URLs for final verification.

## Explanation content

For museum introductions:

- Type: `景点介绍`
- Exhibit: empty
- Dialect: `普通话` unless instructed otherwise
- Content: optimized or officially sourced museum introduction

For exhibits:

- Type: `展品介绍`
- Exhibit: exact matching exhibit
- Dialect: `普通话` unless instructed otherwise
- Content: optimized narration text

The observed explanation editor exposed `展品名称` but no editable `展品编号`. This indicates that code changes should not by themselves break the association. Still verify every affected explanation after renumbering, because only the live backend can confirm current behavior.

## Duplicate policy

Search before creating. Inspect every results page, not only the visible first page.

- Same museum + hall + exhibit name: treat as an existing record and compare fields.
- Same code but different name: stop; resolve the collision before editing.
- Same name in a different hall: confirm whether it is genuinely a separate exhibit.
- Existing narration for the same exhibit, type, and dialect: edit only if the user requested a correction; otherwise skip.
- A previously uploaded museum folder must not be uploaded again merely because it appears in a new source root.
