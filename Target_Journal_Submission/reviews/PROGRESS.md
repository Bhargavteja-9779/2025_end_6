# Internal AI-assisted review process: progress

These are simulated internal reviews by AI subagents, not the journal's peer review.

- Step 1, journal profile: done (`reviews/journal_profile.md`).
- Step 2, agents: done (`.claude/agents/reviewer-01…10`, `paper-reviser`). New agent types load only after a restart, so each round runs the same role definition through a general-purpose subagent: the reviewer receives its agent file verbatim as instructions and is told not to edit files.
- Manuscript exports and backups: `reviews/exports/manuscript_vNN.md` is the text each reviewer NN received (main text and supplement); `reviews/backups/vNN/` holds the editable sources before revision NN.

| Round | Reviewer | Recommendation | Fatal | Major | Moderate | Minor | Response | Commit |
|---|---|---|---|---|---|---|---|---|
