# Security & Responsible Disclosure Policy

## Supported Scope
This repository hosts the public portfolio, 57 browser multiphysics workbenches, and open-core verification modules (`periastra-rlvr`, `periastra-coolops`, `periastra-guard`, `periastra-adjoint-cht`) maintained by **Swapnil Kumar Singh (Periastra Labs)**.

## Operational Safety Invariants
- **`periastra-coolops`** defaults strictly to `DEFAULT_AUTHORITY_MODE = "READ_ONLY_ADVISORY"` with `PHYSICAL_FACILITY_VALIDATED = False`. No actuator write path executes without explicit cryptographic HMAC validation, nonce replay protection, and actuator read-back verification.
- **`periastra-rlvr`** evaluates untrusted candidate solver code inside AST firewalls and isolated subprocess workers (`IsolatedWorkerPool`).

## Reporting a Vulnerability
If you identify a security issue, sandbox escape in `periastra-rlvr`, or cryptographic/protocol flaw in `periastra-coolops`:
1. Do **not** open a public GitHub issue with exploit details.
2. Report privately via [swapnilsingh.co.in/contact.html](https://www.swapnilsingh.co.in/contact.html) or email `swapnilsingh.ph@gmail.com` with steps to reproduce.
3. Initial acknowledgment is provided within 48 hours (CET).
