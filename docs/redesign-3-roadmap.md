# Aeris Redesign 3.0 — roadmap / implementation contract

Status: planning baseline, 30 November 2026. Design concept approved by owner; actual functionality and production distribution are not yet approved. This document is public-safe; the private web application, its source/configuration, access lists, credentials and user data must not be deployed or committed to this public repository.

## Baseline and non-negotiable requirements
- Branch: development/aeris-redesign-3; starting source 64dceefcf9b7bf84d4f1f2a56bbcd33b084746fa (Redesign 2.0 controlled candidate). Preserve release history, existing functions, 50-tool registry, data migration/rollback and official Aeris symbol. No changes to main, existing installer assets or public deployment during development.
- Owner-approved visual reference: Aeris_Redesign_3_0_Prototipo.html; local reference SHA-256 c943bfd7eae723784207cf04cb8532666f70f7a2add3602499c65da936525c20. It is a simulated prototype, not a functioning production product. Keep a protected copy outside this public repo; use the actual reference when implementing. No private prototype upload here.
- Preserve GRAAL, free local functionality, dark green default, soft light theme, PT-BR/EN/ES, privacy by default, local processing when possible, explicit opt-in for external services, no hidden capture/telemetry or mandatory AI subscription. Provider usage may incur independent fees.
- Every milestone records actual commits, files, tests, screenshots, residual risks, rollback and status (not started / in progress / blocked / accepted). Reuse existing evidence for unchanged components; new behavior and exact final binaries require relevant tests. No fabricated passes or quality scores.
- Three deliverables: Windows Desktop, private authenticated interactive Web, and existing public institutional site. Desktop/Web share design tokens and interaction conventions; platform-specific features must be honestly distinguished. Desktop may use a local web UI with an isolated least-privilege native bridge if a focused compatibility spike proves it feasible; otherwise use a suitable native UI. No framework migration until evidence supports it.
- Do not bypass antivirus, change protection policies or publish binaries prematurely. Final gate: evidence-bound score >=90/100, no critical unresolved failures, complete exact-asset integrity, licenses and distribution review, explicit owner acceptance of final candidate.

## 23 requested improvements — traceability
| ID | Requirement | Delivery |
|---|---|---|
| R01 | One truthful install progress bar, real bytes/percent only when available, stages/elapsed/status/errors/cancel/retry; no duplicate or fake progress | M02 |
| R02 | AI performance profiling, streamed replies, cancel, model choice by hardware, optional warmup and truthful timing | M03 |
| R03 | Repair voice conversation: listen/transcribe/think/speak states, interruption, text fallback, actionable diagnostics | M04 |
| R04 | Select actual input/output device, default/change/reconnect, meters, test recording/playback, volume | M04 |
| R05 | Visual searchable library of 50 tools, categories, favorites/recents and opening individual tool screens | M05 |
| R06 | Simplified tasks; natural-language text/voice creates tasks via validated structured commands, dates/priority, visible result/edit/undo; confirm ambiguity or destructive action | M05 |
| R07 | Screen workspace: capture/preview/ask in text or voice, distinct actions and permissions, clear session indicator | M06 |
| R08 | Meetings: prepare audio, transcribe, review decisions/action items/notes, save/export with consent; honest unsupported states | M06 |
| R09 | Complete plain-language tool tutorials: purpose, when, requirements, step-by-step, examples, outputs, limits, troubleshooting | M05–M08 |
| R10 | Permit all / revoke all internal permissions after clear confirmation; individual control; respect OS and per-use sensitive consent | M07 |
| R11 | Guided installation of missing official speech/voice dependencies in PT-BR/EN/ES where supported; consent, elevation, validation, text fallback | M02/M04 |
| R12 | Compact screen assistant with typed input independent of voice, session history, optional speech and stop | M06 |
| R13 | Center headings, balanced spacing, hierarchy, icons, fewer borders, consistent cards; left-align long reading/chat for readability | M01/M05–M08 |
| R14 | Plain-language privacy dashboard, local data controls, masking, backups, autosave; advanced technical detail separate | M07 |
| R15 | Appearance settings with live previews, text size, theme, panel location/size/opacity and shortcuts | M01/M07 |
| R16 | Real collapsible sidebar, icon rail, expanded workspace, keyboard/focus support | M01 |
| R17 | Complete uninstall via ownership inventory; preview and confirmation; remove only exclusive components/models, protect shared/system resources and preserve personal data by default unless explicitly selected | M02/M07 |
| R18 | Soft light theme with contrast/accessibility checks; retain green dark default | M01 |
| R19 | Explain why Ollama is optional, setup guidance/popups, model/device choices and troubleshooting | M02/M08 |
| R20 | Feedback hub in app and institutional site; preview reports before sending, public/private destinations clear, no automatic sensitive logs | M08/M11 |
| R21 | Model catalog, download/test/switch/remove, exact tags/licenses/size/requirements and capabilities; local models prioritized | M03 |
| R22 | User-provided optional external AI or compatible endpoint; secure credentials, explicit destination and cost disclosure, no silent fallback | M03/M10 |
| R23 | Model routing per task (chat, screen/vision, tasks, meetings, coding), explicit selection, hardware recommendations and benchmarks | M03/M10 |

