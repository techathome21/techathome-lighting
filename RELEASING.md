# Release process

Tech@Home Lighting uses semantic versioning: `MAJOR.MINOR.PATCH`.

- `PATCH` — compatible corrections and small improvements.
- `MINOR` — compatible new functionality.
- `MAJOR` — incompatible changes requiring migration guidance.

## Release checklist

1. Validate the candidate in the Tech@Home LAB and record the Home Assistant version and results.
2. Update the version in `manifest.json` and `__init__.py`.
3. Update `CHANGELOG.md`, `README.md`, tests, and release notes.
4. Run `python -m compileall -q custom_components tests scripts`, `python scripts/validate_repository.py`, static analysis, and `pytest`.
5. Push the candidate and require the Python, Hassfest, and HACS jobs to pass.
6. Create an annotated tag `vMAJOR.MINOR.PATCH` on the validated `main` commit.
7. Publish a non-prerelease GitHub release from that tag and mark it as the latest release.
8. Verify the release archive, manifest version, tag target, HACS files, and post-release workflow.
9. Perform the final HACS installation/update check in the LAB.

Publication is intentionally manual. Do not tag or publish a candidate with unresolved critical validation failures.

