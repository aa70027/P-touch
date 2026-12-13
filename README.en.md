# Cable Label Studio — 1.6.0

## Version 1.6.0 — attached data sources for web forms

Each existing form in Web page designer has Delete web page. Confirming removes it from the list and immediately revokes its shared link while retaining print reports. Source files and other templates remain available.

Create or edit a form and choose an existing Attached data source, Upload source file, or Link a Windows Excel path. A linked file belongs to the Windows service host, not the visitor's computer. Select the published sheets; selection applies immediately in this panel. Map each print field to a source column. Expand Sheet-specific column mapping for worksheets with different column headings; Empty value leaves a field unmapped. Save web page to publish. The first row in each worksheet is its header, so use a regular table with named columns. CSV supplies one table without worksheet tabs. Multi-sheet Excel, uploaded files and live Windows paths are supported.

Visitors see Attached source records alongside the saved-rows table when that table is enabled. Choose a sheet tab, click a column heading to sort ascending/descending, and print any valid row using its Print button. Tables paginate at 50 records. Printing uses server-read values and the administrator's mapping without requiring manual entry. Login policy, allowed print options and reporting still apply. Invalid rows require corrected values or mapping. Reload attached source displays saved external changes; the original file is also reread before every source-row print. A changed row must be reviewed and selected again. Refreshing or losing an acknowledgement never queues an earlier request twice.

Each row has a manual OK checkbox: checked rows fade, clearing it restores the normal color. Marks persist in the application database, shared by users of that form. They do not update the original Excel file or confirm physical printing. Reordering unique rows preserves marks; changed row contents or form bindings produce a new identity. Identical duplicate rows are distinguished by occurrence order. The public page fills the available width; input fields use responsive columns and collapse to one column on narrow phones. Press Ctrl+F5 after upgrading.

## Version 1.5.0 — file-copy cuts and saved web-form rows

Complete file copies now run as all copies of file A, followed by all copies of file B. General and per-file cut settings include Between complete copies of one file. Priority is final job, file boundary, complete-file-copy boundary, record boundary, then page. The default Use end-of-record cut preserves older settings. Copies of each page still repeats each page separately; Copies of each file repeats all pages/records of that file. Web-form copies repeat the complete form too.

For two three-page files with four copies each: page copies 1, file copies 4, between pages none, between file copies half, between files full, final file full; for one record set end-of-record to none too. This produces 24 pages, six half cuts and two full cuts. USB spool mocks and TCP loopback verify the stream; physical cutter acceptance remains pending. Windows-driver models retain driver-owned cutter properties.

The web Print button unlocks when the server reports submitted, or simulation ends. A lost status response never automatically resends print data; Check previous request follows the existing ticket. Submission is not physical completion.

Admins independently grant Show saved rows table, Allow saving new rows, and Allow editing/renaming/deleting rows. The default table is shared among users of the same form; personal scope is optional. Shared values are visible to everyone allowed to open that form's link under its login policy; management permission applies to the shared list. Changing scope does not expose previously private rows. View-only access permits printing existing rows while denying creation and mutation.

With Save this print request’s values in the table checked, each valid accepted command creates a numbered row below the form, even if printing subsequently fails. Retrying the same request creates neither a second row nor another print. This is separate from last-input restoration. Buttons print, delete, rename and edit according to current admin permissions. Edit loads the row into the form; Save changes commits it. Printing a stored row uses its saved values without making another row. Stored print options remain subject to current permissions and copy limits. Changed required fields can require row editing before reprint. The list loads 50 rows at a time; Older rows loads more. Reload after upgrading, or Ctrl+F5 if the old interface remains.

## Version 1.4.2 — user print options and live status

In Web page designer, enable font size, bold, underline and copies separately. Set Maximum user copies from 1 to 1000 (default 100). Disabled controls are hidden and unauthorized overrides are also rejected by the server.

Users change the permitted controls in Print options. Font size supports 3–96 pt. Text options apply to all text elements on every page of that print, preserving images and the original admin template. Preview and print share the same settings; each page's overflow policy still applies and automatic shrink can reduce the final size. Copies repeats the whole form. Valid choices are saved while editing, without requiring a print, per form and account or anonymous browser. Other accounts have separate history. Revoked permissions and reduced copy limits ignore incompatible saved values.

