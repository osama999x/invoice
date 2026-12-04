# Speaking notes — POLICALÇO Invoice Organization

Read this while the app is open. Short lines. Point at the screen when a line says **Point**.

---

## Open (about 20 seconds)

“This is the invoice organizer we built for POLICALÇO.

A scan comes in as a PDF. The app reads the tax QR code on it, finds the supplier, and files the PDF in the right folder. Once a day, or on the schedule you choose, it emails a report of what arrived.

It stays on this PC. The invoices are not uploaded anywhere. The only thing that leaves the computer is the report email.”

---

## What we built

“The job was: take supplier invoices from the scanner and organize them.

We did not build software that issues invoices. The QR code is already printed by the supplier. We only read it.

One scan is one invoice. One PDF in, one row in the list.”

---

## Walk the screen

Stay on **Dashboard** for this part.

**Point at the left menu.**

“Five places.

Dashboard is the daily work.
Suppliers is the list of companies, matched by tax number, the NIF.
Storage is where the files live on this PC.
Export is a full spreadsheet of everything saved so far.
Settings is who receives the email, and when.”

**Point at the top.**

“The title is the page you are on. The line under it is the documents folder. English or Portuguese is in the sidebar. The report email uses whichever language is selected when it sends.”

**Point at the number cards.**

“Total invoices — every row we have saved.
Processed — filed under a known supplier.
Unknown suppliers — QR was fine, but that NIF is not in the list yet.
Others — we could not use the QR.
Duplicates — this invoice number was already filed for that supplier.
Total spent — money from processed invoices only. The other statuses are listed, and they are not added to this number.”

**Point at Upload invoices.**

“Drop PDFs here, or click and choose them. Same result as the scanner dropping a file into the input folder.”

**Point at Invoice preview.**

“The page of the PDF we are looking at. Open it if you want the full file.”

**Point at Processing.**

“What the app is doing right now. Idle means it is waiting for the next PDF.”

**Point at the watch bar.**

“Watching means the app is looking at the input folder. Start watching / Stop watching turns that on and off. The path is the folder the scanner should use. The storage button jumps to the Storage page.”

**Point at Recent invoices.**

“Every invoice, newest first. Search by supplier, NIF, or invoice number. Filter by status. Click a row to see the PDF. If the status is unknown supplier, you can register that company from the row.”

**Point at Activity.**

“A plain log of what just happened. Useful when a file does not file the way you expected.”

---

## How one invoice moves

Say this as the story, then show one PDF if you have one.

“1. The scanner, or a person, puts one PDF into the input folder.
2. The app reads the Portuguese tax QR.
3. It checks three things: is this invoice for POLICALÇO, is the supplier already registered, and is this invoice number new.
4. It files the PDF and adds one row: supplier, invoice number, the date printed on the invoice, the amounts, and a status.

The date printed on the paper is used for the folder and the file name.
The day it arrived in the app is a different day. That arrival day is what the email report uses.”

**Point at Storage if they ask where it went.**

“You choose the documents folder. The app creates the rest.

- `input` — the scanner drops files here.
- `output`, then the supplier name, then year, then month. The file is named invoice number, then day, month, year.
- `output\Others` — PDFs we could not file from the QR.
- `invoices.db` — the list, on this PC. Nothing in that database is sent to a server except the report email.”

---

## The four cases

Use these if they ask “what if…”.

**Processed.**
“The QR is valid, the customer is POLICALÇO, the supplier NIF is already in the list, and this invoice number is new. The PDF moves into that supplier’s year and month folder. The amount counts in Total spent.”

**Unknown supplier.**
“The QR is valid, but we have never saved that NIF. The invoice waits. It is not lost. You open Suppliers, or you register it from the row, and you enter the name and the folder name. The moment you save, every waiting invoice for that NIF is filed.”

**Duplicate.**
“That supplier and that invoice number were already filed. We keep a row so you can see it happened. We do not move the original file, and we do not add the money again.”

