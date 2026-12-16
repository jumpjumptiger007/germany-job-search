# Original repository and upstream review

Reviewed 2026-12-16 on a Mac mini. The local `job-search-agent` was on
`main` at `717ac0ba3606eae140dc520ec5431a520bd13b67`. Its package reports
0.9.1 and Git describes the checkout as `v0.9.1-18-g717ac0b`. The workspace
was clean and the public upstream main resolved to the same commit.
Inspection used tracked code and documentation only.

The fixed Career Ops submodule was at
`de7f7fe8fe65852b9743bbdce94f0304101a749e` (`career-ops-v1.34.0`, MIT).
The former Renderer already required `rendercv[full]==2.8`. The LinkedIn
specialist was pinned to MadsLorentzen/ai-job-search v1.0.0,
`905f6e0946ed3d2129954628d097a6d077ea246f`, with its MIT notice.

| Old assets | Decision for Germany Job Search |
| --- | --- |
| `.agents/skills/job-agent/SKILL.md`, `lib/agent-workflow.ts` | Adapt the evidenced requirements, fact links, 1–5 scale and human gate. The host does comparison and drafting. Original validation was SQLite-coupled and used positional fact references. |
| `lib/profile.ts`, `lib/core/job-identity.ts`, `lib/core/job-workflow.ts` | Reimplement small data contracts. Stable fact IDs survive updates. Unicode-aware identity signals and original URL keys keep uncertain cases distinct. Keep permanent job IDs and application history. |
| `scripts/discover.ts`, `lib/discovery.ts`, `lib/integrations/career-ops/` | Discovery moves to the host. The old wrappers require matching configuration, transport, modes and vendor pin. Bring forward source attribution, conservative verification and fixture-based checks. No Career Ops runtime, data or tracker. |
| `lib/integrations/arbeitnow/index.ts` | Retain the useful field-normalization behavior in a rewritten optional offline parser. No pagination or network request. Review source terms before obtaining data. |
| `lib/integrations/workable/index.ts` | Isolate the older aggregated endpoint from the new Skill. Workable documents employer-specific public board endpoints, which may be considered case by case. |
| BA consumer endpoint and LinkedIn guest specialist | Isolate due to unconfirmed automation permission or explicit platform restrictions. Public search links and pasted descriptions are supported. |
| `lib/integrations/rendercv/index.ts`, `scripts/rendercv-*.ts` | Reuse the known stable CLI version and generate from confirmed facts. Implement three themes and two locales with original minimal presets and a separate rendering path. |
| `scripts/export.ts`, `lib/dashboard.ts`, `lib/job-store.ts`, SQLite migrations | Reimplement with canonical CSV, safe atomic writes, snapshots, supplementary audit, and a derived static HTML report. Spreadsheet viewing uses CSV. |
| Core tests, provider cutover, integration, audit and render tests | Reviewed fixture and failure coverage. Reimplemented the relevant verification against the new entry points. Old suite was read as reference and did not run. |
| Next.js, Electron, Bun specialist, native SQLite, XLSX dependency, authentication and old product history | Omit. The new core requires only Python and PyYAML. |

Latest upstream checks and conditions are listed in
[third-party sources](../THIRD_PARTY.md) and [discovery](../references/discovery.md).
Career Ops 2.0.0 introduces a shared hosted map and optional data exchange.
Those components fall outside the approved local Skill architecture.
