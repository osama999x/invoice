"""English and European Portuguese strings for the desktop app."""

from PySide6.QtCore import QObject, Signal

# English is the default. Portuguese is pt-PT (Portugal).
_STRINGS = {
    "app.title": (
        "POLICALÇO — Invoice Organization",
        "POLICALÇO — Organização de faturas",
    ),
    "app.brand": ("INVOICE ORGANIZATION", "ORGANIZAÇÃO DE FATURAS"),
    "nav.dashboard": ("Dashboard", "Painel"),
    "nav.suppliers": ("Suppliers", "Fornecedores"),
    "nav.storage": ("Storage", "Armazenamento"),
    "nav.export": ("Export", "Exportar"),
    "nav.settings": ("Settings", "Definições"),
    "watch.footer": ("Input folder watch", "Vigilância da pasta de entrada"),
    "watch.watching": ("Watching", "A vigiar"),
    "watch.paused": ("Paused", "Em pausa"),
    "watch.title": ("Watching", "Vigilância"),
    "watch.start": ("Start watching", "Começar a vigiar"),
    "watch.stop": ("Stop watching", "Parar vigilância"),
    "top.tagline": (
        "Monitor scans, organize invoices, manage suppliers",
        "Acompanhe digitalizações, organize faturas e gira fornecedores",
    ),
    "top.documents": ("Documents · {root}", "Documentos · {root}"),
    "top.processing": ("Processing", "A processar"),
    "stats.total": ("Total invoices", "Total de faturas"),
    "stats.processed": ("Processed", "Processadas"),
    "stats.unknown": ("Unknown suppliers", "Fornecedores desconhecidos"),
    "stats.others": ("Others", "Outros"),
    "stats.duplicates": ("Duplicates", "Duplicados"),
    "stats.spent": ("Total spent", "Total gasto"),
    "drop.title": ("Upload invoices", "Carregar faturas"),
    "drop.hint": (
        "PDF only · one scan = one invoice",
        "Apenas PDF · uma digitalização = uma fatura",
    ),
    "demo.hint": (
        "Preview · {left} of {limit} left",
        "Pré-visualização · {left} de {limit}",
    ),
    "demo.stopped_title": (
        "Preview limit reached",
        "Limite da pré-visualização atingido",
    ),
    "demo.stopped_hint": (
        "This build organizes {limit} invoices, then stops.",
        "Esta versão organiza {limit} faturas e depois para.",
    ),
    "demo.reason": (
        "Preview limit of {limit} invoices",
        "Limite de {limit} faturas nesta pré-visualização",
    ),
    "license.offline": (
        "Could not reach the license server. New invoices are paused.",
        "Não foi possível contactar o servidor de licença. As novas faturas ficam em pausa.",
    ),
    "license.pending": (
        "This PC is waiting for a license.",
        "Este computador está à espera de uma licença.",
    ),
    "license.stopped": (
        "This PC is stopped. New invoices will not be processed.",
        "Este computador está parado. As novas faturas não serão processadas.",
    ),
    "license.limit": (
        "Invoice limit reached ({used} of {limit}).",
        "Limite de faturas atingido ({used} de {limit}).",
    ),
    "demo.dialog.title": (
        "Preview limit reached",
        "Limite da pré-visualização atingido",
    ),
    "demo.dialog.body": (
        "This preview build has organized its {limit} invoices. New invoices will not be processed.",
        "Esta versão de demonstração já organizou as suas {limit} faturas. As novas faturas não serão processadas.",
    ),
    "drop.release": ("Release to add PDF invoices", "Largue para adicionar faturas PDF"),
    "drop.processing": ("Processing…", "A processar…"),
    "drop.prompt": ("Drop invoice PDFs here", "Largue os PDFs das faturas aqui"),
    "drop.browse": ("or click to browse", "ou clique para procurar"),
    "preview.title": ("Invoice preview", "Pré-visualização da fatura"),
    "preview.idle": ("Idle", "Inativo"),
    "preview.waiting": ("Waiting for next invoice", "À espera da próxima fatura"),
    "preview.placeholder": (
        "PDF preview appears here",
        "A pré-visualização do PDF aparece aqui",
    ),
    "preview.processing": ("Processing…", "A processar…"),
    "preview.unavailable": ("Preview unavailable", "Pré-visualização indisponível"),
    "preview.selected": ("Selected", "Selecionada"),
    "preview.done": ("Done", "Concluído"),
    "activity.title": ("Activity", "Atividade"),
    "col.date": ("Invoice date", "Data da fatura"),
    "col.supplier": ("Supplier", "Fornecedor"),
    "col.invoice": ("Invoice", "Fatura"),
    "col.total": ("Total", "Total"),
    "col.status": ("Status", "Estado"),
    "status.processed": ("Processed", "Processada"),
    "status.pending": ("Pending", "Pendente"),
    "status.unknown_supplier": ("Unknown supplier", "Fornecedor desconhecido"),
    "status.others": ("Others", "Outros"),
    "status.duplicate": ("Duplicate", "Duplicado"),
    "status.error": ("Error", "Erro"),
    "status.demo_limit": ("Stopped", "Parada"),
    "row.pending": ("Pending ({tax})", "Pendente ({tax})"),
    "table.title": ("Recent invoices", "Faturas recentes"),
    "table.search": (
        "Search supplier, NIF or invoice",
        "Pesquisar fornecedor, NIF ou fatura",
    ),
    "filter.all": ("All statuses", "Todos os estados"),
    "filter.processed": ("Processed", "Processadas"),
    "filter.unknown": ("Unknown supplier", "Fornecedor desconhecido"),
    "filter.others": ("Others", "Outros"),
    "filter.duplicates": ("Duplicates", "Duplicados"),
    "table.empty.filters": (
        "No invoices match these filters.",
        "Nenhuma fatura corresponde a estes filtros.",
    ),
    "table.empty.none": (
        "No invoices yet. Drop a PDF above to get started.",
        "Ainda não há faturas. Largue um PDF acima para começar.",
    ),
    "dialog.register.title": ("Register supplier", "Registar fornecedor"),
    "dialog.register.intro": (
        "Unknown supplier NIF: <b>{tax}</b><br>"
        "Enter the supplier name and folder name. "
        "Pending invoices for this NIF will be filed automatically.",
        "NIF de fornecedor desconhecido: <b>{tax}</b><br>"
        "Indique o nome do fornecedor e o nome da pasta. "
        "As faturas pendentes deste NIF serão arquivadas automaticamente.",
    ),
    "dialog.register.name_ph": ("Supplier name", "Nome do fornecedor"),
    "dialog.register.folder_ph": ("Folder name (optional)", "Nome da pasta (opcional)"),
    "dialog.register.name": ("Supplier name", "Nome do fornecedor"),
    "dialog.register.folder": ("Folder name", "Nome da pasta"),
    "dialog.save": ("Save", "Guardar"),
    "dialog.cancel": ("Cancel", "Cancelar"),
    "dialog.missing_name.title": ("Missing name", "Nome em falta"),
    "dialog.missing_name.body": (
        "Supplier name is required.",
        "O nome do fornecedor é obrigatório.",
    ),
    "dialog.suppliers.title": ("Supplier list", "Lista de fornecedores"),
    "dialog.suppliers.heading": ("Suppliers", "Fornecedores"),
    "dialog.suppliers.subtitle": (
        "Register or update suppliers by tax number (NIF).",
        "Registe ou atualize fornecedores pelo NIF.",
    ),
    "dialog.suppliers.nif": ("Tax number (NIF)", "NIF"),
    "dialog.suppliers.name": ("Name", "Nome"),
    "dialog.suppliers.folder": ("Folder", "Pasta"),
    "dialog.suppliers.nif_ph": ("NIF", "NIF"),
    "dialog.suppliers.name_ph": ("Supplier name", "Nome do fornecedor"),
    "dialog.suppliers.folder_ph": ("Folder name (optional)", "Nome da pasta (opcional)"),
    "dialog.suppliers.save": ("Save supplier", "Guardar fornecedor"),
    "dialog.close": ("Close", "Fechar"),
    "dialog.missing_data.title": ("Missing data", "Dados em falta"),
    "dialog.missing_data.body": (
        "NIF and supplier name are required.",
        "O NIF e o nome do fornecedor são obrigatórios.",
    ),
    "dialog.saved.title": ("Saved", "Guardado"),
    "dialog.saved.body": ("Supplier {tax} saved.", "Fornecedor {tax} guardado."),
    "dialog.storage.title": ("Document storage", "Armazenamento de documentos"),
    "dialog.storage.intro": (
        "Choose where scanned and organized invoices are stored on this PC.<br>"
        "Example: <b>E:\\Invoices</b> — the app creates <b>input</b>, <b>output</b> and <b>invoices.db</b>.",
        "Escolha onde as faturas digitalizadas e organizadas ficam neste computador.<br>"
        "Exemplo: <b>E:\\Invoices</b> — a aplicação cria <b>input</b>, <b>output</b> e <b>invoices.db</b>.",
    ),
    "dialog.storage.choose": ("Choose folder…", "Escolher pasta…"),
    "dialog.storage.open": ("Open folder", "Abrir pasta"),
    "dialog.storage.reset": ("Use app folder", "Usar pasta da aplicação"),
    "dialog.storage.preview": (
        "<b>Will use:</b> {root}<br><br>"
        "<b>input</b> — {input}<br>"
        "<b>output</b> — {output}\\Supplier\\Year\\Month<br>"
        "<b>Others</b> — {others}<br>"
        "<b>database</b> — {db}",
        "<b>Vai usar:</b> {root}<br><br>"
        "<b>input</b> — {input}<br>"
        "<b>output</b> — {output}\\Fornecedor\\Ano\\Mês<br>"
        "<b>Others</b> — {others}<br>"
        "<b>base de dados</b> — {db}",
    ),
    "dialog.storage.choose_title": (
        "Choose documents folder",
        "Escolher pasta de documentos",
    ),
    "dialog.storage.cannot_open": (
        "Cannot open folder",
        "Não é possível abrir a pasta",
    ),
    "dialog.storage.need_path": (
        "Please choose or type a folder path.",
        "Escolha ou escreva o caminho de uma pasta.",
    ),
    "dialog.storage.cannot_use": (
        "Cannot use folder",
        "Não é possível usar a pasta",
    ),
    "log.documents": ("Documents folder: {path}", "Pasta de documentos: {path}"),
    "log.watching": ("Watching: {path}", "A vigiar: {path}"),
    "log.watch_failed": (
        "Could not watch input folder: {error}",
        "Não foi possível vigiar a pasta de entrada: {error}",
    ),
    "msg.watch_failed.title": ("Watch folder failed", "Falha ao vigiar a pasta"),
    "msg.watch_failed.body": (
        "Could not watch:\n{path}\n\n{error}",
        "Não foi possível vigiar:\n{path}\n\n{error}",
    ),
    "log.stopped": (
        "Stopped watching the input folder.",
        "Vigilância da pasta de entrada parada.",
    ),
    "msg.invalid_folder": ("Invalid folder", "Pasta inválida"),
    "err.storage_mismatch": (
        "Storage path did not stick.\nWanted: {wanted}\nSaved: {saved}",
        "O caminho de armazenamento não ficou gravado.\nPretendido: {wanted}\nGravado: {saved}",
    ),
    "msg.storage_failed": ("Storage change failed", "Falha ao mudar o armazenamento"),
    "log.saved_root": (
        "Documents folder saved: {path}",
        "Pasta de documentos guardada: {path}",
    ),
    "log.settings_file": ("Settings file: {path}", "Ficheiro de definições: {path}"),
    "msg.storage_updated.title": ("Storage updated", "Armazenamento atualizado"),
    "msg.storage_updated.body": (
        "Documents will now be stored here:\n{root}\n\n"
        "Scanner / drops → {input}\n"
        "Organized files → {output}\n\n"
        "Open Storage again — you should see this same folder.",
        "Os documentos passam a ser guardados aqui:\n{root}\n\n"
        "Digitalizações / ficheiros → {input}\n"
        "Ficheiros organizados → {output}\n\n"
        "Abra Armazenamento outra vez — deve ver esta mesma pasta.",
    ),
    "dialog.choose_invoices": ("Choose invoices", "Escolher faturas"),
    "dialog.pdf_filter": ("PDF files (*.pdf)", "Ficheiros PDF (*.pdf)"),
    "log.not_pdf": (
        "{name} -> skipped (not a PDF)",
        "{name} -> ignorado (não é um PDF)",
    ),
    "log.could_not_add": (
        "{name} -> could not add: {error}",
        "{name} -> não foi possível adicionar: {error}",
    ),
    "log.queued": ("{name} -> already queued", "{name} -> já está na fila"),
    "log.already_processed": (
        "{name} -> already processed",
        "{name} -> já foi processada",
    ),
    "log.no_pdf": (
        "This invoice has no filed PDF.",
        "Esta fatura não tem PDF arquivado.",
    ),
    "log.pdf_missing": (
        "Filed PDF is missing: {path}",
        "O PDF arquivado não existe: {path}",
    ),
    "msg.missing_nif.title": ("Missing NIF", "NIF em falta"),
    "msg.missing_nif.body": (
        "This row has no supplier tax number.",
        "Esta linha não tem NIF de fornecedor.",
    ),
    "msg.register_failed": ("Could not register", "Não foi possível registar"),
    "log.registered": (
        "Registered supplier {tax} as {name}",
        "Fornecedor {tax} registado como {name}",
    ),
    "dialog.export_folder": ("Choose export folder", "Escolher pasta de exportação"),
    "msg.export_failed": ("Export failed", "Falha na exportação"),
    "log.exported": (
        "Exported {suppliers} and {invoices}",
        "Exportados {suppliers} e {invoices}",
    ),
    "msg.export_done.title": ("Export complete", "Exportação concluída"),
    "msg.export_done.body": ("Saved:\n{suppliers}\n{invoices}", "Guardado:\n{suppliers}\n{invoices}"),
    "msg.storage_problem.title": (
        "Storage folder problem",
        "Problema na pasta de armazenamento",
    ),
    "msg.storage_problem.body": (
        "{error}\n\nUsing the app folder instead.",
        "{error}\n\nA usar a pasta da aplicação.",
    ),
    "msg.db_problem.title": ("Database problem", "Problema na base de dados"),
    "msg.db_problem.body": (
        "Could not open the database in:\n{path}\n\n{error}\n\nSwitching to the app folder.",
        "Não foi possível abrir a base de dados em:\n{path}\n\n{error}\n\nA mudar para a pasta da aplicação.",
    ),
    "msg.db_unusable.body": (
        "Could not open the database in:\n{path}\n\n{error}\n\nClose any other copy of the app, then start it again.",
        "Não foi possível abrir a base de dados em:\n{path}\n\n{error}\n\nFeche qualquer outra cópia da aplicação e volte a iniciá-la.",
    ),
    "msg.language_failed": (
        "Could not save the language",
        "Não foi possível guardar o idioma",
    ),
    "log.not_ready": (
        "{name} -> skipped (not ready)",
        "{name} -> ignorado (ainda não está pronto)",
    ),
    "log.crash": ("{name} -> CRASH: {error}", "{name} -> ERRO: {error}"),
    "log.unexpected": (
        "{name} -> unexpected error: {error}",
        "{name} -> erro inesperado: {error}",
    ),
    "log.result": ("{name} -> {status}", "{name} -> {status}"),
    "log.demo_remaining": (
        "Preview build: {left} of {limit} invoices remaining.",
        "Versão de demonstração: faltam {left} de {limit} faturas.",
    ),
    "reason.unknown_supplier": (
        "Unknown supplier: {tax}",
        "Fornecedor desconhecido: {tax}",
    ),
    "reason.already_filed": ("Already filed at {path}", "Já arquivada em {path}"),
    "log.skipped_date": (
        "{invoice} -> skipped (missing date)",
        "{invoice} -> ignorada (falta a data)",
    ),
    "log.missing_file": (
        "{invoice} -> missing file: {path}",
        "{invoice} -> ficheiro em falta: {path}",
    ),
    "log.duplicate_invoice": ("{invoice} -> duplicate", "{invoice} -> duplicado"),
    "log.processed_invoice": (
        "{invoice} -> processed ({path})",
        "{invoice} -> processada ({path})",
    ),
    "err.other_client": (
        "Invoice is for another client: {tax}",
        "A fatura é de outro cliente: {tax}",
    ),
    "err.total_positive": (
        "Total must be greater than zero",
        "O total tem de ser superior a zero",
    ),
    "err.vat": ("VAT value is not valid", "O valor do IVA não é válido"),
    "err.bad_qr_field": ("Bad QR field: {part}", "Campo QR inválido: {part}"),
    "err.qr_empty": ("QR text is empty", "O texto do QR está vazio"),
    "err.qr_missing": ("Missing QR fields: {missing}", "Campos QR em falta: {missing}"),
    "err.bad_date": ("Bad document date: {date}", "Data do documento inválida: {date}"),
    "err.vat_number": (
        "VAT or total is not a number",
        "O IVA ou o total não é um número",
    ),
    "err.cannot_open_pdf": (
        "Cannot open PDF: {error}",
        "Não foi possível abrir o PDF: {error}",
    ),
    "err.no_qr": (
        "No QR code found in this PDF",
        "Nenhum código QR encontrado neste PDF",
    ),
    "err.save_settings": (
        "Could not save settings to {path}: {error}",
        "Não foi possível guardar as definições em {path}: {error}",
    ),
    "err.settings_mismatch": (
        "Settings did not save correctly.\n"
        "Tried to save: {root}\n"
        "File still has: {verified}\n"
        "Settings file: {path}",
        "As definições não foram gravadas corretamente.\n"
        "Tentou gravar: {root}\n"
        "O ficheiro ainda tem: {verified}\n"
        "Ficheiro de definições: {path}",
    ),
    "err.cannot_write": (
        "Cannot write to {folder}: {error}",
        "Não é possível escrever em {folder}: {error}",
    ),
    "queue.title": ("Processing", "Processamento"),
    "queue.hint": (
        "Waiting and the file in progress come from the live queue. The other numbers are saved totals.",
        "Em espera e o ficheiro em curso vêm da fila atual. Os outros números são totais guardados.",
    ),
    "queue.waiting": ("Waiting", "Em espera"),
    "queue.current": ("In progress", "Em curso"),
    "queue.idle": ("Idle", "Inativo"),
    "queue.processed": ("Processed", "Processadas"),
    "queue.unknown": ("Unknown supplier", "Desconhecido"),
    "queue.duplicate": ("Duplicates", "Duplicados"),
    "queue.unreadable": ("Unreadable", "Ilegíveis"),
    "drop.more": ("+ {count} more", "+ {count} mais"),
    "drop.added": ("Processing…", "A processar…"),
    "preview.empty_title": ("No invoice selected", "Nenhuma fatura selecionada"),
    "preview.empty_body": (
        "Select an invoice in the list, or drop a PDF, to preview the real document.",
        "Selecione uma fatura na lista, ou largue um PDF, para ver o documento real.",
    ),
    "preview.loading": ("Loading preview…", "A carregar a pré-visualização…"),
    "preview.error_title": ("This PDF cannot be displayed", "Não é possível mostrar este PDF"),
    "preview.error_body": (
        "The file could not be drawn. You can still try to open it.",
        "Não foi possível desenhar o ficheiro. Ainda pode tentar abri-lo.",
    ),
    "preview.open": ("Open PDF", "Abrir PDF"),
    "details.title": ("Invoice details", "Detalhes da fatura"),
    "details.supplier": ("Supplier", "Fornecedor"),
    "details.nif": ("Supplier NIF", "NIF do fornecedor"),
    "details.number": ("Invoice number", "Número da fatura"),
    "details.date": ("Invoice date", "Data da fatura"),
    "details.total": ("Total", "Total"),
    "details.vat": ("VAT", "IVA"),
    "details.excl": ("Excluding VAT", "Sem IVA"),
    "details.status": ("Status", "Estado"),
    "details.source": ("Original file", "Ficheiro original"),
    "details.dest": ("Destination file", "Ficheiro de destino"),
    "details.open": ("Open PDF", "Abrir PDF"),
    "details.register": ("Register supplier", "Registar fornecedor"),
    "details.unavailable": ("Not available", "Não disponível"),
    "export.title": ("Export CSV", "Exportar CSV"),
    "export.subtitle": (
        "One export writes both files into the folder you choose.",
        "Uma exportação grava os dois ficheiros na pasta que escolher.",
    ),
    "export.suppliers_title": ("Supplier file", "Ficheiro de fornecedores"),
    "export.suppliers_body": (
        "suppliers.csv contains the NIF, name, folder name and the date each supplier was registered.",
        "suppliers.csv contém o NIF, o nome, o nome da pasta e a data de registo de cada fornecedor.",
    ),
    "export.invoices_title": ("Invoice file", "Ficheiro de faturas"),
    "export.invoices_body": (
        "invoices.csv contains the date, supplier, NIF, invoice number, total, status and file paths.",
        "invoices.csv contém a data, o fornecedor, o NIF, o número, o total, o estado e os caminhos dos ficheiros.",
    ),
    "export.action": ("Choose folder and export", "Escolher pasta e exportar"),
    "export.working": ("Exporting…", "A exportar…"),
    "toast.added_one": (
        "Processing 1 invoice.",
        "A processar 1 fatura.",
    ),
    "toast.added_many": (
        "Processing {count} invoices.",
        "A processar {count} faturas.",
    ),
    "toast.already_processed": (
        "{name} was already processed.",
        "{name} já foi processada.",
    ),
    "toast.not_pdf": (
        "{name} was skipped because it is not a PDF.",
        "{name} foi ignorado porque não é um PDF.",
    ),
    "toast.could_not_add": ("Could not add {name}.", "Não foi possível adicionar {name}."),
    "activity.empty": (
        "Activity appears here as invoices are processed.",
        "A atividade aparece aqui à medida que as faturas são processadas.",
    ),
    "dialog.suppliers.search": ("Search NIF, name or folder", "Pesquisar NIF, nome ou pasta"),
    "dialog.suppliers.empty": (
        "No suppliers match this search.",
        "Nenhum fornecedor corresponde à pesquisa.",
    ),
    "dialog.suppliers.count": ("{count} suppliers", "{count} fornecedores"),
    "dialog.suppliers.confirm_update.title": ("Update supplier?", "Atualizar fornecedor?"),
    "dialog.suppliers.confirm_update.body": (
        "A supplier with NIF {tax} already exists ({name}, folder {folder}). Saving replaces that name and folder.",
        "Já existe um fornecedor com o NIF {tax} ({name}, pasta {folder}). Guardar substitui esse nome e essa pasta.",
    ),
    "dialog.storage.confirm_reset.title": ("Use the application folder?", "Usar a pasta da aplicação?"),
    "dialog.storage.confirm_reset.body": (
        "This only fills the path with the application folder. Nothing changes until you save.",
        "Isto apenas preenche o caminho com a pasta da aplicação. Nada muda até guardar.",
    ),
    "dialog.storage.current": ("Selected storage", "Armazenamento selecionado"),
    "dialog.storage.input": ("Input folder", "Pasta de entrada"),
    "dialog.storage.output": ("Output folder", "Pasta de saída"),
    "dialog.storage.others": ("Others folder", "Pasta Outros"),
    "dialog.storage.database": ("Database", "Base de dados"),
    "dialog.storage.access_ok": ("Accessible", "Acessível"),
    "dialog.storage.access_missing": ("Not created yet", "Ainda não existe"),
    "dialog.storage.access_locked": ("Not writable", "Sem permissão de escrita"),
    "dialog.storage.watching": ("Watching this input folder", "A vigiar esta pasta de entrada"),
    "dialog.storage.stopped": ("Watching is stopped", "A vigilância está parada"),
    "dialog.storage.other_folder": ("Not the folder being watched", "Não é a pasta vigiada"),
    "dialog.storage.output_note": (
        "Supplier \\ Year \\ Month",
        "Fornecedor \\ Ano \\ Mês",
    ),
    "dialog.field_required": ("This field is required.", "Este campo é obrigatório."),
    "table.hint": (
        "Click a row for details. Double-click opens the PDF.",
        "Clique numa linha para ver os detalhes. Duplo clique abre o PDF.",
    ),
    "watch.input_label": ("Input folder", "Pasta de entrada"),
    "report.prompt.title": ("Email reports", "Relatórios por email"),
    "report.prompt.intro": (
        "Enter the address that should receive invoice reports. You can change it later in Settings.",
        "Indique o endereço que deve receber os relatórios de faturas. Pode alterá-lo depois em Definições.",
    ),
    "report.prompt.email": ("Email address", "Endereço de email"),
    "report.prompt.email_ph": ("name@company.com", "nome@empresa.com"),
    "report.prompt.cron": ("Schedule (cron)", "Agenda (cron)"),
    "report.prompt.cron_hint": (
        "Five fields: minute hour day month weekday. 0 8 * * * sends every day at 08:00. 0 8 * * 1 sends on Mondays. 0 8 1 * * sends on the first day of the month. 0 8 1 1 * sends on 1 January.",
        "Cinco campos: minuto hora dia mês dia-da-semana. 0 8 * * * envia todos os dias às 08:00. 0 8 * * 1 envia às segundas. 0 8 1 * * envia no primeiro dia do mês. 0 8 1 1 * envia a 1 de janeiro.",
    ),
    "report.bad_email": (
        "Enter a valid email address.",
        "Indique um endereço de email válido.",
    ),
    "report.bad_cron": (
        "Enter a valid five-field cron expression.",
        "Indique uma expressão cron válida com cinco campos.",
    ),
    "report.protect_failed": (
        "Could not protect the email address on this Windows account.",
        "Não foi possível proteger o endereço de email nesta conta Windows.",
    ),
    "report.no_password": (
        "Enter the mailbox password in Settings and save.",
        "Indique a palavra-passe da caixa de correio em Definições e guarde.",
    ),
    "report.kind.daily": ("Daily report", "Relatório diário"),
    "report.kind.weekly": ("Weekly report", "Relatório semanal"),
    "report.kind.monthly": ("Monthly report", "Relatório mensal"),
    "report.kind.yearly": ("Yearly report", "Relatório anual"),
    "report.kind.custom": ("Scheduled report", "Relatório agendado"),
    "report.subject": (
        "POLICALÇO {kind} — {period}",
        "POLICALÇO {kind} — {period}",
    ),
    "report.intro.daily": (
        "Invoices that arrived on {period}. The date printed on the invoice does not decide this list.",
        "Faturas que chegaram em {period}. A data impressa na fatura não decide esta lista.",
    ),
    "report.intro.weekly": (
        "Invoices that arrived from {start} through {end}, Monday through the report day.",
        "Faturas que chegaram de {start} até {end}, de segunda-feira até ao dia do relatório.",
    ),
    "report.intro.monthly": (
        "Invoices that arrived from {start} through {end}.",
        "Faturas que chegaram de {start} até {end}.",
    ),
    "report.intro.yearly": (
        "Invoices that arrived from {start} through {end}.",
        "Faturas que chegaram de {start} até {end}.",
    ),
    "report.intro.custom": (
        "Every invoice that has arrived on or before {period}. This is the full history saved in the app.",
        "Todas as faturas que chegaram até {period}. É o histórico completo guardado na aplicação.",
    ),
    "report.col.supplier": ("Supplier", "Fornecedor"),
    "report.col.invoices": ("Invoices", "Faturas"),
    "report.col.total": ("Total with VAT", "Total com IVA"),
    "report.col.date": ("Arrived", "Chegada"),
    "report.col.number": ("Invoice", "Fatura"),
    "report.col.status": ("Status", "Estado"),
    "csv.invoice_date": ("Invoice date", "Data da fatura"),
    "csv.nif": ("NIF", "NIF"),
    "csv.vat": ("VAT", "IVA"),
    "csv.name": ("Name", "Nome"),
    "csv.folder": ("Folder", "Pasta"),
    "csv.created": ("Created", "Criado"),
    "csv.filed": ("Filed file", "Ficheiro arquivado"),
    "csv.source": ("Source file", "Ficheiro de origem"),
    "report.section.suppliers": ("Processed invoices by supplier", "Faturas processadas por fornecedor"),
    "report.section.invoices": ("Invoices that arrived in this period", "Faturas que chegaram neste período"),
    "report.more": (
        "Showing {shown} of {total}. The attached CSV files list every invoice in this period.",
        "A mostrar {shown} de {total}. Os CSV em anexo listam todas as faturas deste período.",
    ),
    "report.empty": (
        "No invoices arrived in this period.",
        "Não chegaram faturas neste período.",
    ),
    "report.vat_line": ("VAT {vat} · Excl. VAT {excl}", "IVA {vat} · Sem IVA {excl}"),
    "report.total_rule": (
        "The total adds up the processed invoices in this delivery.",
        "O total soma as faturas processadas nesta entrega.",
    ),
    "report.footer": (
        "POLICALÇO invoice organization",
        "POLICALÇO organização de faturas",
    ),
    "report.body": (
        "Invoice report for {when}.\n\nProcessed: {processed}\nUnknown supplier: {unknown}\nUnreadable: {others}\nDuplicates: {duplicates}\nTotal with VAT: {total}\n\nThe attached files are the supplier and invoice CSV export.",
        "Relatório de faturas de {when}.\n\nProcessadas: {processed}\nFornecedor desconhecido: {unknown}\nIlegíveis: {others}\nDuplicadas: {duplicates}\nTotal com IVA: {total}\n\nOs ficheiros em anexo são a exportação CSV de fornecedores e faturas.",
    ),
    "log.report_sent": (
        "Report sent to {email}",
        "Relatório enviado para {email}",
    ),
    "log.report_failed": (
        "Report email failed: {error}",
        "Falha no envio do relatório: {error}",
    ),
    "report.test_subject": (
        "POLICALÇO test email",
        "Email de teste POLICALÇO",
    ),
    "report.test_body": (
        "This is a test email from POLICALÇO.\nSent at {when}.",
        "Este é um email de teste da POLICALÇO.\nEnviado em {when}.",
    ),
    "report.need_email": (
        "Save an email address before sending a test.",
        "Guarde um endereço de email antes de enviar um teste.",
    ),
    "settings.subtitle": (
        "Choose who receives invoice reports and when they are sent.",
        "Escolha quem recebe os relatórios de faturas e quando são enviados.",
    ),
    "settings.email_title": ("Email settings", "Definições de email"),
    "settings.email_current": ("Current recipient", "Destinatário atual"),
    "settings.email_empty": ("No address saved yet.", "Ainda não há endereço guardado."),
    "settings.email_help": (
        "Add or change the address. Leave it empty and save to stop reports.",
        "Adicione ou altere o endereço. Deixe-o vazio e guarde para parar os relatórios.",
    ),
    "settings.schedule_title": ("Report schedule", "Agenda do relatório"),
    "settings.mode": ("Repeat", "Repetir"),
    "settings.mode.daily": ("Daily", "Diário"),
    "settings.mode.weekly": ("Weekly", "Semanal"),
    "settings.mode.monthly": ("Monthly", "Mensal"),
    "settings.mode.yearly": ("Yearly", "Anual"),
    "settings.mode.custom": ("Custom expression", "Expressão agendada personalizada"),
    "settings.when": ("Date and time", "Data e hora"),
    "settings.hint.daily": (
        "Sends at this time every day. The email lists invoices that arrived that calendar day, whatever date is printed on them.",
        "Envia a esta hora, todos os dias. O email lista as faturas que chegaram nesse dia, seja qual for a data impressa.",
    ),
    "settings.hint.weekly": (
        "Sends on this weekday. The email lists invoices that arrived from Monday through that day.",
        "Envia neste dia da semana. O email lista as faturas que chegaram de segunda-feira até esse dia.",
    ),
    "settings.hint.monthly": (
        "Sends on this day of the month. The email lists invoices that arrived from the 1st through that day.",
        "Envia neste dia do mês. O email lista as faturas que chegaram do dia 1 até esse dia.",
    ),
    "settings.hint.yearly": (
        "Sends on this date each year. The email lists invoices that arrived from 1 January through that day.",
        "Envia nesta data todos os anos. O email lista as faturas que chegaram de 1 de janeiro até esse dia.",
    ),
    "settings.hint.custom": (
        "Five fields: minute hour day month weekday. Example: 0 8 * * 1 sends on Mondays at 08:00. Each email lists every invoice the app has received up to that day.",
        "Cinco campos: minuto hora dia mês dia-da-semana. Exemplo: 0 8 * * 1 envia às segundas às 08:00. Cada email lista todas as faturas recebidas até esse dia.",
    ),
    "settings.expression": ("Expression", "Expressão"),
    "settings.next": ("Next delivery", "Próximo envio"),
    "settings.next_none": ("No upcoming delivery.", "Sem envio agendado."),
    "settings.timezone": ("Timezone", "Fuso horário"),
    "settings.timezone_help": (
        "08:00 means 08:00 in this timezone. It does not follow the clock of the computer.",
        "08:00 significa 08:00 neste fuso horário. Não segue o relógio do computador.",
    ),
    "settings.smtp_title": ("SMTP status", "Estado SMTP"),
    "settings.smtp_ready": ("Ready to send", "Pronto a enviar"),
    "settings.smtp_missing": ("Password not set", "Palavra-passe em falta"),
    "settings.smtp_host": ("Server", "Servidor"),
    "settings.smtp_account": ("Account", "Conta"),
    "settings.smtp_security": ("Security", "Segurança"),
    "settings.password": ("Mailbox password", "Palavra-passe da caixa de correio"),
    "settings.password_ph": (
        "Password for invoices.test@currydor.com",
        "Palavra-passe de invoices.test@currydor.com",
    ),
    "settings.password_keep": (
        "A password is saved. Type a new one only to replace it.",
        "A palavra-passe está guardada. Escreva uma nova apenas para a substituir.",
    ),
    "settings.password_help": (
        "Save it here. It is stored in settings.json next to the program, not inside the exe. Copy that file into the same folder when you share the build.",
        "Guarde-a aqui. Fica em settings.json junto do programa, não dentro do exe. Copie esse ficheiro para a mesma pasta quando partilhar a aplicação.",
    ),
    "settings.test": ("Send test email", "Enviar email de teste"),
    "settings.testing": ("Sending test email…", "A enviar email de teste…"),
    "settings.test_ok": (
        "Test email sent to {email}",
        "Email de teste enviado para {email}",
    ),
    "settings.saved": ("Settings saved", "Definições guardadas"),
    "settings.save": ("Save settings", "Guardar definições"),
}

_INDEX = {"en": 0, "pt": 1}
_language = "en"


class _Language(QObject):
    changed = Signal(str)


translator = _Language()


def language():
    return _language


def tr(key, **kwargs):
    pair = _STRINGS.get(key)
    if pair is None:
        text = key
    else:
        text = pair[_INDEX.get(_language, 0)] or pair[0]
    if kwargs:
        return text.format(**kwargs)
    return text


def set_language(code, persist=True):
    """Switch language. English is used for any unknown code."""
    global _language
    if code not in _INDEX:
        code = "en"
    if persist:
        import paths

        paths.save_language(code)
    if code == _language:
        return
    _language = code
    translator.changed.emit(code)