The active tab checks printer status every 2 seconds without reloading. Returning to the tab or reconnecting the browser network triggers a check. Probes do not overlap and a short result is shared across visitors. Device/driver response time also affects detection latency. Green means a reachable connection, red offline/connection error, and amber unconfirmed; none confirms physical label output. Admin status visibility is respected. Reload with Ctrl+F5 after upgrading.

## Version 1.4.1 — time format, defaults and remembered inputs

Admins choose 12-hour (AM/PM) or 24-hour format for each time field. Display and printed text follow the choice; midnight is 12 AM and noon 12 PM. Without saved history, Persian/Gregorian dates default to today and time to the user's current local time. Today/Now refreshes these values.

Valid inputs are saved to the application database while editing, previewing or printing; printing is not required. Saved values, including explicit blanks, take precedence over today/now defaults. History is scoped by form and account; anonymous visitors see only their browser identity's values. A stale form cannot save into a newly switched account. Incompatible field type changes discard restored values; 12/24 format changes convert saved times. Clearing visitor cookies creates a new anonymous identity. Online is green, offline/connection error red, and unconfirmed amber. Status refreshes every 2 seconds and respects the admin's visibility setting. Reload with Ctrl+F5 after upgrading.

## Version 1.4.0 — web form designer and printing

Current limits per form: 30 fields, 20 pages and up to 500 characters per input; the default input limit is 100 characters.

Admins open Web page designer → New web page, then choose title, language, enabled link, login requirement and printer status visibility. Fields support single-line digits, single-line text/numbers, Persian date YYYY/MM/DD, Gregorian date and HH:MM:SS time. Numeric/date inputs normalize Persian/Arabic digits and preserve leading zeros. Persian dates use Windows PersianCalendar validation including leap days; Today fills the browser's current Persian date.

Each field has a unique ASCII key, label, fixed prefix, required flag and maximum length. Bind `{FieldKey}` in the design and `{@prefix:FieldKey}` for its configured prefix. Select 1–3 lines and comma-separated field keys per page, apply line layout, then open Design print template. This is the original editor with fonts, images, positions, frames and multiple pages. Line layout rebuilds text while retaining non-text elements. Return to web form before saving. Per-page long-text policies grow label length, shrink text at fixed length, shrink to line height while growing length, or keep font/length and omit the suffix. Physical tape width stays fixed. Shrink rejects text still too large at minimum font size; only the explicit omit policy truncates.

Save creates a unique link. For LAN users enable LAN forms and restart, then choose/correct the share base address for this Windows host and configured port. The Windows service must remain running, reachable and connected to its configured printer. Remote access exposes only shared form routes; management remains local. This is not automatic Internet hosting or storage of an app in printer memory. Internet deployment requires separate HTTPS routing restricted to form paths; do not expose the whole management panel through a proxy.

Users open the link, log in if required using an account created under Users, fill fields, preview all pages and submit. Form login is independent of the global management login switch. Public clients cannot select templates, copies or printer settings; each submission prints one copy of each configured page. Disable or rotate links to revoke access.

Reports retain actor/Public, time, job state, submitted counts and errors. Aggregate usage attributes these jobs to the actual actor or public group. Submission is not physical completion. A repeated request ID does not enqueue another job. An uncertain interrupted submission requires queue review before creating a fresh request. Forms/events live in the local database and the form cookie key is a private data-directory file; preserve the data folder for complete migration. Reload with Ctrl+F5 after upgrade.

## Version 1.3.1 — persistent designer panes and top toolbar

Update completion now retries atomic state replacement across brief Windows sharing locks. Readers retain the complete previous state until replacement succeeds; persistent failures remain explicit.

On desktop, the properties column scrolls independently while the central preview and data remain available. The center has its own scrolling for large datasets. Rerendering label settings preserves both pane scroll positions. Narrow screens use normal page flow.

Click the Label properties, Elements or Selected element header to collapse/expand that card. Native summary controls support keyboard access. Each account's panel choices persist in this browser across rerenders.

