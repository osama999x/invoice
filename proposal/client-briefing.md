# POLICALÇO Invoice Organization — client briefing

This is the working Windows app for organizing supplier invoices from scans. It reads the Portuguese AT QR code, files each PDF by supplier, and emails a report on a schedule the client chooses.

The date printed on the invoice does not decide which email it appears in. The report uses the day the PDF arrived in the app, in the timezone selected in Settings.

## What the app does

1. A scanner, or a person, drops one PDF into the `input` folder.
2. The app reads the QR code and checks the supplier tax number (NIF).
3. It files the PDF and records one row: supplier, invoice number, printed date, amounts, and status.
4. At the scheduled time it emails a report of the invoices that arrived in that period. Two CSV files are attached.

The same file is never processed twice. Registering a supplier later does not change the day the invoice arrived.

## Where files live

The client picks the folder in **Storage**. The app creates:

| Path | Role |
|---|---|
| `input` | Watched folder. New PDFs land here. |
| `output\Supplier\Year\Month\` | Filed invoices. The name is `InvoiceNumber_DD_MM_YYYY.pdf`. |
| `output\Others\` | PDFs whose QR could not be read. |
| `invoices.db` | Local database. Nothing is sent to a server except the report email. |

Settings, including the report address and schedule, stay in `settings.json` next to the app.

## What happens to each PDF

| Status | When | What the client sees |
|---|---|---|
| Processed | The supplier NIF is already registered, and this invoice number is new. | PDF moves into that supplier’s year/month folder. Amounts count in the totals. |
| Unknown supplier | The QR is valid, but that NIF is not registered yet. | The invoice waits. After the supplier is saved, the app files every waiting invoice for that NIF. |
| Duplicate | That supplier and invoice number were already filed. | A new row is recorded. The original file is left where it is. It is not added to the money total. |
| Others | No QR, an unreadable QR, or a PDF that fails the checks. | The file moves to `output\Others`. It is listed in the report and is not added to the money total. |

Built-in suppliers on a new database: NOS Comunicações, Topázio da Feira, and the Others folder. Any other supplier is added on the Suppliers page with NIF, name, and folder name.

## What the QR is used for

The app reads the AT QR. It does not generate QR codes.

| Field | Use |
|---|---|
| A | Supplier NIF |
| B | Customer NIF, when present |
| F | Document date, used for the folder and the file name |
| G | Invoice number, used for the file name and the duplicate check |
| N | VAT total |
| O | Total with VAT |

## Email reports

Settings → Report schedule. The clock time is the time in the timezone chosen there, not the timezone of the PC.

The email is a snapshot of invoices already saved when the clock reaches that time. Set the send time after the day’s invoices have arrived. An invoice that arrives later the same day is not added to an email that already went out.

The money total includes **processed** invoices only. Unknown supplier, unreadable, and duplicate rows are listed with their status and are left out of the total. The message shows up to 30 rows. The attached `invoices.csv` has every invoice in the period, with both the arrival day and the date printed on the invoice.

### Daily

Every invoice that arrived on that calendar day, whatever date is printed on the PDF.

Example: the report runs on 3 December. A PDF dropped on 3 December whose invoice is dated 9 March is included. A PDF dropped on 2 December is not.

### Weekly

Monday of that week through the report day. The rest of the week is not included, because those invoices have not arrived yet.

Example: the report runs on Wednesday 2 December. It includes invoices that arrived on Monday 30 November, Tuesday 1 December, and Wednesday 2 December.

### Monthly

From the 1st of the current month through the report day.

Example: the report runs on the 26th. It includes invoices that arrived from the 1st through the 26th. Invoices that arrive on the 27th wait for a later report whose window covers that day.

### Yearly

From 1 January through the report day.

Example: the report runs on 15 October. It includes invoices that arrived from 1 January through 15 October.

### Custom cron

The five-field expression only decides **when** the email is sent. Each custom email lists every invoice the app has received up to that day. If the app has been running for two years, those two years of arrivals are in the email.

Example: `0 8 * * 1` sends at 08:00 every Monday and attaches the full history saved so far.

## Pages

| Page | Use |
|---|---|
| Dashboard | Counts, totals, invoice list, drop zone, preview, activity log, folder watch. |
| Suppliers | Search, add, and update a supplier by NIF. Saving a new NIF files the invoices that were waiting for it. |
| Storage | Choose the documents folder. Shows whether input, output, Others, and the database are reachable. |
| Export | Writes `suppliers.csv` and `invoices.csv` to a folder the user picks. This is the full database, not one report period. |
| Settings | Report address, daily / weekly / monthly / yearly / custom schedule, timezone, mailbox password, and a test email. |

Language in the sidebar: English or Portuguese. The report is sent in the language selected at send time.

## What this app does not do

- It does not issue invoices or generate the AT QR code.
- It does not post invoices to Centralgest or any accounting API.
- It does not upload the PDF archive. Only the scheduled report email leaves the PC.
- It does not repeat an invoice in a later daily report just because the invoice’s printed date is old. Once its arrival day has passed, it belongs to that day, that week, that month, and that year.

## Sharing the app

Build with PyInstaller (`Supplier Invoices.spec`). Send the whole `dist\POLICALCO Invoice Organization` folder as a zip, by Drive or USB. Do not commit `dist` or `build` to git: the OpenCV library used to read QR codes makes a single file larger than GitHub allows.

The next build leaves out the unused OpenCV video library (about 30 MB). QR reading still uses OpenCV on the scanned page, so the folder remains a desktop app of roughly this size.
