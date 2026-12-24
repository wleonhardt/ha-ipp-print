# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versions follow
semver-ish `0.x`.

## [0.12.6] - Unreleased

### Security

- Printer capabilities require read access to the current-job sensor.
  Dashboard and HTTP printing and shared cancellation require control access.
- **Local file action permission change.** Calls carrying a user ID now require
  an administrator. Home Assistant calls without a user ID continue to work.
  Check scripts that forward a user ID. Other users with printer control
  can upload their own files from the dashboard.
- Setup and options explain transport risks. Plain IPP with a configured
  password logs a warning. Saved TLS settings and defaults are unchanged.

### Privacy

- Routine job logs omit filenames and printer reasons. File and communication
  errors give guidance without exposing paths or raw exception messages.
- Settings validation reports the numeric IPP status and guidance for common
  refusals without displaying printer-supplied attribute names or values.
- New Recorder sensor history excludes filenames, byte counts, print settings,
  reasons and warnings. Live sensor data, events and recent activity remain
  available. Existing history and backups are unchanged.
- Printing from `www` still warns and continues for authorized actions.

## [0.12.5] - 2026-12-23

### Privacy

The Print file action now warns in the Home Assistant log when a document
comes from `www`, including through a symlink. The warning omits the file name
and path. Existing actions still print.

Move private documents to a private media folder or an allowed private directory
and update the paths in your automations. Anyone with a `www` file's URL can
download it without signing in.

## [0.12.4] - 2026-11-16

