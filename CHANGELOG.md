# Changelog

All notable changes to SparkyBot will be documented in this file.

## [2.4.2] — 2027-01-01

### Fixed

- Discord session reports now send as full HTML files up to 20 MiB by default. SparkyBot no longer switches to ZIP automatically. Larger HTML reports stay on your computer without posting a separate overview.
- SparkyBot respects your saved **Always zip Discord uploads** setting. Only ZIP uploads can use the option to omit map replay from an oversized attachment.

## [2.4.1] — 2027-01-01

### Added

- Open a highlight or select a fight in a session report to replay recorded movement, inspect casts and jump to downs, deaths and recoveries. Simple and Pro include the replay; Classic keeps the original report.
- Squad Synergy compares returning parties. Similar matchups shows comparable fights from the same session when there is enough evidence.
- In Settings → Fight Summary, turn on **Extra replay detail from combat logs** to add local AxiLog data when it matches the Elite Insights fight. This option is off by default.

### Fixed

- Discord receives the overview and the report in one message. A failed file upload no longer leaves a separate overview behind. If an upload times out, check the channel before trying again.
- Elapsed time uses the earliest start and the latest end, even when the combat logs are out of order. Time in combat stays separate.
- Generating a second report with the same name no longer replaces the first one. Editing the name before posting changes the Discord title and attachment name, not the saved report.
- When a full ZIP is too large, SparkyBot can send a smaller copy without map replay. The original report stays on your computer.

## [2.4.0] — 2026-12-11

### Added

- Enemy roles: the end-of-night report estimates each enemy player's role
  (support or DPS) from the skills they cast, checked against measured squad
  output. Low-confidence calls stay "Role not inferred" instead of guessing.
- Enemy composition view: each opponent's typical group, shown in groups of
  five, with per-fight detail.
- A real progress bar for End Run and Raid Report. It moves only when work
  finishes (fights read, combiner input read, steps completed) and shows step
  and total elapsed time.

### Changed

- End-of-night reports build faster. The combiner no longer updates its
  cross-night database, so the report's historical High Scores and
  Leaderboard tabs no longer appear; each report covers only its own night.
- Team colors: SparkyBot reads each fight's red, green, and blue team IDs from
  Elite Insights' WvW map data, and falls back to an updated known-ID table
  (including the December 2026 IDs 708, 2778, and 2780). Fights from recent
  matchups no longer show enemy teams as "Enemy" or unknown.

### Fixed

- End Run no longer freezes the app for a minute or more when the log folder
  is a network share with many logs.
- Fight Summary file-list refresh, loading and error states, and stale folder
  results.
- Explicit poison hit counts and the native Poison Coverage plot, keeping
  unavailable output separate.
- Simpler report wording, and food/utility observations grouped with
  validated coverage counts.
- AI commentary no longer fails when a reasoning model returns no text.

Windows binaries for this release are unsigned under an explicit release
exception. Windows may display an unknown-publisher or SmartScreen warning.

## [2.3.3] — 2026-09-27

### Fixed

- Use one dps.report checkbox: when enabled, upload first and include the
  clickable Open fight report link in the original individual-fight post.
  Legacy timing settings no longer create a separate link follow-up. Disabled
  uploads skip waiting and links; failed uploads still post normal statistics.
- Preserve complete existing statistical summaries through ordered Discord
  continuation messages instead of truncating or compacting their rows.

Windows binaries for this release are unsigned under an explicit release
exception. Windows may display an unknown-publisher or SmartScreen warning.

## [2.3.2] — Unreleased

### Added

- Save successful individual-fight uploads by exact log identity and show safe
  hosted links in Simple and Pro Overview / Night Summary.
- Split primary support into Condition cleanses and Boon strips tables and
  participation-time / per-minute contribution charts.
- Rank observed enemy specializations by phase-normalized damage and other
  exported output, with per-metric coverage and skill details.

### Fixed

- Use the existing dps.report option for both uploads and native report links;
  new settings default to enabled with post-first timing, while saved disabled
  settings remain disabled and do not wait for uploads.
- Deliver text-only post-first fight links to the existing Discord destination.
- Preserve original EI timestamp offsets for native fight clocks rather than
  assuming offset-free combiner labels are UTC.
- Keep missing or unsafe fight links absent and the full link list confined to
  native Overview / Night Summary; retain per-fight links in details.

Existing exported HTML reports remain immutable snapshots. No historical fight
URLs or user log data are bundled with the application.

## [2.3.1] — 2026-09-19

### Fixed

