# Contributing to Allie SDK

Thank you for your interest in improving Allie SDK! This guide explains how the project is run and how to get a change merged.

## How this project is maintained

Allie SDK is an open source project under the [Apache 2.0 License](LICENSE). A team at Alation maintains it, and members of the Alation community contribute to it. The maintainers review all changes, decide what is included in each release, and publish releases to [PyPI](https://pypi.org/project/allie-sdk/).

Allie SDK is a client for the public [Alation REST APIs](https://developer.alation.com/dev). It only supports endpoints that are documented there.

## Ways to contribute

- **Report a bug.** Open a [GitHub issue](https://github.com/Alation/Allie-SDK/issues) with the Allie SDK version, your Python version, the method you called, the error or log output, and the steps to reproduce it. Remove credentials, hostnames and data from your Alation instance first (see [Keep your contribution safe to publish](#keep-your-contribution-safe-to-publish)).
- **Request support for an endpoint or feature.** Open an issue that links to the relevant page of the [Alation API reference](https://developer.alation.com/dev/reference).
- **Improve the documentation.** The documentation source is in [`docs`](docs) and is published at <https://alation.github.io/Allie-SDK/>. Small fixes can be made directly with the **Edit this page** link.
- **Submit code.** See [Submitting a pull request](#submitting-a-pull-request).

> **Security issues:** don't report vulnerabilities in public issues. Follow [SECURITY.md](SECURITY.md) instead.

Allie SDK is community supported: please don't open an Alation support case for problems with the SDK.

## Before you start coding

For anything bigger than a small bug fix, please **open an issue first** (or comment on an existing one) and describe what you plan to do. This lets the maintainers confirm the change fits the project before you invest time in it, and avoids two people working on the same thing.

## Development setup

1. Install Python 3.13 or later and [uv](https://github.com/astral-sh/uv).
2. Fork the repository and clone your fork.
3. In the project root, install the package and the development dependencies:

   ```shell
   uv sync
   ```

4. Run the test suite:

   ```shell
   uv run pytest -v tests
   ```

## Making a change

### Where things go

Each Alation API endpoint is covered by a set of related files. When you add or change a method, update every file in the set:

| What | Where |
| --- | --- |
| Method implementation | `allie_sdk/methods/<endpoint>.py` |
| Data classes (models) | `allie_sdk/models/<endpoint>_model.py` |
| Unit tests (mocked requests) | `tests/methods/test_<endpoint>.py`, `tests/models/test_<endpoint>_model.py` |
| Working example | `examples/example_<endpoint>.py`, with switches in `examples/config.sample.ini` |
| Error example | `example_errors/<endpoint>/` |
| Reference documentation | `docs/pages/reference/` (for example `BISource.md`) |

New method clients also need to be registered in `allie_sdk/alation.py`. [`AGENTS.md`](AGENTS.md) describes the repository layout in more detail.

### Code standards

- Every function and method has a docstring that explains its purpose, lists its arguments and return value, and links to the official API documentation where available.
- Use type hints, descriptive (non-abbreviated) names, double quotes and f-strings.
- Add logging and handle errors explicitly. Don't fail silently.
- POST, PUT and PATCH methods return `JobDetails` (or a subclass), with response content mapped to `JobDetails.result`. See the [Contribute](docs/pages/Contribute.md) documentation page for how methods should be structured.
- Tests use `pytest` (not `unittest`) and the `requests_mock` pytest fixture (no imports or decorators needed). Group tests in test classes.
- Check the files you changed with `uv run ruff check <files>` and `uvx pyrefly check <files>`.

### Breaking changes

Avoid breaking changes to public methods and models where possible. If one is unavoidable, explain it in the pull request and add an entry to [`BREAKING-CHANGES.md`](BREAKING-CHANGES.md). Record significant design decisions in [`ARCHITECTURAL-DECISION-RECORD.md`](ARCHITECTURAL-DECISION-RECORD.md).

## Submitting a pull request

1. Create a branch in your fork. If there is an issue, start the branch name with its number, for example `184-add-data-product-notifications`.
2. Make your change, including tests, the example and the documentation.
3. Make sure `uv run pytest tests` passes.
4. Open a pull request against `main`. Describe what changed and why, and link the issue (for example, `Closes #184`).
5. A maintainer will review your pull request. The unit test workflow must pass and at least one maintainer must approve before it is merged. Pull requests are merged with squash or rebase.

Maintainers might ask for changes, or decline contributions that don't fit the direction of the project. When that happens we will explain why.

## Keep your contribution safe to publish

Everything in this repository, including issues, pull requests, commit messages and code comments, is public and is kept in the Git history permanently. Before you post, make sure you are not including:

- Credentials: API access tokens, refresh tokens, OAuth client secrets or passwords. Never commit your `config.ini`. Only the `config.sample.ini` files belong in the repository.
- Hostnames or URLs of your Alation instance.
- Data from your Alation instance, such as object names, user names, email addresses or query text. Use made-up values such as `example.com` in tests, examples and bug reports.
- Unredacted logs. SDK log files can contain request URLs and API response data, so review and redact them before you share them.

If you have published a credential by mistake, revoke it in Alation immediately: deleting the comment or commit isn't enough.

## Licensing of contributions

Allie SDK is licensed under the [Apache License 2.0](LICENSE). As described in section 5 of the license, any contribution you intentionally submit for inclusion in the project is licensed under the same terms. Only submit code that you have the right to contribute.
