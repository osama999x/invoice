# POLICALÇO Invoice Organization

Windows desktop app that files supplier invoices from scanned PDFs. It reads the Portuguese tax QR code (AT), stores each invoice by supplier, and emails a report on a schedule you choose.

Invoices stay on the computer. The report email is the only thing the app sends out. It does not create invoices, print QR codes, or post documents to Centralgest or any other accounting system.

The screen is English or Portuguese. The language switch at the bottom of the sidebar controls both the window and the language of the next report, including the attached CSV files.

`main` has no processing cap. The `clientbuild` branch is a preview build that stops after 30 invoices on that PC.

## Requirements

- Windows
- Python 3.11 or newer (the project is developed on Python 3.14)
- The libraries in `requirements.txt`:

| Package | Use |
|---|---|
| PySide6 | The window (Qt 6) |
| pymupdf | Read the PDF page and turn a sideways scan upright |
| opencv-python, numpy | Find the QR code on the page |
| watchdog | Watch the input folder |
| tzdata | Report timezones on Windows |

## Run from source

From the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe .\src\main_window.py
```

Watching starts when the app opens. The computer needs to be on, and the app needs to be open, for new scans to be filed and for the report email to go out.

### First use

1. Open **Storage**, choose a documents folder (for example `D:\Invoices`), and save.
2. Point the scanner at that folder’s `input` subfolder.
3. Open **Settings**, enter the report address, set the time and timezone, and save. The first launch with no address saved asks for one.

If the chosen folder cannot be written, the app says so and uses the folder next to the program instead.

## Where files live

You pick the documents folder. The app creates the rest. Settings stay next to the program, in `settings.json`. The invoice list stays in the documents folder, in `invoices.db`.

| Path | Role |
|---|---|
| `input` | Scanner destination and dropped PDFs. Only this folder is watched, not its subfolders. |
| `output\Supplier\Year\Month\` | Filed invoices. The file name is `InvoiceNumber_DD_MM_YYYY.pdf`. |
| `output\Others\` | PDFs whose QR could not be used, or that are not for POLICALÇO. |
| `invoices.db` | Local database. Nothing in it is uploaded. |

Example, supplier folder `NOS`, invoice `FT 202692/2722137`, dated 17 September 2026:

`output\NOS\2026\09\FT 202692_2722137_17_09_2026.pdf`

Characters Windows does not allow in a file name are replaced with `_`. If that name already exists, the app adds `_1`, `_2`, and so on. It does not overwrite a PDF. Changing a supplier’s folder name later affects new invoices only. Files already filed stay where they are.

A PDF you drop on the dashboard is copied into `input`. The original file is left where it was.

## Screens

| Page | What it is for | Shortcut |
|---|---|---|
| Dashboard | Drop PDFs, see totals, preview an invoice, watch the input folder | Ctrl+1 |
| Suppliers | Companies, matched by tax number (NIF) | Ctrl+2 |
| Storage | Choose the documents folder and see whether each path is reachable | Ctrl+3 |
| Export | Write the full database to two CSV files | Ctrl+4 |
| Settings | Report address, schedule, timezone, mailbox password, test email | Ctrl+5 |

Ctrl+F jumps to the invoice search. F5 reloads the dashboard.

The dashboard shows six totals for everything saved, not only today: total invoices, processed, unknown suppliers, others, duplicates, and total spent. Total spent is processed invoices only, with VAT. On a narrower window the cards wrap instead of squeezing onto one row.

The invoice table shows the latest 500 rows, newest first. Search matches supplier name, NIF, or invoice number. The status filter is applied in that search, so it is not limited to whatever was already on screen. Click a row to preview it. Double-click a row to open the PDF. Double-click an unknown supplier to register that company.

## What happens to each PDF

One scan is one PDF. One PDF becomes one row.

The app reads the QR, checks that the customer is POLICALÇO (NIF **517714299**), that the supplier NIF is registered, and that this invoice number is new for that supplier.

| Status | When | Result |
|---|---|---|
| Processed | Known supplier, new invoice number | PDF moves to `output\Supplier\Year\Month\`. The amount counts in Total spent. |
| Unknown supplier | QR is valid, NIF is not registered yet | Row waits as Pending plus the NIF. The PDF stays in `input`. Saving that supplier files every waiting invoice for that NIF. |
| Duplicate | That supplier and invoice number were already filed | A row is kept. The original PDF is not replaced and the money is not added again. |
| Others | No QR, unreadable QR, unusable amounts, or a customer that is not POLICALÇO | PDF moves to `output\Others`. It is listed and is not added to Total spent. |

The date printed on the invoice (QR field F) chooses the year/month folder and the date in the file name. The day the PDF arrived in the app is a different day. That arrival day is what the email uses.

A few suppliers are already present on a new database, including NOS Comunicações and Topázio da Feira, plus the Others folder. Any other company is added with NIF, name, and folder name.

### QR fields that are used

The app reads the QR. It does not generate one.

| Field | Meaning | Use |
|---|---|---|
| A | Supplier NIF | Company and folder |
| B | Customer NIF | Must be 517714299. Any other customer goes to Others. |
| F | Document date `YYYYMMDD` | Folder and file name |
| G | Invoice number | File name and duplicate check |
| N | VAT | Details, export, and the email |
| O | Total with VAT | Total spent, for processed invoices |

Total excluding VAT is total minus VAT. Other QR letters are not required for filing.

## Report email

Settings → Report schedule. The clock is the timezone chosen there, not the timezone of the PC. The default is `Europe/Lisbon`.

The app checks the schedule about once a minute while it is open, and again shortly after it starts. If the PC was off at the planned time, the latest missed report is sent the next time the app is open. It does not send a separate email for every missed day. Clear the address and save to stop reports.

The message is a snapshot of invoices already saved when that time arrives. A PDF that arrives later belongs to the next report whose window covers that arrival day. Money in the email is processed invoices only. The message shows up to 30 rows. Two CSV files are attached and list every invoice in the period: `suppliers.csv` (processed invoices grouped by supplier) and `invoices.csv` (arrival day, printed date, supplier, NIF, invoice number, totals, status). Column names and status words follow the language selected at send time.

| Repeat | Which arrivals are included |
|---|---|
| Daily | That calendar day |
| Weekly | Monday of that week through the send day |
| Monthly | The 1st of that month through the send day. A send set for the 31st does not run in shorter months. |
| Yearly | 1 January through the send day |
| Custom | Every invoice saved on or before the send day. This is the full history, not one week. |

A custom schedule is five fields: minute, hour, day of month, month, weekday. Sunday is 0 and Monday is 1. `0 8 * * 1` sends every Monday at 08:00.

**Send test email** sends one report immediately. The mailbox password stays in `settings.json` on this PC. The sending account and server are shown under SMTP in Settings. You choose the recipient. You do not pick a different mail server in the app.

Export is separate from the email. **Export** writes the full supplier list and the full invoice list, including file paths, into a folder you choose. The on-screen list is capped at 500 rows. The export file includes up to 100,000 invoice rows.

## Build a copy to share

```powershell
.\.venv\Scripts\pyinstaller.exe --noconfirm ".\Supplier Invoices.spec"
```

The folder to send is `dist\POLICALCO Invoice Organization\`. Zip the whole folder (the `.exe` and `_internal`). The package is large because QR reading uses OpenCV. GitHub rejects a single file over 100 MB, so send the zip by Drive, WeTransfer, or USB, not by git.

```powershell
cd D:\InvoiceAutomation\dist
Compress-Archive -Path ".\POLICALCO Invoice Organization" -DestinationPath ".\POLICALCO-Invoice-Organization.zip" -Force
```

Before zipping, delete any local `invoices.db`, `settings.json`, `input`, and `output` inside that folder so the recipient does not receive your invoices. Share the whole folder, not only the `.exe`. Rebuild after code changes.

On the other PC: unzip somewhere permanent, run `POLICALCO Invoice Organization.exe`, and if Windows blocks it choose **More info** then **Run anyway**. Then set Storage and Settings as above.

`build/` and `dist/` are gitignored. Do not commit them.

## Project layout

| Path | Role |
|---|---|
| `src/main_window.py` | Window, pages, shortcuts, startup and shutdown |
| `src/processor.py` | One PDF: read, validate, file, record |
| `src/intake.py` | Input-folder watch and the one-at-a-time processing queue |
| `src/database.py` | SQLite suppliers and invoices |
| `src/qr_reader.py`, `src/qr_parser.py`, `src/validator.py` | QR image, AT fields, business rules |
| `src/mailer.py`, `src/report_email.py` | Schedule and the report message |
| `src/ui/` | Qt widgets, theme, icons, dialogs, PDF preview |
| `src/i18n.py` | English and European Portuguese strings |
| `proposal/product-guide.md` | Longer day-to-day description of the same behavior |
| `proposal/how-to-run-and-share.md` | Short run-and-zip steps |

Processing runs off the UI thread. Closing the window stops the folder watch, the report timer, and the preview thread.