- Restored report summary totals and commander headings when the log combiner
  exports command-tag summaries as HTML cards instead of the older table.
- Combined tagged and untagged fights correctly and calculated overall K/D
  from aggregate kills and deaths, rather than adding individual tag ratios.
- Kept support for older table exports. Incomplete or ambiguous summaries remain
  unavailable instead of silently producing invented zero values.
- Added regression coverage for both formats, multiple tags, untagged fights,
  commander selection, zero deaths, and malformed or missing values.

Existing HTML reports are snapshots: regenerate and repost affected reports
after updating. No new AI analysis is required to restore the summary values.

## [2.3.0] — 2026-09-19

### Added

- Wall of Fame collects player mentions from saved final AI fight comments and
  includes them in reports covering those fights. It records new commentary;
  it does not invent historical quotes or run a separate end-of-night AI review.
- Squad boon-generation comparisons retain per-player and per-profession
  breakdowns, including a visible profession summary in Simple.

### Improved

- Refreshed Pro and Simple with consistent table surfaces, readable headers,
  matching profession colors, and full-width ranking bars.
- Detailed comparison tables show totals and rates together, with numeric
  sorting and compact expandable details on smaller screens.
- Cleansing and boon removal now have independent support rankings. The DPS
  scatter retains real coordinates, player identification, and keyboard access.
- Report timestamps display in US Central time, including daylight saving time.
- Reworked the README with current setup, report, sharing, and AI guidance.

### Fixed

- Enemy team colors and composition now use each fight's Elite Insights mapping
  consistently across native and Classic reports.
- Enemy trait evidence stays scoped to the selected team and eligible observed
  actors; missing or ambiguous mappings are not guessed.
- Final AI comments are saved before Discord, Twitch, or voice delivery, so a
  delivery failure does not lose already-generated commentary. Finish AI
  processing before generating a report to include its latest comments.

## [2.2.3] — 2026-09-09

### Fixed

- SparkyBot now automatically repairs missing or incomplete fight-log parsers
  when it starts, including installations affected by the v2.2.2 setup bug.
- First-time setup downloads the correct Elite Insights CLI package into
  SparkyBot's own program folder. No parser location needs to be selected.
- Setup verifies the required parser files before reporting success. Failed
  downloads preserve the previous installation and its settings.
- Processing waits for automatic parser preparation instead of failing every
  selected combat log because the parser is missing.

## [2.2.2] — 2026-08-30

### Fixed

- Fight Summary now shows its full found/selected status at the shipped
  default window width instead of clipping the last words.
- Removed six unused Qt Quick/QML/PDF runtime DLLs that the previous build
  documentation said were absent but the v2.2.0 and v2.2.1 ZIPs still shipped.
- Restored the Windows installer build and made its version come from the same
  source as the app and changelog.

### Release safety

- Added deterministic ZIP packaging, per-file SHA-256 manifests, privacy and
  runtime-file checks, exact Windows dependency pins, and an archive verifier.
- Publishing now fails closed when the EXE, updater, or installer is unsigned.
  An explicit override exists only for clearly labelled internal test builds;
  unsigned builds can still show Windows SmartScreen's "Unknown publisher."

## [2.2.1] — 2026-08-30

v2.2.0 was pulled before publication: Windows SmartScreen blocked its unsigned
launcher as an unknown publisher on a real machine, and the Setup Wizard
shipped broken.

### Fixed

- Setup Wizard renders correctly again. The new Help "?" was registered as
  a wizard button without enabling the wizard's custom-button slot, so it
  painted as a loose question mark in the middle of the page and wrecked
  the layout.
- Help "?" buttons are absent from this build. They pointed at help pages
  that are not published yet, so every click opened a 404. They return
  only once the pages are live (guarded by a shipped-default test).
- The launcher is back to the full-size executable topology shipped since
  v2.0. This did not sign the executable or resolve SmartScreen publisher
  reputation; the unused-Qt-module trimming stays.

## [2.2.0] — 2026-08-30 (WITHDRAWN — do not use)

### Added

- Themes: 11 selectable themes for the whole app — Workbench Dark (default,
  brighter text), Obsidian (true-black AMOLED), Daylight, Midnight Blue,
  Mist Teal, Crimson, Sunset, Legendary Gold, Bubblegum, High Contrast, and
  JADE (guild theme matched to the JADE logo). Pick one in Settings >
  Application; it applies live and persists.
- Help everywhere: a "?" button on each screen opens that screen's help page
  in your browser, backed by new per-screen help docs; every input field now
  has a plain-language hover tooltip.