Print labels, Standalone printing, Save template, Save file and New are icon buttons beside the language selector. Hover shows the localized title; each has an accessible name. The large designer heading/description have been removed to raise the work area. The top toolbar remains visible while scrolling.

**Incomplete requirement: direct template and CSV transfer with no other software.** This release does not implement it. Experimental static-image LBX preparation and official Brother tool handoff retain the 1.3.0 limits: CSV is not dynamically bound to the image templates. The official mobile SDK documents transfer of BLF/PDZ created by Transfer Manager; it does not provide a Windows compiler or a specification for creating field-bound binary packages. Independent compilation/transfer requires a validated implementation and actual device testing. A print-port write or prepared ZIP is not storage of a template/database in printer memory. Automatic device status readback is also unsupported.

Reload with **Ctrl+F5** after upgrading. Software checks do not establish browser or hardware acceptance. Visual inspection could not be completed because browser control was stopped by the automation tool.

## Version 1.3.0 — original Excel status and standalone preparation

**Original-file status:** Open Data sources → Excel print status and select an owned original XLSX/XLSM linked through Windows. Uploaded copies cannot update the original. Provide a fixed unique ID within each sheet and a plain-text status column, such as `RecordID` and `PrintStatus`. Select sheets and columns, read the rows, mark selected IDs OK or enter a value, then save in the original workbook. Close the file in Excel before writing.

Only status cells change. An exact prior-file backup, owner-only history and backup download are retained. Formulas, VBA bytes, drawings and other package parts are preserved. Protected sheets, signed workbooks, missing/duplicate/formula IDs and formula status columns are rejected. Changes after inspection require refresh/review. Convert legacy XLS in Excel. Excel recalculates dependent formulas when opening the workbook.

**CSV status exchange:** After reading statuses, export CSV with `ExchangeID`, `Sheet`, `RecordID`, `PrintStatus`. Edit only the final column and preserve UTF-8 and identifiers. Import a genuine readable updated CSV or a user-edited file. A paginated preview lists updates/conflicts; only explicit Apply writes the original Excel. Concurrent status changes, changed print-data values, removed/unknown rows and a relinked source reject the affected import. Reordered rows match by stable ID. One exchange supports 65,000 CSV records, at most 10,000 changed rows and a 10 MB file. Applying the same plan again is idempotent.

**Standalone printing — experimental image LBX export:** Open Standalone printing in the designer or Data sources, choose the record range and prepare the package. Each record/page becomes an independent static image LBX of the actual rendered design, preserving shaping, fonts, images, flags and evaluated rules. Its text is not editable on the device. CSV data is separate and not dynamically bound to LBX images. `labels.csv` and `manifest.json` map records/pages to unique template files/titles. Packages contain LBX, PNG, records.csv, the original design and three-language instructions. Limits: 99 templates, image dimensions up to 2048 pixels, 64 MB total LBX data. Actual P-touch Editor/device acceptance remains unverified; no hardware certification is claimed.

Open an LBX in **P-touch Editor** and verify PT-E550W, tape dimensions and preview. Use `File → Transfer Template` to register it in **P-touch Transfer Manager**. USB transfer uses the selected printer and free slots in Transfer Manager. For Wi-Fi, save a template BLF, then use **BRAdmin Professional**, `Control → Load Firmware (Manual) → TFTP PUT`, for that template BLF; enter the printer admin password only in the official tool. Application buttons open discovered installed tools. Prepared packages and opened tools are not device transfer acknowledgements. Use `File → Transferred Templates` on the printer and choose copies/cutting there. The application sends no firmware commands or unverified raw transfer packets.

**Limits:** Status changes are manual acknowledgements; submission, simulation or package preparation never automatically marks OK. Proprietary Brother backups are not editable CSV and are not imported. Automatic retrieval of edited PT-E550W cells into the application/Excel is unsupported. The return workflow in this release is readable CSV import with review. `examples/device-status-sample.csv` is synthetic test data, not a device backup. Reload the browser once with Ctrl+F5 after upgrading.

