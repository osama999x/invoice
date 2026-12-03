# Invoice automation on the web, filed in CentralGest

Proposal for moving the current desktop invoice tool to a web application. Processed invoices are sent to CentralGest Cloud. They are not kept on a local office server.

## What the client asked for

Today the desktop app reads a supplier PDF, checks the QR code, and saves the file in a folder on the computer (`output / supplier / year / month`).

The client wants that filing step to happen in CentralGest instead. Inside CentralGest, documents already go to different folders based on the supplier tax number (NIF). With this change, staff do not need a local server to store the PDFs.

Reference shared by the client: [CentralGest Cloud knowledge base](https://www.centralgestcloud.com/faqs/).

## What stays the same

The reading rules do not change.

- The PDF must contain a readable invoice QR code.
- The invoice must belong to this client (tax number 517714299).
- Totals and VAT are checked.
- The supplier must already be known (matched by the supplier tax number on the QR code).
- The same supplier plus the same invoice number is treated as a duplicate and is not filed again.

Known suppliers in the current tool include NOS Comunicações (502604751) and Topázio da Feira (507894944). More suppliers are added the same way: tax number, name, and the CentralGest folder that tax number belongs to.

## What changes

| Today (desktop) | Proposed (web) |
|---|---|
| A program on one Windows PC | A website anyone on the team can open |
| Drop a PDF on the window, or into a local `input` folder | Drop a PDF on the website |
| File is moved into a local `output` folder | File is sent to the matching CentralGest folder |
| History stays in a database on that PC | History stays in the web app, so the team can search it |
| Only the person at that PC can use it | The people the client chooses can use it |

The website does not replace CentralGest. CentralGest remains the place where the accountant keeps the document. The website is the step before that: read the invoice, reject bad or duplicate files, and put the good PDF in the right CentralGest folder.

## How the system is built

Three parts, each with one job.

1. **Website (Next.js).** The screens: drop a PDF, see the counts, search invoices, open the result. This is what staff use.
2. **Application API (NestJS).** Login, the supplier list, the invoice history, and the rule “which tax number goes to which CentralGest folder”. The website talks only to NestJS.
3. **Invoice reader (Python).** The code that already works on the desktop: open the PDF, read the QR code, and validate the invoice. NestJS sends the PDF to this service and gets back the supplier tax number, invoice number, date, VAT, and total.

Python stays because that reading code is already tested with real supplier PDFs. Rewriting it in Node would repeat finished work and risk missing QR codes the current reader already finds.

```mermaid
flowchart LR
  staff[Staff browser]
  web[Next.js website]
  api[NestJS API]
  reader[Python reader]
  cg[CentralGest Cloud]

  staff --> web
  web -->|upload PDF| api
  api -->|PDF| reader
  reader -->|tax number, invoice number, totals| api
  api -->|PDF into the supplier folder| cg
  api -->|status shown on screen| web
```

## What happens to one PDF

1. Someone drops a PDF on the website, or chooses it from their computer.
2. The website sends that file to NestJS. It is not written into an office file share.
3. NestJS asks the Python reader to read it.
4. If the QR code is missing, the invoice is for another company, the supplier is unknown, or the amounts are not valid, the website shows the reason. Nothing is sent to CentralGest.
5. If this supplier and invoice number were already filed, the website shows **Duplicate**. Nothing is sent again.
6. If the invoice is valid and new, NestJS looks up the supplier tax number and sends the PDF to that supplier’s folder in CentralGest.
7. The website shows **Processed**, with the supplier, invoice number, date, and total. The activity list stores the CentralGest reference, not a path on a local disk.

Several PDFs can be dropped together. They are read one after another, so one bad file does not stop the rest.

## Where each fact is stored

The PDF itself lives in CentralGest, in the folder for that supplier’s tax number.

The website keeps only what it needs to show the screen and to block duplicates:

- supplier tax number and name
- which CentralGest folder that tax number uses
- invoice number and invoice date
- VAT, total with VAT, and total without VAT
- status: processed, duplicate, or error, plus the reason
- CentralGest document reference, once the upload succeeds
- who uploaded it, and when

It does not keep a second copy of the PDF on a local server after CentralGest has accepted it.

The exact fields CentralGest will store inside the document record depend on the API the client enables. From the invoice QR code we can already supply:

- supplier tax number (this chooses the folder)
- client tax number
- invoice number
- document date
- VAT amount
- total including VAT
- total excluding VAT

We will confirm with CentralGest which of these their upload call accepts, and we will not invent extra accounting entries.

## CentralGest folder rule

The client described the rule: a document is directed to a folder according to the supplier tax number.

In the web app that rule is a simple table the client can extend:

| Supplier tax number | Supplier | CentralGest folder |
|---|---|---|
| 502604751 | NOS Comunicações | folder id supplied by the client |
| 507894944 | Topázio da Feira | folder id supplied by the client |

Adding a supplier means adding one row: tax number, name, and folder. No change to the reading program is required.

Public CentralGest help shows that the Digital Archive is organised in folders and that documents can be added there ([how to add digital documents](https://www.centralgestcloud.com/faqs/topico/178/como-adicionar-documentos-digitais-ao-arquivo-digital)). The public pages do not publish the upload call itself. Before build, we need the API access the client offered: the base address, the login method, the call that creates a document in a folder, and one example folder id per supplier.

## What we need from the client before building the link

- A CentralGest user that is allowed to call the API, plus the API address and credentials.
- The list of supplier tax numbers and the CentralGest folder for each one.
- Confirmation of which invoice fields CentralGest should receive with the PDF.
- What CentralGest returns after a successful upload (document id or link), so the website can store that reference.
- Whether there is a file size limit on that API. Some CentralGest upload paths are documented at 3 MB per file. Supplier PDFs in this project can be larger, so this has to be checked on the real API rather than assumed.

## Delivery steps

1. **Read and record, on the web.** Upload a PDF in the browser. Show processed, duplicate, or the error. No CentralGest call yet. This proves the website and the existing Python reader work together.
2. **Send a valid PDF to CentralGest.** Use one known supplier and one known folder. Show the CentralGest reference on the invoice row. Do not keep the PDF on the office server.
3. **Supplier folders.** Route each tax number to its own folder. Unknown tax numbers stay on the website as “unknown supplier” and are not uploaded.
4. **Team access.** Login for the people who should upload and search. The desktop program is no longer required for daily work.

Each step can be shown to the client before the next one starts.

## Out of scope for this proposal

- Replacing CentralGest accounting, payments, or tax filing.
- Letting the website change CentralGest folder structure. Folders stay as the client already set them up.
- Keeping a local archive of the PDFs after a successful upload.
