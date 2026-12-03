# CentralGest API Integration Request

**Applicant:** Leancar Sociedade Unipessoal Lda  
**Contact:** Luís — leancarpt@gmail.com  
**CentralGest account:** belongs to the client’s accounting firm  
**Technology partner:** Leancar (responsible for development and implementation)

> Do not put API tokens in this form or in email/WhatsApp. Keep credentials in a private channel only.

---

## Part A — CentralGest questionnaire (answers to submit)

### 1. What is the objective of the integration?

Automatically send supplier invoices scanned at the client’s premises to CentralGest.

An application developed by Leancar reads the invoice at the moment of scanning (QR code), validates the supplier and amounts, rejects duplicates, and submits the PDF to CentralGest (Client Connect / Digital Archive). Documents should be routed by the supplier’s tax number (NIF) into the correct destination for Purchases or Miscellaneous Operations.

Systems involved:

- Leancar invoice automation application (scan / upload / validation)
- CentralGest Cloud (Client Connect / Digital Archive)

### 2. Which operations do you intend to perform through the API?

**Type of integration:** Retrieval and writing

**Writing**

- Submit purchase documents (PDF/image) to Client Connect / Digital Archive
- Specify the company and the destination
- Route by supplier tax number (NIF) when CentralGest supports that
- Send available invoice fields extracted from the QR code when accepted by the API:
  - supplier tax number (NIF)
  - invoice number
  - document date
  - VAT amount
  - total including VAT
  - total excluding VAT

**Retrieval**

- Obtain the list of companies
- Obtain document types / destinations
- Confirm documents already submitted (to avoid duplicates and to store a CentralGest reference in our app)

### 3. What is the scope of the implementation?

**Number of companies for the first release:** 1

**Will this integration later be implemented in the remaining companies?** Yes

### 4. Is there an IT team responsible for the integration?

**Yes**

Leancar, technology partner.  
Contact: Luís — leancarpt@gmail.com  

CentralGest provides the API, support, and access.  
Development and implementation are the responsibility of Leancar.

---

## Part B — Status after reading the official API docs

Full English reading of the Swagger docs: `proposal/centralgest-api-summary.md`  
Docs URL: https://academy.centralgest.com/api/v1/api-doc/

### Already answered by the docs

| Topic | Answer from CentralGest API |
|---|---|
| Auth | Header `x-auth-token` **or** Bearer JWT from `POST /api/v1/auth/login` |
| Main module | **Client Connect** |
| Upload | `POST /api/v1/clientconnect/documents?folderId={folderId}` |
| List / confirm | `GET /api/v1/clientconnect/documents` (filter by NIF, document number, dates) |
| One document | `GET/DELETE /api/v1/clientconnect/documents/{docid}` |
| Companies | `GET /api/v1/empresas` |
| Folders | `GET /api/v1/clientconnect/folderstructure` |
| Switch company | `POST /api/v1/auth/changeempresa?cgId=...` |

### Still ask CentralGest (or prove with one test call)

1. Exact file body for upload (`multipart` field name / content-type). Swagger does not show the request body clearly.
2. Real `folderId` values for this client’s Purchases and Miscellaneous Operations (or per-supplier folders).
3. Is the provided token already locked to one company, or must we call `changeempresa` first?
4. Max file size and allowed formats on this API path.
5. Sample JSON returned after a successful upload (which id should we store: `docID`?).
6. Sandbox/test company available, or only production?
7. Main error codes for bad token, unknown folder, file too large.

### Short follow-up email

**Subject:** Client Connect upload — request body and folder ids

Hello,

We reviewed https://academy.centralgest.com/api/v1/api-doc/ and will use Client Connect:

- `POST /api/v1/clientconnect/documents?folderId=...`
- `GET /api/v1/clientconnect/documents`
- `GET /api/v1/clientconnect/folderstructure`

Please confirm:

1. The exact request body / multipart format for uploading one PDF.
2. The production `folderId` values for Purchases and Miscellaneous Operations for our first company.
3. Whether our API token is company-scoped.
4. Max file size for this endpoint.
5. A sample successful upload response.

Thank you.  
Leancar — Luís — leancarpt@gmail.com