## Execution stages
### M00 — Preserve baseline and requirements [complete: documentation only]
Freeze source and visual reference, register the 23 requirements and distinct environments, preserve history. No product implementation.
### M01 — Desktop design system and architecture [next]
Inspect actual prototype and existing modules. Compare native UI with shared web shell/native bridge in a small isolated spike, including packaging/licensing, sandboxing, keyboard/accessibility, memory/startup and native API integration. Adopt tokens, typography, centered headers, light/dark themes, true sidebar collapse, responsive windows and shared component patterns. Deliver working home/sidebar and screenshots, not just mockups. Preserve old UI fallback until migration validated.
### M02 — Installation, setup and lifecycle
One install wizard, optional official Ollama and model setup, real progress, cancellation/retry/resume/error diagnostics, official speech component setup, check actual availability, ownership manifest, safe uninstall plan. No forced installs or privilege elevation without consent. Test already installed, absent, offline, failed, canceled, interrupted, shared and clean reinstall cases.
### M03 — AI engine and model hub
Local-first provider abstraction; catalog of verified model tags (e.g. families Phi, Gemma, Llama, Qwen, Mistral, DeepSeek, vision-capable models; do not assume all variants or licenses are free); hardware/space checks; real download progress; model benchmarks; streaming, cancellation and context budgets; optional external provider adapters with protected API keys, explicit costs/data destination, opt-in and no automatic external fallback; per-activity routing. Measure cold/warm first-token latency, throughput, memory and error paths on declared hardware; no universal speed claim.
### M04 — Voice and audio
Fix pt-BR recognition and expose actual supported locales, enumerate/select physical input/output including defaults, test meter and playback, reconnect and permission errors. Voice state machine with speech-to-text, TTS and text fallback; no recording before consent. Validate actual microphone/headphones in client Windows; document loopback limitations.
### M05 — Library, tasks and tool migration A
Create interactive library with search, favorite/recent, 10 groups and individual routes. Rework essentials/productivity/memory/quick actions (20 tools), including natural-language tasks, due dates, priority, local persistence, edit/undo and reminders. Preserve existing semantics; no arbitrary LLM command execution. Validate all 20 tool workflows and tutorials.
### M06 — Collaboration, capture, meetings, intelligence
Rework screen capture and compact text/voice panel (capture is periodic, not live video unless implemented and approved); preview and explicit send; stop and session retention; meeting microphone/loopback readiness, transcript/notes, minutes and action items. Migrate Communication and Intelligence (10 tools); verify each workflow and tutorial.
### M07 — Remaining tool migration, privacy and settings
Migrate Learning, Business, Files and Security (20 tools). Simple privacy and settings, permit/revoke all while respecting OS and per-operation consent, local data inventory and controls, backup/restore, autosave, secure storage, safe file actions and uninstall UI. Explicit confirmation for destructive changes. Verify all 20 tools and tutorials, migration and settings persistence.
### M08 — Desktop usability closure
All 50 tool screens and tutorials, onboarding/help popups, plain language PT/EN/ES, feedback form with review/redaction and safe destinations. Run end-to-end task-based UX checks against owner-approved prototype, screenshots at multiple window sizes/scales, keyboard navigation, contrast and screen-reader checks. Owner reviews before build. Do not release.
### M09 — Private Web foundation
Separate private repository, never host private app assets on public Pages. Verify hosting, account requirements, plan quotas and cost before selecting deployment (Cloudflare Access/Workers is a candidate, not a promise). Authentication at server/edge for HTML, assets and APIs; deny by default, explicit authorized accounts, admin/member roles, revoke/session expiry, MFA or equivalent per identity provider, no public origin bypass. Authorization checked per resource. No keys in browser bundles, private repo, logs or client storage. Test anonymous and revoked users cannot retrieve assets/data via alternate URLs. User must provision authorized account/repository/hosting where connector permissions require it. No public staging of private content.
### M10 — Web tools and optional Desktop integration
Reuse approved UI, shared tool contracts, classify all 50 as web-native / browser-limited / native-only with visible reason. Implement web-capable chat, tasks, notes, tools, providers and screen/audio with browser consent. Desktop bridge optional, authenticated per origin/session, scoped API, loopback only and no arbitrary native execution; no unauthenticated Ollama exposure or broad CORS. Local browser storage or per-user encrypted server storage with user opt-in, tenant isolation, export/delete; optional sync with conflicts, opt-out and rollback. No forced cloud data or API costs. Test cross-user isolation and browser capability failures.
### M11 — Institutional public site
Keep existing GitHub Pages separate. Explain Desktop/Web capabilities, public downloads only for approved builds, PT/EN/ES documentation, installation and model guides, support, accessibility, changelog, status and feedback hub. Login/request-access link only once protected service verified; never include private app assets, token, authorized addresses or technical logs. Feedback on public issue tracker must warn before disclosure; private support option as available. Update K&G Vision ecosystem references when approved.
### M12 — Integrated qualification and release
Evidence-bound validation of exact candidate files and supported environments, 50-tool test matrix, real voice/screen/AI/meeting/client Windows tests, performance, migration/rollback, accessibility and user review. Threat model, dependency/license inventory and notices, current Defender + ClamAV evidence, SHA-256, unsigned status if applicable, no ignored detections; private-web access/tenant/security tests; independent review and documented acceptance. Keep same approved bytes, no rebuilding after final scans. Only publish authorized versions after all applicable gates; separately control Desktop publication and private Web deployment. Public status accurately distinguishes preview/stable and verified/reported results.

