# Browser workflow

## Prepare the session

1. Use a browser-control skill available in the environment; prefer the user's existing authenticated Chrome session when the task depends on its login.
2. Read that browser skill completely before acting.
3. Claim the already-open `online-guide.aitourist.net` tab or navigate there in the selected browser.
4. Verify the page title, URL, visible museum filters, and current section.
5. Confirm file access permission is enabled if local uploads fail.

Use semantic locators based on roles, labels, exact button text, and table rows. Use coordinates only when a hover-only control cannot be reached semantically, and verify the resulting state immediately.

## Inspect before writing

Open the relevant create/edit dialogs and record the actual field labels, accepted file types, size limits, required fields, and save behavior. Backend releases may change these details.

Run read-only queries for each target museum:

- 景点管理: existing halls
- 展品管理: existing exhibit names, codes, and images
- 讲解内容管理: existing museum introduction and exhibit narration rows

Traverse pagination and record counts. Build an upload ledger before the first mutation.

## Select and filter reliably

For each operation:

1. Reset old filters.
2. Select the museum by exact name.
3. Select the hall by exact name when relevant.
4. Search the exact exhibit code or name.
5. Require the returned row to contain the expected museum, hall, name, and code before opening Edit.

Never rely on the row number because sorting and pagination change it.

## Upload a file

Use the browser's supported file-upload mechanism. Prepare the file-chooser wait before clicking the upload control, then set an absolute local path. Do not fake a file input with DOM mutation or call undocumented upload endpoints.

For each image group:

1. If an old image exists, focus its upload-list item and invoke the visible delete control or the supported Delete-key action.
2. Wait until the old list item count becomes zero; UI removal can animate for several hundred milliseconds.
3. Start waiting for the file chooser.
4. Click the upload card.
5. Set the absolute image path.
6. Wait for exactly one preview item and no visible validation error.

Repeat independently for `缩略图URL` and `图片URL`.

## Save and verify one record

Before clicking 确认, re-read the dialog values. After saving:

- Require the dialog to close.
- Require a success message when the UI provides one.
- Search the record again and reopen it.
- Confirm the exact name and code.
- Confirm both image fields persist with server URLs rather than temporary `blob:` URLs.
- For narration, confirm type, dialect, exhibit selection, and content are still present.

Only after this pilot passes should the remaining batch run.

## Batch with checkpoints

Process small groups and keep a ledger with these states:

`planned -> matched -> uploaded -> saved -> reopened -> verified`

Stop the batch immediately when a row mismatch, collision, missing file, validation message, unexpected dialog, or save failure occurs. Preserve the last verified checkpoint and diagnose before resuming.

## Final reconciliation

For each museum:

1. Collect every exhibit row across all pages.
2. Compare its name set with the local inventory.
3. Verify codes form the intended sequence and are unique.
4. Reopen every corrected image record and check both URLs.
5. Collect every `展品介绍` row and compare its exhibit-name set with the exhibit set.
6. Confirm exactly the intended `景点介绍` row exists.
7. Report counts and any deliberately skipped duplicates.

Keep the final backend tab available to the user. Do not claim full verification if only a subset was reopened.