## Cut-command and USB transmission patch 1.2.1 — 2026-11-27

Final full cutting now uses the independent no-chain/end-of-strip feed-and-cut control. Selecting a final full cut no longer enables full-cut-each-label mode; cut-each-one is sent only for an explicit intermediate full cut. The shared encoder change applies to both USB and Wi-Fi.

Previous RAW transmission opened and closed a Windows spool page around every label. The redundant page wrappers are removed: continuous copies now travel in one RAW document using Brother's own page boundaries. A confirmed-record pause still starts a separate segment. This corrects a suspect USB boundary; the exact cause of the user's extra physical cuts and mechanical output remain subject to device testing. Network transport sends the shared encoder output over one connection.

For one page, one record and five copies: designer Page copies 1, print Copies of each page 5, Copies of each file 1, Continuous mode, Between pages/copies Half cut and At end of final file Full cut. Stream regression verifies four half-cut policies and one final full-cut policy; this does not certify physical printing. The technical log now records each submitted page's cut, index, segment boundaries and spool ID without label text, under Settings → Application logs.

## Version 1.2.0 — 2026-11-27

**Per-file cuts:** Opening Print reads the current saved general policy. Files without an override inherit it; files with an override show their own saved policy. Edit all four boundaries—pages/copies, records, files and final file—in a separate section for each selected file. Starting print persists changed policies for their files. Use general settings removes the override so later prints inherit fresh defaults. A queued job holds a fixed snapshot; changing general settings mid-job cannot change its cuts. At a file boundary, the policy of the file being finished applies.

Saving an owned file's cuts patches only that field and preserves other layout edits. A changed unsaved design or another user's shared file is saved as your private copy at submission. Cancelling the dialog discards its unconfirmed changes. Windows-driver profiles still leave actual cutter control to the Brother driver's properties; that existing limitation is unchanged.

**Persian digits:** Enable Persian digits in text in Label properties. After binding data and evaluating formulas, human-readable text converts Latin and Arabic-Indic digits to ۰۱۲۳۴۵۶۷۸۹ in both preview and printing. Source Excel values, conditional rules, QR and barcode payloads remain unchanged. This page-level preference persists in documents/templates and JSON exports; disabling it restores the original digits.

**Measured centering:** Position and size provides Center across tape width for the selected element and Center on page / cell for both axes. Measurement includes text, images and rotation. Page centering fixes the current automatic length so moving the content cannot move its center again; the button has an explanatory hint. Width-only centering preserves automatic length.

Out-of-area preview errors include a Move content to the center of tape width button. It centers the content group while preserving relative spacing. If the group/frame is physically taller than the printable area, or saved margins prevent page centering, an actionable error asks for size/margin changes. Text is not silently shrunk or clipped.

**Destination after sending:** The Print dialog offers two buttons: Print queue page or Stay on this page. The preference is remembered for the current user in that browser. Staying preserves the designer and selection, while a small five-second notification reports submission success, simulation completion, failure or cancellation. Submission success is not hardware-confirmed completion. Live status, cancellation and Next record remain available in the designer, including confirm-each-record mode. Status reconnection never resends print data.

Install/upgrade using `CableLabelStudio-1.6.0-Setup.exe`, or the repaired in-app updater. The 1.1.1 HTTPS fix remains included. Users of the affected 1.1.0 package may manually upgrade directly to 1.2.0. Development additionally uses Node's built-in test runner for the print-dialog tests; the installed application does not require Node.

In per-record confirmation mode, use the inline Next record button or `Ctrl+Enter` inside the designer. After an in-app upgrade, reload the browser page once with `F5` to load the new interface.


## Update error fixed in 1.1.1 — 2026-11-18

The 1.1.0 Windows bundle omitted a certificate-policy PEM required by the build runtime. Creating the HTTPS context failed with `[Errno 2] No such file or directory` before contacting GitHub. Version 1.1.1 bundles that exact required policy; certificate and hostname verification remain enabled. Release checks now include a real GitHub HTTPS check from the frozen executable. Persistent error reports include the exception type, operation stage and technical traceback on the same update page.

