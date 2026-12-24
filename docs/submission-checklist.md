# Submission checklist

Use the seminar assessment PDF as the source of truth; check current course
instructions before submitting.

- [ ] Initial and change history are committed; the ZIP contains the `.git`
      directory.
- [ ] A clean copy of the repository installs and starts exactly as described
      in the paper.
- [ ] `python -m pytest -q` passes in that clean copy.
- [ ] `openspec validate --all --strict` passes and `openspec list` has no open
      changes.
- [ ] Every requirement and scenario is linked to a meaningful test in
      `docs/traceability.md`.
- [ ] `docs/control-log.md` has at least eight real entries for individual
      work, or six per team member; each archived change is covered and every
      evidence reference exists.
- [ ] At least one core calculation has an independent hand check or reference
      implementation comparison.
- [ ] Key agent sessions are exported under `docs/sessions/`.
- [ ] `docs/ai-declaration.md` lists every AI tool and the exact models used.
- [ ] `paper/thesis.pdf` follows the required headings and is at most eight
      pages excluding appendix.
- [ ] No secrets, credentials, or confidential raw/processed partner data are
      committed.
- [ ] The paper includes the contribution statement for team work and the
      declaration of AI use in its appendix.
