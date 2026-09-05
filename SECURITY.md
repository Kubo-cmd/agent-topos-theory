# Security Policy

## Supported versions

Security fixes are applied to the latest revision on the default branch.

## Reporting

Report suspected vulnerabilities through the repository's private security-advisory channel. Do not place secrets, exploit payloads, or personal data in a public issue.

## Security boundary

This library performs deterministic in-process calculations. It does not provide authentication, authorization, sandboxing, network isolation, or probabilistic calibration. Morphism mappings and proposition text are caller-supplied data and must not be treated as trusted policy decisions.

No credentials are required at runtime.