If the broken 1.1.0 updater cannot check releases, **download the current 1.3.0 installer manually once and run Upgrade**. Maintenance preserves user data. Subsequent releases can be checked/downloaded through the repaired updater. Printer configuration and user label files did not cause this error.

An offline Windows application with a browser interface for designing and submitting Brother PT-E550W labels. The local engine stores templates, files, uploads, accounts, rules and reports on this computer.

## Installation and maintenance

Run `CableLabelStudio-1.6.0-Setup.exe`. Choose English, Persian or Arabic, select New installation and choose a dedicated installation folder. The wizard displays progress, SHA-256 verification and a saved operation log. Launch the desktop or Start menu shortcut. The default URL is `http://127.0.0.1:8765` and no login is required initially.

The package targets Windows 10/11 x64 and bundles Python. The wizard uses Windows .NET Framework 4.7.2 or later. Installation is per Windows user; choosing a protected installation folder may require appropriate Windows permissions. The application binds only to loopback, not the LAN.

Re-run Setup or use the Start menu Maintenance shortcut for repair, update or uninstall. Repair replaces application files from the installer package. Upgrade by running a newer installer. An interrupted overlay restores previous application files. User data remains separate and is preserved during repair, update and uninstall. The portable ZIP runs by extracting it into a dedicated directory and opening `CableLabelStudio.exe`.

## Printer connection

In Settings choose USB and an installed Brother PT-E550W queue, or Wi-Fi and the printer IP address/TCP port (default 9100). USB requires the official Brother Windows driver. The application refuses RAW jobs for unrelated printer models. Changing the target IP in this application does not reconfigure the printer's own network interface.

Driver installation, USB device presence, Windows queue state and TCP reachability are separate signals. A reachable TCP port does not establish tape readiness or prove physical print completion. No unsupported status-polling command is sent to the E550W.

