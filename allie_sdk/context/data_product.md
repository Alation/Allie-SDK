The intention of this document is to provide LLMs additional context (since method docstrings can't possibly cover everything).

# Data Product Lifecycle

High level only, this does not include every possible option.

Initial data product creation:

1. Create data product.
2. Publish data product to data product marketplace. If the marketplace requires approval for listing/publishing, the 'publish data product' request creates a workflow request to get the approval for publishing the data product and returns a workflow approval id. In a subsequent step you have to approve data product publishing request using this workflow approval id. Only after this, the data product is published (available in the data product marketplace).

If somebody wants to update the data product description etc:

1. Update the data product specification: Here you need to make sure the increase the version number in the data product specification since otherwise the update will be rejected. Once you start updating a data product specification, it is to be considered in a draft version.
2. Call the "Update published data product version" method. If the marketplace requires approval for listing/publishing, the "Update published data product version" request creates a workflow request to get the approval for publishing the data product and returns a workflow approval id. In a subsequent step you have to approve data product publishing request using this workflow approval id. Only after this, the data product is published (available in the data product marketplace). 

Removing the data product from the data product marketplace:

1. Call the "Unpublish data product" method. If the marketplace requires approval for unpublishing, the "Unpublish data product" request creates a workflow request to get the approval for unpublishing the data product and returns a workflow approval id. In a subsequent step you have to approve data product unpublishing request using this workflow approval id. Only after this, the data product will be removed from the marketplace. 


# Agent Listing Lifecycle

Use `get_agents(marketplace_id)` to find visible listings and their `agent_ref` values. The default status filter is `listed`. Pass `AgentListingParams(listing_status="all")` to include other statuses. Alation omits deleted agents and agents the caller cannot view.

1. Call `list_agent` to publish an agent to the marketplace.
2. If the marketplace has an approval workflow for listing/publishing, a workflow request is created and the listing takes effect once it is approved.
3. Call `get_agent(marketplace_id, agent_ref)` to read the listing's status, agent metadata and standards results directly from `AgentListingDetail`. HTTP 404 can mean the agent is missing or the caller lacks `view` access.
4. Call `update_agent_status` on an existing listing to suspend or re-list the agent without another approval. A manual suspension remains until you re-list the agent. For `listed` or `warning`, marketplace standards can change the requested status. Read `job.result.status` for the applied status.
5. Call `remove_agent` to remove the listing and keep the agent. The optional `workflow_id` selects an unlisting workflow. A `MessageResponse` in `job.result` confirms removal. For an `AgentListingWorkflowResponse`, track `job.result.workflow_request_id` and wait for approval before treating the listing as removed.
