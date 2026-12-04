# POLICALÇO Invoice Organization

Product guide for daily use. This describes the Windows app as it works today: what each screen shows, how a scanned invoice is filed, and how the report email is built.

The app organizes supplier invoices that already exist. It does not issue invoices, and it does not print the Portuguese tax QR code. The supplier’s invoicing software prints that QR. This app reads it.

One scan is one PDF. One PDF becomes one row in the list.

The invoices stay on this computer. They are not uploaded to a server. The only thing that leaves the computer is the report email.

The app is available in English and Portuguese. The language switch is at the bottom of the left menu. The report email uses whichever language is selected at the moment it is sent.

---

## What the app is for

A scanner (or a person) drops a PDF into a folder. The app:

1. Turns the page upright when the QR code shows the scan is sideways or upside down.
2. Reads the Portuguese tax QR on the PDF.
3. Checks that the invoice is addressed to POLICALÇO, that the supplier is known, and that this invoice number is new for that supplier.
4. Files the PDF in the right folder and adds one row: supplier, invoice number, the date printed on the invoice, VAT, total, and a status.
5. On the schedule you choose, emails a report of invoices that arrived in that window.

```mermaid
flowchart LR
    scan[Scanner or dropped PDF] --> input[Input folder]
    input --> read[Read tax QR]
    read --> decide{Checks}
    decide --> filed[Filed under supplier]
    decide --> wait[Waiting for supplier]
    decide --> others[Others folder]
    decide --> dup[Marked duplicate]
    filed --> list[Dashboard list and totals]
    wait --> list
    others --> list
    dup --> list
    list --> mail[Scheduled report email]
```

---

## What it does not do

- It does not create invoices.
- It does not generate or print the tax QR.
- It does not send invoices into Centralgest or any accounting system.
- It does not upload the PDF archive. The archive stays in the folder you choose.
- It does not put an old printed date into a later daily email. The day the PDF arrived in the app decides the report. The date printed on the paper decides the folder and the file name.

---

## Before the first scan

1. Unzip the app folder somewhere permanent and run **POLICALÇO Invoice Organization**.
2. If Windows blocks the file, choose **More info**, then **Run anyway**.
3. Open **Storage**, choose the documents folder (for example `D:\Invoices`), and save.
4. Point the scanner at that folder’s `input` subfolder.
5. Open **Settings**, enter the address that should receive reports, set the time, and save. The first time the app opens with no address saved, it asks for one.

Watching starts by itself when the app opens. The computer needs to be on, and the app needs to be open, for new scans to be filed and for the report email to go out.

---

## The screen

The left menu has five places.

| Page | What it is for |
|---|---|
| Dashboard | Daily work: drop PDFs, see totals, open an invoice |
| Suppliers | Companies, matched by tax number (NIF) |
| Storage | Where the files live on this PC |
| Export | A full spreadsheet of everything saved so far |
| Settings | Who receives the email, and when |

The title at the top is the page you are on. The line under it is the documents folder. While a PDF is being read, the top bar shows **Processing**.

---

## Dashboard

### Number cards

These six cards are totals of everything saved, not only today.

| Card | What the number means |
|---|---|
| Total invoices | Every row saved, all statuses together |
| Processed | Filed under a known supplier |
| Unknown suppliers | The QR was readable, but that supplier NIF is not in the list yet |
| Others | The QR could not be used, or the invoice is not for POLICALÇO |
| Duplicates | This invoice number was already filed for that supplier |
| Total spent | Money from **processed** invoices only, with VAT. Unknown, Others, and Duplicates are listed and are not added to this number |

Amounts are shown in euro. In English that looks like `16.01 €`. In Portuguese it looks like `16,01 €`.

### Upload invoices

Drop PDF files here, or click and choose them. Only PDFs are accepted. Anything else is skipped and noted in Activity.

A file you drop is copied into the input folder. The original file you picked is left where it was. This is the same result as the scanner dropping a file into the input folder.

### Invoice preview

Shows the page of the PDF you are looking at. **Open PDF** opens the full file in the normal PDF viewer. If nothing is selected, the panel waits for the next invoice.

### Processing

What the app is doing right now.

| Item | Meaning |
|---|---|
| Waiting | PDFs still in the queue |
| In progress | The file being read now. **Idle** means it is waiting for the next PDF |
| Processed | Saved total, same idea as the card above |
| Unknown supplier | Saved total |
| Duplicates | Saved total |
| Unreadable | Saved Others count |

Waiting and In progress come from the live queue. The other four numbers are saved totals.

### Watch bar

