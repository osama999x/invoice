# Scope alignment — POLICALÇO Invoice Organization

## Two different documents

| Document | What it is | Does our app “cover” it? |
|---|---|---|
| `Invoice_Organization_Technical_Scope-1-2.pdf` | **Product scope** — organize supplier invoices from scans | **Yes** — this is what we built |
| `qr-code-technical-specifications.pdf` | **Portuguese AT (Ordinance 195/2020)** — how certified software must **generate** the QR payload | **Partially by design** — we **read** the QR; we do not generate QR codes |

The QR PDF is not a product feature list. It is the tax-authority format for fields inside the QR (`A:…*B:…*F:…*G:…` etc.). Our app depends on that format existing on supplier invoices.

---

## Short verdict

| Question | Answer |
|---|---|
| Does the QR PDF equal the app scope? | **No** — format reference only |
| Does the Invoice Organization scope match the app? | **Yes** for local Windows organization |
| Branding | **POLICALÇO** logo + name |
| Storage location | **Configurable** — client picks a folder on their PC |

---

## Invoice Organization scope → app

| Client requirement | App |
|---|---|
| Watch scanner input folder | Yes — `input` under chosen documents folder |
| One scan = one invoice | Yes (same operational rule) |
| Read QR: supplier NIF, invoice number, date | Yes (`A`, `G`, `F`) |
| Supplier List by NIF | Yes |
| Unknown supplier form + auto-file pending | Yes |
| `/Supplier/Year/Month` + `InvoiceNumber_DD_MM_YYYY` | Yes |
| Others folder for bad/unreadable | Yes |
| Exporter | Yes (CSV) |
| Client chooses document location on PC | Yes — **Storage** button |

---

## What we use from the QR technical specification

We parse the AT message and use the fields the product scope needs:

| QR code | Meaning | Used by app |
|---|---|---|
| **A** | Issuer TIN (supplier NIF) | Yes — supplier lookup |
| **B** | Customer TIN | Yes — optional buyer check |
| **F** | Document date `YYYYMMDD` | Yes — folder year/month + rename |
| **G** | Document unique id | Yes — rename + duplicate check |
| **N** | Total taxes | Yes — stats / export |
| **O** | Gross total | Yes — stats / export |
| C, D, E, H, I*, J*, K*, L, M, P, Q, R, S… | Other AT fields | Not required by Invoice Organization scope |

We do **not** implement QR generation (ECC, size, margins, software certificate number, etc.). That belongs to invoicing software that **issues** documents — not to this organizer.

---

## Documents folder (client PC)

Default: next to the `.exe` (or project folder in development).

Client can change it in the app (**Storage**):

```
[chosen folder]/
  input\                 ← scanner / drops
  output\
    Supplier\Year\Month\
    Others\
  invoices.db
```

Setting is saved in `settings.json` next to the app.
