The intention of this document is to provide LLMs additional context (since method docstrings can't possibly cover everything).

# Data Product Lifecycle

High level only, this does not include every possible option.

Initial data product creation:

1. Create data product.
2. Publish data product to data product marketplace: This does not publish the data product straight away, but instead triggers a workflow approval request (So somebody has to approa
ve the data product first before it gets published). (This call returns a workflow approval id)
3. Approve data product publishing request: After this, the data product is published (available in the data product marketplace).

If somebody wants to update the data product description etc:

1. Update the data product specification: Here you need to make sure the increase the version number in the data product specification since otherwise the update will be rejected. Once you start updating a data product specification, it is to be considered in a draft version.
2. Call the "Update published data product version" method. This does not publish the new version of the data product straight away, but instead triggers a workflow approval request (So somebody has to approave the data product first before it gets published). (This call returns a workflow approval id)
3. Approve data product publishing request: After this, the data product is published (available in the data product marketplace).

Removing the data product from the data product marketplace:

1. Unpublish data product. This does not remove the data product from the marketplace straight away but instead triggers an approval workflow. (This call returns a workflow approval id)
2. Approve data product publishing request: After this, the data product is published (available in the data product marketplace).