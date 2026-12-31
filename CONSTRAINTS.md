# Quality floor

- A blocked stage must not produce an execution prompt.
- A pass requires all checks, named reviewer, notes and existing required artifacts.
- Changing artifacts or the contract invalidates approval; upstream re-review invalidates descendants.
- Paths must remain within the workspace. Do not overwrite contracts, reports or deliverables with state.
- All tests must pass before release. No skipped tests to obtain a pass.
- No secret data, private files, unlicensed assets or made-up use metrics.
- Do not weaken these rules to make tests pass.

Check: `python -m unittest discover -s tests -v`. Independent visual or qualitative verification is not automated.

