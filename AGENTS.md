# Project instructions

Read NEXT_UPDATE.md and all three README guides before planning a release. The six original next-update requirements are implemented in 1.1.0; preserve them and the creator, project link and free MIT attribution in future releases.

Keep Persian, English and Arabic guides synchronized locally and on GitHub. Read the pending physical-acceptance checklist before claiming model support is hardware-tested. Native Raster support is limited to documented models. Windows-driver transport leaves private media/cutter properties to that driver; do not promise direct RAW Wi-Fi or app-controlled cutter behavior for those profiles.

Never publish runtime databases, external linked Excel paths, raw logs, credentials or machine-specific test directories. Source packaging is allowlisted. Keep software tests, loopback/mock tests, Windows integration and real physical printing clearly separated.

For 1.1.1 and future packages, preserve required_runtime_files() in build.py and exercise a real HTTPS request from the frozen executable. Source-only HTTPS tests do not validate the standalone TLS runtime. Do not remove certificate policy or weaken TLS verification to fix packaging failures.

For 1.2.0 and later, preserve per-document cut_settings=None inheritance and snapshot the displayed effective cut policies into each queued job. Keep digit conversion at rendering time without changing source rows, rules or encoded payloads. Run both Python and Node print-dialog tests. Preserve inline record confirmation and distinguish submission from physical completion.

For 1.2.1 and later, do not wrap individual native Raster labels in Windows StartPagePrinter/EndPagePrinter calls. The Raster stream owns its FF/Control-Z boundaries; one continuous or confirmed-record segment uses one RAW document. Keep five-copy USB/TCP stream regression and short-write abort coverage. A software trace cannot prove physical cutter behavior or identify the user's fault without device evidence.

Keep final-strip no-chain feed/cut separate from per-label auto-full-cut; ESC i A cut-each-one belongs only to explicit intermediate full cuts. Verify both USB and TCP five-copy streams and preserve no-cut and intermediate full-cut behavior.

For 1.3.0 and later, preserve original-workbook edit guards and CSV three-way conflict checks. Native LBX output is experimental static images, not a dynamic database template. Never report a prepared package or opened Brother tool as transferred, and never report file-mediated CSV import as automatic printer database readback. Keep all three Node behavior suites and frozen status/native package smoke tests.

For 1.3.1 and later, keep editor-only icon commands in the top toolbar, localized accessible titles, per-account collapsed panels and pane scroll restoration on rerenders. Run all four Node suites. Direct memory transfer without Brother tools is still incomplete; do not equate native image preparation with a field-bound template/database compiler or verified transfer.

For 1.4.0 preserve scoped LAN routes: remote clients must never reach management while global auth is off. Public forms must use admin-owned designs/assets, session-based login independent of global auth, bounded validated values, private visitor results, persistent CSRF key and durable idempotency reservations before print queue creation. Preserve legacy overflow=error defaults. Calendar helper must ship in frozen packages.

For 1.4.2 preserve independent server-enforced form print permissions, scoped saved preferences and request hashes including print options while retaining legacy replay hashes when options are absent. User overrides must never modify the admin template. Keep bounded shared non-overlapping status probes and active-tab polling without browser caching.

For 1.5.0 preserve document-first complete-copy planning and final/file/repeat/record/page cut precedence with legacy record fallback. Web-form copy counts repeat whole forms. Saved row snapshots and print reservations must be durable and idempotent, scoped to form and configured shared/personal scope, with separate view/create/manage grants. Permission or schema changes must never allow stored overrides to bypass current policy. Public print controls must finish on submitted/simulated states and unknown acknowledgements must never be resent as a new request automatically.

For 1.6.0 preserve tombstoned forms and revoked public links without deleting reports. Public sources must be owner-authorized resources with selected sheet/column mapping; never accept visitor paths or client-supplied source values. Reread live files before print, reject changed record identities, and replay existing reservations before resolving changed sources. Manual OK marks are shared per form in the app database, never automatic Excel writeback or physical completion. Keep responsive public fields, source pagination and three-language source instructions.
