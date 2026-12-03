Hello,

Thank you for the CentralGest API access and docs.

### What we will do
1. Our app reads and checks the supplier invoice when scanned  
2. Sends the PDF to **CentralGest Client Connect**  
3. Puts it in the correct folder (**Purchases** or **Miscellaneous Operations**)

### APIs we will use
| API | What it does |
|---|---|
| `POST /api/v1/clientconnect/documents` | Upload the invoice PDF |
| `GET /api/v1/clientconnect/documents` | Check invoices already sent |
| `GET /api/v1/clientconnect/folderstructure` | Get the correct folders |
| `GET /api/v1/empresas` | Get the company list |

### What we need from you / CentralGest
| What we need | Where we will use it |
|---|---|
| How to upload one PDF (exact format) | To send invoices to CentralGest |
| Folder codes for Purchases and Miscellaneous Operations | To put each invoice in the right folder |
| Confirm if the API token is for one company already | To connect to the correct company |
| Max file size and allowed formats (PDF/JPG) | To know which scans we can send |
| Which id to save after upload | To confirm the invoice was received |
| If a test company is available | To test before going live |

Once we have this, we can start the integration.

Thank you,  

