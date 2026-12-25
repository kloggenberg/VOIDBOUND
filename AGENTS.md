# Working on VOIDBOUND

## Start with the requested change

- Check the active branch, working tree and relevant code before editing.
  Preserve unrelated changes. Flag missing prerequisites or conflicts.
- Keep one focused feature per branch and one PR at a time. Treat
  [ROADMAP.md](ROADMAP.md) as planning context. Implement only the work
  the user requests. Discuss scope changes before making them.
- Leave commits, pushes and PR publication to the user unless requested.
  When asked for a commit message, provide a concise conventional subject
  and useful detail. Return PR descriptions in fenced Markdown blocks.
- Use [PROJECT_SCOPE.md](PROJECT_SCOPE.md) for design intent and
  [ARCHITECTURE.md](ARCHITECTURE.md) for ownership and migration plans.
  Check the code for current behaviour.

## Code conventions

- Use Python with type hints, Pygame and Ruff. Keep changes readable and
  introduce modules as their responsibilities become necessary.
- Reuse working systems. Avoid new dependencies without a concrete need.
- Build on the Sector 03 experience launched by `main.py`. Preserve its
  visuals and movement as systems are extracted. Keep `--showcase` as an
  alias and use `--arena` to check the original combat prototype.
- Interpret movement relative to the screen. Preserve consistent diagonal
  speed and use actual movement for facing and animation.
- Keep movement and collision in world coordinates. Base collision and
  depth ordering on footprints. Sort by projected foot position. Keep visual height, camera transforms
  and display scaling in rendering code.
- Keep run progress independent of layout generation. New generation
  logic should be deterministic for a supplied seed.
- Update documentation when controls, setup or architecture change.

## Verification and handoff

- Add or update focused pytest coverage for changed behaviour. The user
  prefers GitHub Actions to run automated tests. Skip local test execution
  unless explicitly requested.
- Use Ruff to format touched Python files and check linting. Keep formatting
  changes scoped to the task. The [README](README.md) covers both Windows
  interpreter layouts.
- CI runs build, tests with coverage, lint, formatting, documentation,
  typing and security checks on PRs targeting main and pushes to main. Report only checks actually run or confirmed.
- For playable changes, provide a short manual check and mention visible
  limitations. Leave manual PR checkboxes open until the user confirms
  those behaviours.
