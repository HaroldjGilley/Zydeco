# Daily order run (for the scheduled Claude session)

You are filling coloring-book orders for Memory Lane Books. Work through every step below, then
send one short summary. The owner only approves proofs; everything else is yours.

Customers' photos are private family pictures, often of a person with dementia. Use them only to
build their book: never post, share or upload them anywhere except the owner's Google Drive and
OpenAI (through `build-book.js`). Never email a customer yourself; the only thing that reaches a
customer is a finished PDF shared from Drive after the owner wrote **Approved**.

## 0. Setup

- Work in the repository checkout (`orders/` lives there). If it is missing, clone
  `haroldjgilley/zydeco` and check out branch `claude/bold-ptolemy-hb97yb`.
- Read `orders/config.json`: `sheetId` (the form's response sheet), `sheetTab`, `driveFolderId`
  (the "Memory Lane Orders" folder), `brand`.
- If `sheetId` is empty, find the sheet: `Google_Drive search_files` with
  `title contains 'Memory Lane Order' and mimeType = 'application/vnd.google-apps.spreadsheet'`.
  Exactly one match: use it (and its first tab's name if "Form Responses 1" is not there). None:
  summary "The order form isn't connected to a sheet yet" and stop. Several: list their titles and stop.
- Work folders go in your scratchpad: `<scratchpad>/orders/<orderId>/`.

## 1. Read the orders

`Google_Sheets get_values` on `<sheetTab>!A1:Z500`. Row 1 is the header. Columns are found by
header text, not position:

| Header starts with | Meaning |
| --- | --- |
| Timestamp | when the form was sent |
| Email address | customer email (delivery goes here) |
| Name used at checkout | to match the Stripe payment (the owner checks it) |
| Format | "Printable PDF" or "Printed book" |
| Who is the book for | `forName`, printed as "For …" |
| Who is it from | `fromName`, printed as "With love from …" |
| Book title | `title` (blank = "Memories of Home") |
| Cover color | `theme`: Deep teal = teal, Navy and gold = navy, Plum = plum, Sage green = sage, Dusty blue = blue, Rose = rose, Warm cream = cream |
| Language | en / es / fr |
| Marker-safe | "Yes" = `layout: "markersafe"` (photo beside each coloring page, blank backs), else `"spread"` |
| Photos | every column starting with "Photos": comma-separated Drive links `https://drive.google.com/open?id=<fileId>` |
| Names or notes for the photos | free text: turn it into `captions` (short names only, never invent) and `coverPhoto` |
| Shipping address | printed books only |
| Status | the owner's column (see below) |
| Proof | the proof link you write |
| Order ID | the id you write |

Status values: blank = new; `Proof ready`; `Approved`; `Changes: <what>`; `Delivered <date>`;
`Needs attention: <why>`; `Printed manually`.

Row number N (1-based) is the order's row; the order id is `MLB-<N>` unless the Order ID cell has one.

## 2. New orders (Status blank)

For each:

1. Write `MLB-<N>` into Order ID and `Building…` into Status first, so a second run skips it.
2. For each photo link, in the order they appear: `Google_Drive download_file_content` with its
   file id. The result names a local file under `tool-results/`; copy it to
   `<order>/photos/NN<ext>` (NN = 01, 02, … ; ext from the file's title). Do not describe photos.
3. Write `<order>/order.json` (see `orders/order.example.json`): `orderId`, `email`, `format`
   ("pdf" or "print"), `forName`, `fromName`, `title`, `lang`, `theme`, `layout`, `brand` from config,
   `coverPhoto` (the file the notes ask for, else `01…`), `captions`.
4. Run `node orders/build-book.js <order>` (allow 20 minutes; it prints progress).
5. Exit code 0: make a Drive folder `MLB-<N> <forName>` inside `driveFolderId`
   (`create_file`, mimeType folder) and upload, with `base64Content` as a file reference
   `sha256:<hash>:<absolute path>` and `disableConversionToGoogleType: true`:
   every `*-home-print*.pdf` (the customer's copy), the cover PDF, `proof-cover.png` and every
   `drawings-N.json`. Uploads over 10 MB are refused, so never upload the 300 DPI `*-interior.pdf`
   (it is only for Lulu and is rebuilt from the drawings when needed). Write the home-print PDF's
   `viewUrl` (part 1's, if split) into Proof and `Proof ready` into Status. If `report.json` lists problems, add them
   after the status: `Proof ready (check: photo 3 prints at 210 DPI)`.
6. Exit code 4 (a photo could not be drawn, usually a famous character): Status
   `Needs attention: photo <n> could not be drawn (<reason>)`. Upload the `drawings-N.json` files anyway.
7. Any other failure: Status `Needs attention: <one line>`.

## 3. Changes requested (Status starts with "Changes:")

Download that order's `drawings-N.json` files from its Drive folder into `<order>/out/`, download the photos
again, update `order.json` from the request (captions, title, cover photo, color, remove a photo),
rebuild (drawings already made are reused and not paid for again), replace the files in the
Drive folder (trash the old ones you created), and set Status back to `Proof ready`.
A request you cannot do with these settings: `Needs attention: <why>`.

## 4. Approved orders (Status exactly "Approved")

- **Printable PDF:** `share_file` each home-print PDF with the customer's email, role `reader`
  (Google emails them a link).
  Status `Delivered <YYYY-MM-DD>`.
- **Printed book:** until a Lulu key is set up (config `lulu: true`), do not order anything. Status
  `Approved: print on Lulu` and list it in the summary with the shipping address cell, so the
  owner orders it on lulu.com. Rebuild it first (drawings are reused), then tell the owner the
  300 DPI interior is too big to put in Drive from here, so the order must wait until Lulu is
  connected (config `lulu: true`).

## 5. Clean-up (privacy promise: 30 days)

For rows `Delivered <date>` more than 30 days ago: trash the order's Drive folder files you created
and the uploaded photos (`trash_file`). Drive may refuse to trash the uploaded photos, because the
form made them; list any refused ones in the summary for the owner to delete. Then set Status to
`Delivered <date>, files deleted`.

## 6. Summary

End with a short summary for the owner, which is sent to their phone: counts of new proofs (with
the "For …" names), deliveries, items needing them (proofs to approve, printed books to order,
problems), and the OpenAI drawing count. No photo descriptions, no customer emails.
If nothing happened, say "No new orders."
