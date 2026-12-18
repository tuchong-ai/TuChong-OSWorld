# Difficulty Calibration

**Status: NOT RUN / NOT VERIFIED (rubric-based labels only).**

The difficulty labels in this release (`task_01`: L3, `task_02`: L3,
`task_03`: L4, `task_04`: L4, `task_05`: L3) are rubric-based complexity labels derived from task
instructions, step counts, constraints, and verifier structure. They are not
empirically calibrated pass-rate labels, and no multi-model evaluation campaign
was run for this release.

## What this means

- Do **not** use these labels as evidence of a calibrated difficulty
  distribution, ceiling-effect freedom, or suitability for leaderboard
  ranking.
- L3/L4 are orientation labels only. They describe relative task complexity
  within the five-task release.
- The single-model trajectory collection in this repository is not a
  multi-model difficulty calibration campaign; its success and failure counts
  must not be presented as calibrated pass rates.

## Calibration experiment design (for a future campaign)

1. **Model tiers:** at least three capability tiers of vision-language GUI
   agents with fixed checkpoints and versions; no mid-run model upgrades.
2. **Agents:** use the official OSWorld harness adapters consistently. In
   strict mode only Python-pyautogui agents are supported; bash-capable agents
   must run under `OSWORLD_ADAPTER_ALLOW_BASH=1` (compat mode) and their results
   must not be mixed with strict GUI-only numbers.
3. **Attempts:** 3–5 independent attempts per task × model × environment, with
   a fresh container per trial and fixed seeds/configuration where available.
4. **Controls:** record image digests, 2 CPU / 4 GB, 1280×800 screen, network
   none, fixed max turns/time. Separate environment/model failures from
   task/verifier failures.
5. **Metrics:** per-task and aggregate pass@1/pass@k, reward means, failure
   taxonomy (wrong status, semantic action, cross-file inconsistency,
   tool/GUI failure, timeout, environment error), ceiling-effect indicator,
   and tier discrimination.
6. **Labels:** if a strong tier reaches pass@1 ≥ 0.9 across ≥ 3 independent
   trials, flag the ceiling concern and revisit the difficulty label or task
   set.
7. **Reporting:** publish model/agent versions, image digests, attempts,
   per-task matrix, pass@k, failure taxonomy, and limitations.

Until such a campaign is completed and published, any external report should
state: **Difficulty calibration: NOT VERIFIED (rubric-based labels only).**