## 50-tool registry preservation (IDs stable)
- Core 01–05: Hub, Spotlight, Health, Backup, Bridge.
- Productivity 06–10: Focus, Workspace, Checklist, Reminder, Routine.
- Memory 11–15: Vault, Capture, Timeline, Ideas, Bookmarks.
- Quick Actions 16–20: Autofill, Clipboard, Snippets, Expand, Convert.
- Communication 21–25: Translate, Voice, Text, Email, Meeting.
- Learning 26–30: Learn, Research, Flashcards, Pronounce, Accessibility.
- Intelligence 31–35: Copilot, Context, Interview, Search, Debug.
- Business 36–40: Data, Dashboard, Report, Calculator, Decision.
- Files 41–45: Documents, Organizer, Drop, Compare, Lens.
- Security 46–50: Privacy, Link, Verify, Permissions, Metadata.
Each tool: individual screen, genuine functionality, accessible empty/loading/error/success states, tutorial, scope/permissions and documented test evidence. No deletion or silent downgrade. If Web cannot access native functions, offer a clearly labeled Desktop handoff, not an imitation.

## Proposed quality rubric (not an achieved score)
Functionality/50-tool preservation 25; AI/voice and performance 15; UX/accessibility 20; privacy/security 20; distribution/reliability 10; help/localization/support 10. Weighted evidence >=90/100 plus all mandatory release gates. Any critical defect blocks release irrespective of score. Score separately for Desktop and Web as applicable; unsupported browser functions must be explicitly classified.

## Continuation protocol
One milestone per user continuation by default. First inspect real repo/current status, preserve prior artifacts, execute the next concrete change, test only relevant scope, commit to isolated development branch, link evidence and report what is unresolved. When blocked by user account permissions/hardware, request only the necessary action. Never claim background execution; do not auto-publish or change main. Next: M01.
