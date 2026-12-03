# How to run and share — POLICALÇO Invoice Organization (Windows)

## 1. Run on your PC (development)

```powershell
cd D:\InvoiceAutomation
.\.venv\Scripts\python.exe .\src\main_window.py
```

### Documents folders
Click **Storage** in the app to choose any folder on the PC. That folder will contain:

| Subfolder | Use |
|---|---|
| `input` | Scanner destination / drops |
| `output\Supplier\Year\Month\` | Organized invoices |
| `output\Others\` | Unreadable files |
| `invoices.db` | Local database |

Default (if you never change it): the same folder as the app / project.

Setting is saved in `settings.json` next to the `.exe` (or project root).

---

## 2. Build the Windows app (for the client)

```powershell
cd D:\InvoiceAutomation
.\.venv\Scripts\pyinstaller.exe --noconfirm ".\Supplier Invoices.spec"
```

Built app folder:

`D:\InvoiceAutomation\dist\POLICALCO Invoice Organization\`

---

## 3. Share with the client

Do not put `dist` or `build` in git. The packaged folder is about 120 MB because QR reading needs OpenCV, and GitHub rejects any single file over 100 MB.

Zip the **whole** `POLICALCO Invoice Organization` folder (exe + `_internal`) and send that zip by Drive, WeTransfer, or a USB stick.

```powershell
cd D:\InvoiceAutomation\dist
Compress-Archive -Path ".\POLICALCO Invoice Organization" -DestinationPath ".\POLICALCO-Invoice-Organization-client.zip" -Force
```

Before zipping, delete local data if present: `invoices.db`, `settings.json`, files in `input` / `output`.

---

## 4. Client steps

1. Unzip somewhere permanent
2. Run `POLICALCO Invoice Organization.exe`
3. If Windows blocks → **More info** → **Run anyway**
4. Click **Storage** → **Choose folder…** → pick e.g. `D:\Invoices` → **Save**
5. Point the scanner at that folder’s `input` subfolder
6. Drop PDFs or let watching process them
7. Double-click **Unknown supplier** to register

---

## 5. Important

- Share the whole folder, not only the `.exe`
- Rebuild after code changes before sending a new version