**Watching** means the app is looking at the input folder. **Start watching** / **Stop watching** turns that on and off. The path is the folder the scanner should use. The storage button jumps to the Storage page.

When watching starts, every PDF already sitting in the input folder is picked up, not only files that arrive later. The watch looks at that folder only. PDFs placed in a subfolder of input are not seen.

### Recent invoices

Every invoice, newest first, up to 500 rows. Search by supplier name, NIF, or invoice number. Filter by status: All, Processed, Unknown supplier, Others, Duplicates.

Columns: **Invoice date**, **Supplier**, **Invoice**, **Total**, **Status**.

- The invoice date is the date printed on the paper (from the QR). Others rows have no date, so the date shows as a dash.
- An unknown supplier is shown as **Pending** plus the NIF, until you register the company.
- Others rows do not show a money amount.
- Click a row to preview the PDF and open the details window.
- Double-click a normal row to open the PDF.
- Double-click an unknown-supplier row to register that company.

The details window shows supplier, supplier NIF, invoice number, invoice date, total, VAT, total excluding VAT, status, the original file, and the destination file. From there you can open the PDF, or register the supplier when the status is unknown.

The table also has shortcuts to **Suppliers** and **Export**.

### Activity

A plain log of what just happened: a file filed, skipped, already processed, a supplier registered, a report sent, or a report that failed. Useful when a file does not land where you expected.

---

## How one invoice is processed

```mermaid
flowchart TD
    drop[PDF arrives in input] --> ready[Wait until the scanner finishes writing]
    ready --> upright[Turn the page upright if the QR is rotated]
    upright --> qr{Tax QR readable?}
    qr -->|No| others[Move PDF to Others and add an Others row]
    qr -->|Yes| rules{POLICALÇO invoice, total and VAT valid?}
    rules -->|No| others
    rules -->|Yes| known{Supplier NIF already registered?}
    known -->|No| unknown[Leave the PDF in input and mark Unknown supplier]
    known -->|Yes| new{This invoice number already filed for that supplier?}
    new -->|Yes| duplicate[Keep the original file, add a Duplicate row, leave this PDF in input]
    new -->|No| processed[Move PDF to Supplier / Year / Month and mark Processed]
```

The app reads one PDF at a time, even if several arrive together.

Two dates are stored, and they are not the same:

| Date | Where it comes from | What it is used for |
|---|---|---|
| Invoice date | Field F on the QR, the date printed on the paper | Year and month folder, and the date in the file name |
| Arrival day | The moment the app saved the row | Which report email includes this invoice |

Example: a PDF dropped on 3 December whose paper is dated 17 September is filed under September, and it belongs to the 3 December report.

---

## The four outcomes

### Processed

The QR is valid, the customer is POLICALÇO, the supplier NIF is already in the list, and this invoice number is new.

The PDF moves into that supplier’s year and month folder. The amount counts in **Total spent** and in the email total.

### Unknown supplier

The QR is valid, but that NIF has never been saved as a real supplier.

The invoice is not lost. The PDF stays in the input folder. The row shows **Pending** and the NIF. Register the company from that row, or add the same NIF on the Suppliers page. The moment you save, every waiting invoice for that NIF is filed. If one of those invoice numbers was already filed, that waiting row becomes a duplicate instead of a second copy.

### Duplicate

That supplier and that invoice number were already filed.

A row is kept so you can see it happened. The original filed PDF is not replaced, and the money is not added again. The new PDF stays in the input folder. You can delete that copy from input when you no longer need it. The app will not process that same file path a second time.

### Others

The PDF goes to `output\Others` and the row does not count in Total spent. This happens when:

- there is no QR, or the QR cannot be read
- a required QR field is missing or the date, VAT, or total is not usable
- the total is not greater than zero
- VAT is negative, or VAT is larger than the total
- the customer tax number is not POLICALÇO’s NIF **517714299**

The reason is written in Activity, for example “No QR code found in this PDF” or “Invoice is for another client”.

---

## What is read from the QR

The app does not create the QR. It reads the one the supplier printed. The text looks like `A:502604751*B:517714299*F:20260917*G:FT 202692/2722137*N:2.99*O:16.01`.

| Field | Meaning | How the app uses it |
|---|---|---|
| A | Supplier tax number (NIF) | Picks the company and the folder |
| B | Customer tax number | Must be POLICALÇO, NIF 517714299. Any other customer goes to Others |
| F | Document date, `YYYYMMDD` | Year and month folder, and the date in the file name |
| G | Invoice number | File name, and the duplicate check |
| N | VAT | Shown in details, export, and the email |
| O | Total with VAT | The amount in Total spent, for processed invoices |

