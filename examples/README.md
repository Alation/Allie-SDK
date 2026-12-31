# Initial Setup

Copy `config.sample.ini` to `config.ini` and enter credentials in `config.ini`.
Git ignores `config.ini`.

Adjust the config settings in each example file. Each file will list any prerequisites that are required for running the code - these are listed at the beginning of the file.

## Data Products example

`example_data_product.py` demonstrates product and marketplace CRUD, version
management, UI page templates, publishing, workflow approvals, search, standards checks, reviews,
bookmarks, and permissions.

Copy the `[data_product]` and `[data_product_examples]` sections from
`config.sample.ini` into your `config.ini`, alongside your existing `[api]`
credentials. All inputs and switches for this example are configured there.
`DATA_PRODUCT_DEFINITION`, `MARKETPLACE_DEFINITION`, and `CHECK_STANDARDS` contain JSON;
keep continuation lines indented. Product/version/marketplace IDs come from the
shared ID settings and do not need to be repeated in the JSON definitions.
The definitions are converted into typed SDK models, including nested schema
fields, samples, access instructions, and metrics.

Review the switches, including cleanup, before running `python example_data_product.py`
from the `examples` directory. Enable the create, get, and update
switches together for a lifecycle demonstration, or supply existing object IDs
when running selected examples. Enable `PARTIAL_UPDATE_DATA_PRODUCT` and set
`DATA_PRODUCT_PARTIAL_UPDATE_JSON` to a JSON object with the fields you want to send
to the latest version. Set `VERSION_STATUS=ready` and enable
`UPDATE_DATA_PRODUCT_VERSION_STATUS` before publishing a draft version.
For permission examples, set `PERMISSION_SUBJECT_ID` to an existing test user or
group other than your own account.

To publish a test agent, set `MARKETPLACE_ID` and `AGENT_REF` (the agent UUID)
and enable only `LIST_AGENT`. You need `list_to_marketplace` permission on the
agent. Leave `AGENT_LISTING_COMMENT` and `AGENT_LISTING_WORKFLOW_ID` blank to use
the marketplace defaults. The example logs the listing status or the approval
request ID. It leaves the listing or request in place.

To find agents in a marketplace, set `MARKETPLACE_ID` and enable only
`FETCH_AGENTS`. The example logs each visible agent's name, UUID, status
and last update. The sample `AGENT_LISTING_PARAMS` includes all statuses.
Use `{"listing_status": "warning", "limit": 10}` for one page of up to ten
warnings, or `{}` for all pages of listed agents.

To read an existing listing, set `MARKETPLACE_ID` and `AGENT_REF` and enable
only `FETCH_AGENT`. The example logs the status, update time, available agent
metadata and standards results. Alation returns HTTP 404 if the agent no
longer exists or you lack `view` access.

To update an existing test listing, set `MARKETPLACE_ID`, `AGENT_REF` and
`AGENT_LISTING_STATUS` and enable only `UPDATE_AGENT_STATUS`. Use `suspended`
for a manual suspension. Use `listed` or `warning` to re-list the agent.
The change takes effect immediately. Check the log for the status Alation
applied after evaluating marketplace standards. If you also enable `LIST_AGENT`
and the listing requires approval, run the update alone after approval.

To remove a test listing, set `MARKETPLACE_ID` and `AGENT_REF` and enable only
`REMOVE_AGENT`. Leave `AGENT_UNLISTING_WORKFLOW_ID` blank to use the marketplace
defaults or supply the UUID of an unlisting workflow. The example logs a
confirmation or an approval request ID. The listing remains in place while
approval is pending. The agent itself is preserved.

You can enable `LIST_AGENT`, `FETCH_AGENTS`, `FETCH_AGENT`, `UPDATE_AGENT_STATUS` and `REMOVE_AGENT`
for a full run. If listing requires approval, run the remaining steps after
approval. The script blocks marketplace deletion while an agent listing or
removal request from this run is pending.

To inspect an existing marketplace, set `MARKETPLACE_ID` and enable only
`LIST_AVAILABLE_MARKETPLACE_FILTERS`. This requires permission to update
`marketplace.filters` and shows both enabled and disabled filters. Use
`LIST_MARKETPLACE_FILTER_OPTIONS` to see the enabled groups in display order.

To create a UI page template, choose a tenant-wide unique `UI_PAGE_TEMPLATE_EXTERNAL_ID`,
set `UI_PAGE_TEMPLATE_NAME` and enable `CREATE_UI_PAGE_TEMPLATE`. The example reads
`sample_ui_page_template.yaml` by default. Set `UI_PAGE_TEMPLATE_SPEC_PATH` to use
your own layout. Enable `LIST_UI_PAGE_TEMPLATES` to list templates after creation.
By default, the example leaves the new template in place.

To retrieve one template, set `UI_PAGE_TEMPLATE_EXTERNAL_ID` to its external ID
and enable `FETCH_UI_PAGE_TEMPLATE`. You can also enable creation and retrieval
in the same run. The example logs the template details and component count for
each panel.

To update the same template, enable `UPDATE_UI_PAGE_TEMPLATE` and set
`UI_PAGE_TEMPLATE_UPDATE_NAME` to the new display name. To replace the entire
layout, set `UI_PAGE_TEMPLATE_UPDATE_SPEC_PATH` to a YAML file relative to
`config.ini`. Leave either setting blank to keep its current value. The update
runs after creation, listing and retrieval when those switches are enabled.

To delete a disposable template during cleanup, check `UI_PAGE_TEMPLATE_EXTERNAL_ID`
and enable `DELETE_UI_PAGE_TEMPLATE`. If a marketplace uses it as the default
data product template, choose a different default first to avoid HTTP 422.

All reads and updates precede cleanup. When enabled, cleanup removes notifications
and bookmarks, unpublishes the product, removes the agent listing, then deletes
the marketplace custom field, UI page template, permission, product version,
product and marketplace in that order. Enable cleanup only for disposable objects.
The script never enables a prerequisite or cleanup switch automatically.