### Fixed
- A JPEG with no JFIF or Exif header (common after a website or app strips
  the metadata) failed in the CUPS image filters and could come out as a
  blank page or not at all (issue #8). Such a file now gets a minimal JFIF
  header before it is sent; the image data is unchanged.

## [0.12.3] - 2026-10-27

### Fixed
- The inline PDF preview flickered on browsers with a PDF viewer because
  every state update rewrote the preview's source and reloaded the viewer
  (issue #8 follow-up report). The source is now set once per chosen file.

## [0.12.2] - 2026-10-26

### Fixed
- Where the browser cannot render PDFs (the Home Assistant Android app),
  the preview now shows only the short notice instead of an empty 320 px
  box around it.

## [0.12.1] - 2026-10-26

### Fixed
- Preview no longer opens a new window. In the Home Assistant Android app
  that replaced the dashboard with a blank page and lost the chosen file.
  Images keep their thumbnail; a chosen PDF now previews inline where the
  browser can render PDFs and shows a short notice where it cannot.

## [0.12.0] - 2026-10-26

### Added
- Orientation and Scaling print options (issue #8). Both follow the printer's
  advertised `orientation-requested-supported` and `print-scaling-supported`
  values, appear in the card's Options, and are accepted by `print_file` and
  `POST /api/ipp_print/print` as `orientation` (3–7) and `scaling` (`auto`,
  `auto-fit`, `fill`, `fit`, `none`). Rejected values submit nothing. IPP has
  no percentage zoom, so none is offered.
- Preview of the chosen file: a thumbnail for JPEG/PNG on the card and a
  **Preview** action that opens any chosen file in the browser. No rendering
  library; the preview shows the document, not the printer's output.

### Changed
- Fresh capability lookups request four batches of eight attributes instead
  of three.

## [0.11.6] - 2026-10-26

### Fixed
- Keep the per-poll connection timestamps (`checked_at`, `last_success_at`,
  `next_check_at`) and the `Current job` sensor's `device_connection` attribute
  out of Recorder. Each minute's check previously stored a new attribute row
  for both entities. Live attributes and the card's freshness check are
  unchanged.

## [0.11.5] - 2026-10-09

### Fixed
- Restore entity/device-targeted print service calls on HA 2024.12. Select the
  supported target-helper signature before calling it, preserving HA's routing
  and validation without catching or retrying failed submissions.

### Tests
- Run the full Python suite on the exact advertised HA 2024.12.0 minimum in
  an isolated CI job, alongside the newer test environment. No settings or
  runtime dependencies added.

## [0.11.4] - 2026-10-09

### Fixed
- Bound document preparation and submission to one request across uploads,
  service calls and configured printers. Concurrent requests get a clear busy
  error before reading their document; they are never queued or resent.
  The slot ends after submission, without waiting for physical printing.
- Release stalled HTTP uploads after five minutes with an actionable timeout
  and confirmation that no job was submitted. This deadline does not shorten
  the existing outgoing printer timeout.
- Keep the slot through entry reload and canceled background file reads;
  release it after failures and cancellation so a new explicit attempt can work.
  No new settings or dependencies.

## [0.11.3] - 2026-10-09

### Fixed
- After a temporary format/paper settings lookup failure, a new print attempt
  can make one early settings check after 30 seconds. If that check fails too,
  the full five-minute backoff resumes. Dashboard reads keep normal backoff;
  authentication, TLS, malformed-data and IPP rejection errors are not fast-tracked.
- Failed settings reads explain how long to wait before trying again. Diagnostics
  retain failure evidence through recovery and expose the next permitted submission lookup.
  No print job is automatically retried, and no new setting or dependency is added.

## [0.11.2] - 2026-10-09

### Added
- Include capability-query freshness and the most recent redacted lookup failure
  in the existing diagnostics download, separately for each printer and format.
  Preserve its time, duration, category and HTTP/IPP status after recovery.
- Record the latest print attempt blocked by unavailable format/paper settings,
  with confirmation that it stopped before submission. Evidence is bounded and
  held in memory until reload/restart; no raw errors or document content are saved.

## [0.11.1] - 2026-10-09

### Fixed
- Offer **Allow legacy cipher suites** during secure discovery confirmation,
  so older HP endpoints can be configured explicitly without automatic fallback.
- Keep Options compatible with card-mod’s dialog update hooks while preserving
  the native panel, browser Back and focus return.

## [0.11.0] - 2026-10-09

### Added
- Standalone Sections cards default to automatic rows for expanding activity.
- Add a collapsed **Recent activity** section shared with the Scan card design.
  Keep up to ten per-printer outcomes for seven days across Home Assistant
  restarts, with reported counts and localized times.
- Store metadata only. Uploaded documents are not saved and there is no reprint
  action. Interrupted tracking is labeled outcome unknown; jobs are never
  restored, resent or canceled by history recovery.
- Prune expired metadata and remove it when its integration entry is removed.

## [0.10.3] - 2026-10-09

### Fixed
- Remove the empty warning row's extra gap and reserve the same two-line status
  space as Scan in native cards. Paired controls align while long messages and
  filenames remain free to expand. No host CSS overrides or fixed heights.

### Documentation
- Add a multiple-printer example and friendly device naming guidance for native
  and standalone cards, with explicit per-card printer targets.

## [0.10.2] - 2026-10-09

### Fixed
- A known unsupported document format is rejected before querying its paper
  settings. Printers that reject that query (including the HP M283fdw for PNG)
  no longer produce a misleading connection error when the card sends defaults.
- The error names the detected content format and supported PDF/JPEG/PNG
  alternatives, and explains that renaming a file does not convert it. Upload
  contents remain authoritative even when the name or browser MIME type differs.
- Stale generic format data cannot override a successful fresh format probe.

## [0.10.1] - 2026-10-09

### Fixed
- Intermittent native Tile/Mushroom “Configuration error” on a fresh dashboard
  load when a late scoped custom-element polyfill replaces the browser registry.
  Restore missing registrations for the card, feature, editors and Options
  dialog while preserving existing constructors, selected settings and files.
  Recovery uses load/navigation events without continuous polling or DOM scans.

## [0.10.0] - 2026-10-09

### Added
- Optional `custom:ipp-print-feature` for native Tile and current Mushroom Template
  cards. The host owns the title/surface; the feature reuses the existing workflow,
  visible Two-sided switch, Options dialog, progress and recovery behavior.
- Native feature picker, visual defaults editor and paired examples. Modern host
  context and legacy entity delivery are supported; unrelated/area-only hosts
  and inline placement show configuration guidance without device actions.

### Changed
- Shared presentation core v3 includes the native host adapter without additional
  assets or dependencies. Existing standalone card configurations remain supported.
- A feature follows only its parent's job sensor. Changing that sensor discards
  staged files and detaches old replies; control gestures do not trigger host actions.

## [0.9.1] - 2026-10-09

### Fixed
- Live HP testing showed job-impressions growing from 0 to 2 to 4 during a
  four-side print. Show completed pages/sheets while processing instead of a
  provisional fraction such as 2/2. Completion still requires the printer's
  terminal state; backend counters remain available to automations.

## [0.9.0] - 2026-10-09

### Added
- A native Connection binary sensor per device, independent of job state, with
  last-check/last-success timestamps. Read-only protocol checks run once a minute,
  back off to five minutes after failures, and stop cleanly on unload.
- Shared, versioned presentation core for both document cards: localization,
  Options dialogs, base styles and expandable error guidance. CI detects drift;
  each integration still ships one complete card asset without a build step.

### Changed
- Cards explain stale/failed device checks separately from job outcomes and
  disable device actions while disconnected from Home Assistant.

### Fixed
- Follow Home Assistant's pushed job state from first mount, including other
  cards and service submissions, without redundant per-card subscriptions.
  Refresh/reconnect restores current tracking without resubmitting documents.
- Freeze the submitting/active printer and ignore stale replies using sensor,
  job number, submission time and request generation. Keep staged files local.
- Distinguish sheets from impressions; retain zero progress and never use a
  requested total as proof of completed pages. Lost tracking reports an unknown
  outcome with queue-check guidance rather than falsely claiming failure.
- Optional submission identity on cancellation prevents stale queue-ID reuse
  from canceling a newer tracked job. Existing cancellation clients still work.

## [0.8.0] - 2026-10-08

### Added
- Translation-ready English catalog for the card and visual editor, with Home
  Assistant language selection, regional/base/English fallback, placeholders
  and plural forms. No extra download, build step or dependency. Additional
  languages will be added after review.

### Changed
- Readable editor binding choices and help explain one-copy/one-sided defaults
  without changing IPP values. Paper and tray labels also use the catalog.
- Name the Options button by task, focus the dialog heading without opening the
  phone keyboard, and associate settings guidance with controls. Avoid repeated
  announcements of unchanged status; preserve focused inputs on updates.

### Fixed
- Editor defaults match actual behavior without changing saved config on open;
  clearing optional copies restores the default rather than saving a blank.

### Included since the previous HACS release (0.5.0)
- Capability-aware printer/copies/binding/paper/tray/color/quality Options,
  readable paper names/dimensions, completed filename cleanup and mobile Back
  navigation. Existing card types and YAML remain supported.
- Typed IPP capabilities, validated multipart copies/sides, format-specific
  settings, Validate-Job preflight, discovery reconciliation and safe diagnostics.
  No automatic replay of an ambiguous submission. See 0.6.x/0.7.x below.
- HP M283fdw live checks verify selected Letter/color/grayscale settings,
  long-edge duplex and exactly two copies with correct short-edge orientation.
  Other printer/bridge hardware remains outside this physical test.

## [0.7.2] - 2026-10-08

### Fixed
- Close Options through Home Assistant's dialog navigation so Back dismisses
  settings before leaving the dashboard. Reset the native dialog when the card
  is removed, preventing an inline settings panel after returning to the page.
- Keep native dismissals, Done and Escape synchronized with the Options button
  and preserve selected settings when the same card reconnects.

## [0.7.1] - 2026-10-08

### Changed
- Show readable paper names with dimensions in Print Options and the loaded-paper
  hint. Distinguish regional sizes such as ISO B5 and JIS B5; retain printer
  keywords as submitted values. Tidy tray and automatic black-and-white labels.

## [0.7.0] - 2026-10-08

### Added
- Bounded typed IPP groups, collections, ranges, resolutions and unknown values.
- Format-specific settings and Validate-Job preflight with explicit-version-only
  read retries. Print submissions are never replayed automatically.
- Common Options dialog: printer, copies, binding, paper, tray, color and quality;
  explicit one-copy/one-sided card defaults and optional options-only duplex.
- Preserve successful-with-warning statuses and requested settings in job tracking.

### Fixed
- Auto-sensing no longer falsely advertises every upload format as supported.
- Use numeric paper dimensions with trays: HP rejects media-size-name in media-col.
- Separate supported/default/ready media. Avoid huge routine media-col-database
  queries that caused real HP settings refreshes to time out.
- Preserve staged files on confirmed preflight failures; protect ambiguous submissions.
- Reconcile discovery addresses and legacy UUID forms without merging distinct
  print queues or changing existing IDs. Redact diagnostic paths/names/identities.

## [0.6.1] - 2026-10-08

### Fixed
- Clear the submitted filename when its tracked print job ends, including
  completion received immediately after submission. Late updates cannot clear
  the next document's filename, and clearing a new selection cannot revive it.

## [0.6.0] - 2026-10-08

### Added
- Authenticated, entity-scoped capability API with supported formats, binding
  modes, copy limits, request fields and fresh/stale/unknown cache metadata.
- Optional copies and sides on multipart uploads, using the same validation,
  target routing and fresh default-paper behavior as the print_file service.
- On-demand capability refresh after 15 minutes, serialized reads, five-minute
  failure backoff and a bounded fetch time; no background capability polling.

### Fixed
- Reject fractional/boolean/coerced copy counts in both upload and service calls.
  Duplicate, unknown and oversized multipart fields never submit a print.
- Ignore invalid advertised copy ranges instead of treating them as device limits.

## [0.5.0] - 2026-10-08

### Changed
- Stage PDF/JPEG/PNG files locally before an explicit Print action. Add Replace
  and Clear; canceling file selection keeps the previous document.
- Match the sister scan card with neutral theme surfaces, native icons, readable
  text, real buttons, keyboard focus and matching Sections sizing.
- Default title is Print. Existing explicit titles and card types remain valid.

### Fixed
- Recover slow-loading cards through Home Assistant's card wrapper so later
  state updates cannot reinsert a stale Configuration error beside the card.
- Prevent repeated submissions and file changes while a print is active.
- Release staged files after acceptance or an ambiguous submission. Explain
  that the printer queue must be checked before retrying; known validation
  rejections retain the selected file.
- Reject malformed success responses without a positive integer job ID.
- Register lifecycle callbacks before defining the custom element, so detached
  cards actually unsubscribe and remove open file pickers. Unlock file selection
  when tracking ends because the printer sensor disappears.

### Added
- Shared card contract, paired fixtures and direct Sections dashboard example.

## [0.4.1] - 2026-10-08

### Fixed
- Preserve configured ports in printer URLs and support IPv6 literals.
- Reject truncated/malformed IPP responses, invalid job IDs/states, error
  statuses carrying job attributes, and responses for the wrong job.
- A purged job with no observed final state reports `unknown` instead of
  claiming successful printing. Missing attributes are retried to the failure cap.
- Serialize cancellation with polling; only an accepted Cancel-Job records
  cancel intent. Refuse cancel for terminal jobs and tracking after unload.
- Match impression progress to impression totals, preserving zero counts.
- Send an explicit `copies: 1` rather than inheriting the printer's default,
  and reject copy counts above the advertised maximum.
- Read the printer's current default paper size for each print with explicit
  sides and send it automatically, without requiring user input,
  fixing HP duplex jobs that otherwise print on separate sheets. Require
  IPP attribute fidelity for explicit print settings so unsupported settings
  are rejected instead of silently substituted.

- Close card subscriptions and timers on disconnect, replacement, and early
  terminal updates; ignore stale progress/cancel callbacks.
- Keep progress for long jobs past 90 seconds, show paused printing with a
  cancel button, use live app auth after healing, and reject oversized files
  before upload.

- Reject duplicate/unexpected multipart fields and invalid cancel IDs;
  cap printer-selection fields and return 400 for malformed upload bodies.
- Bound local file reads even when a file grows after its initial size check;
  refuse special files and preserve extensions when truncating filenames.
- Serialize shared card route/resource registration, load stored Lovelace
  resources before editing them, and close sessions after setup failure or HA stop.
- Use the probed UUID at discovery confirmation; distinguish CUPS queues
  by path and check effective options when detecting duplicate endpoints.

- Avoid a second full-document allocation during IPP submission using a
  sized payload with backpressure. Preserve Content-Length for firmware compatibility.
- Bound printer responses to 1 MiB and reject HTTP redirects instead of
  implicitly replaying jobs against another endpoint.
- Update the vulnerable test-only `source-map-js` dependency; audit is clean.

- Prefer strict image signatures over incidental PDF text in image metadata.
- Prevent manual setup from duplicating legacy entries with host/port IDs;
  unload partially initialized sensor platforms on setup failure.
- Explain when a newer job replaces the card's followed sensor, and scope
  pending cancel requests to the job so they cannot block a later job.

- Explain that a timed-out submission or missing job ID may already have
  printed, so retrying without checking the queue can create duplicates.

### Added
- `config_entry_id` on job events identifies the printer when job IDs overlap.

## [0.4.0] - 2026-10-08

### Added
- **Multiple printers.** Add as many config entries as you have printers;
  each gets its own device and `Current job` sensor (#7).
- `ipp_print.print_file` takes a `target:` (job sensor or device) to pick
  the printer. `POST /api/ipp_print/print` accepts an `entity_id` form
  field and `POST /api/ipp_print/cancel` an `entity_id` JSON key for the
  same purpose. All of these stay optional while only one printer is
  configured; with several they are required (`400`).
- The card uploads to the printer whose job sensor it follows (`entity:`).
  With one printer it finds the sensor on its own; with several it asks
  you to set `entity:`.

### Changed
- The job sensor's entity_id is now derived from the device name
  (`sensor.<printer>_current_job`) instead of being fixed to
  `sensor.printer_current_job`. Existing installs keep their current id
  via the entity registry; new installs get the derived one.

## [0.3.0] - 2026-09-06

### Added
- **`ipp_print.print_file` action.** Print a file from the HA host
  (`www/`, media dirs, or `allowlist_external_dirs`) from any automation,
  with optional `copies`, `sides` (duplex), `job_name`, and
  `document_format`. Returns the job id via `response_variable`.
- **Zeroconf discovery.** Printers advertising `_ipp._tcp` / `_ipps._tcp`
  appear under *Discovered*; host, port, path, and TLS come from the
  advertisement.
- **JPEG and PNG** accepted alongside PDF (card, endpoint, action). Formats
  are checked against the printer's `document-format-supported` when known.
- **Configurable IPP path** (`/ipp/print` default) so CUPS queues
  (`/printers/<name>`) and non-standard printers work.
- **Device** per printer with name, make/model, and a link to its web UI,
  populated from `Get-Printer-Attributes`.
- **Diagnostics** download (redacted config, printer capabilities, current
  job).

### Changed
- Config-flow probe uses `Get-Printer-Attributes` instead of a fake
  `Get-Job-Attributes`; entry title and unique id now come from the printer
  (`printer-info` / `printer-uuid`) with host fallback.
- Card accepts images; theme-aware colors carried over from 0.2.0.

## [0.2.0] - 2026-09-06

### Fixed
- **Non-admin users got no print progress.** The card subscribed with
  `subscribe_trigger`, an admin-only websocket command. Now uses
  `subscribe_entities`, scoped to the job sensor, which any user may call.
- **Options flow crashed on Home Assistant 2024.8–2024.11** (`config_entry`
  property missing on `OptionsFlow`). Minimum supported version is now
  2024.12.
- **Unreachable printer no longer wedges the sensor.** A job whose printer
  stops answering is given up after 10 consecutive failed polls (with
  exponential backoff) and reported as `aborted` /
  `state_reasons: printer-unreachable`.
- **Reload/unload leaves nothing running.** Options changes cancel the old
  poll task and close the old printer session instead of leaking them.
- **Cancel then purge reported as `completed`.** Cancel intent is recorded;
  a job the printer purges right after Cancel-Job now reports `canceled`.
- **Self-healed card instances had no `hass`.** Upload/cancel/progress fall
  back to the app root's live `hass`, and auth-refreshing `fetchWithAuth` is
  preferred over a copied bearer token.
- Non-200 HTTP responses from the printer surface as a clear error
  (`authentication failed (check user/password)` for 401/403) instead of an
  IPP parse failure.
- `%PDF-` magic is accepted anywhere in the first 1024 bytes (per spec).
- Card title updates live when edited in the card editor.
- Upload is refused with 503 before the body is read when no printer is
  configured.

### Changed
- One pooled `aiohttp.ClientSession` per printer with the SSL context built
  once off the event loop — no more TLS handshake per 1.5 s poll.
- Card colors come from the active HA theme (`--primary-color`,
  `--error-color`, `--success-color`) instead of hardcoded mint green.
- Card accepts `entity:` to follow a renamed job sensor.
- Card appears in the Lovelace card picker with a stub config.
- Legacy cipher option uses `SECLEVEL=1` instead of `SECLEVEL=0`.
- Card is served with cache headers (content-hashed URL).
- Config-flow field help moved to `data_description`.
- `hacs.json`: `hide_default_branch` so only tagged releases are offered.
- README rewritten for the HACS default store; `info.md` removed (HACS 2.0
  renders README only).
- Print-Job timeout raised to 300 s; poll timeout lowered to 10 s.

### Added
- `pytest` harness (parser, coordinator, views, config flow), `ruff`, and
  `node --check` in CI.
- `CHANGELOG.md` and a tag-driven release workflow.
- `integration_type: device` in the manifest.

## [0.1.6] - 2026-06-08

### Fixed
- "Nothing happens when I upload a PDF": the card's file input was never
  inserted into the DOM, so modern Chrome/Safari dropped the `change` event.

## [0.1.5] - 2026-05-24

### Fixed
- Narrow-width card layout (container queries) and duplicate error-card
  healing.

## [0.1.4] - 2026-05-24

### Fixed
- Duplicate static-route registration on entry reload.

## [0.1.3] - 2026-05-24

### Fixed
- Bug fixes from integration testing (sister fixes to ha-escl-scan v0.1.5).

## [0.1.2] - 2026-05-24

### Changed
- Branding matched to the sister project.

## [0.1.1] - 2026-05-24

### Fixed
- Slow-reload race in card registration.

## [0.1.0] - 2026-05-24

Initial release.

[0.3.0]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.1.6...v0.2.0
[0.1.6]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/wleonhardt/ha-ipp-print/releases/tag/v0.1.0

[0.4.1]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/wleonhardt/ha-ipp-print/compare/v0.3.0...v0.4.0