The total excluding VAT is calculated as total minus VAT. Other letters on the QR (document type, ATCUD, tax breakdown, and so on) are not required for filing.

---

## Where files go

You choose the documents folder on **Storage**. The app creates the rest. Settings themselves stay next to the app, in `settings.json`. The invoice list stays in the documents folder, in `invoices.db`.

```mermaid
flowchart TD
    root[Documents folder you chose]
    root --> input[input]
    root --> output[output]
    root --> db[invoices.db]
    input --> scans[Scanner drops PDFs here]
    output --> supplier[Supplier folder]
    output --> othersFolder[Others]
    supplier --> year[Year]
    year --> month[Month]
    month --> file["InvoiceNumber_DD_MM_YYYY.pdf"]
```

Example, for supplier folder `NOS`, invoice `FT 202692/2722137`, dated 17 September 2026:

`output\NOS\2026\09\FT 202692_2722137_17_09_2026.pdf`

Characters Windows does not allow in a file name (`\ / : * ? " < > |`) are replaced with `_`. If that exact file name already exists, the app adds `_1`, `_2`, and so on, so it does not overwrite a PDF.

Changing a supplier’s folder name later updates the name used for **new** invoices. PDFs already filed stay in the old folder.

If the chosen folder cannot be written, the app tells you and falls back to the folder next to the program.

On Storage you can:

- choose a folder
- see input, output, Others, and the database, and whether each one is accessible
- open the folder in Windows
- reset the path to the application folder (nothing changes until you save)

---

## Suppliers

A supplier is a tax number, a display name, and a folder name.

A new installation already includes:

| NIF | Name | Folder |
|---|---|---|
| 502604751 | NOS Comunicações | NOS |
| 507894944 | Topázio da Feira | Topazio |

The Others folder is created as well. It is not a real supplier and it does not appear in the supplier list.

Any other company is added by NIF, name, and folder name. If you leave the folder name empty, the app uses the supplier name.

On the Suppliers page you can search by NIF, name, or folder. Click a row to fill the form. Saving a NIF that already exists asks you to confirm, then replaces the name and folder. Saving a NIF that had waiting invoices files those invoices immediately.

---

## Export

**Export** writes two CSV files into a folder you choose. This is the full database. It is not limited to one email period. The files open in Excel. They use the language selected in the app.

**suppliers.csv**

NIF, name, folder, and the date the supplier was registered. This includes the built-in suppliers.

**invoices.csv**

Invoice date, supplier, NIF, invoice number, total, status, the filed file path, and the original file path.

The dashboard list shows the newest 500 invoices. The export includes the full set.

---

## The report email

Open **Settings** for this.

The app checks the schedule about once a minute while it is open, and again shortly after it starts. If the computer was off at the planned time, the latest missed report is sent the next time the app is open. It does not send a separate email for every missed day in between. Set the send time for after the day’s scans are in.

The email is a snapshot of invoices already saved when that time arrives. A PDF that arrives later is not pushed into an email that already went out. It belongs to the next report whose window covers that arrival day.

Clear the address and save if you want the emails to stop.

### What the message contains

The subject is `POLICALÇO` plus the report type and the period, for example `POLICALÇO Daily report — 03 Dec 2026`.

Inside the message:

- a short explanation of which arrival days are included
- four counts: Processed, Unknown supplier, Others, Duplicates
- the total with VAT, plus VAT and the total excluding VAT
- a line that the total adds up processed invoices only
- a table of processed invoices by supplier (name, count, total)
- a table of invoices in the period: arrival day, supplier, invoice number, total, status

The on-screen table shows up to 30 invoices. The attached files list every invoice in that period.

Two files are attached:

| Attachment | What it contains |
|---|---|
| suppliers.csv | Processed invoices in this period, grouped by supplier: name, count, total. This is not the full supplier registry |
| invoices.csv | Every invoice in this period: arrival day, invoice date, supplier, NIF, invoice number, total with VAT, VAT, status |

The **Export** page is different. That suppliers file is the company list, and that invoices file is the whole database, including file paths.

### Clock and timezone

Repeat is Daily, Weekly, Monthly, Yearly, or a custom expression.

The time you set is the time in the timezone chosen here. Eight in the morning means eight in that timezone, even if the PC clock is set differently. The default timezone is `Europe/Lisbon`. **Next delivery** shows the next time a report will go out, including a missed time that is still due.

