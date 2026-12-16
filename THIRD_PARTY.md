# Third-party sources

Last checked 2026-12-16. Runtime dependencies install into the user's separate
Python environment. The project includes original presets and templates.
No upstream Skill content, themes, fonts, employer dataset or job listings are
vendored or distributed.

| Source | Checked version or reference | Licence and use |
| --- | --- | --- |
| [RenderCV](https://github.com/rendercv/rendercv/releases/tag/v2.8) | Stable v2.8, commit `2eba248100726dc2f75e634bea6b77654e951d0d` | [MIT](https://github.com/rendercv/rendercv/blob/v2.8/LICENSE). Optional third-party renderer. The original presets select its built-in Classic, Engineering Resumes and Engineering Classic themes, A4, and its German / English locales. |
| [RenderCV official Skill](https://github.com/rendercv/rendercv-skill/tree/8827ed90076b85bb0054307415ed24c0e9083326) | `8827ed90076b85bb0054307415ed24c0e9083326`, describes RenderCV 2.8 | [Official install guide](https://docs.rendercv.com/user_guide/how_to/use_the_ai_agent_skill/). The separate Skill repository showed no explicit licence at the checked commit. Referenced only. |
| [PyYAML](https://pypi.org/project/PyYAML/6.0.3/) | 6.0.3 | MIT. Safe YAML loading with duplicate key and alias rejection. |
| [Typst Python bindings](https://pypi.org/project/typst/0.15.2/) | 0.15.2 | Apache-2.0 metadata. Optional RenderCV dependency also used with an original cover-letter template. |
| [Career Ops](https://github.com/career-ops-hq/career-ops/releases/tag/career-ops-v2.0.0) | Stable `career-ops-v2.0.0`, inspected main `a05c1ecf52cd52b9f51afb821ac5ce63c239a151` | MIT code and CC BY 4.0 employer data as stated by upstream. Workflow and provider reference only. |
| [Agent Skills](https://agentskills.io/specification) | Spec repository at `83021e2be457a9b6679148719c1f6074f0ad975e` | [Apache-2.0 repository](https://github.com/agentskills/agentskills/blob/83021e2be457a9b6679148719c1f6074f0ad975e/LICENSE). Format used with original instructions. |
| [Job Search Agent](https://github.com/jumpjumptiger007/job-search-agent/tree/717ac0ba3606eae140dc520ec5431a520bd13b67) | `v0.9.1-18-g717ac0b` | MIT. Design and test references. See [repository review](docs/repository-review.md). |
| [Arbeitnow](https://www.arbeitnow.com/terms) | Response schema inspected 2026-12-16 | Terms apply. Optional offline parser for an already-local authorized response. Fictional test data only. |

Use the installed distribution metadata for the full transitive dependency
and font licences. The lock lists the exact Python package versions used
by the tested render environment. Do not copy upstream templates, fonts,
provider snapshots, or Skill content into this repository without checking
the applicable terms and preserving required notices. German guidance and
source permissions are listed in [materials](references/materials.md)
and [discovery](references/discovery.md).
