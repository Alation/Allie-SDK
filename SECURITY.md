# Security policy

## Reporting a vulnerability

**Please don't report security vulnerabilities in public GitHub issues, discussions or pull requests.**

If you think you have found a security vulnerability in Allie SDK, report it privately in one of these ways:

- **GitHub private vulnerability reporting (preferred):** on the [Security tab](https://github.com/Alation/Allie-SDK/security) of this repository, select **Report a vulnerability**. The report is visible only to you and the maintainers.
- **Email:** send the details to security@alation.com, as described in the [Alation Vulnerability Disclosure Program](https://www.alation.com/legal/vulnerability-disclosure-program/).

Please include:

- The Allie SDK version and Python version you used.
- The affected module, method or file.
- A description of the issue and its potential impact.
- Steps to reproduce it, or a proof of concept.

Don't include real credentials, data from an Alation instance, or details of systems you don't own.

## What happens next

The maintainers will acknowledge your report, investigate it, and keep you informed of progress. When a fix is ready, we will publish a new release and, where appropriate, a [GitHub security advisory](https://github.com/Alation/Allie-SDK/security/advisories) that credits you, unless you prefer to remain anonymous. Please keep the details confidential until the fix is released.

## Scope

This policy covers the code in this repository: the `allie-sdk` Python package, its examples and its GitHub workflows.

Report vulnerabilities in the Alation product itself, including the Alation REST APIs, through the [Alation Vulnerability Disclosure Program](https://www.alation.com/legal/vulnerability-disclosure-program/).

## Supported versions

Security fixes are released only for the latest version of Allie SDK on [PyPI](https://pypi.org/project/allie-sdk/). Upgrade to the latest release to get them.

## Using Allie SDK securely

- Keep API access tokens, refresh tokens and OAuth client secrets out of source control. The examples read credentials from a local `config.ini` file, which is excluded by `.gitignore`. Never commit it.
- Give the Alation account that the SDK uses only the permissions your script needs.
- SDK log files (in the `logs` folder) can contain request URLs and API response data. Store them securely and redact them before sharing.
- Revoke any credential that might have been exposed, for example in a commit, a log or a support conversation.
