# CentralGest API — what the docs say (English)

Source: [CentralGest Swagger](https://academy.centralgest.com/api/v1/api-doc/)  
OpenAPI: `https://academy.centralgest.com/api/v1/swagger`  
Title: **CentralGest Rest** v1.0.0  
Language in the docs: Portuguese. This note is the English reading for Leancar.

> Keep the API token private. Use header auth only in server config, never in chat or the client app.

---

## 1. How authentication works

CentralGest supports two auth styles:

| Type | How to send it |
|---|---|
| API key | Header `x-auth-token: <token>` |
| JWT | Header `Authorization: Bearer <jwt>` |

Login (if you need a JWT instead of a fixed token):

- `POST /api/v1/auth/login`
- Body: `{ "username": "", "password": "", "flow": "" }`
- Returns a `token` and the current company (`erp`)

Useful extras:

- `GET /api/v1/auth/me` — current user/session
- `POST /api/v1/auth/changeempresa?cgId=...` — switch company
- `GET /api/v1/empresas` — list companies

For the first integration, the token CentralGest gave you is almost certainly the **`x-auth-token`** style.

---

## 2. Matches the client request: Client Connect

The client wants scanned supplier invoices sent into **Client Connect**. The API has a dedicated **Client Connect** section. That is the right place to start.

### Upload a document

`POST /api/v1/clientconnect/documents?folderId={folderId}`

- **Required:** `folderId` (root folder where the PDF goes)
- Summary in docs: “Add documents”
- Swagger does not clearly show the file body format (likely multipart upload). We must confirm with one real test call.

### List submitted documents

`GET /api/v1/clientconnect/documents`

Filters available:

- `nifde` / `nifate` — supplier NIF from / to
- `ndocumentode` / `ndocumentoate` — document number from / to
- `datadocumentode` / `datadocumentoate` — document date from / to
- `datainsercaode` / `datainsercaoate` — insert date from / to
- `mostrardocclassificados` — show classified docs
- `mostraapenaslancrobot` — only robot postings

Returned fields that matter to us:

- `docID`
- `nif` (supplier tax number)
- `nDocumento` (invoice number)
- `dataDoc`
- `totalIVA`, `totalBase`, `total`
- `folder` / `folderID`
- `fileName`
- `status`, `erro`
- `temQRCode`
- `gDoc.docID`, `gDoc.nomeFicheiro`

This is enough to confirm a document already exists (duplicate check) and to store a CentralGest reference in our app.

### Get / delete one document

- `GET /api/v1/clientconnect/documents/{docid}`
- `DELETE /api/v1/clientconnect/documents/{docid}?folderId=...`

### Folder structure (for supplier destinations)

- `GET /api/v1/clientconnect/folderstructure?folderId=...`
- `GET /api/v1/clientconnect/folderstructureupwards?folderId=...`
- `GET /api/v1/clientconnect/configs` (includes `syncFolders`, `lastFolder`)

This is how we discover the folder ids for Purchases / Miscellaneous Operations (or per-supplier folders).

---

## 3. Related APIs (optional later)

| Endpoint | Meaning |
|---|---|
| `POST /api/v1/gdoc/{folderid}/uploadfile` | Generic file upload into a document folder |
| `POST /api/v1/contabilidadedigital/documents/savedocsdigitalizados` | Save digitised docs in Digital Accounting (after OCR metadata exists) |
| `POST /api/v1/comercialdigital/documents/savedocsdigitalizados` | Same idea for Commercial Digital |
| `GET /api/v1/fornecedores` | List suppliers |
| `GET /api/v1/contabilidadedigital/configs/keyclientconnect` | Client Connect sync key |

For phase 1, stay on **Client Connect documents + folders**. Do not jump into full accounting posting yet.

---

## 4. How this maps to our product flow

```text
Scan / drop PDF
   → Leancar app reads QR + validates
   → if OK and not duplicate
   → POST /api/v1/clientconnect/documents?folderId=<supplier or purchase folder>
   → store returned docID in our database
   → later GET /api/v1/clientconnect/documents?nifde=...&ndocumentode=... to confirm
```

Supplier tax number still comes from our QR reader. CentralGest then receives the PDF in the chosen `folderId`. Our app keeps the mapping:

| Supplier NIF | Supplier name | CentralGest folderId |
|---|---|---|
| 502604751 | NOS Comunicações | (from folderstructure) |
| 507894944 | Topázio da Feira | (from folderstructure) |

---

## 5. What the docs already answered

- Auth method: `x-auth-token` and/or Bearer JWT
- Correct module: Client Connect
- Upload endpoint exists
- List/filter by NIF and document number exists
- Company list endpoint exists
- Folder structure endpoints exist

## 6. What we still must confirm with one test (or ask CentralGest)

1. Exact upload body for `POST /clientconnect/documents` (multipart field name, filename, content-type).
2. Real `folderId` values for this client’s Purchases / Miscellaneous Operations (or per-supplier folders).
3. Whether the provided token is already company-scoped, or we must call `changeempresa` first.
4. Max file size on this API path (public Client Connect mentions 3 MB in product pages; API may differ).
5. Sample successful response JSON from a real upload (to know which id to store).

---

## 7. Suggested first technical test

1. Call `GET /api/v1/auth/me` or `GET /api/v1/empresas` with header `x-auth-token: <token>`.
2. Call `GET /api/v1/clientconnect/folderstructure`.
3. Pick one folder id.
4. Upload one small test PDF with `POST /api/v1/clientconnect/documents?folderId=...`.
5. List it back with `GET /api/v1/clientconnect/documents`.

If step 1 fails, auth is wrong. If step 4 fails, we only need the upload body format from CentralGest support.