[Official Brother downloads](https://support.brother.com/g/b/downloadtop.aspx?c=us&lang=en&prod=e550weus)

## Design and layout

Layouts include general, cable flag, cable wrap, patch panel, faceplate, die-cut flag layout and terminal block. An additional heat-shrink layout is available for simulation; physical HSe tube printing is blocked until an appropriate media profile is validated.

Select the actual installed tape width: 3.5, 6, 9, 12, 18 or 24 mm for TZe tape. A 24 mm tape has about 18 mm of printable width. Keep content inside the printable area; overflowing elements are rejected during preview and full preflight.

Length may be manual or calculated from content. The requested length includes at least 2 mm of mechanical blank margin at each end; optional before/after margins may be set to zero but cannot remove that mechanical requirement. For auto length, each record can have a different physical length. Very short isolated labels may feed out to 24.5 mm because of cutter position. Length values are in millimetres; the rendered layout range is 4.4–1000 mm. The preview separately shows a conservative isolated-label output estimate.

Choose standard 180×180 dpi or high 180×360 dpi. High mode improves one axis only. Mirror printing reverses the final raster once. Full-device tests are required to establish tape/firmware-specific dimensional accuracy and cutter behavior.

Add text, images, lines, frames, QR codes or Code 128. Text settings include font, point size, bold, underline, alignment, direction and rotation. Persian/Arabic joining and bidirectional text are processed before rasterizing. Select a font with the required glyphs. Code 128 supports ASCII; use QR for Unicode content.

Drag elements, use the numeric X/Y/W/H fields, or press arrow keys to move the selected element by 0.1 mm (Shift: 1 mm). Width zero automatically fits text. Increase the element frame or reduce font size if text overflows; the renderer does not silently clip text.

Cable flag repeats the same data on two sides from one field. Configure the cable gap, separator text and separator line. Cable wrap repeats vertically according to the repetition count. Patch-panel and terminal-block layouts use cell count and pitch; `{#cell}` resolves to the one-based cell number. Die-cut flag is a printed layout on continuous tape: this cutter cannot create a shaped die-cut outline.

In flag layouts the manual length field specifies each flag side; the preview shows the total including both sides and the cable gap. Manual patch-panel/terminal length must accommodate all cells and end margins; a longer manual length adds trailing blank space without changing cell pitch.

Documents can contain multiple pages, each with its own elements, dimensions and page repetition. Save documents or reusable templates in the application. Export/import uses the project's `.label.json` format, not Brother's native `.lbx` format. Saved datasets are independent resources selected at printing time. Template and document files store layouts, rules and sample variables.

## Images and fonts

Upload PNG/JPG/JPEG/BMP/WEBP images or TTF/OTF fonts in Images & fonts. They remain in the library across restarts and can be selected in element properties. Each upload is limited to 50 MB. Only use fonts and images for which you have appropriate rights.

## Excel, CSV and Access

Upload XLSX, XLSM, XLS, CSV, TSV, MDB or ACCDB. Choose one or more worksheets, or an Access table, text encoding and delimiter as applicable, then read the source. The first spreadsheet/CSV row supplies column names; duplicate/blank column names are made unique. Excel formulas use the saved calculated values: recalculate and save the workbook in Excel before import. Macros are not executed.

Access requires a 64-bit Microsoft Access Database Engine or Access Runtime ODBC driver. Diagnostics identifies missing drivers. The application does not silently install this prerequisite. Excel and CSV do not need Access or Microsoft Office installed.

Uploaded source files are snapshots; linked Windows paths are refreshed as described in the 1.1.0 section below. Re-upload the original file to capture external changes. Reload source re-reads the stored snapshot with the chosen sheet/table settings. Save a dataset, use it in the designer and bind text with `{Rack}`, `{Port}` or any exact column name. Manual JSON arrays and inline record editing are also available. A dataset may contain up to 100,000 nonempty records; larger input is rejected rather than truncated. The grid shows a bounded preview; the complete imported dataset remains available to printing and export.

## Rules and expressions

Rules run from top to bottom. Each rule has an output field, condition, value expression and optional otherwise expression. Subsequent rules can reference previous output fields. Example: target `B`, condition `not EMPTY(COL("X"))`, value `'A'`; bind the desired text element to `{B}`.

```text
IF(EMPTY(COL("X")), "", "A")
CONCAT(COL("Rack"), "-", PAD(COL("Port"), 2))
COL("Type") == "Fiber"
CONTAINS(LOWER(COL("Description")), "fiber")
```

Available functions: `COL`, `IF`, `EMPTY`, `CONCAT`, `PAD`, `UPPER`, `LOWER`, `TRIM`, `TEXT`, `NUMBER`, `LEN`, `REPLACE`, `CONTAINS`, `ROUND`, `AND`, `OR`, `NOT`. Arithmetic, comparisons and conditional expressions are supported. An element expression starts with `=`. Escape literal braces with `{{` and `}}`. The evaluator disallows arbitrary Python execution, attribute access, file access and loops.

## Printing and cutting

The Print dialog chooses copies of each page, copies of the complete files, all records or a record range, and optional additional saved files. The current design is first, followed by selected saved files. The per-page repetition setting multiplies the dialog's page-copy count. Each file copy traverses all selected documents and their records in order.

Continuous mode submits all records without a manual gate. Confirm-each-record mode keeps the next record local until you click Next record or press Enter/Space on the Print queue page. The gate follows submission of the previous record, not a hardware-confirmed completion signal. USB gated records are separate spool jobs.

Settings provides full, half or no cut between pages/copies, at record boundaries, between files and at the end of the final file. Priority is final-job boundary, file boundary, record boundary, then page boundary. Tape material and printer firmware may constrain the resulting combination; validate with your real cassette before production.

Simulation is an explicit option and sends no data to a printer. It writes PNG and, for native Raster models, printer-specific PRN output, available in job details. Simulation never increases the real submission counter. A job is fully preflighted before queueing, including all record-dependent formulas and layouts. A single job is limited to 100,000 labels; split larger runs into batches.

Cancel stops future sends; data already handed to Windows/the printer may still print. A connection failure never causes an automatic resend. After a crash, active jobs become Interrupted and require review before reprinting to avoid duplicates. History supports reprinting the saved job request after explicit review.

## Accounts and visibility

The initial local account is the administrator. Open its profile to set a username/password, then enable authentication in Settings. Passwords require at least eight characters and use Argon2 hashes. At least one active password-protected administrator is required before enabling login. The built-in account retains administrator capability for the no-login mode.

There is no contractual user-count cap; practical capacity depends on the PC. Administrators manage users. Each user controls default sharing for templates, saved documents, images, fonts, datasets and uploaded sources. A resource may override that setting with Only me, All users or User default. Other users open shared resources as editable copies; only the owner can overwrite/delete the original.

Administrators see all print jobs and aggregate reports. Ordinary users see their own jobs/reports. Private design resources are not automatically exposed just because another user is an administrator. Account password resets invalidate that account's sessions. Authentication-mode changes invalidate existing sessions.

## Settings, logs, reports and backup

Configure browser port, default language/width/quality, printer timeout, audit-retention days and startup at Windows sign-in. Save before restarting to apply a changed port. Startup uses the current Windows account's Run registry value, not a pre-login Windows service.

Reports separate requested, submitted, simulated, failed, cancelled and interrupted activity by user/date range and export to CSV. Device-confirmed counts remain distinct and are not incremented without a reliable hardware signal.

The application stores data in `%LOCALAPPDATA%\CableLabelStudio`, with logs in `logs`. Settings shows persistent audit events and technical log output. Full backup downloads a ZIP containing the SQLite database and uploaded assets. For restore: stop the app, back up the existing data directory, then extract the ZIP into the data directory. Backups contain account hashes and print data; keep them appropriately protected.

## Validation status

See `ACCEPTANCE.md` for software and installer checks. A physical PT-E550W and its Brother driver were unavailable on the build machine. Physical USB/Wi-Fi printing, actual sizes, half-cut/full-cut combinations and high-resolution results still require acceptance with the user's device. Access import needs verification with a real database and the matching driver. The program does not represent simulations or spool submission as verified physical output.

## Version 1.1.0 features

Creator: **Amir Rahimi**. Advanced label design and printing software, free and open source under the [MIT license](LICENSE.txt). Project, editable source and Windows releases: https://github.com/aa70027/P-touch . Every application page, login screen and installer includes the creator, free license and project link.

### Installation and online updates

The first wizard question is “زبان را انتخاب کنید / Select your language / اختر لغتك”, with three simultaneous buttons: فارسی, English and العربية. Only after language selection are installation mode and destination shown. New install, repair, update, uninstall and custom paths remain available. “Detect Brother printers” in the installer distinguishes USB PnP hardware from installed queues/drivers. Maintenance preserves user data.

Open Settings → Updates & downloads and check GitHub releases. The same page shows installed/release versions, download/install progress, events, errors and the persistent installer log. Preview releases are optional; save the setting or press Check to apply it. Online installation requires the packaged Windows app. Downloads come from this repository's Releases and must pass its SHA-256 checksum before installation. This is transfer-integrity verification, not a publisher code signature. A database backup precedes installation; the installer rolls back previous application files if copying fails. Active print jobs block installation. The local service stops briefly during installation; this page reconnects automatically and displays the result/log. Use the downloadable offline installer if an internet update is unavailable.

### Multi-sheet Excel and a live Windows path

In Data sources, either upload a workbook or choose Link Windows Excel file to open the real Windows file picker. Linked mode stores the original path privately without creating an uploaded copy. All sheets appear as checkboxes; select one or several and press Reload source. Columns are unioned and `_sheet` preserves each record's source worksheet for rules and text bindings. An existing `_sheet` column is preserved as `_sheet_value`. The aggregate limit is 100,000 selected records.

Edit and **save** the workbook in Excel. Preview and creation of a new print job reread the original file without reuploading. Each queued job holds a fresh, fixed record snapshot so later external edits cannot change a running job. Reload source refreshes the visible table and record count. Manual cell editing in the application detaches automatic reads until the next source reload. Change linked file path replaces the original path through another native selection. Missing, inaccessible or exclusively locked files produce an error rather than silently printing stale data. Unsaved Excel changes and formula recalculation are not available; save Excel's calculated values first. Save a dataset to retain the source binding for later sessions. Backups retain linked paths, not external workbook contents; back up those files separately.

### Connections, detection and changing IP addresses

Settings → Connection & discovery configures model, USB/Wi-Fi, Windows queue, IP/port, hostname, MAC and local subnet. Save before identifying. USB model detection uses PnP names/hardware IDs even when the driver is absent; installed driver/queue state is separate. Network model identification uses a read-only SNMP query. With SNMP disabled or blocked, the model stays unknown. TCP reachability alone does not prove model identity or physical completion.

Prefer a stable printer DNS hostname or a DHCP reservation on the router. Alternatively, enter the printer's **Wi-Fi MAC**, enable Find current IP by MAC before printing and choose the local adapter subnet. Search local network displays progress and matching IP/MAC/model candidates. Select the correct result and save. Resolution also runs before a print job starts; a missing/mismatched MAC blocks printing. MAC lookup is limited to the same local link. Routed networks, different VLANs and client isolation need valid DNS/router configuration. Discovery accepts only an explicitly selected local IPv4 subnet of at most 1024 addresses. Unknown model results remain unknown.

**PT-E550W direct mode:** select `Menu → WLAN → Network Mode → Direct Mode` on the printer. Read its network/IP information at `WLAN → Network Status → Direct Mode`; obtain the SSID/key from the printer or official Printer Setting Tool. Open Windows Wi-Fi settings from the app and join the printer's SSID. Enter the displayed IP or search its Wi-Fi MAC. The PC may lose internet access while directly connected, so download updates first.

**Through the router:** select `Menu → WLAN → Network Mode → Infrastructure Mode`, then `WLAN → Network Setting → Infrastructure Mode → Setup Wizard`. Join the router SSID and enter its key on the printer. Connect Windows to the same router over Ethernet or Wi-Fi. Avoid guest networks/client isolation. Save the hostname/IP and MAC in the app. The app does not collect the Wi-Fi password or silently reconfigure the printer. E550W Direct and Infrastructure modes are not simultaneous.

### Other Brother models and official downloads

PT-E550W, PT-P750W and PT-P710BT have documented Raster profiles. E550W/P750W offer USB and Wi-Fi, full/half/no-cut policies. P710BT uses USB here and supports full/no cut, not Wi-Fi or half-cut. These profiles support 3.5–24 mm TZe media and 180×180 / 180×360 rendering.

PT-P700, PT-P900W, PT-P950NW, QL-800, QL-810W and QL-820NWB use an installed official Brother Windows driver, with a USB or network queue. P900/P950 render up to 36 mm at 360×360 / 360×720; the listed QL profiles up to 62 mm at 300×300 / 300×600. A generic Brother Windows driver profile permits additional models after their actual media is configured and verified in the driver. For driver transport, media size, orientation, final quality and physical cuts are controlled by the driver's private properties. App cut policies do not synthesize RAW commands for these models. Incompatible media dimensions are rejected instead of silently scaled. Driver-free direct RAW Wi-Fi is not supported for this group. Their simulation produces PNG; PRN is available only for Raster profiles.

On Updates & downloads, select a model and open its official Brother download page. Choose the Windows version/software on Brother's site, then paste the direct `.exe`, `.msi` or `.zip` download URL into the app. Progress, errors, the downloaded file and SHA-256 appear on the same page. Only HTTPS links on brother.com/subdomains are accepted. Open the downloaded file to install it; drivers are not executed automatically. Brother controls its own driver versions and license terms.

Software and simulation tests do not certify physical printers. Actual USB/Wi-Fi output, dimensions, special media, cutting and resolution require acceptance on each device. Access requires the matching 64-bit ODBC driver and a real database test. See [ACCEPTANCE.md](ACCEPTANCE.md) and [NEXT_UPDATE.md](NEXT_UPDATE.md).

Official references: [E550W network guide](https://download.brother.com/welcome/docp100010/pte550w_eng_net_01.pdf), [E550W/P750W/P710BT Raster reference](https://download.brother.com/welcome/docp100064/cv_pte550wp750wp710bt_eng_raster_102.pdf), [P900W specifications](https://support.brother.com/g/b/spec.aspx?c=my&lang=en&prod=p900weas).