**Others.**
“No QR, a QR we cannot read, a total that does not make sense, or an invoice that is not addressed to POLICALÇO. The PDF goes to Others. It shows in the list and in the report. It is not added to Total spent.”

“A few suppliers are already in a new installation, including NOS and Topázio da Feira, plus the Others folder. Any other company is added by NIF, name, and folder name.”

---

## What we take from the QR

“We do not create the QR. We read the one the supplier printed.

- A — supplier tax number. This is how we pick the company.
- B — customer tax number. It must be POLICALÇO. If it is another company, the file goes to Others.
- F — the date printed on the invoice. This chooses the year and month folder, and the date in the file name.
- G — the invoice number. This is the file name, and the check for duplicates.
- N — VAT.
- O — total with VAT. This is the amount in Total spent, for processed invoices.”

---

## Suppliers, Storage, Export

**Suppliers.**
“Search the list. Add or update a company by NIF. Saving a NIF that had waiting invoices files those invoices immediately.”

**Storage.**
“Choose any folder on this PC. After you save, input, output, Others, and the database live there. The watch path changes to the new input folder. Settings themselves stay next to the app, in settings.json.”

**Export.**
“Choose a folder. You get two CSV files: every supplier, and every invoice. This is the full database. It is not limited to one email period.”

---

## The email clock

Open **Settings** before this part.

**Point at Email settings.**

“This address receives the report. Clear it and save if you want the emails to stop.”

**Point at Report schedule.**

“Repeat is Daily, Weekly, Monthly, Yearly, or a custom expression.

The time you set is the time in the timezone chosen here. Eight in the morning means eight in that timezone, even if the PC clock is set differently.

The email is a snapshot of invoices already saved when that time arrives. Set the send time for after the day’s scans are in. A PDF that arrives later is not pushed into an email that already went out. It belongs to the next report whose window covers that arrival day.

The message shows a short table. Two files are attached: suppliers.csv and invoices.csv. The invoice file has both days: the day it arrived, and the date printed on the paper.

Total money in the email is processed invoices only.”

**Daily.**
“Every invoice that arrived on that calendar day. The printed date does not matter.

Example: the report runs on 3 December. A PDF dropped on 3 December is included, even if the invoice is dated in March. A PDF dropped on 2 December is not.”

**Weekly.**
“From Monday of that week through the day the email sends. Later days of the week are not in it yet, because those invoices have not arrived.

Example: the email goes on Wednesday. It includes Monday, Tuesday, and Wednesday.”

**Monthly.**
“From the 1st of this month through the day the email sends.

Example: it sends on the 26th. The 1st through the 26th are included. The 27th waits for a later report.”

**Yearly.**
“From 1 January through the day the email sends.

Example: it sends on 15 October. Everything that arrived from 1 January through 15 October is included.”

**Custom expression.**
“This is the same clock, written as five numbers: minute, hour, day of the month, month, weekday.

Example: `0 8 * * 1` means every Monday at 08:00.

A custom email is the full history saved in the app up to that day. It is not only that week. If the app has been running for two years, those two years are in the email.”

**Point at Next delivery.**

“This is the next time a report will go out. If a planned time was missed because the PC was off, that missed report is still due the next time the app is open.”

**Point at SMTP and Send test email.**

“The mailbox password stays on this PC. Send test email sends one report now, so you can see the message before the schedule runs.”

---

## If they ask what it does not do

“It organizes invoices you already received.

It does not create invoices, and it does not print the tax QR.

It does not send invoices into Centralgest or any accounting system.

It does not upload the PDF archive. The archive stays in the folder you chose.

It does not put the same invoice into a later daily email just because the date on the paper is old. The arrival day decides the report.”

---

## Close

“Scanner into input. QR decides the supplier, the folder, and the file name. The list and the totals update immediately. The email goes out on the schedule you set, for the invoices that arrived in that window.

I can run one invoice now, and then open Settings and show the next delivery time.”