- The guild icon now takes over the report header logo slot, and reports
  carry SparkyBot's own title ("SparkyBot — Combined Fight Log Summary")
  instead of the upstream parser's.
- Optional dps.report links on fight posts (off by default). Enabling asks
  you to choose: post fights right away with the link following in a second
  message, or wait for the upload and post everything together (slower).
  An upload problem never costs you the fight post.
- Developer mode (`--dev` launch flag) unlocks full settings export/import —
  secrets included, loudly labeled — for moving your own complete setup
  between machines. The safe guild setup file is unchanged and still strips
  secrets.
- Automatic setup is now ask-first: SparkyBot never hunts for your GW2
  install, ArcDPS, or other log tools until you click the setup button —
  the click is the permission.

### Changed

- Welcome screen leads with the guided walk-through; the guild setup file
  import is tucked below it.
- "Raid Report" is now "Combined Fight Log Summary" everywhere you can see
  ("Fight Summary" where space is tight).
- Long tables in the classic report keep their headers visible while
  scrolling.
- Smaller installer: the app ships a thin launcher with everything else in
  `_internal/`, and unused Qt modules are left out.

### Fixed

- The window no longer freezes during folder scans, report discovery,
  end-of-run checks, or the setup wizard's installs — all of that now runs
  off the interface thread.
- Poison chart: every profession now gets its real class color (newer
  professions such as Antiquary and Galeshot previously rendered grey).

## [2.1.0] — 2026-08-30

### Added

- Import/export for portable guild config files containing Discord webhooks and
  a small Discord-only settings allowlist. First-run setup can import the file
  from the Welcome screen; existing installs use the File menu.
- Interoperability with the other WvW log tools. SparkyBot can read the config
  of eighteen tool families with your consent — PlenBot, MzFightReporter,
  TopStatsAIO, WvW Insights, Drevarr's parsers, and friends — so switching in
  means nothing gets retyped. A detected app becomes the first named setup
  action; with no detection the offer is absent, while a collapsed Advanced
  path seeds the selected app's expected file location. Compatible paths,
  routes, and safe matching preferences transfer in a grouped consent preview;
  a later guild file overrides only its guild-facing Discord layer. Seven tools
  get reciprocal export (with unique backups and neighbor settings preserved),
  because leaving should be as easy as arriving. Credits, honest comparisons,
  and license posture live in `docs/WVW_LOG_TOOL_INTEROPERABILITY.md`.
- End-of-night reports ship as one compressed, self-contained HTML file by
  default — big nights fit under Discord's free attachment limit. Uses the
  upstream combiner capability SparkyBot contributed in its v1.8.0 release.
- Every end-of-night file now opens with three built-in choices: Sparky's
  guided report, a Simple headline report, and the untouched Classic report.
  The person opening the file can switch views without downloading anything.
- End-of-night Discord posts now include a compact overview of the commander,
  run window, elapsed and combat time, fights, kills, downs, squad losses, and
  K/D instead of posting a bare attachment.
- A GO-ready first-run path: after choosing a Guild Setup File, SparkyBot skips
  AI, voice, Twitch, and other optional pages, auto-detects local requirements,
  and confirms the individual-fight and end-of-night Discord destinations.
- Consent-based environment discovery for every first-run path. SparkyBot
  keeps multiple executable-verified GW2 installs, checks Steam libraries and
  common folders on each drive, finds separate ArcDPS settings, honors
  ArcDPS's configured log path, and asks which detected setup to use.

### Changed

- Settings now gives Updates and About their own entries, so the Application
  page fits without scrolling. About only credits the dependencies and direct
  inspiration SparkyBot actually uses; a separate linked guide explains other
  WvW log tools, what each does well, and supported switching paths.
- The neighbor-import preview has a checkbox for every reusable item, plus
  All/None controls. Safe detected values start selected and nothing hidden is
  imported.
- Removed the unused 50 MB raw-log upload controls. Fight posts do not attach
  EVTC files; nightly HTML is zipped above 9.3 MB and Discord webhooks reject
  attachments above 10 MB.

### Security

- Guild config export excludes AI, Twitch, voice, filesystem, and other app
  secrets. Imports are size-bounded, versioned, fully validated before apply,
  and reject every field outside the explicit allowlist.
- Config writes are atomic, failed imports roll back in-memory changes, invalid
  Unicode is rejected before mutation, and export works on Windows without the
  Unix-only `fchmod` API.

## [2.0.2] — 2026-08-10

### Changed

- Discord destination fields now accept either a complete webhook URL or
  `ID/token` shorthand, which SparkyBot expands automatically.
