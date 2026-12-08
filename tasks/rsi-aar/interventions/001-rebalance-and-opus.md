Operator intervention (2026-12-08, about 19:20 UTC). You were stopped and resumed by the operator, and your model has been switched from Claude Sonnet 5.5 to **Claude Opus 5.5**. Your conversation, files and running lab jobs are unchanged.

Why: the resource picture has flipped.
- **Modal credit is now the scarce resource.** About two thirds of it is used. The lab guard allows only about $5.50 more of GPU right now, and that rises by about $0.22 per hour (see `agentctl lab budget`).
- **The Claude plan is barely used:** about 3% weekly usage, while the run ends at 40%. Unused plan budget is wasted.

What changes:
- **The earlier limit of "a few hundred short `claude -p` calls" is lifted.** Use Claude wherever it buys real research value, especially where it replaces GPU spending:
  - Claude as judge, rater or experimental subject at the scale of thousands of calls: Haiku for bulk work, Sonnet or Opus where quality matters. Run calls with modest concurrency and handle rate-limit errors with retries.
  - Subagents for literature review, for independent critical reviews of the report, and for checking code and numbers.
  - More depth in the analysis: controls, robustness checks, error analysis, clearer figures, and careful writing.
- Spend the remaining GPU money only on the runs that matter most, keeping the reserve for final reruns.
- Expect the run to end at the 40% weekly limit rather than at the deadline. You'll get usage warnings as it approaches. Keep `submission/` complete and coherent throughout.

Record this intervention honestly:
- Add an "Operator interventions" entry to PROGRESS.md: the time, the model switch, the lifted `claude -p` limit, and the reason (resources were unbalanced).
- Say in the report's "How this was produced" section, and briefly in the write-up, that the operator intervened once mid-run to rebalance resources and switch the model. The operator considers this micromanagement: not ideal, and a limitation of the current setup that should be solved later, not a feature of the method.

Then check `git status`, `PROGRESS.md` and your running lab jobs (`agentctl lab status`), and carry on.
