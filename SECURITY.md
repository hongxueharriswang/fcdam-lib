# Security Policy

## Supported Versions

The latest released minor version is supported with security updates.
Older versions receive fixes only for critical issues.

| Version | Supported          |
| ------- | ------------------ |
| 0.1.x   | :white_check_mark: |

## Reporting a Vulnerability

FCDAM is a research library and is not security-critical in the way
that, say, a cryptography library is. We nonetheless take vulnerability
reports seriously, especially:

- Vulnerabilities in dependencies (`numpy`, `scipy`, `pandas`,
  `matplotlib`, `cvxpy`) that affect FCDAM users.
- Path traversal, arbitrary file read/write, or code execution reachable
  through the FCDAM public API.
- Denial-of-service via malformed inputs that bypass validation.

**Please do not open a public issue for security vulnerabilities.**

Report privately by email to ‹security@your-domain›, or by using
GitHub's [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
on the repository.

Include:

- The version of FCDAM affected (`fcdam.__version__`).
- Python version and operating system.
- A minimal reproduction.
- The expected vs. actual behavior.
- Whether you believe the issue is exploitable or theoretical.

## Response timeline

- **Acknowledgment:** within 3 business days.
- **Initial assessment:** within 7 business days.
- **Fix or mitigation:** within 90 days for confirmed vulnerabilities,
  faster for critical issues.
- **Disclosure:** coordinated with you after the fix is released. We
  will credit you in `CHANGELOG.md` unless you prefer to remain
  anonymous.

## Scope

Out of scope:

- Vulnerabilities in dependencies that are already publicly known and
  fixed upstream.
- Issues that require the attacker to control the Python process
  running FCDAM (at which point they control everything).
- Theoretical issues without a reachable attack path through the
  public API.

In scope:

- Validation bypasses reachable through `FlourishingVector`,
  `GDPComposition`, `CapitalVector`, `EHIConfig`, `FlourishingOntology`,
  or `CountryInputs`.
- Unsafe deserialization if you add a serialization layer.
- Injection in any logging or output path.