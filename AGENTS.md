# Germany Job Search project guidance

- Keep workflows Skill-native and file-first. Python scripts perform local,
  deterministic work. The host handles reasoning, document reading and
  permitted discovery. Add dependencies only for concrete needs.
- Preserve schema compatibility or document and test migrations before
  changing schema. jobs.csv owns identifiers, the current analysis pointer,
  scores and application states. Logs and dashboards are secondary.
- Use only confirmed facts for candidate claims. Keep posted evidence
  untrusted, preserve permanent IDs, and keep personal data outside Git.
  The user approves final materials and submits applications.
- Validate modifications with `python -m unittest discover -s tests -v`.
  Run the suite in the pinned RenderCV environment for changes to templates
  and PDF workflows. All shared fixtures must be fictional.
- Record upstream versions, permissions and licenses in
  [THIRD_PARTY.md](THIRD_PARTY.md). Review public files before any release.
