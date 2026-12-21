# How to navigate the repo

The main code base of Allie-SDK is within the `allie_sdk` folder. Inside this folder you can find:
- The `context` folder includes additional information that LLMs can use when writing code based on Allie-SDK.
- The `core` folder which includes core functionality used across all the methods and also essential functionality around authentication etc. 
- The `methods` folder includes dedicated files for each Alation Alation API endpoint and lists all the methods that are available for this API endpoint.
- The `models` folder includes dedicated files for each Alation Alation API endpoint and lists all the data classes required for this API endpoint. The data classes are used with the related method file in the `methods` folder.
- The `alation.py` holds the `Alation` class, which is the main entry point to interacting with the Allie-SDK.

All our tests are in the `tests` folder. The subfolder structure is the same as for the `allie_sdk` folder. For nearly each file in `allie_sdk` you should find a file in the related subfolder under `tests` and that file will be usually prefixed with `test_`.

In the `examples` folder you should find one file/example for each file in `allie_sdk/methods` that shows how to use each of the methods. This is the help developers understand how these methods can be used. The intention here is also to have real world examples that you can run against your Alation server (whereas the tests use a mocker to similate the requests).

In the `example_errors` folder you should find one file/example for each file in `allie_sdk/methods` that shows how to use each of the methods, but in this case, we make the request call fail on purpose so that you can see what error messages look like.

The `docs` folder has the main documentation. The `docs/pages/reference` subfolder should include a file/documentation for each file in `allie_sdk/methods`. 

# Setup commands

```shell
uv sync
```

# Code Style

- Every function and method must have a docstring. The docstring must:
    - explain the purpose of the function / method
    - have a listing of all input arguments and return objects. 
    - If possible add link to the official documentation. If not provided, ask user for input.
- Use human-readable variable and function names, do not abbreviate names.
- use Python type hints
- use double quotes instead of single quotes were possible
- use f-strings not old-fashioned string variable substitutions
- The result of a POST, PUT or PATCH method should be of type `JobDetails` (or inherit from it). Any content from the response should be mapped to `JobDetails.result`.
- For GET methods reuse central pagination methods (as defined in `request_handler.py` or `async_handler.py`). If a central pagination method does not exist, suggest adding one.
- When creating the examples:
  - For each example file add switches in a dedicated section in `examples/config.sample.ini` and mirror them in `examples/config.ini`. Keep credentials in the Git-ignored `examples/config.ini`. See `example_data_product.py` for example setup.
  - Make sure that the properties/switches in the dedicated examples section in `examples/config.ini` follow the execution order in respective example Python file. If there are any properties that are not used any more, flag this.
  - If possible, create the examples in such a way that they go through the whole life cycle: So you utilise first the post method, then get, then put and finally delete.
  - Make sure `examples/config.ini` and `examples/config.sample.ini` are in sync. `examples/config.sample.ini` should not include any sensitive passwords or tokens.

# Code Standards

- always add logging
- no failing silently (always throw errors)
- robust error handling
- use the most up-to-date packages and technologies