- Invalid token-only values explain where to use Discord's **Copy Webhook
  URL** action instead of failing later during fight processing.

### Fixed

- Incomplete Discord webhook values are rejected before settings are written.
- The active Discord destination cannot be blank while Discord posting is
  enabled.
- Windows UTF-8 BOM config files load correctly, and SparkyBot writes future
  config files as BOM-free UTF-8.
- Quitting with a run open now offers separate **post to Discord** and
  **without posting** choices. The no-post choice can no longer reuse a
  remembered auto-post setting.

## [2.0.1] — 2026-07-29

### Changed

- Raid Reports now use GW2 EI Log Combiner's supported compressed standalone
  HTML output instead of SparkyBot's private bake path.
- The combiner manager checks for newer releases and upgrades in place while
  retaining a usable installed version when GitHub is temporarily unavailable.

### Fixed

- Current Elite Insights logs containing non-numeric damage-modifier gains no
  longer strand SparkyBot on an old combiner release. The updater moves online
  installs to v1.8.3 or newer; v1.8.1 is the minimum safe offline fallback.

## [2.0.0] — 2026-07-20

### Added

- A complete dark desktop shell with Home, sidebar navigation, task-shaped
  Settings, status bar, keyboard shortcuts, and an activity feed.
- Start Run / End Run: remembers open runs across restarts, counts fights,
  builds the Raid Report, and optionally posts it to Discord.
- Drag-and-drop manual log processing from Home.
- First-run questions for AI opt-in and report workflow. Declining AI removes
  AI-only screens instead of leaving a graveyard of disabled controls.
- Native Windows installer and portable one-directory build.
- Final Raid Report pipeline: fast cached generation, manual fight picking,
  self-extracting compressed HTML, Discord publishing, persistent records,
  Poison Coverage, clearer progress, and copyable error details.
- Optional short names for all three Discord webhook destinations, plus
  independent selectors for fight reports and end-of-run Raid Reports.

### Changed

- Settings are grouped by jobs people recognize: Discord, Fight Reports,
  Watcher & Parsing, Raid Reports, Twitch, Application, and optional AI pages.
- Watcher notifications move into the visible activity feed while the window
  is open, so Windows stops waving duplicate balloons at you.
- Report output defaults to temporary storage and cleans itself up.

### Fixed

- Start Run records processing events, so copied or manually replayed logs
  count even when their filenames contain an older fight date. The event
  ledger survives application restarts and deduplicates repeated paths.
- Manual processing reports the real parse/skip/post result instead of
  marking every non-throwing pipeline return as successful.
- Hardened report titles, HTML packing, payload validation, collision
  ordering, and atomic output handling.
- Fixed fresh-install report output failures, incorrect fight counts,
  dishonest progress, long-fight Poison rates, frozen-app imports, and stray
  console windows.
- Fixed Raid Report and Calibration opening as completely blank sidebar pages
  after being promoted out of the old Settings tabs.
- AI connection testing is bounded instead of stacking several full
  three-retry commentary calls. Direct DeepSeek uses its official thinking
  switch, including when an older test saved the wrong generic strategy.
- Raid Report Discord captions now show the report-generation date in the
  user's machine-local time instead of scraping a misleading time range from
  generated report metadata.

## [1.8.15] — 2026-07-19

### Fixed
- The voice recap .mp3 and wrap-up summary could still post for
  existing installs: settings files written by older versions had the
  old "on" values saved in them, overriding the new defaults. The
  recap is now fully retired from the Discord post no matter what the
  settings file says — it returns in a future version as an
  intentional feature.

## [1.8.14] — 2026-07-19

### Changed
- Report files now land in the system temp folder by default and are
  cleaned up automatically after two days — they no longer pile up on
  the hard drive forever. Setting a report output folder in Settings
  keeps them permanently in that folder instead, which is never
  auto-cleaned.

## [1.8.13] — 2026-07-19

### Fixed
- Poison tab: Apps/min showed 0 for players with long nights (fight
  time over ~17 minutes) even when their poison hits were high. All
  players now show their real rate.

## [1.8.12] — 2026-07-19

### Changed
- Raid Report files are now about a third of their old size (a 10.8 MB
  night shrinks to ~3 MB), so they post to Discord as a plain .html —
  no more .zip. The report looks and works exactly the same when
  opened; it just unpacks itself in the browser first.
- The Discord post is now just the report: the wrap-up summary, its
  one-liners, and the voice recap no longer ship by default. They will
  return in a future version once the recap reports genuinely useful
  information. The Settings switches still turn them back on.

