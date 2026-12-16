# Contributing

Open an issue for a reproducible defect, a compatibility report, or a proposed
improvement. Include the environment, command or Skill request, expected
behavior and a minimal fictional example. Remove personal data, tokens, private
paths and real application materials before attaching anything.

Use Python 3.12 and the requirement set relevant to your change. Run
`python -m unittest discover -s tests -v`. Use the RenderCV requirement set
for changes affecting design, generation or approval. Run the fictional demo
outside Git and inspect affected outputs. For a template change, confirm both
language presets, PDF text extraction and visual layout.

Use a short branch and a focused pull request. Describe the affected workflow,
the validation actually run, and any data schema or upstream permission
changes. See [maintenance](docs/maintenance.md) for upstream checks.
Automated update pull requests require human review and fresh tests.
