# This repository is public

Allie SDK is an open source project. Everything in this repository is public: code, comments, docstrings, tests, examples, sample config files, documentation, the `allie_sdk/context` files, commit messages, branch names, issues and pull request descriptions. Assume that anything you write can be read by anyone and stays in the Git history permanently.

Never include:

- Credentials or secrets of any kind (access tokens, refresh tokens, OAuth client secrets, passwords), even in tests, examples or `config.sample.ini` files. Use obviously fake placeholders.
- Hostnames, URLs or data from real Alation instances (object names, user names, email addresses, query text, log output). Use placeholders such as `https://test.alation.com` or `example.com`, and synthetic test data.
- Names of customers, prospects or partners, or any detail that identifies who requested a change.
- Links to, or content copied from, internal systems such as Jira, Confluence, Slack, internal Git repositories or internal documents. A Jira ticket key on its own (for example `AL-123456`) is fine, because the keys are published in the Alation release notes.
- Unreleased or undocumented Alation features or APIs, roadmap plans, release dates, or business strategy. Only implement and describe endpoints that are documented in the public [Alation API reference](https://developer.alation.com/dev/reference).

You may have access to internal sources, for example a Jira ticket, a Slack thread or other connected tools. Use them only to understand the task. Write code, comments, commits and pull request descriptions in neutral technical terms: describe what the SDK change does, not who asked for it or why the business needs it. If you can't describe a change without internal information, stop and ask the user instead of writing it into the repository.

Human contributors follow the same rules, described in [CONTRIBUTING.md](CONTRIBUTING.md). Security issues are handled privately as described in [SECURITY.md](SECURITY.md). Never open a public issue or pull request that describes an unfixed vulnerability.

# How to navigate the repo

The main code base of Allie-SDK is within the `allie_sdk` folder. Inside this folder you can find:
- The `context` folder includes additional information that LLMs can use when writing code based on Allie-SDK.
- The `core` folder which includes core functionality used across all the methods and also essential functionality around authentication etc.
- The `methods` folder includes dedicated files for each Alation API endpoint and lists all the methods that are available for this API endpoint.
- The `models` folder includes dedicated files for each Alation API endpoint and lists all the data classes required for this API endpoint. The data classes are used with the related method file in the `methods` folder.
- The `alation.py` holds the `Alation` class, which is the main entry point to interacting with the Allie-SDK.

All our tests are in the `tests` folder. The subfolder structure is the same as for the `allie_sdk` folder. For nearly each file in `allie_sdk` you should find a file in the related subfolder under `tests` and that file will be usually prefixed with `test_`.

In the `examples` folder you should find one file/example for each file in `allie_sdk/methods` that shows how to use each of the methods. This is to help developers understand how these methods can be used. The intention here is also to have real world examples that you can run against your Alation server (whereas the tests use a mocker to simulate the requests).

In the `example_errors` folder you should find one file/example for each file in `allie_sdk/methods` that shows how to use each of the methods, but in this case, we make the request call fail on purpose so that you can see what error messages look like.

The `docs` folder has the main documentation. The `docs/pages/reference` subfolder should include a file/documentation for each file in `allie_sdk/methods`.

Record significant design decisions in `ARCHITECTURAL-DECISION-RECORD.md` and breaking changes in `BREAKING-CHANGES.md`. Keep both technical: they are public, too.

# Setup commands

```shell
uv sync
```

# Test commands

```shell
uv run pytest -v tests
```

# Code Style

- Every function and method must have a docstring. The docstring must:
    - explain the purpose of the function / method
    - have a listing of all input arguments and return objects.
    - If possible add a link to the official public documentation. If not provided, ask user for input.
- Use human-readable variable and function names, do not abbreviate names.
- use Python type hints
- use double quotes instead of single quotes where possible
- use f-strings not old-fashioned string variable substitutions
- The result of a POST, PUT or PATCH method should be of type `JobDetails` (or inherit from it). Any content from the response should be mapped to `JobDetails.result`.
- For GET methods reuse central pagination methods (as defined in `request_handler.py` or `async_handler.py`). If a central pagination method does not exist, suggest adding one.
- When creating the examples:
  - For each example file add switches in a dedicated section in `examples/config.sample.ini` and mirror them in `examples/config.ini`. Keep credentials in the Git-ignored `examples/config.ini`. See `example_data_product.py` for example setup.
  - Make sure that the properties/switches in the dedicated examples section in `examples/config.ini` follow the execution order in respective example Python file. If there are any properties that are not used any more, flag this.
  - If possible, create the examples in such a way that they go through the whole life cycle: So you utilise first the post method, then get, then put and finally delete.
  - Make sure `examples/config.ini` and `examples/config.sample.ini` are in sync. `examples/config.sample.ini` should not include any sensitive passwords or tokens.

# Code Standards

- always add logging, but never log credentials or authentication headers
- no failing silently (always throw errors)
- robust error handling
- use the most up-to-date packages and technologies

# Commits and pull requests

- Branch names and commit titles start with the GitHub issue number where there is one, for example `184 add support for data product notifications`.
- Pull request descriptions follow the structure of `.github/pull_request_template.md`. It isn't applied automatically when you pass `--body` or `--body-file` to `gh pr create`, so read it and fill in its sections and checklist yourself. Link the GitHub issue (for example `Closes #184`) and summarize the change in public, technical terms.
- Before you open a pull request, check the diff, commit messages and description against the rules in [This repository is public](#this-repository-is-public).
