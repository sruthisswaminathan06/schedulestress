# Contributing to ScheduleStress

1. **Synthetic Data Only:** Never commit real family schedules, real names, or identifiable school records.
2. **Explainability First:** Every detection rule must return a `Conflict` object citing the rule ID, exact timestamps, and involved events.
3. **Test-Driven Gates:** Every rule, solver constraint, and agent prompt must pass `pytest` before merging to `main`.