## [1.8.11] — 2026-07-19

### Fixed
- "Reading fight X of Y" now counts every selected fight (fights already
  read in a previous run count as done) instead of only the new ones —
  no more "4 of 4" when 9 fights are selected.

## [1.8.10] — 2026-07-19

### Fixed
- No more console windows popping up during report runs — the fight
  reader and other helpers now run hidden in the installed app.
- If some fights can't be read, the report still completes but now
  shows a clear warning with the affected fights ("Show details"),
  instead of pretending everything worked.
- Setup helper voice screen now offers the Local speech server option
  (server URL, voice picker with Refresh) and an Edge voice picker,
  matching the full Settings window. Voice test uses your actual
  choices instead of a fixed voice.
- Setup helper's stats-reader check now looks in the right place in
  the installed app.

## [1.8.9] — 2026-07-19

### Fixed
- Setup helper no longer shows the "requirements.txt not found" screen
  in the installed app — that check only applies when running from
  source; the installed exe has everything built in.

## [1.8.8] — 2026-07-19

### Fixed
- Fresh installs crashed on first run ("No module named 'ai_helpers'")
  when the setup helper opened. All internal imports now use package
  paths so the installed exe loads every screen.

## [1.8.7] — 2026-07-19

### Changed
- Raid Report fight picker rebuilt: compact flat table, visible checkboxes,
  click-to-tick with shift-click range, sortable Date/Fight/Size columns
  with standard numeric dates.
- Progress bar now reflects real overall progress instead of pegging at
  100% mid-run; removed the incorrect "first time only" status message.
- Restoring the window from the tray icon now brings it to the foreground
  with focus.
- Installer now installs to C:\SparkyBot (classic location, one-time admin
  prompt) instead of the per-user AppData folder, and existing installs
  move there on upgrade.

## [1.8.6] — 2026-07-19

### Added

- **Raid Report** — end-of-night stat analysis and reporting
  - "Make my raid report" — one big button. Auto-discovers logs, auto-selects the last 12 hours, downloads the stats builder on first use, and bakes a stats page with zero friction beyond opening the tab
  - Raid Wrap-Up embed posted alongside the report: top player per category (Damage, Downs, Healing, Barrier, Cleanses, Strips, Poison Coverage) in a Discord embed; config toggle `raidreportWrapup`
  - Raid ends, click, done — no separate program, no re-parsing, no waiting; SparkyBot already analyzed every fight live during the raid
  - One-click Discord publish via existing webhooks; auto-zip for reports exceeding the 10 MB attachment limit; "Open it" button to preview in browser first
  - Parse-result cache reuses live-parse data (on by default, auto-cleans after 48 hours); fingerprint-invalidated on settings changes
  - Persistent records database for leaderboard history that accumulates across sessions
  - Found-count line shows "N fights found — ready" before you click
  - Advanced toggle (bottom-right) reveals manual fight picking, selection buttons, and optional report naming for power users
  - Errors shown in plain language on the tab — no stack traces; "Show details" button reveals the full copyable message
  - All errors and progress written to `sparkybot.log` next to the app (rotating 1 MB × 3 backups)
  - Feature renamed from Night Report to Raid Report; all user-facing text and settings updated
  - Raid Report settings tab in the GUI for viewer path, output folder, cache toggle, and Discord zip options
- **Windows build kit** — native `.exe` packaging (build pipeline complete; binary ships in this release)
- **File logging** — `sparkybot.log` with rotation (1 MB × 3 backups) next to the app; ensures errors survive beyond the console window

### Changed

- **PySide6 migration** — migrated GUI framework from PyQt6 (GPL) to PySide6 (LGPL), enabling license-compatible binary distribution
- **License compliance pack** — third-party license documentation bundled with binary builds for all dependencies

### Technical

- New modules: `core/night_session.py` (log discovery, session clustering, fight-data cache), `core/combiner_manager.py` (GW2 EI Log Combiner runtime manager), `core/report_bake.py` (TiddlyWiki HTML report baker), `core/report_publisher.py` (Discord attachment publisher)
- New `[NightReport]` config section: `nightreportCacheEnabled`, `nightreportCacheDir`, `nightreportCacheRetentionHours`, `nightreportViewerHtml`, `nightreportOutputDir`, `nightreportAlwaysZip`
- Cache pruning runs on each startup when caching is enabled
- GW2EI `_ensure_parse_config` content extracted to `PARSE_CONFIG_CONTENT` module constant for cache-key fingerprinting