The mailbox password stays on this computer, in `settings.json` next to the program. It is not stored inside the program file. **Send test email** sends one real report immediately, so you can see the message before the schedule runs. The subject starts with `POLICALÇO test email`.

The sending account shown in Settings is `invoices.test@currydor.com`, using a secure connection on port 465. You do not choose a different mail server in the app. You choose the recipient.

### Which invoices are included

The date printed on the invoice is not used for this. Only the arrival day is.

```mermaid
flowchart TD
    mode{Repeat}
    mode -->|Daily| daily[That calendar day only]
    mode -->|Weekly| weekly[Monday of that week through the send day]
    mode -->|Monthly| monthly[The 1st of that month through the send day]
    mode -->|Yearly| yearly[1 January through the send day]
    mode -->|Custom expression| custom[Every invoice saved on or before the send day]
```

**Daily.** Every invoice that arrived on that calendar day.

Example: the report runs on 3 December. A PDF dropped on 3 December is included, even if the invoice is dated in March. A PDF dropped on 2 December is not.

**Weekly.** From Monday of that week through the day the email sends. Later days of the week are not in it yet, because those invoices have not arrived.

Example: the email goes on Wednesday. It includes Monday, Tuesday, and Wednesday. The weekday is taken from the date you pick in **Date and time**.

**Monthly.** From the 1st of this month through the day the email sends.

Example: it sends on the 26th. The 1st through the 26th are included. The 27th waits for a later report. If you pick the 31st, months that do not have a 31st do not get a send that month.

**Yearly.** From 1 January through the day the email sends.

Example: it sends on 15 October. Everything that arrived from 1 January through 15 October is included.

**Custom expression.** The same clock, written as five numbers: minute, hour, day of the month, month, weekday. Sunday is 0 and Monday is 1.

| Expression | When it sends |
|---|---|
| `0 8 * * *` | Every day at 08:00 |
| `0 8 * * 1` | Every Monday at 08:00 |
| `0 8 1 * *` | The 1st of every month at 08:00 |
| `0 8 1 1 *` | 1 January at 08:00 |

A custom email is the full history saved in the app up to that day. It is not only that week. If the app has been running for two years, those two years are in the email.

---

## Everyday situations

**The scanner drops a PDF for NOS, and NOS is already in the list.**  
The row becomes Processed. The file moves to `output\NOS\year\month\`. The total is added to Total spent.

**The scanner drops a PDF for a company you have never entered.**  
The row becomes Unknown supplier. The PDF stays in input. Register the NIF. Every waiting invoice for that NIF is filed at that moment.

**The same invoice is scanned twice.**  
The second row is Duplicate. Total spent does not change. The first PDF stays where it was filed. The second PDF stays in input.

**The page is sideways.**  
If the QR can be seen, the app rotates the page upright before filing.

**The PDF is a delivery note, a photo, or a page with no QR.**  
It goes to Others. It appears in the list and in the report. It is not added to Total spent.

**The invoice is addressed to another company.**  
It goes to Others, with the reason that it is for another client.

**You drop ten PDFs at once.**  
They queue. Processing shows how many are waiting and which file is in progress. Each one is still one row.

**You drop the same PDF again after it was already saved.**  
Activity says it was already processed. It is not filed a second time.

**You change the documents folder.**  
New scans use the new input folder. The watch path follows it. Files already stored are not moved for you. Copy them if you still need them in the new place.

**You rename a supplier’s folder.**  
New invoices use the new folder. Invoices already on disk stay in the previous folder.

**The report time arrives and the PC is asleep or the app is closed.**  
Nothing is sent then. The next time the app is open, it sends the latest report that was due. Keep the app open during the hour you chose.

**You want to check the email before relying on the schedule.**  
Settings → **Send test email**. You receive the same kind of report, immediately.

**You want a spreadsheet of everything, not only this week.**  
Use **Export**, not the email attachments.

**You want the emails to stop.**  
Settings → clear the address → **Save settings**.

---

## A normal day

1. Leave the app open. Watching should say **Watching**, and the path should be the scanner’s input folder.
2. Scans appear in Recent invoices within a short time. Processed rows are already in the supplier folders.
3. If any row says Unknown supplier, register that NIF. The waiting PDFs file themselves.
4. Others and Duplicates stay visible so they can be checked. They do not change Total spent.
5. At the time set in Settings, the report goes to the saved address. **Next delivery** shows when that is.

Scanner into input. The QR decides the supplier, the folder, and the file name. The list and the totals update as each PDF finishes. The email goes out on the schedule you set, for the invoices that arrived in that window.
