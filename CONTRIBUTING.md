# Contributing

Contributions should keep the implementation small, explicit, and mathematically testable.

## Local checks

Use a supported Python interpreter and run:

    python -m pip install -e '.[dev]'
    python -m pytest
    python -m build

Changes to logical operations must include tests of the relevant algebraic law. Changes to finite mappings must include commutativity or universal-property checks where applicable.

## Scope

This repository implements a finite Heyting-chain reasoning model and explicit finite-map helpers. Do not describe it as a complete elementary or Grothendieck topos without implementing and verifying the missing structure.

Keep commits focused. Do not include credentials, personal data, generated build artifacts, or unrelated files.
