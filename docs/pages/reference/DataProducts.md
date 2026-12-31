---
title: Data Products
parent: SDK Reference
---

# Data Products
{:.no_toc}

* TOC
{:toc}

Access the Data Products API through `alation.data_product`. The examples
assume an authenticated `alation` client and use `import allie_sdk as allie`.
The SDK uses the `/dps/integration/data-products/v1/` API namespace.

- Data product CRUD
- Data product source creation
- JSON Schemas for products, marketplaces, and UI page templates
- Example YAML definitions for products and marketplaces
- Adding, listing, and removing bookmarks
- Manual notification creation, notification listing and deletion, and notification settings
- Active-draft candidates for a data product
- Feeds linked to a data product
- Data product version management
- Data product sync configuration
- On-demand drift checks for data product versions
- Marketplace CRUD, product statistics, approval workflows, custom fields, and domains
- Listing an agent in a marketplace, with or without approval
- Fetching all visible agent listings or a single listing with metadata and standards results
- Suspending or re-listing an agent in a marketplace
- Removing an agent listing, with or without approval
- Available marketplace filters for admins and enabled filter options for visitors
- Creating, listing, fetching, updating, and deleting UI page templates for data products and marketplaces
- Publishing
- Pending reviews for owned products
- Approval workflow request listing and approval
- Standards checks
- Marketplace search
- Permission management

## Models

### Spec Models

Use `DataProductSpec` when creating or updating a data product. The SDK converts
dictionaries to the same model and validates both forms before sending JSON.
It sends YAML strings unchanged for Alation to validate.

| Model | Purpose |
|------|------|
| `DataProductSpec` | Wrapper for the top-level `product` block. |
| `DataProductSpecDefinition` | Main product definition including `productId`, `version`, contact information, delivery systems, record sets, and metadata. |
| `DataProductDescription` | Localized product text such as `name`, `description`, and `shortDescription`. |
| `DataProductDeliverySystem` | Delivery system entry keyed inside `deliverySystems`. |
| `DataProductAccessRequestInstruction` | Manual or external access request instructions for a delivery system. |
| `DataProductRecordSet` | Record-set definition keyed inside `recordSets`. |
| `DataProductRecordSetField` | Schema field definition for a record set. |
| `DataProductRecordSetSample` | Mock sample data block for a record set. |
| `DataProductDataAccess` | Access details for a record set. |
| `DataProductQualifiedName` | Qualified database/schema/table/column information for SQL access. |
| `DataProductRelationship` | Relationship definition between record sets. |
| `DataProductMetadata` | Optional metadata block. |
| `DataProductMetric` | Metric definition inside `metadata.metrics`. |

### Marketplace Spec Models

Use `DataMarketplaceSpec` when creating or updating a marketplace.

| Model | Purpose |
|------|------|
| `DataMarketplaceSpec` | Wrapper for the top-level `marketplace` block. |
| `DataMarketplaceDefinition` | Main marketplace definition including `marketplaceId`, contact info, standards, and branding. |
| `DataMarketplaceLanguage` | Localized marketplace text such as `name`, `description`, and `heroImage`. |
| `DataProductStandard` | Badge or minimum-standard definition used in marketplace specs. |
| `DataProductStandardDisplayName` | Localized display label for a standard or badge. |

### Response Models

| Model | Purpose |
|------|------|
| `DataProduct` | Product returned by `get_data_products`, `get_data_product`, and `get_data_product_version`. Also returned in `JobDetails.result` after a version status update. |
| `DataProductSyncConfigResponse` | Current sync and export settings returned in `JobDetails.result` after a sync configuration update. |
| `DataProductActiveDraftsResponse` | Marketplace scope, resolved version ID, and ordered list of active-draft candidates. |
| `BookmarkedDataProduct` | A product version with the current user's bookmark details, tenant-wide bookmark count, and optional pending review count. |
| `BookmarkedDataProductsResponse` | Raw API page containing bookmarked product versions and pagination metadata. |
| `DataProductNotificationsResponse` | Raw API page model for callers parsing a response directly. |
| `DataProductNotification` | Notification entry returned in list results and in `JobDetails.result` after creation. It includes content, visibility, read state, email delivery fields, and timestamps. |
| `DataProductNotificationSettings` | Complete notification and email settings returned by the get method and in `JobDetails.result` after an update. |
| `DataProductRelatedFeedsResponse` | Raw API page model for callers parsing a response directly. |
| `DataProductRelatedFeed` | Feed metadata, visibility, schedule, creator, pages, latest chart, linked objects, and caller permissions. |
| `DataProductFeedScheduleOwner` | User whose data-source credentials are used by a feed's schedule, with the schedule's start time. |
| `DataProductFeedComponentCounts` | Counts of charts, individual metric cards, insights, and tables across a feed. |
| `DataProductFeedPageSummary` | Feed tab label, position, latest run status, and component counts. |
| `DataProductFeedRunChart` | Latest run metadata and the main component's rendering payload. |
| `DataProductFeedLinkedObject` | Linked object's type, external ID, display name, and optional metadata. |
| `DataProductSourceInfo` | Catalog object or semantic source linked to a product version. |
| `DataProductSourceResponse` | Created source with its UUID, product UUID, catalog details, and timestamps. Stored in `JobDetails.result`. |
| `DataProductWithMarketplaceInfo` | Data product response with `marketplace_context` and an optional marketplace page-visit `count`. |
| `DataProductMarketplaceContext` | Marketplace badges on a published product or search result. |
| `AgentListingApplyResponse` | Message, agent UUID and status for a listing that took effect immediately. |
| `AgentListingWorkflowResponse` | Message and workflow request UUID for a listing or removal awaiting approval. |
| `MessageResponse` | Confirmation message for an immediate agent listing removal. |
| `AgentListingDetail` | One listing from `get_agents`, `get_agent` or `JobDetails.result` after a status update. Includes the effective status, timestamps, agent metadata and standards results. |
| `AgentSummary` | Listed agent's identity, description, prompt, tags, owner IDs and timestamps. |
| `StandardEvaluationResult` | One standard's check, explanation, key, type, raw status and `passed` decision. |
| `StandardEvaluationStatus` | Raw check outcome of `pass`, `fail`, `not_applicable` or `error`. |
| `AvailableMarketplaceFilters` | Effective filter mode and all filters an admin can enable, including disabled ones. |
| `AvailableMarketplaceFilter` | A filter's type, name, field ID, source, options, enabled state and display position. |
| `MarketplaceFilterOptions` | Ordered enabled filter groups and the deprecated `badges` and `owners` lists. |
| `MarketplaceFilterGroup` | Domain, owner, badge, product name, or pick-list custom field group. |
| `BadgeFilterOption` | Badge ID, name, optional icon, and matching product count. |
| `OwnerFilterOption` | Owner or contact name, matching user and group IDs, and product count. |
| `ProductNameFilterOption` | Filter ID, display name, and number of listed products sharing the name. |
| `CustomFieldFilterOption` | Case-sensitive pick-list value and matching product count. |
| `DataProductSearchResponse` | Marketplace search response containing `results` and `search_id`. |
| `DataProductSearchResultItem` | Search match containing a `DataProductWithMarketplaceInfo` in `product` and a `suggestion`. |
| `DataProductReviewsResponse` | Raw API page model for callers parsing a response directly. |
| `DataProductReviews` | A product's pending review items and counts. |
| `DataProductPeerReviewItem` | Pending peer revision with its target UUID and source version. |
| `DataProductContractReviewItem` | Open contract issue count for a product version. |
| `DataProductDriftCheckResponse` | Boolean `peer_created` outcome stored in `JobDetails.result` by `trigger_drift_check`. |
| `DataProductPublicationResponse` | API `message` and `workflow_request_id` stored in `JobDetails.result` by publish, update-published, and unpublish methods. |
| `DataProductWorkflowRequest` | Approval request with status, approval counts, action payload, timestamps, and nested target/initiator details. Returned by listing and stored in `JobDetails.result` by approval. |
| `DataProductWorkflowProductInfo` | External product ID, version, name, contact details, and chat flag on a workflow request. |
| `DataProductWorkflowUserInfo` | Hydrated user identity used for workflow initiators, feed creators, and schedule owners (API `CreatorRef`). |
| `DataProductWorkflowAgentSummary` | Agent identity, prompt, tags, owner, and timestamps for agent targets. |
| `DataProductWorkflowFeedSummary` | Feed identity, page count, creator details, and timestamps for feed targets. |
| `DataMarketplace` | Marketplace returned by list and get endpoints. |
| `MarketplaceAdminStats` | Marketplace statistics with a `product_counts` object. |
| `MarketplaceProductCounts` | Total products, counts by listing status and privacy mode, and the number with missing or deactivated owners when available. |
| `ApprovalWorkflow` | Configured actions, marketplace scope, activity and default settings, and review steps. |
| `ApprovalWorkflowStep` | Review order, step name, required approval count, and assigned approvers. |
| `ApprovalWorkflowStepApprover` | User, group, or role assigned to a review step. |
| `MarketplaceCustomField` | Field definition returned by listing and stored in `JobDetails.result` after creation or update. Includes its UUID, name, type, related Alation field ID, and aggregation rule. |
| `MarketplaceAggregationRule` | Aggregation type and optional parameters for a marketplace custom field. |
| `DomainProductCount` | A marketplace domain or alias group, its ancestor titles, and its visible product count. |
| `MarketplaceDomainsResponse` | One API page of domain counts with `count`, `next`, `previous`, and typed `results`. |
| `UIPageTemplate` | Page layout returned by template lookups and listings. Creation and updates return the same model in `JobDetails.result`. Includes the UUID, external ID, display name, page type, YAML, parsed JSON, and timestamps. |
| `JobDetails` | Operation `status`, optional message in `msg`, and method-specific response in `result`. |
| `DataProductMarketplaceAssociation` | Marketplace and listing state attached to a product or version summary. |
| `DataProductMarketplaceAssociationMarketplace` | Marketplace name and external ID for an association. |
| `DataProductMarketplaceAssociationState` | Association status and creation and update timestamps. |
| `DataProductVersion` | Updated version returned in `JobDetails.result` by `partial_update_data_product`. Includes display settings and release notes. |
| `DataProductVersionSummary` | A version in `DataProduct.versions_details` when `group_by_product=True` or in `DataProductActiveDraftsResponse.candidates`. |

### Helper Models

| Model | Purpose |
|------|------|
| `DataProductParams` | Optional query parameters for `get_data_products`. |
| `DataProductSourceCreate` | Source name, provider, type, and optional catalog details for `create_data_product_source`. |
| `BookmarkedDataProductParams` | Optional marketplace context, pagination, and pending review flag for `get_bookmarked_data_products`. |
| `DataProductNotificationCreate` | Request body for `create_data_product_notification`. |
| `DataProductNotificationParams` | Optional visibility, entry type, status, read state, and pagination for `get_data_product_notifications`. |
| `DataProductNotificationSettingsUpdate` | Optional boolean settings for `update_data_product_notification_settings`. |
| `DataProductRelatedFeedsParams` | Optional page bounds for `get_related_feeds`. |
| `DataProductReviewsParams` | Optional product pagination, per-product item limit, and contract alert filter for `get_data_product_reviews`. |
| `DataMarketplaceParams` | Optional query parameters for `get_data_marketplaces` and `get_data_marketplace`. |
| `MarketplaceCustomFieldCreate` | Request body for `create_marketplace_custom_field`. |
| `MarketplaceCustomFieldUpdate` | Changes to send to `update_marketplace_custom_field`. |
| `MarketplaceAggregationRuleCreate` | Aggregation type and optional parameters for creating or updating a field. |
| `MarketplaceDomainParams` | Domain selection, listing status, sort order, and page bounds for `get_marketplace_domains`. |
| `UIPageTemplateCreate` | External ID, name and YAML specification for `create_ui_page_template`. |
| `UIPageTemplateParams` | Optional page type filter for `get_ui_page_templates`. |
| `UIPageTemplateUpdate` | New display name, replacement YAML specification or both for `update_ui_page_template`. |
| `UIPageTemplateType` | Type hint for the two valid page types, `"data_product"` and `"marketplace"`. |
| `ListingActionBody` | Optional approval comment and workflow UUID for `list_agent`. |
| `AgentListingParams` | Sort order, listing status and page bounds for `get_agents`. |
| `AgentListingStatusUpdate` | Required request body for `update_agent_status`. |
| `WritableAgentListingStatus` | Status you can request for an agent listing, one of `listed`, `warning` or `suspended`. |
| `MarketplaceListingStatus` | Listing status returned by Alation, one of `listed`, `warning`, `suspended` or `overridden`. |
| `PublishedDataProductParams` | Pagination, badge, owner, pick-list custom field, and visit count options for `get_published_data_products`. |
| `DataProductPublishParams` | Optional `version` query parameter for publish/update-published calls. |
| `PublishInfo` | Standalone helper for serializing a product ID and optional version ID. The publication methods take `product_id` directly. |
| `DataProductWorkflowRequestParams` | Optional product, marketplace, target, status, creator, and pagination filters for `get_workflow_requests`. |
| `DataProductWorkflowActionRequest` | Optional approval body with a nullable `comment` string. |
| `DataProductSyncConfigUpdate` | Request body for updating automatic sync and export settings. |
| `DataProductVersionStatusUpdate` | Request body for `update_data_product_version_status`. |
| `DataProductVersionPartialUpdate` | Settings for `partial_update_data_product`. Supply at least one field. |
| `DataProductVersionStatus` | Numeric lifecycle status enum used by `DataProductVersionPartialUpdate`. |
| `DataProductCheck` | Request body for `check_data_product_against_standards`. |
| `DataProductCheckStandard` | Standard entry used inside `DataProductCheck`. |
| `DataProductCheckResultItem` | Result row returned by `check_data_product_against_standards`. |
| `DataProductSearchQuery` | Natural-language marketplace search request. |
| `DataProductPermission` | Permission request and response model. |
| `DataProductPermissionParams` | Optional filters for `get_permissions`. |

## Methods

### Specification Schemas

```python
get_spec(item_type: Literal["product", "marketplace", "template"]) -> str
```

Retrieve the JSON Schema for a data product (`product`), a marketplace
(`marketplace`), or a UI page template (`template`). The SDK calls
`GET /dps/integration/data-products/v1/specs/{item_type}/` and returns YAML text.
It preserves YAML text and converts JSON schema objects and booleans to YAML.
Pass the result to `yaml.safe_load()` to work with the schema in Python.
An unsupported item type or an invalid response raises `ValueError`. Failed
HTTP requests raise `requests.HTTPError`.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/specifications/get_spec.md)

```python
schema_yaml = alation.data_product.get_spec(item_type="product")
print(schema_yaml)
```

```python
download_spec(item_type: Literal["product", "marketplace", "template"]) -> bytes
```

Download the schema file using `GET /dps/integration/data-products/v1/specs/{item_type}/download/`.
Alation names the YAML attachment `{item_type}.yaml`. The SDK returns its bytes
unchanged so you can save them to a path of your choice. An unsupported item
type or an empty attachment raises `ValueError`.
[Official Alation download endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/specifications/download_spec.md)

```python
from pathlib import Path

schema_bytes = alation.data_product.download_spec(item_type="product")
Path("product.yaml").write_bytes(schema_bytes)
```

### Example YAML Documents

```python
get_example(item_type: Literal["product", "marketplace"]) -> str
```

Retrieve a complete example definition using
`GET /dps/integration/data-products/v1/tools/examples/{item_type}/`.
Alation names the attachment `{item_type}_example.yaml`. The SDK returns the
definition as YAML text, preserving comments and formatting in YAML responses
and converting JSON objects to YAML. An unsupported item type or a response
without a non-empty definition mapping raises `ValueError`.
[Official Alation example endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/specifications/get_example.md)

```python
example_yaml = alation.data_product.get_example(item_type="marketplace")
print(example_yaml)
```

### Data Products

```python
get_data_products(query_params: DataProductParams | None = None) -> list[DataProduct]
create_data_product(data_product_spec: DataProductSpec | dict[str, Any] | str) -> JobDetails | None
update_data_product(data_product_spec: DataProductSpec | dict[str, Any] | str) -> JobDetails | None
partial_update_data_product(product_id: str, update: DataProductVersionPartialUpdate) -> JobDetails
get_data_product(data_product_id: str) -> DataProduct
delete_data_product(product_id: str) -> JobDetails
```

#### Create or replace a product

Pass the complete specification to `create_data_product` or `update_data_product`.
For an update, keep the product ID and increase the version in the specification.
Both methods return `None` for an empty response. Otherwise, creation stores
the API response in `JobDetails.result`, while an update stores the API's
`message` in `JobDetails.msg` and leaves `result` as `None`.

#### List and retrieve products

`get_data_products` returns a list of products. Pass
`DataProductParams(group_by_product=True)` to request version summaries
in each product's `versions_details` list.

`get_data_product` returns a `DataProduct` with three specification fields.
The same fields are available on other product responses, including bookmarked
and published products.

| Field | Value |
|-------|-------|
| `spec` | A typed `DataProductSpec`. The SDK uses a supplied `spec` or `spec_json` mapping and falls back to parsing `spec_yaml`. If no specification is available, this field is `None`. |
| `spec_yaml` | The YAML value supplied by Alation, including its original comments, whitespace, and formatting. |
| `spec_json` | The original JSON dictionary supplied by Alation, including custom `x-` properties and other extension fields. |

```python
data_product = alation.data_product.get_data_product(
    data_product_id="finance:last_quarter_sales",
)
if data_product.spec and data_product.spec.product:
    print(data_product.spec.product.productId)
print(data_product.spec_yaml)
print(data_product.spec_json)
```

#### Partially update the latest version

Pass the external product ID and at least one field to update. Calling
`partial_update_data_product` with an empty `DataProductVersionPartialUpdate()`
raises `InvalidPostBody` before the SDK sends a request. The SDK omits unspecified
fields, preserves `False` and empty release notes, and sends explicit `None`
values as JSON `null`.

| Fields | Scope |
|------|------|
| `status`, `release_notes`, `related_assets_enabled` | The latest version, which can differ from the version listed in a marketplace. |
| `chat_enabled`, `delivery_systems_enabled` | Every version, including the listed version. `delivery_systems_enabled` controls the visibility of the Get Data button. |

For `status`, pass a `DataProductVersionStatus` member or its integer value.
The supported values are `DRAFT` (0), `READY` (1), `ARCHIVED` (2), and
`CANCELLED` (3). The SDK returns the updated `DataProductVersion` in `JobDetails.result`.

```python
from allie_sdk import DataProductVersionPartialUpdate

job = alation.data_product.partial_update_data_product(
    product_id="finance:last_quarter_sales",
    update=DataProductVersionPartialUpdate(
        related_assets_enabled=False,
        release_notes="Updated sample queries.",
    ),
)
print(job.result.version_id, job.result.release_notes)
```

[Alation API reference](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/partial_update_data_product.md)

### Add a Source to a Data Product

```python
create_data_product_source(product_id: str, source: DataProductSourceCreate) -> JobDetails
```

Use the product's external ID, such as `finance:last_quarter_sales`.
The SDK sends `POST /dps/integration/data-products/v1/data-product/{external_product_id}/sources`
to record the origin of an existing product. [Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_source.md)

| Source field | Description |
|--------------|-------------|
| `source_name` | Required source object name, up to 500 characters. |
| `source_provider` | Required provider, up to 100 characters. For example, `snowflake`. |
| `source_type` | Required source object type, up to 100 characters. For example, `semantic_view`. |
| `catalog_object_id` | Optional integer ID of the Alation catalog object. |
| `catalog_object_type` | Optional Alation object type, up to 100 characters. For example, `semantic_model`. |
| `ds_id` | Optional integer ID of the Alation data source containing the object. |

The successful job's `result` contains a `DataProductSourceResponse`. Its `id`
is the new source's UUID, and `data_product_id` is the internal product UUID.
The `ts_created` and `ts_updated` timestamps are returned as `datetime` objects.

```python
from allie_sdk import DataProductSourceCreate

job = alation.data_product.create_data_product_source(
    product_id="finance:last_quarter_sales",
    source=DataProductSourceCreate(
        source_name="SV_SALES_ANALYSIS",
        source_provider="snowflake",
        source_type="semantic_view",
    ),
)
print(job.result.id)
```

### Update Data Product Sync Configuration

```python
update_data_product_sync_config(
    product_id: str,
    sync_config: DataProductSyncConfigUpdate,
) -> JobDetails
```

The product needs a semantic model source. Pass its external ID to update its settings using
`PATCH /dps/integration/data-products/v1/data-product/{external_product_id}/sync-config`.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_sync_config.md)

| Setting | Meaning |
|---------|---------|
| `auto_sync_on_mde` | Sync from the source system when metadata extraction (MDE) runs. |
| `auto_export_on_publish` | Export to the target system when a listing is approved. |

Pass `True` to enable a setting or `False` to disable it. Leave a setting out
to omit it from the PATCH body. An explicit `None` sends JSON `null`.

The returned `JobDetails.result` is a `DataProductSyncConfigResponse` with
the current boolean values for both settings. A malformed success response
raises `ValueError`. API errors raise `requests.HTTPError`.

```python
from allie_sdk import DataProductSyncConfigUpdate

job = alation.data_product.update_data_product_sync_config(
    product_id="finance:last_quarter_sales",
    sync_config=DataProductSyncConfigUpdate(auto_sync_on_mde=False),
)
print(job.result)
```

### Bookmarked Data Products

#### Add a Bookmark

```python
bookmark_data_product(product_id: str) -> JobDetails
```

Bookmark a data product for the authenticated user by passing its external
product ID. The SDK sends a bodyless
`POST /dps/integration/data-products/v1/data-product/{external_product_id}/bookmark/`.
The operation is idempotent, so repeating it leaves the product bookmarked.
The API confirmation is available in `JobDetails.result["message"]`.
An invalid identifier raises `InvalidPostBody`, a malformed success response
raises `ValueError`, and a failed HTTP request raises `requests.HTTPError`.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/bookmark_data_product.md)

```python
job = alation.data_product.bookmark_data_product(product_id="finance:last_quarter_sales")
print(job.result["message"])
```

#### List Bookmarks

```python
get_bookmarked_data_products(
    query_params: BookmarkedDataProductParams | None = None,
) -> list[BookmarkedDataProduct]
```

Returns the latest version of each product bookmarked by the authenticated
user, ordered from most to least recently bookmarked. The SDK calls
`GET /dps/integration/data-products/v1/data-product/bookmarks/`.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_bookmarked_data_products.md)

| Parameter | Meaning |
|-----------|---------|
| `marketplace_id` | Marketplace ID used to populate `marketplace_context`. |
| `limit` | Products per page, from 1 to 500. The API defaults to 100. |
| `offset` | Number of products to skip. The API defaults to 0. |
| `show_pending_reviews` | Set to `True` to request pending peer review counts. The API defaults to `False`. |

The SDK follows page links by default and returns the bookmarks from all
pages in a single list. Set `limit` or `offset` explicitly to fetch one page.
The method returns `[]` when there are no matching bookmarks.

Each result includes the user's `bookmarked_at` timestamp as a `datetime` and
the tenant-wide `bookmark_count`. `pending_review_count` is populated when
requested for products the user can update. Unavailable counts are `None`.

```python
from allie_sdk import BookmarkedDataProductParams

bookmarks = alation.data_product.get_bookmarked_data_products(
    query_params=BookmarkedDataProductParams(
        marketplace_id="finance:public",
        limit=25,
        show_pending_reviews=True,
    ),
)
for product in bookmarks:
    print(product.product_id, product.version_id, product.bookmarked_at, product.bookmark_count)
```

#### Remove a Bookmark

```python
unbookmark_data_product(product_id: str) -> JobDetails
```

Pass the external product ID to remove the authenticated user's bookmark. The
SDK sends `DELETE /dps/integration/data-products/v1/data-product/{external_product_id}/bookmark/`.
The operation is idempotent and also succeeds when the bookmark is already absent.
The API confirmation is available in `JobDetails.msg` and in the response
dictionary at `JobDetails.result["message"]`. An unknown product raises a
`requests.HTTPError` with status 404.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/unbookmark_data_product.md)

```python
job = alation.data_product.unbookmark_data_product(product_id="finance:last_quarter_sales")
print(job.msg)
```

### Data Product Notifications

#### Create a Manual Notification

```python
create_data_product_notification(
    product_id: str,
    notification: DataProductNotificationCreate,
) -> JobDetails
```

Creates a manual notification for an external data product ID using
`POST /dps/integration/data-products/v1/data-product/{external_product_id}/notifications`.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_notification.md)

| Request field | Meaning |
|---------------|---------|
| `title` | Required string of at most 200 characters. |
| `body` | Optional notification text. |
| `visibility` | `consumer`, `internal`, or `all` (default). |
| `urgent` | Marks the notification as urgent. Defaults to `False`. Urgent notifications trigger email subject to visibility and admin settings. |
| `send_email` | `True` or `False` overrides automatic email delivery. `None` (default) uses Alation's automatic behavior. |
| `status` | `draft` or `active` (default). |

On HTTP `201`, `JobDetails.status` is `"successful"` and `JobDetails.result`
contains the created `DataProductNotification`, including its ID, status, and
timestamps. Invalid request fields raise `InvalidPostBody`, and Alation HTTP
errors propagate as `requests.HTTPError`.

```python
from allie_sdk import DataProductNotificationCreate

job = alation.data_product.create_data_product_notification(
    product_id="finance:last-quarter-sales",
    notification=DataProductNotificationCreate(
        title="Upcoming sales data maintenance",
        body="Sales refreshes will pause during the maintenance window.",
        visibility="internal",
        send_email=False,
        status="draft",
    ),
)
print(job.result.id, job.result.status)
```

#### List Notifications

```python
get_data_product_notifications(
    product_id: str,
    query_params: DataProductNotificationParams | None = None,
) -> list[DataProductNotification]
```

Lists notifications for an external data product ID using
`GET /dps/integration/data-products/v1/data-product/{external_product_id}/notifications`.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_notifications.md)

| Parameter | Meaning |
|-----------|---------|
| `visibility` | `consumer`, `internal`, or `all`. Omitting it or passing `internal` selects the editor view for callers with product update permission. Other callers get the consumer view. |
| `entry_type` | Notification event type, such as `version_published`, `manual`, or `listing_resumed`. The official endpoint documentation lists all supported values. |
| `status` | `draft`, `active`, `removed`, or `all`. |
| `read` | `True` for read notifications or `False` for unread notifications. Applies in the consumer view. |
| `limit` | Notifications per page, from 1 to 500. The API default for a single page is 50. |
| `offset` | Number of notifications to skip, starting at 0. |

The method returns only the notifications in the API's `data` list, in API
order. Each entry is a `DataProductNotification` with its own `is_read` state.
If no notifications match, the method returns `[]`. Notification timestamps
are `datetime` values, and `email_sent_at` can be `None`.

By default, the SDK combines all matching pages into one list. It advances
`offset` by the number of notifications returned on each page until it reaches
the first page's reported total. Set either `limit` or `offset` to fetch a single page.

```python
from allie_sdk import DataProductNotificationParams

notifications = alation.data_product.get_data_product_notifications(
    product_id="finance:last-quarter-sales",
    query_params=DataProductNotificationParams(visibility="consumer", read=False, limit=25, offset=0),
)
for notification in notifications:
    print(notification.ts_created, notification.title)
```

#### Delete a Notification

```python
delete_data_product_notification(
    product_id: str,
    notification_id: str,
    permanent: bool = False,
) -> JobDetails
```

Deletes a notification using
`DELETE /dps/integration/data-products/v1/data-product/{product_id}/notifications/{notification_id}`.
Pass the external product ID and the UUID from `DataProductNotification.id`.
The default sets the notification status to `removed`. Set `permanent=True`
to permanently delete an already-removed notification.

Both modes return HTTP 204 on success. The SDK returns a successful `JobDetails`
with `result` set to `None`. [Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/delete_notification.md)

```python
product_id = "finance:last-quarter-sales"
notification_id = "4459bebd-7f92-443d-b216-289148606301"

alation.data_product.delete_data_product_notification(product_id, notification_id)

# Optional permanent deletion after the notification is removed.
alation.data_product.delete_data_product_notification(product_id, notification_id, permanent=True)
```

#### Get Notification Settings

```python
get_data_product_notification_settings(product_id: str) -> DataProductNotificationSettings
```

Retrieves notification and email settings for an external data product ID using
`GET /dps/integration/data-products/v1/data-product/{product_id}/notification-settings`.
The caller needs `view` permission on the data product.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_notification_settings.md)

| Boolean field | Meaning |
|---------------|---------|
| `auto_email_enabled` | Enables automatic notification emails for the product. |
| `email_on_drift` | Enables email notifications for drift events. |
| `email_on_version` | Enables email notifications for version events. |
| `email_on_status_change` | Enables email notifications for status changes. |

```python
settings = alation.data_product.get_data_product_notification_settings(product_id="finance:last-quarter-sales")
print(settings.auto_email_enabled, settings.email_on_drift)
```

#### Update Notification Settings

```python
update_data_product_notification_settings(
    product_id: str,
    settings: DataProductNotificationSettingsUpdate,
) -> JobDetails
```

Updates notification and email settings for an external data product ID using
`PATCH /dps/integration/data-products/v1/data-product/{product_id}/notification-settings`.
The caller needs `update` permission on the data product. Each of the four fields
in the settings table above accepts `True` or `False`. Fields set to `None` are
omitted from the request. `JobDetails.result` contains all four settings as a
`DataProductNotificationSettings` instance.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_notification_settings.md)

```python
from allie_sdk import DataProductNotificationSettingsUpdate

job = alation.data_product.update_data_product_notification_settings(
    product_id="finance:last-quarter-sales",
    settings=DataProductNotificationSettingsUpdate(email_on_version=False),
)
print(job.status, job.result)
```

### Feeds Linked to a Data Product

```python
get_related_feeds(
    external_product_id: str,
    query_params: DataProductRelatedFeedsParams | None = None,
) -> list[DataProductRelatedFeed]
```

Lists active feeds linked to a product using
`GET /dps/integration/data-products/v1/data-product/{external_product_id}/related-feeds/`.
The API returns public feeds and feeds for which the caller has at least viewer access.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_related_feeds.md)

| Parameter | Meaning |
|-----------|---------|
| `external_product_id` | Required external data product ID, such as the `productId` in the product spec. |
| `limit` | Maximum feeds per page, from 1 to 200. The API defaults to 50. |
| `offset` | Number of feeds to skip, starting at 0. The API defaults to 0. |

The method returns only the feeds in the API's `results` list, in API order.
Each entry is a `DataProductRelatedFeed`. If no linked feeds are visible, the
method returns `[]`.

By default, the SDK follows page links and combines all feeds into one list.
If a link is missing and the API reports more feeds, the SDK continues by
offset. Set either `limit` or `offset` explicitly to fetch a single page.

Feed, schedule, and run timestamps are `datetime` values when present. A run's
`latest_main_component` retains the API JSON, including chart specs and rendered
HTML when available.

```python
from allie_sdk import DataProductRelatedFeedsParams

feeds = alation.data_product.get_related_feeds(
    external_product_id="last-quarter-sales",
    query_params=DataProductRelatedFeedsParams(limit=25, offset=0),
)
for feed in feeds:
    print(feed.external_feed_id, feed.first_page_title, feed.page_count)
```

### Pending Product Reviews

```python
get_data_product_reviews(
    query_params: DataProductReviewsParams | None = None,
) -> list[DataProductReviews]
```

Lists pending reviews for products the authenticated user owns and can view using
`GET /dps/integration/data-products/v1/data-product/review`. The response includes
products with pending peer revisions or open contract issues. Peer revision types
are `drift_heal`, `chat_feedback`, `suggested_improvement`, and `enrichment`.
Enrichment revisions appear once the enrichment job for their source version has
finished. Each version with open contract issues contributes one `contract_alerts`
item, whose `count` is the number of open issues for that version.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_product_reviews.md)

| Parameter | Meaning |
|-----------|---------|
| `limit` | Products per page, from 1 to 200. Defaults to 100. |
| `offset` | Number of products to skip, starting at 0. Defaults to 0. |
| `items_limit` | Maximum review items per product, from 1 to 200. Defaults to 100. |
| `include_contract_alerts` | Defaults to `True`. Set to `False` to exclude contract alert rows from products and counts. |

The method returns only the products in the API's `data` list. By default, the
SDK follows page links and combines all products in order. Set either `limit`
or `offset` to fetch a single page. In both cases the result is a list of
`DataProductReviews` objects, or `[]` when no products match.

Each product's `count` is the number of items returned and `total_count` is its
item count before applying `items_limit`. Review timestamps are `datetime` values.

```python
from allie_sdk import DataProductReviewsParams

reviews = alation.data_product.get_data_product_reviews()
print(len(reviews))

page = alation.data_product.get_data_product_reviews(
    query_params=DataProductReviewsParams(
        limit=25,
        offset=0,
        items_limit=10,
        include_contract_alerts=False,
    ),
)
for product in page:
    print(product.external_product_id, product.count, product.total_count)
```

### Active-Draft Candidates

```python
get_data_product_active_drafts(
    product_id: str,
    marketplace_id: str | None = None,
) -> DataProductActiveDraftsResponse
```

Lists unlisted, in-flight versions eligible to become the product's next listing.
The method takes an external `product_id` and an optional external `marketplace_id`.
Alation uses the tenant's sole marketplace when `marketplace_id` is omitted. It
returns HTTP 422 if the tenant has multiple marketplaces and the ID is omitted,
or if the specified marketplace cannot resolve active drafts.
[Official Alation endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_active_drafts.md)

The response includes the `marketplace_id` used for resolution, the
`resolved_version_id` Alation would select, and a list of `DataProductVersionSummary`
objects in resolver priority order. Semantic versions appear highest first,
followed by other version labels ordered by creation time. When Alation finds no
eligible version, `resolved_version_id` is `None` and `candidates` is empty.

```python
active_drafts = alation.data_product.get_data_product_active_drafts(
    product_id="finance:last_quarter_sales",
    marketplace_id="finance:public",
)
print(active_drafts.resolved_version_id)
for candidate in active_drafts.candidates:
    print(candidate.version_id, candidate.status)
```

### Versions

```python
get_data_product_version(product_id: str, version_id: str) -> DataProduct
update_data_product_version_status(
    product_id: str,
    version_id: str,
    data_product_version: DataProductVersionStatusUpdate,
) -> JobDetails
trigger_drift_check(product_id: str, version_id: str) -> JobDetails
delete_data_product_version(product_id: str, version_id: str) -> JobDetails
```

`get_data_product_version` returns the requested version as a `DataProduct`.
Use `spec` for the typed specification and `spec_yaml` or `spec_json` for
the original API values.

```python
version = alation.data_product.get_data_product_version(
    product_id="finance:last_quarter_sales",
    version_id="1.0.0",
)
if version.spec and version.spec.product:
    print(version.spec.product.version)
print(version.spec_yaml)
print(version.spec_json)
```

`update_data_product_version_status` accepts `"draft"` or `"ready"` in
`DataProductVersionStatusUpdate.status`. It returns `JobDetails` with the updated
`DataProduct` in `result`. Read `status` for the operation outcome and
`result.status` for the product status returned by Alation.

```python
update_result = alation.data_product.update_data_product_version_status(
    product_id="finance:last_quarter_sales",
    version_id="1.0.0",
    data_product_version=allie.DataProductVersionStatusUpdate(status="ready"),
)
print(update_result.status)  # successful
print(update_result.result.version_id)  # 1.0.0
print(update_result.result.status)  # ready
```

#### Trigger an On-Demand Drift Check

Pass the external product and version identifiers to check a `ready` or `draft`
version. The check runs synchronously and looks for structural and logical
metadata changes. If it finds drift, Alation creates or updates a `drift_heal`
peer revision in the peer review queue. The returned `JobDetails` contains a
`DataProductDriftCheckResponse` in `result`, with Alation's `peer_created`
boolean. [Alation API reference](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/trigger_drift_check.md)

```python
drift_check_job = alation.data_product.trigger_drift_check(
    product_id="finance:last_quarter_sales",
    version_id="1.0.0",
)
print(drift_check_job.result.peer_created)
```

The caller needs update permission on the data product. The SDK raises
`requests.HTTPError` if Alation rejects the check, including HTTP 422 for
archived or cancelled versions.

### Marketplaces

```python
get_data_marketplaces(query_params: DataMarketplaceParams | None = None) -> list[DataMarketplace]
create_data_marketplace(marketplace_spec: DataMarketplaceSpec | dict[str, Any] | str) -> JobDetails | None
update_data_marketplace(marketplace_spec: DataMarketplaceSpec | dict[str, Any] | str) -> JobDetails
get_data_marketplace(
    marketplace_id: str,
    query_params: DataMarketplaceParams | None = None,
) -> DataMarketplace
delete_data_marketplace(marketplace_id: str) -> JobDetails
```

`get_data_marketplaces` unwraps the API's `{"data": [...], "total": 2}` response
and returns a `list[DataMarketplace]`. An empty `data` list returns `[]`. When no
limit or offset is supplied, the method uses `total` to fetch all pages with
`limit` and `skip`. Set either bound with `DataMarketplaceParams` to fetch one page.

`get_data_marketplace` fetches all product pages when the API supplies
`products_total`. Set `limit` or `offset` in `DataMarketplaceParams` to fetch
a single product page.

`create_data_marketplace` maps the API's message-only response to `JobDetails`:

```json
{
  "message": "Marketplace with ID: my-marketplace successfully created."
}
```

```python
creation_result = alation.data_product.create_data_marketplace(marketplace_spec)
if creation_result is not None:
    print(creation_result.status)  # successful
    print(creation_result.msg)  # Marketplace with ID: my-marketplace successfully created.
```

The method returns `None` when the API response is empty. Call
`get_data_marketplace(marketplace_id)` to retrieve the created marketplace's details.

`update_data_marketplace` stores the API's `message` in `JobDetails.msg`.
Any other response fields appear as a dictionary in `JobDetails.result`.
When the API returns only a message, `result` is `None`.

```python
update_result = alation.data_product.update_data_marketplace(marketplace_spec)
print(update_result.status)  # successful
print(update_result.msg)
```

### Marketplace Product Statistics

```python
get_marketplace_admin_stats(marketplace_id: str) -> MarketplaceAdminStats
```

Pass the external marketplace ID to retrieve counts for the entire marketplace,
including products the caller cannot view individually. The caller must be a
marketplace admin, marketplace maintainer, or server admin. The SDK sends one
request to `GET /dps/integration/data-products/v1/marketplace/{marketplace_id}/admin/stats/`.

```python
statistics = alation.data_product.get_marketplace_admin_stats(marketplace_id="finance:public")
counts = statistics.product_counts
print(f"{counts.total} products, including {counts.suspended} suspended")
if counts.owner_deactivated is not None:
    print(f"{counts.owner_deactivated} listings have a missing or deactivated owner")
```

| Fields on `product_counts` | What they count |
|---|---|
| `total` | All products in the marketplace. |
| `listed`, `warning`, `suspended` | Products in each listing status. |
| `public`, `unrestricted`, `restricted` | Products in each privacy mode. |
| `owner_deactivated` | Products in `listed` or `warning` status whose owner is missing or deactivated. |

Only server admins can see owner account status. If the caller lacks access or
Alation cannot look up the owners, `owner_deactivated` is `None`. A value of
`0` means the lookup succeeded and no listings were affected.

See Alation's [Get marketplace product statistics](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md) reference.

### Marketplace Approval Workflows

```python
get_marketplace_approval_workflows(marketplace_id: str) -> list[ApprovalWorkflow]
```

Pass the external marketplace ID to see which actions require approval and who
can approve each step. To track individual approval requests, use
[`get_workflow_requests`](#approval-workflow-requests).

```python
workflows = alation.data_product.get_marketplace_approval_workflows(marketplace_id="finance:public")
for workflow in workflows:
    if workflow.is_active and "list" in workflow.action_types:
        print(workflow.name or workflow.id)
        for step in workflow.steps:
            print(step.step_order, step.step_name or step.id, step.required_approvals_count)
            for approver in step.approvers:
                print(approver.approver_type, approver.approver_id)
```

The SDK sends one `GET /dps/integration/data-products/v1/marketplace/{marketplace_id}/workflows`
request without pagination. It preserves the order Alation returns and yields
`[]` when no workflows are configured.

- `action_types` can include `list`, `unlist`, and `edit`.
- On a workflow, `marketplace_id` is the internal UUID and `external_marketplace_id`
  is the external ID. Both are `None` for global workflows.
- `approver_id` is a string containing a user ID, group ID, or role name,
  depending on `approver_type` (`user`, `group`, or `role`).
- Workflows, steps, and approvers expose `ts_created` and `ts_updated` as
  `datetime` objects with the original timezone offsets.

See Alation's [List approval workflows for a marketplace](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md) reference.

### Marketplace Custom Fields

#### Create a Marketplace Custom Field

```python
create_marketplace_custom_field(
    marketplace_id: str,
    custom_field: MarketplaceCustomFieldCreate,
) -> JobDetails
```

Pass the external marketplace ID and a field definition. The required
`name` must be 1–255 characters long and `type` must be 1–50 characters long.

```python
job = alation.data_product.create_marketplace_custom_field(
    marketplace_id="finance:public",
    custom_field=allie.MarketplaceCustomFieldCreate(
        name="Business purpose",
        type="text",
    ),
)
print(job.result.id, job.result.name)
```

To link an existing Alation field, supply its ID as a string in
`related_field_id`. To configure aggregation, pass a
`MarketplaceAggregationRuleCreate` or a dictionary with a string `type`
and optional `params` dictionary. For example, a field definition can use
`aggregation_rule=allie.MarketplaceAggregationRuleCreate(type="union")`.
The SDK omits optional values set to `None` and preserves an empty `params` dictionary.

On HTTP 201, `job.result` contains the new `MarketplaceCustomField`, including
its assigned UUID and any `MarketplaceAggregationRule` returned by Alation.
Passing the wrong request model raises `UnsupportedPostBody`. An invalid
marketplace ID or field definition raises `InvalidPostBody` before the POST.
Malformed responses raise `ValueError`, and HTTP failures raise `requests.HTTPError`.

See Alation's [Create a custom field for a marketplace](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md) reference
for `POST /dps/integration/data-products/v1/marketplace/{external_marketplace_id}/custom-fields/`.

#### List Marketplace Custom Fields

```python
get_marketplace_custom_fields(marketplace_id: str) -> list[MarketplaceCustomField]
```

Pass the external marketplace ID to list all custom field definitions in
API order. The SDK makes one request without pagination and returns `[]`
if the marketplace has no custom fields.

```python
fields = alation.data_product.get_marketplace_custom_fields(marketplace_id="finance:public")
for field in fields:
    print(field.name, field.type, field.id)
    if field.related_field_id is not None:
        print("Related Alation field", field.related_field_id)
    if field.aggregation_rule is not None:
        print(field.aggregation_rule.type, field.aggregation_rule.params)
```

The marketplace field's `id` is a UUID string. The linked Alation field's
`related_field_id` is a separate string, or `None` if there is no link.
`aggregation_rule` is `None` when no rule is configured. A rule's `params`
can be a dictionary or `None`. For pick-list values and matching product
counts, use [marketplace filters](#marketplace-filters).

An invalid marketplace ID raises `InvalidPostBody` before the request.
Malformed responses raise `ValueError`, and HTTP failures raise `requests.HTTPError`.

See Alation's [List custom fields for a marketplace](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md) reference
for `GET /dps/integration/data-products/v1/marketplace/{external_marketplace_id}/custom-fields/`.

#### Update a Marketplace Custom Field

```python
update_marketplace_custom_field(
    marketplace_id: str,
    field_id: str,
    custom_field: MarketplaceCustomFieldUpdate,
) -> JobDetails
```

Use the external marketplace ID and the field's UUID from
`get_marketplace_custom_fields()` or the creation job's `result.id`.
The following example renames a field while leaving its other properties unchanged.

```python
job = alation.data_product.update_marketplace_custom_field(
    marketplace_id="finance:public",
    field_id="4459bebd-7f92-443d-b216-289148606301",
    custom_field=allie.MarketplaceCustomFieldUpdate(name="Primary business purpose"),
)
print(job.result.id, job.result.name, job.result.type)
```

The PUT sends only the properties you supply. Pass `None` to send JSON `null`,
for example `MarketplaceCustomFieldUpdate(aggregation_rule=None)`.

| Property | Accepted non-null value |
|----------|-------------------------|
| `name` | Display name of 1–255 characters. |
| `type` | Field type of 1–50 characters. |
| `related_field_id` | Linked Alation custom field ID as a string, separate from the marketplace field UUID. |
| `aggregation_rule` | A `MarketplaceAggregationRuleCreate` or a dictionary with a string `type` and optional `params` dictionary. Use a dictionary with `"params": None` to send explicit null parameters. |

On HTTP 200, `job.result` contains the complete updated `MarketplaceCustomField`,
including any `MarketplaceAggregationRule`. Invalid identifiers or property values
raise `InvalidPostBody` before the request. The wrong request model raises
`UnsupportedPostBody`. Malformed responses raise `ValueError`, and HTTP failures
raise `requests.HTTPError`.

See Alation's [Update a custom field](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md) reference
for `PUT /dps/integration/data-products/v1/marketplace/{external_marketplace_id}/custom-fields/{field_id}/`.

#### Delete a Marketplace Custom Field

```python
delete_marketplace_custom_field(marketplace_id: str, field_id: str) -> JobDetails
```

Pass the external marketplace ID and the UUID of the field definition to remove.
Use the field's `id` from `get_marketplace_custom_fields()` or the creation job's
`result.id`. The separate `related_field_id` identifies a linked Alation field.

```python
job = alation.data_product.delete_marketplace_custom_field(
    marketplace_id="finance:public",
    field_id="4459bebd-7f92-443d-b216-289148606301",
)
print(job.status)
```

The SDK sends a DELETE without a request body. On HTTP 204, `job.status` is
`"successful"` and `job.result` is `None`. An invalid marketplace ID or field
UUID raises `InvalidPostBody` before the request. HTTP failures, including
404 for a missing marketplace or field, raise `requests.HTTPError`.

See Alation's [Delete a custom field](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_marketplace_custom_field.md) reference
for `DELETE /dps/integration/data-products/v1/marketplace/{external_marketplace_id}/custom-fields/{field_id}/`.

### Marketplace Domains

```python
get_marketplace_domains(
    marketplace_id: str,
    query_params: MarketplaceDomainParams | None = None,
) -> list[DomainProductCount]
```

Pass the external marketplace ID to list domains containing products you can
see in that marketplace. Each `product_count` counts distinct products.
By default, suspended products are excluded and only populated domains appear.
The method returns `[]` if no domains match.

```python
from allie_sdk import MarketplaceDomainParams

domains = alation.data_product.get_marketplace_domains(
    marketplace_id="finance:public",
    query_params=MarketplaceDomainParams(order_by="alphabetical"),
)
for domain in domains:
    title = domain.name or f"Domain {domain.domain_id}"
    print(" / ".join([*domain.ancestor_titles, title]), domain.product_count)
```

| Query parameter | What it controls |
|---|---|
| `order_by` | Most products first with `product_count` (default) or `mostProducts`, A–Z with `name` or `alphabetical`, recent additions with `recentlyAdded`, or marketplace activity with `mostPopular`. |
| `listing_status` | `listed` (default), `warning`, `suspended`, or `all`. Counts always respect product visibility. |
| `domain_id` | Up to 500 catalog IDs, such as `[12, 34]`. The SDK repeats the query parameter for each ID. Explicit IDs take precedence over `use_spec_selection`. |
| `use_spec_selection` | Set to `True` to use a manual `browseDomains.domainIds` selection in the order configured by the marketplace admin. In this case Alation ignores `order_by`. Defaults to `False`. |
| `limit` | Domains per page, from 1 to 500. The API defaults to 100. |
| `offset` | Number of domains to skip, starting at zero. |

The SDK combines pages in API order, following page links or advancing by
offset until it reaches the total `count`. Set either `limit` or `offset`
to request one page, even when `offset=0`.

Explicit and manually selected IDs can return zero products. An unknown ID
has `name=None`. For an alias, `domain_ids` lists all catalog IDs in the
group and `ancestor_titles` is empty. Two requested IDs in the same group
each retain their own `domain_id` and share the group's `product_count`.
Adding those counts together would count the same products twice.

See Alation's [List a marketplace's domains](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md) reference
for `GET /dps/integration/data-products/v1/marketplace/{external_marketplace_id}/domains/`.

### Create a UI Page Template

```python
create_ui_page_template(template: UIPageTemplateCreate) -> JobDetails
```

You need admin access to at least one marketplace. Choose an `external_id`
unique within your tenant. It can contain 1 to 300 letters, digits, underscores,
periods, colons or hyphens. The display `name` must contain 1 to 255 characters.

Pass the layout as a YAML string in `spec`. Alation reads the page type from
`template.type` in the YAML. Set it to `data_product` or `marketplace`.
The SDK sends only `external_id`, `name` and `spec` in the JSON body.

This example adds a business purpose field to the main panel of a data product page.

```python
layout = """\
template:
  type: data_product
  panels:
    mainPanel:
      - type: field
        id: x-business-purpose
        fieldType: markdown
        en:
          label: Business purpose
"""
job = alation.data_product.create_ui_page_template(
    template=allie.UIPageTemplateCreate(
        external_id="sales:product-details",
        name="Sales product details",
        spec=layout,
    ),
)
created = job.result
print(created.id, created.external_id, created.type)
print(created.spec_json["template"]["panels"]["mainPanel"])
```

On HTTP 201, `job.status` is `"successful"` and `job.result` is a
`UIPageTemplate`. The SDK preserves the YAML in `spec` and exposes the
parsed layout in `spec_json`. Use `get_spec(item_type="template")` to check
which panels and components each page type supports.

The SDK raises `UnsupportedPostBody` for a different request model and
`InvalidPostBody` for invalid fields, malformed YAML or a missing or unsupported
page type. Alation validates the layout. HTTP errors raise `requests.HTTPError`
with the original response, and a malformed success response raises `ValueError`.

See Alation's [Create a UI page template](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md) reference
for `POST /dps/integration/data-products/v1/templates/`.

### List UI Page Templates

```python
get_ui_page_templates(query_params: UIPageTemplateParams | None = None) -> list[UIPageTemplate]
```

List the current tenant's templates, newest first. Call the method without
arguments for both page types, or set `type` to `"data_product"` or
`"marketplace"`. The SDK sends one request without pagination and returns
`[]` when no templates match.

```python
templates = alation.data_product.get_ui_page_templates()
for template in templates:
    print(template.external_id, template.name, template.type, template.ts_created)

product_templates = alation.data_product.get_ui_page_templates(
    query_params=allie.UIPageTemplateParams(type="data_product"),
)
for template in product_templates:
    panels = template.spec_json["template"].get("panels", {})
    print(template.name, panels.get("mainPanel", []))
```

Use `spec` for the original YAML or `spec_json` for the parsed dictionary.
Panels can include `mainPanel` and `sidePanel`. Data product templates can
also include `hidden`. The SDK keeps the template UUID in `id` as a string
and converts `ts_created` and `ts_updated` to `datetime` objects.

An unsupported page type raises `ValueError` before the request. Passing a
different query model raises `UnsupportedQueryParams`. Malformed responses
raise `ValueError`, and HTTP failures raise `requests.HTTPError`.

See Alation's [List UI page templates](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md) reference
for `GET /dps/integration/data-products/v1/templates/`.

### Get a UI Page Template

```python
get_ui_page_template(external_id: str) -> UIPageTemplate
```

Pass the `external_id` you chose when creating the template or read from
`get_ui_page_templates()`. The separate `id` field holds Alation's internal UUID.
The SDK encodes the external ID in the URL and returns one `UIPageTemplate`.

```python
template = alation.data_product.get_ui_page_template(external_id="sales:product-details")
print(template.name, template.type, template.ts_updated)
print(template.spec)  # Original YAML
panels = template.spec_json["template"].get("panels", {})
for component in panels.get("mainPanel", []):
    print(component["type"])
```

Blank IDs, non-string values, `.` and `..` raise `InvalidPostBody` before the
request. An unknown external ID raises `requests.HTTPError` with a 404 response.
Other HTTP errors also preserve the original response. A malformed success
response raises `ValueError`.

See Alation's [Get a UI page template](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_template.md) reference
for `GET /dps/integration/data-products/v1/templates/{external_id}/`.

### Update a UI Page Template

```python
update_ui_page_template(external_id: str, template: UIPageTemplateUpdate) -> JobDetails
```

You need admin access to at least one marketplace. Pass the template's
`external_id` from creation or listing. This ID stays fixed because product
and marketplace specifications reference it.

To change only the display name, supply a `name` of 1 to 255 characters.
The SDK sends only the fields you supply. Passing `None` explicitly sends
JSON `null`.

```python
job = alation.data_product.update_ui_page_template(
    external_id="sales:product-details",
    template=allie.UIPageTemplateUpdate(name="Sales product overview"),
)
print(job.result.name, job.result.ts_updated)
```

To replace the entire layout, pass a YAML string in `spec`. You can include
`name` in the same call. Alation derives the page type again from
`template.type`, which must be `data_product` or `marketplace`.
This example reads a layout from the `examples` directory.

```python
from pathlib import Path

layout = Path("examples/sample_ui_page_template.yaml").read_text(encoding="utf-8")
job = alation.data_product.update_ui_page_template(
    external_id="sales:product-details",
    template=allie.UIPageTemplateUpdate(spec=layout),
)
print(job.result.type, job.result.spec_json["template"])
```

On HTTP 200, `job.status` is `"successful"` and `job.result` is the complete
updated `UIPageTemplate`, including the original YAML and parsed layout.
Invalid identifiers, names, YAML or page types raise `InvalidPostBody` before
the request. A different request model raises `UnsupportedPostBody`.
Alation validates the layout. HTTP failures, including a 404 for an unknown
template, raise `requests.HTTPError` with the original response. A malformed
success response raises `ValueError`.

See Alation's [Update a UI page template](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md) reference
for `PUT /dps/integration/data-products/v1/templates/{external_id}/`.

### Delete a UI Page Template

```python
delete_ui_page_template(external_id: str) -> JobDetails
```

You need admin access to at least one marketplace. Pass the template's
`external_id` from creation or `get_ui_page_templates()`.

If any marketplace uses this template as its default for data products,
Alation rejects the deletion with HTTP 422. Choose another default for each
affected marketplace before retrying. Deletion leaves other references intact.
Products whose `templateId` points to the deleted template display using the
marketplace default.

```python
job = alation.data_product.delete_ui_page_template(external_id="sales:product-details")
print(job.status)
```

The SDK sends a DELETE without a request body. On HTTP 204, `job.status` is
`"successful"` and `job.result` is `None`. Blank IDs, non-string values, `.`
and `..` raise `InvalidPostBody` before the request. HTTP failures, including
404 for an unknown ID, raise `requests.HTTPError` with the original response.

See Alation's [Delete a UI page template](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_template.md) reference
for `DELETE /dps/integration/data-products/v1/templates/{external_id}/`.

### List an Agent in a Marketplace

```python
list_agent(
    marketplace_id: str,
    agent_ref: str,
    listing_action: ListingActionBody | None = None,
) -> JobDetails
```

This call **publishes an agent** or creates a request for approval. You need
`list_to_marketplace` permission on the agent. Pass the external marketplace ID
and the agent's UUID. Omit `listing_action` to send no request body.

```python
job = alation.data_product.list_agent(
    marketplace_id="acme-market-2",
    agent_ref="f753782e-3206-4b60-9ecf-8bd568f504eb",
    listing_action=allie.ListingActionBody(comment="Ready for the finance team to review."),
)

result = job.result
if isinstance(result, allie.AgentListingApplyResponse):
    print(result.agent_ref, result.status, result.message)
elif isinstance(result, allie.AgentListingWorkflowResponse):
    print("Awaiting approval", result.workflow_request_id, result.message)
```

When an approval workflow applies, Alation uses the marketplace default unless
you pass a `workflow_id` (UUIDv4) in `ListingActionBody`. The returned
`workflow_request_id` identifies the new [approval request](#approve-a-workflow-request).
The listing takes effect only after approval. Without a workflow, Alation ignores
both options and applies the listing immediately.

In both cases `job.status` is `"successful"` and `job.msg` contains the API message.
For immediate listings, check `result.status` to distinguish `listed` from `warning`.

Invalid identifiers or comments raise `InvalidPostBody` before sending the POST.
Passing a different body type raises `UnsupportedPostBody`. A malformed success
response raises `ValueError`. For HTTP failures, inspect the original response on
`requests.HTTPError`. The following standards checks prevent publication.

| HTTP status | `detail.code` | What to do |
|-------------|---------------|------------|
| 422 | `agent_standards_failed` | Review `detail.full_evaluation` and fix the failing standards that require suspension. |
| 503 | `agent_standards_unchecked` | Check `detail.unchecked_keys` and retry when checks are available. |

Other 422 responses can contain validation errors or a message, for example
when the agent is already listed or a request is pending.

See Alation's [List an agent in a marketplace](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md)
for `POST /dps/integration/data-products/v1/marketplace/{marketplace_id}/agent/{agent_ref}/`.

### List Agents in a Marketplace

```python
get_agents(
    marketplace_id: str,
    query_params: AgentListingParams | None = None,
) -> list[AgentListingDetail]
```

Pass the external marketplace ID to retrieve agent listings you can view.
Alation omits deleted agents and agents for which you lack `view` access.
The method returns an empty list when no visible listings match.

```python
listings = alation.data_product.get_agents(
    marketplace_id="acme-market-2",
    query_params=allie.AgentListingParams(listing_status="all", order_by="-ts_updated"),
)
for listing in listings:
    print(listing.agent_ref, listing.name, listing.status, listing.ts_updated)
    if listing.agent is not None:
        print(listing.agent.tags)
```

| Query parameter | What it controls |
|---|---|
| `listing_status` | Choose `listed` (default), `warning`, `suspended` or `all`. The status `overridden` can appear in results only. |
| `order_by` | Sort by `ts_created`, `ts_updated` or `status`. Prefix the field with `-` for descending order. The default is `-ts_updated`. |
| `limit` | Maximum agents on the requested page, from 1 to 1000. Alation defaults to 100 when only `offset` is set. |
| `offset` | Skip this many agents, starting at zero. Setting `offset=0` explicitly requests only the first page. |

Omit both `limit` and `offset` to combine all pages in API order. The SDK
requests up to 1000 listings per page and advances by the requested page size
until it reaches the first page's `total`. This accounts for listings Alation
omits from a page, even when the entire page is empty.

Use a returned `agent_ref` with [`get_agent`](#get-a-single-agent-listing) to
refresh one listing. To publish an agent, use [`list_agent`](#list-an-agent-in-a-marketplace).

An invalid marketplace ID raises `InvalidPostBody`. Passing the wrong query
model raises `UnsupportedQueryParams`. Invalid filters, page bounds or response
data raise `ValueError`. If any page request fails, the SDK propagates the
HTTP error without returning partial results.

See Alation's [List agents in a marketplace](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md)
for `GET /dps/integration/data-products/v1/marketplace/{marketplace_id}/agent/`.

### Get a Single Agent Listing

```python
get_agent(marketplace_id: str, agent_ref: str) -> AgentListingDetail
```

Pass the external marketplace ID and the agent's UUID to read an existing
listing. If publishing requires approval, wait for approval before fetching
the listing. The method returns an `AgentListingDetail` directly.

```python
listing = alation.data_product.get_agent(
    marketplace_id="acme-market-2",
    agent_ref="f753782e-3206-4b60-9ecf-8bd568f504eb",
)
print(listing.status, listing.ts_updated)
if listing.agent is not None:
    print(listing.agent.name, listing.agent.tags)
for evaluation in listing.standards_evaluation or []:
    print(evaluation.key, evaluation.status, evaluation.passed)
```

The listing status can be `listed`, `warning`, `suspended` or `overridden`.
Timestamps are `datetime` objects. When no check is stored, both
`standards_checked_at` and `standards_evaluation` can be `None`. A check's
raw `status` can be `"fail"` while `passed` is `True` if the marketplace
warns about or ignores the failure.

Invalid identifiers raise `InvalidPostBody` before the GET. A malformed
success response raises `ValueError`. Alation returns **HTTP 404** both when
the agent no longer exists and when you lack `view` access. In either case,
the SDK raises `requests.HTTPError`, so a 404 alone cannot confirm deletion.

See Alation's [Get a single agent listing](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md)
for `GET /dps/integration/data-products/v1/marketplace/{marketplace_id}/agent/{agent_ref}/`.

### Update an Agent Listing's Status

```python
update_agent_status(
    marketplace_id: str,
    agent_ref: str,
    status_update: AgentListingStatusUpdate,
) -> JobDetails
```

Use this method after the agent's listing has taken effect. You need
`list_to_marketplace` permission on the agent. The change takes effect
immediately without a new approval request.

```python
job = alation.data_product.update_agent_status(
    marketplace_id="acme-market-2",
    agent_ref="f753782e-3206-4b60-9ecf-8bd568f504eb",
    status_update=allie.AgentListingStatusUpdate(status="listed"),
)
listing = job.result
if isinstance(listing, allie.AgentListingDetail):
    print(listing.agent_ref, listing.status, listing.ts_updated)
    for evaluation in listing.standards_evaluation or []:
        print(evaluation.key, evaluation.status, evaluation.passed, evaluation.explanation)
```

| Requested status | Effect |
|------------------|--------|
| `suspended` | Manually suspends the listing. Later standards checks cannot lift this suspension. |
| `listed` or `warning` | Re-lists the agent. If the marketplace has agent standards, their results determine the status. A request for `warning` can return `listed` when every check passes. |

On success, `job.status` is `"successful"`. Read `job.result.status` for the
**actual listing status**. The SDK converts timestamps to `datetime` objects.
`agent` can be `None` if the agent no longer exists. `standards_checked_at` and
`standards_evaluation` can be `None` when no check is stored. A check can have
`status="fail"` and `passed=True` if the marketplace treats failure as a warning
or ignores it.

Invalid identifiers or statuses, including `overridden`, raise `InvalidPostBody`
before the PUT. Passing the wrong body type raises `UnsupportedPostBody`.
A malformed success response raises `ValueError`.

If a standard requires suspension and fails (HTTP 422, `agent_standards_failed`),
the listing stays unchanged. Fix the failures in `detail.full_evaluation` before
re-listing. If checks are unavailable (HTTP 503, `agent_standards_unchecked`),
the listing also stays unchanged and you can retry later. Inspect
`error.response.json()["detail"]` on `requests.HTTPError` for the API's explanation.
The shared HTTP client can raise `requests.exceptions.RetryError` if it exhausts
its retries on repeated 503 responses.

See Alation's [Update an agent listing's status](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md)
for `PUT /dps/integration/data-products/v1/marketplace/{marketplace_id}/agent/{agent_ref}/`.

### Remove an Agent Listing

```python
remove_agent(
    marketplace_id: str,
    agent_ref: str,
    workflow_id: str | None = None,
) -> JobDetails
```

Use the marketplace's external ID and the agent's UUID to remove a listing.
The agent itself and its listings in other marketplaces are unaffected.
You need `list_to_marketplace` permission on the agent.

```python
job = alation.data_product.remove_agent(
    marketplace_id="acme-market-2",
    agent_ref="f753782e-3206-4b60-9ecf-8bd568f504eb",
)
result = job.result
if isinstance(result, allie.MessageResponse):
    print("Listing removed", result.message)
elif isinstance(result, allie.AgentListingWorkflowResponse):
    print("Removal awaiting approval", result.workflow_request_id, result.message)
```

Both outcomes return `job.status == "successful"` and the API message in `job.msg`.
**When approval is required, the listing remains in place until approval.**
Use the returned `workflow_request_id` to track the [approval request](#approval-workflow-requests).

Omit `workflow_id` to use the marketplace defaults. To select a specific
[unlisting workflow](#marketplace-approval-workflows), pass its UUID as
`workflow_id`. The SDK sends it in the query string and sends no request body.

Invalid identifiers raise `InvalidPostBody` before the DELETE. A malformed success
response raises `ValueError`. For HTTP failures, inspect `requests.HTTPError.response`
for details. The HTTP client can raise `requests.exceptions.RetryError` after
exhausting its retries.

See Alation's [Remove an agent listing](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md)
for `DELETE /dps/integration/data-products/v1/marketplace/{marketplace_id}/agent/{agent_ref}/`.

### Available Marketplace Filters

```python
get_available_marketplace_filters(marketplace_id: str) -> AvailableMarketplaceFilters
```

Pass the external marketplace ID to see every filter an admin can enable.
This requires the same permission as updating `marketplace.filters`.
For the filters visitors see, use [`get_marketplace_filter_options`](#marketplace-filters).

```python
available = alation.data_product.get_available_marketplace_filters(marketplace_id="acme-market-2")
print(available.mode)
for item in available.filters:
    print(item.name, item.enabled, item.position, item.options)
```

The SDK preserves the order Alation returns. The four built-in filters
(`domain`, `owner`, `badge`, `productName`) come first, followed by one
`customField` per pick-list field sorted by name. For a `"catalog"` source,
`fieldId` identifies a picker or multi-picker field. For a `"template"` source,
it holds the `x-` identifier of a `singleSelect` or `multiSelect` field.
Built-in filters have `None` for both `source` and `fieldId`.

| Mode | Enabled filters | `position` |
|------|-----------------|------------|
| `"all"` (default when `marketplace.filters` is absent) | Every filter | `None` |
| `"none"` | No filters | `None` |
| `"selected"` | Filters chosen by the admin | Zero-based display order for enabled filters, otherwise `None` |

In `"selected"` mode, sort enabled entries by `position` to reproduce the
admin's display order. Each filter's `options` contains strings. An empty list
means there are no choices. A catalog field can have `None` when Alation
cannot read its choices. Domains always have `None` here. Use
[`get_marketplace_domains`](#marketplace-domains) to fetch them separately.

The SDK sends one GET without pagination. Invalid marketplace IDs raise
`InvalidPostBody` before the request. Malformed responses raise `ValueError`.
HTTP failures such as 403 or 404 raise `requests.HTTPError` with the original response.

See Alation's [available marketplace filters reference](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md)
for `GET /dps/integration/data-products/v1/marketplace/{marketplace_id}/filter-options/available`.

### Marketplace Filters

```python
get_marketplace_filter_options(marketplace_id: str) -> MarketplaceFilterOptions
```

Use `groups` to display the filters in the order configured by the marketplace
admin. With all filters enabled, Alation returns domains, owners, badges,
product names, then one group per pick-list custom field in alphabetical order.
The deprecated `badges` and `owners` lists are empty when their respective
group is disabled. Filter configuration controls
which options are offered. Product listings accept filter values independently
of that configuration. [Alation filter options API](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options)

The SDK represents each group as a `MarketplaceFilterGroup`. Check `group.type`
to decide how to read its options.

- `"domain"` marks where to display the domain filter.
  `group.options` is `None`. Fetch domain choices and counts with
  [`get_marketplace_domains(marketplace_id)`](#marketplace-domains).
- `"badge"` and `"owner"` supply lists of `BadgeFilterOption` and `OwnerFilterOption` objects, respectively.
- `"productName"` supplies a list of
  `ProductNameFilterOption` objects. Each option's `product_count` can exceed
  one when multiple products share a name.
- `"customField"` supplies a list of `CustomFieldFilterOption` objects and a `fieldId` on the group.

Pass each badge or owner option's `id` to `PublishedDataProductParams.badge`
or `.owner`. For a custom field, join the group's `fieldId` and the selected
option's `value` with a colon and pass the resulting string in `custom_field`.
Supply raw values and the SDK URL-encodes them. Case and whitespace are
significant. Alation accepts up to 50 custom field values, returns HTTP 400 for
malformed values, and returns HTTP 422 when the limit is exceeded.

Alation matches any value within each of the `badge`, `owner`, and `custom_field`
filters. It combines different filters to narrow the result. Undefined badge
names are ignored. A badge selection with no defined names produces an empty
result. Set `count=True` to include each product's marketplace page-visit total.
The SDK represents an omitted count as `None`. [Alation published products API](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/list_published_data_products)

```python
products = alation.data_product.get_published_data_products(
    marketplace_id="acme-market-2",
    query_params=allie.PublishedDataProductParams(
        badge=["Certified", "Reviewed"],
        owner=["Finance Data Team"],
        custom_field=["x-consumption-pattern:Executive Dashboard"],
        count=True,
    ),
)
```

### Publishing

```python
get_published_data_products(
    marketplace_id: str,
    query_params: PublishedDataProductParams | None = None,
) -> list[DataProductWithMarketplaceInfo]
get_published_data_product(
    marketplace_id: str,
    product_id: str,
) -> DataProductWithMarketplaceInfo
publish_data_product(
    marketplace_id: str,
    product_id: str,
    query_params: DataProductPublishParams | None = None,
) -> JobDetails
update_published_data_product(
    marketplace_id: str,
    product_id: str,
    query_params: DataProductPublishParams | None = None,
) -> JobDetails
unpublish_data_product(marketplace_id: str, product_id: str) -> JobDetails
```

To publish or update a listing, pass the marketplace and product IDs.
Use `DataProductPublishParams(version="2.0.0")` to select a version or omit
`query_params` to let Alation choose.

`publish_data_product`, `update_published_data_product`, and `unpublish_data_product`
return `JobDetails`. Each job's `result` is a `DataProductPublicationResponse`
containing the API's `message` and `workflow_request_id`.

```python
publication_job = alation.data_product.update_published_data_product(
    marketplace_id="acme-market-2",
    product_id="last-quarter-sales",
    query_params=allie.DataProductPublishParams(version="2.0.0"),
)
print(publication_job.status)  # successful
print(publication_job.result.message)
print(publication_job.result.workflow_request_id)  # 4459bebd-7f92-443d-b216-289148606301
```

The `successful` job status means the request succeeded. Publication changes take
effect after the workflow request is approved. If the API returns an empty body,
`result` is still a `DataProductPublicationResponse`, with both fields set to `None`.

### Approval Workflow Requests

```python
get_workflow_requests(
    query_params: DataProductWorkflowRequestParams | None = None,
) -> list[DataProductWorkflowRequest]
```

Lists requests using `GET /dps/integration/data-products/v1/workflow-requests/`.
See the [official endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/list_workflow_requests.md).
The API returns a bare JSON array, which the SDK converts into typed models.
An empty array returns `[]`.

| Filter | Meaning |
|------|------|
| `data_product_id` | External product ID, such as `last-quarter-sales`. |
| `marketplace_id` | External marketplace ID, such as `acme-market-2`. |
| `target_id` | Internal UUID of the target, including agent or feed targets. |
| `status` | `pending_approval`, `approved`, `rejected`, or `cancelled`. |
| `created_by_me` | Restrict to requests created by the authenticated user when `True`. API default: `False`. |
| `limit` | Page size from 1 to 100. API default for a single page: 50. |
| `offset` | Non-negative number of results to skip. API default: 0. |

Without an explicit `limit` or `offset`, the SDK fetches all pages, preserving
filters and requesting at most 100 rows per page until a short or empty page.
Setting either pagination bound, including `offset=0`, fetches just one page.
This endpoint sends `offset` directly.

```python
# Fetch all pending requests for this product and marketplace.
workflow_requests = alation.data_product.get_workflow_requests(
    query_params=allie.DataProductWorkflowRequestParams(
        data_product_id="last-quarter-sales",
        marketplace_id="acme-market-2",
        status="pending_approval",
    ),
)
for workflow_request in workflow_requests:
    print(workflow_request.id, workflow_request.status)
    print(workflow_request.current_approval_count, workflow_request.required_approval_count)
    if workflow_request.product is not None:
        print(workflow_request.product.external_product_id)

# Fetch a single page of requests initiated by the current user.
workflow_page = alation.data_product.get_workflow_requests(
    query_params=allie.DataProductWorkflowRequestParams(
        created_by_me=True,
        limit=25,
        offset=0,
    ),
)
```

The request's `id` corresponds to the `workflow_request_id` returned by publication
methods. Response `data_product_id`, `data_product_version_id`, and `marketplace_id`
are internal UUIDs. Use `product.external_product_id`, `product.data_product_version`,
and `external_marketplace_id` for external identifiers. The `target_kind` identifies
`data_product_version`, `agent`, or `feed`; `agent` and `feed` contain typed summaries
when present. Nullable values remain `None`. Timestamp strings become `datetime`
objects with their timezone preserved. `action_payload` remains a JSON/YAML string,
and `standards_evaluation` retains the API's dictionaries.

Invalid statuses, limits, or offsets raise `ValueError` before sending a request.
An unsupported query model raises `UnsupportedQueryParams`. Malformed response
shapes raise `ValueError`, and HTTP failures propagate as `requests.HTTPError`,
including failures on later pages.

#### Approve a Workflow Request

```python
approve_workflow_request(
    workflow_request_id: str,
    action_request: DataProductWorkflowActionRequest | None = None,
) -> JobDetails
```

Approves a request using
`POST /dps/integration/data-products/v1/workflow-requests/{workflow_request_id}/approve`
(no trailing slash). See the
[official approval endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md).
Use the workflow instance UUID returned by a publication method in
`result.workflow_request_id`, or the `id` from `get_workflow_requests`.
The authenticated user must have approval permission.

Omit `action_request` to send no request body. Pass
`DataProductWorkflowActionRequest(comment="...")` to attach a comment.
An unset or `None` comment serializes to `{}`. The SDK sends an empty string unchanged.

```python
approval_job = alation.data_product.approve_workflow_request(
    workflow_request_id="4459bebd-7f92-443d-b216-289148606301",
    action_request=allie.DataProductWorkflowActionRequest(
        comment="Reviewed the specification and marketplace standards.",
    ),
)
print(approval_job.status)  # successful
workflow = approval_job.result  # DataProductWorkflowRequest
print(workflow.status)  # approved or pending_approval
print(workflow.current_approval_count, workflow.required_approval_count)
```

The job's `successful` status means the approval call succeeded. The workflow can
remain `pending_approval` until all required approvals and steps are complete.
`result` uses the same nested models and timestamp conversion as workflow listing.
For agent targets, the approval response has `agent=None`. Use
`get_workflow_requests` to inspect the agent summary when available. Feed
targets include a typed `DataProductWorkflowFeedSummary` in `feed`.

Invalid UUID strings or non-string comments raise `InvalidPostBody` before HTTP.
An unsupported action body raises `UnsupportedPostBody`. Empty or non-object
success responses raise `ValueError`. API failures propagate as
`requests.HTTPError`, preserving the response (including 401, 403, 404, 422, 429,
and 500 errors).

### Checks, Search, and Permissions

```python
check_data_product_against_standards(data_product_check: DataProductCheck) -> list[DataProductCheckResultItem]
search_data_products_in_marketplace(
    marketplace_id: str,
    search_query: DataProductSearchQuery,
) -> DataProductSearchResponse
get_permissions(query_params: DataProductPermissionParams | None = None) -> list[DataProductPermission]
create_permission(permission: DataProductPermission) -> JobDetails
update_permission(permission: DataProductPermission) -> JobDetails
delete_permission(permission: DataProductPermission) -> JobDetails
get_user_permissions() -> list[DataProductPermission]
```

For a Domains standard, set `marketplace_id` and `product_id` on
`DataProductCheck` so Alation can load the product's stored domains.
For a Template field standard, set `key` to the field's `x-` identifier and
`oneOf` to its allowed options on `DataProductCheckStandard`. Include the
product's field value under the same `x-` identifier in
`DataProductSpecDefinition.extensions` or in the product definition dictionary.
The returned list contains one result per standard in submission order.
[Alation API documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/check_data_product)

Marketplace search returns the API's `results` wrapper and `search_id`. Each entry
in `results` contains a typed `product` and the API's `suggestion` string. When
there are no matches, `results` is an empty list and `search_id` is preserved.

```python
search_response = alation.data_product.search_data_products_in_marketplace(
    marketplace_id="finance:public",
    search_query=allie.DataProductSearchQuery(user_query="Which products contain sales data?"),
)
print(search_response.search_id)
for match in search_response.results:
    print(match.product.product_id, match.suggestion)
```

`get_permissions` lists role assignments. When filtering by subject, pass
`subject_type` and `subject_id` together. The same rule applies to `object_type`
and `object_id`. Use `get_user_permissions` for the authenticated user's
effective permissions. Creating, updating, or deleting an assignment requires
a `DataProductPermission` with both pairs and a `role`.

## Notes

- The create and update endpoints for products and marketplaces accept either JSON or YAML. Pass a typed model or `dict` for JSON, or pass a raw YAML string when you want the request body sent as `application/x-yaml`.
- Methods that accept `limit` and `offset` fetch all pages by default. Setting either bound, including `offset=0`, requests one page.
- `DataProductParams` and `DataMarketplaceParams` send `offset` as `skip`. The other paginated Data Products query models send `offset` directly.

## Examples

To run `examples/example_data_product.py`, copy `examples/config.sample.ini`
to `examples/config.ini` if needed and configure authentication in `[api]`.
Enable the desired switches in `[data_product_examples]` and set inputs in
`[data_product]`. The script runs enabled operations in order, with cleanup last.

Enable `FETCH_SPEC` in `[data_product_examples]` of `examples/config.ini` and set
`SPEC_ITEM_TYPE` in `[data_product]` to choose the schema to fetch.

Enable `DOWNLOAD_SPEC` in the same section to save the selected schema to
`{item_type}.yaml` in the working directory.

Enable `FETCH_EXAMPLE` in `[data_product_examples]` of `examples/config.ini` and set
`EXAMPLE_ITEM_TYPE` in `[data_product]` to print a product or marketplace example.

Enable `FETCH_A_SINGLE_DATA_PRODUCT` to retrieve `DATA_PRODUCT_ID` and log its
typed product ID, YAML, and JSON when available. Use `LIST_DATA_PRODUCTS`
with `GROUP_BY_PRODUCT=True` to request version summaries.

Enable `PARTIAL_UPDATE_DATA_PRODUCT` to apply the fields in
`DATA_PRODUCT_PARTIAL_UPDATE_JSON` to `DATA_PRODUCT_ID`. For example,
`{"chat_enabled": true}` enables chat across versions. To submit a complete
replacement instead, enable `UPDATE_DATA_PRODUCT` and set `UPDATED_CONTACT_EMAIL`
and a higher `UPDATED_DATA_PRODUCT_VERSION`.

Enable `CREATE_DATA_PRODUCT_SOURCE` in `[data_product_examples]` and set
`DATA_PRODUCT_ID` and the `DATA_PRODUCT_SOURCE` JSON object in `[data_product]`.
To create a product in the same run, also enable `CREATE_DATA_PRODUCT`.

Enable `UPDATE_DATA_PRODUCT_SYNC_CONFIG` in `[data_product_examples]` of
`examples/config.ini`. Set `DATA_PRODUCT_ID`, `AUTO_SYNC_ON_MDE`, and
`AUTO_EXPORT_ON_PUBLISH` in `[data_product]` to choose the product and settings.

Enable `BOOKMARK_DATA_PRODUCT` to bookmark `DATA_PRODUCT_ID` and
`LIST_BOOKMARKED_DATA_PRODUCTS` to list the user's bookmarks. Set
`BOOKMARKS_SHOW_PENDING_REVIEWS=True` to request pending review counts.
The example omits marketplace context. To request it in your own code, pass
`marketplace_id` to `BookmarkedDataProductParams`. Enable `UNBOOKMARK_DATA_PRODUCT`
to remove the bookmark during cleanup.

Enable `LIST_DATA_PRODUCT_NOTIFICATIONS` in `[data_product_examples]` of
`examples/config.ini` to list notifications for `DATA_PRODUCT_ID`. Use the
`NOTIFICATIONS_*` settings in `[data_product]` to choose filters and page bounds.

Enable `CREATE_DATA_PRODUCT_NOTIFICATION` in `[data_product_examples]` of
`examples/config.ini` to create a manual notification for `DATA_PRODUCT_ID`.
Use the `NOTIFICATION_*` settings in `[data_product]` to configure the request.
The sample creates an internal draft with email disabled. To list that draft
after creation, also enable `LIST_DATA_PRODUCT_NOTIFICATIONS` and set
`NOTIFICATIONS_VISIBILITY=internal`, `NOTIFICATIONS_ENTRY_TYPE=manual`, and
`NOTIFICATIONS_STATUS=draft`.

Enable `DELETE_DATA_PRODUCT_NOTIFICATION` in `[data_product_examples]` of
`examples/config.ini` to mark a notification as removed. Enable
`PERMANENTLY_DELETE_DATA_PRODUCT_NOTIFICATION` to permanently delete a removed
notification. Both switches use `NOTIFICATION_ID` from `[data_product]` unless
the same run creates a notification, in which case they use its ID. When both
switches are enabled, the example marks the notification as removed first.

Enable `FETCH_DATA_PRODUCT_NOTIFICATION_SETTINGS` in `[data_product_examples]` of
`examples/config.ini` to fetch the email settings for `DATA_PRODUCT_ID`.

Enable `UPDATE_DATA_PRODUCT_NOTIFICATION_SETTINGS` in the same section to update
the settings for `DATA_PRODUCT_ID`. Set the desired `NOTIFICATION_SETTINGS_*`
values in `[data_product]` and leave unused fields blank. The sample disables version
emails. When both switches are enabled, the example fetches the current settings
before applying the update.

Enable `LIST_DATA_PRODUCT_ACTIVE_DRAFTS` in `[data_product_examples]` of
`examples/config.ini` and set `DATA_PRODUCT_ID` in `[data_product]`. The example
uses `MARKETPLACE_ID` from the same section. A blank value lets Alation select
the marketplace when the tenant has exactly one.

Enable `LIST_RELATED_FEEDS` in `[data_product_examples]` of `examples/config.ini`
and set `DATA_PRODUCT_ID` in `[data_product]` to list that product's linked feeds.
The sample fetches all pages. To request one page, add `RELATED_FEEDS_LIMIT`
or `RELATED_FEEDS_OFFSET` to `[data_product]` with an integer value.

Enable `LIST_DATA_PRODUCT_REVIEWS` in `[data_product_examples]` of
`examples/config.ini` to list pending reviews for the authenticated user's
products. Set `REVIEWS_ITEMS_LIMIT` and `REVIEWS_INCLUDE_CONTRACT_ALERTS` in
`[data_product]` to configure the review item limit and contract alert filter.

Enable `TRIGGER_DRIFT_CHECK` in `[data_product_examples]` of `examples/config.ini`
and set `DATA_PRODUCT_ID` and `DATA_PRODUCT_VERSION` in `[data_product]` to run
a drift check.

To reproduce the HTTP 422 error, run
`example_errors/data_product/trigger_drift_check_immutable_version.py` with
`TRIGGER_DRIFT_CHECK_IMMUTABLE_VERSION` enabled in `[data_product_examples]` of
`example_errors/config.ini`. Set `DATA_PRODUCT_ID` and
`IMMUTABLE_DATA_PRODUCT_VERSION` in `[data_product]` to the external IDs of an
existing product and its archived or cancelled version.

Enable `LIST_WORKFLOW_REQUESTS` to list requests for `DATA_PRODUCT_ID` and
`MARKETPLACE_ID`. The example uses `WORKFLOW_STATUS`, `WORKFLOW_CREATED_BY_ME`,
`LIST_LIMIT`, and `WORKFLOW_OFFSET` to select one page.

With `APPROVE_WORKFLOW_REQUEST` enabled, the example first uses the request ID
returned by publication in the same run, then falls back to `WORKFLOW_REQUEST_ID`.
If neither ID is available and publication is disabled, the example requires
exactly one pending request from the listing. Set `WORKFLOW_APPROVAL_COMMENT`
to attach a comment or leave it blank to send no body.

Enable `FETCH_MARKETPLACE_ADMIN_STATS` in `[data_product_examples]` of
`examples/config.ini` and set `MARKETPLACE_ID` in `[data_product]` to log product
counts. To see how the SDK handles a blank identifier, enable
`FETCH_MARKETPLACE_ADMIN_STATS_INVALID_ID` in `[data_product_examples]` of
`example_errors/config.ini` and run
`example_errors/data_product/get_marketplace_admin_stats_invalid_id.py`.

To list workflow definitions, set `MARKETPLACE_ID` in `[data_product]` and enable
`LIST_MARKETPLACE_APPROVAL_WORKFLOWS` in `[data_product_examples]` of `examples/config.ini`.
To try a blank ID, enable `LIST_MARKETPLACE_APPROVAL_WORKFLOWS_INVALID_ID` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/get_marketplace_approval_workflows_invalid_id.py`.
This example raises `InvalidPostBody` locally before authentication.

To create a custom field, set `MARKETPLACE_ID` and the `MARKETPLACE_CUSTOM_FIELD`
JSON object in `[data_product]` of `examples/config.ini`. Enable
`CREATE_MARKETPLACE_CUSTOM_FIELD` in `[data_product_examples]` and run
`examples/example_data_product.py`. Each run with creation enabled sends a new POST.
Enable `LIST_MARKETPLACE_CUSTOM_FIELDS` to list the definitions and aggregation
rules after creation or independently.

To update an existing field, set `MARKETPLACE_ID`, `MARKETPLACE_CUSTOM_FIELD_ID`
and the `MARKETPLACE_CUSTOM_FIELD_UPDATE` JSON object in `[data_product]` of
`examples/config.ini`. Enable `UPDATE_MARKETPLACE_CUSTOM_FIELD` in
`[data_product_examples]` and run `examples/example_data_product.py`.
If creation is also enabled, the update uses the newly created field's UUID
instead of the configured ID. Listing runs between creation and update.

To delete a field during cleanup, set `MARKETPLACE_ID` and
`MARKETPLACE_CUSTOM_FIELD_ID` in `[data_product]` and enable
`DELETE_MARKETPLACE_CUSTOM_FIELD` in `[data_product_examples]`. This switch
defaults to `False`. To try the full lifecycle with a disposable field,
enable creation, listing, update, and deletion together. The script uses the
new field's UUID for both the update and deletion, even if an ID is configured.

To try a name longer than 255 characters, enable
`CREATE_MARKETPLACE_CUSTOM_FIELD_INVALID_NAME` in `[data_product_examples]` of
`example_errors/config.ini` and run
`example_errors/data_product/create_marketplace_custom_field_invalid_name.py`.
The example raises `InvalidPostBody` locally.

To try a blank marketplace ID, enable `LIST_MARKETPLACE_CUSTOM_FIELDS_INVALID_ID`
in `[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/get_marketplace_custom_fields_invalid_id.py`.

To try an invalid field UUID, enable `UPDATE_MARKETPLACE_CUSTOM_FIELD_INVALID_ID`
in `[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/update_marketplace_custom_field_invalid_id.py`.
The SDK raises `InvalidPostBody` before sending a request.

To test deletion with an invalid field UUID, enable
`DELETE_MARKETPLACE_CUSTOM_FIELD_INVALID_ID` in `[data_product_examples]` of
`example_errors/config.ini` and run
`example_errors/data_product/delete_marketplace_custom_field_invalid_id.py`.
The SDK raises `InvalidPostBody` locally and sends no DELETE.

To list domains, enable `LIST_MARKETPLACE_DOMAINS` in `[data_product_examples]`
of `examples/config.ini`. Set `MARKETPLACE_ID` and the `MARKETPLACE_DOMAIN_PARAMS`
JSON object in `[data_product]`. Use `{}` for the API defaults or
`{"use_spec_selection": true}` to display the marketplace's curated domains.

To try an invalid page size, enable `LIST_MARKETPLACE_DOMAINS_INVALID_LIMIT`
in `[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/get_marketplace_domains_invalid_limit.py`.
The SDK raises `ValueError` before sending a request.

To create a template, enable `CREATE_UI_PAGE_TEMPLATE` in `[data_product_examples]`
of `examples/config.ini`. Set `UI_PAGE_TEMPLATE_EXTERNAL_ID`, `UI_PAGE_TEMPLATE_NAME`
and `UI_PAGE_TEMPLATE_SPEC_PATH` in `[data_product]`. The example resolves the
YAML path relative to the configuration file and defaults to
`sample_ui_page_template.yaml`. Enable listing in the same run to see the new
template. Disable creation before rerunning with the same external ID.

To try an invalid external ID, enable `CREATE_UI_PAGE_TEMPLATE_INVALID_ID` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/create_ui_page_template_invalid_id.py`.
The SDK rejects the slash in `sales/overview` before sending a request.

To list UI page templates, enable `LIST_UI_PAGE_TEMPLATES` in
`[data_product_examples]` of `examples/config.ini`. Leave `UI_PAGE_TEMPLATE_TYPE`
blank in `[data_product]` for all templates, or set it to `data_product` or
`marketplace`.

To see why `product` is an invalid template type, enable
`LIST_UI_PAGE_TEMPLATES_INVALID_TYPE` in `[data_product_examples]` of
`example_errors/config.ini` and run
`example_errors/data_product/get_ui_page_templates_invalid_type.py`.

To fetch one template, enable `FETCH_UI_PAGE_TEMPLATE` in `[data_product_examples]`
of `examples/config.ini` and set `UI_PAGE_TEMPLATE_EXTERNAL_ID` in `[data_product]`.
Enable `CREATE_UI_PAGE_TEMPLATE` in the same run to fetch the template you just created.

To try a blank ID, enable `FETCH_UI_PAGE_TEMPLATE_INVALID_ID` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/get_ui_page_template_invalid_id.py`.

To update a template, enable `UPDATE_UI_PAGE_TEMPLATE` in `[data_product_examples]`
of `examples/config.ini`. Set `UI_PAGE_TEMPLATE_EXTERNAL_ID` in `[data_product]`
and supply `UI_PAGE_TEMPLATE_UPDATE_NAME`, `UI_PAGE_TEMPLATE_UPDATE_SPEC_PATH`
or both. The example resolves the YAML path relative to the configuration
file and omits blank settings. By default, enabling the switch changes only
the display name.

To try an unsupported page type, enable `UPDATE_UI_PAGE_TEMPLATE_INVALID_SPEC`
in `[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/update_ui_page_template_invalid_spec.py`.
The SDK rejects `product` before sending the update.

To delete a disposable template during cleanup, set `UI_PAGE_TEMPLATE_EXTERNAL_ID`
in `[data_product]` and enable `DELETE_UI_PAGE_TEMPLATE` in `[data_product_examples]`
of `examples/config.ini`. You can enable creation, listing, retrieval, update and
deletion in the same run. Deletion is disabled by default.

To try a blank ID, enable `DELETE_UI_PAGE_TEMPLATE_INVALID_ID` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/delete_ui_page_template_invalid_id.py`.
The SDK raises `InvalidPostBody` before sending a DELETE.

To publish a test agent, set `MARKETPLACE_ID` and `AGENT_REF` in `[data_product]`
of `examples/config.ini` and enable only `LIST_AGENT` in `[data_product_examples]`.
Optionally set `AGENT_LISTING_COMMENT` and `AGENT_LISTING_WORKFLOW_ID`.
The script logs the listing status or the workflow request ID.

To try an invalid agent UUID, enable `LIST_AGENT_INVALID_REF` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/list_agent_invalid_ref.py`. This raises
`InvalidPostBody` locally.

To browse agent listings, set `MARKETPLACE_ID` in `[data_product]` of
`examples/config.ini`, enable only `FETCH_AGENTS` in `[data_product_examples]`
and run `examples/example_data_product.py`. Edit `AGENT_LISTING_PARAMS` to
filter the results, for example `{"listing_status": "suspended", "limit": 10}`.

To try an invalid page size, enable `FETCH_AGENTS_INVALID_LIMIT` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/get_agents_invalid_limit.py`. A limit of 1001
raises `ValueError` before sending a GET.

To fetch an existing listing, set `MARKETPLACE_ID` and `AGENT_REF` in
`[data_product]` of `examples/config.ini`. Enable only `FETCH_AGENT` in
`[data_product_examples]` and run `examples/example_data_product.py`.
If you also enable `LIST_AGENT` and approval is required, the script stops
before the lookup. Run `FETCH_AGENT` alone after approval.

To try an invalid UUID, enable `FETCH_AGENT_INVALID_REF` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/get_agent_invalid_ref.py`. The SDK raises
`InvalidPostBody` before sending a GET.

To change an existing test listing, set `MARKETPLACE_ID`, `AGENT_REF` and
`AGENT_LISTING_STATUS` in `[data_product]` of `examples/config.ini`. Enable only
`UPDATE_AGENT_STATUS` in `[data_product_examples]`. The script logs both the
requested and applied statuses. If you also enable `LIST_AGENT` and approval
is required, the script stops before the update. After approval, run just
`UPDATE_AGENT_STATUS`.

To try a read-only status, enable `UPDATE_AGENT_STATUS_INVALID_STATUS` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/update_agent_status_invalid_status.py`.
The SDK rejects `overridden` locally.

To remove a test listing, set `MARKETPLACE_ID` and `AGENT_REF` in `[data_product]`
of `examples/config.ini`. Optionally set `AGENT_UNLISTING_WORKFLOW_ID`. Enable only
`REMOVE_AGENT` in `[data_product_examples]` and run `examples/example_data_product.py`.
The script logs the confirmation or the approval request ID.

To try an invalid workflow UUID, enable `REMOVE_AGENT_INVALID_WORKFLOW_ID` in
`[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/remove_agent_invalid_workflow_id.py`.
The SDK raises `InvalidPostBody` before sending a DELETE.

To inspect the available filters on an existing marketplace, set `MARKETPLACE_ID`
in `[data_product]` of `examples/config.ini` and enable only
`LIST_AVAILABLE_MARKETPLACE_FILTERS` in `[data_product_examples]`.
The script logs the effective mode and each filter's settings.

To try a blank marketplace ID, enable `LIST_AVAILABLE_MARKETPLACE_FILTERS_INVALID_ID`
in `[data_product_examples]` of `example_errors/config.ini` and run
`example_errors/data_product/get_available_marketplace_filters_invalid_id.py`.
The example raises `InvalidPostBody` locally.

### Validation Errors

Run the error examples from `example_errors/data_product` so scripts that read
`../config.ini` can find `example_errors/config.ini`. To try an empty product ID
on a partial update, enable `PARTIAL_UPDATE_DATA_PRODUCT_INVALID_ID` and run
`partial_update_data_product_invalid_id.py`.

For a validation-failure example, see `/example_errors/data_product/create_data_product_invalid_spec.py`.
For an unsupported schema item type, see `/example_errors/data_product/get_spec_invalid_item_type.py`
and enable `FETCH_SPEC_INVALID_ITEM_TYPE` in `example_errors/config.ini`.
For the corresponding download error example, see
`/example_errors/data_product/download_spec_invalid_item_type.py` and enable
`DOWNLOAD_SPEC_INVALID_ITEM_TYPE` in `example_errors/config.ini`.
To demonstrate validation of the example item type, see
`/example_errors/data_product/get_example_invalid_item_type.py` and enable
`FETCH_EXAMPLE_INVALID_ITEM_TYPE` in `example_errors/config.ini`.
For invalid bookmark identifier validation, see
`/example_errors/data_product/bookmark_data_product_invalid_id.py` and enable
`BOOKMARK_DATA_PRODUCT_INVALID_ID` in `example_errors/config.ini`.
For invalid bookmark page size validation, see
`/example_errors/data_product/get_bookmarked_data_products_invalid_limit.py`
and enable `LIST_BOOKMARKED_DATA_PRODUCTS_INVALID_LIMIT` in `example_errors/config.ini`.
For invalid notification page size validation, see
`/example_errors/data_product/get_data_product_notifications_invalid_limit.py`
and enable `LIST_DATA_PRODUCT_NOTIFICATIONS_INVALID_LIMIT` in `example_errors/config.ini`.
For manual notification title validation, see
`/example_errors/data_product/create_data_product_notification_invalid_title.py`
and enable `CREATE_DATA_PRODUCT_NOTIFICATION_INVALID_TITLE` in `example_errors/config.ini`.
For notification UUID validation before deletion, see
`/example_errors/data_product/delete_data_product_notification_invalid_id.py`
and enable `DELETE_DATA_PRODUCT_NOTIFICATION_INVALID_ID` in `example_errors/config.ini`.
For blank product ID validation when fetching notification settings, see
`/example_errors/data_product/get_data_product_notification_settings_invalid_id.py`
and enable `FETCH_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_ID` in `example_errors/config.ini`.
For invalid notification setting value validation, see
`/example_errors/data_product/update_data_product_notification_settings_invalid_value.py`
and enable `UPDATE_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_VALUE` in `example_errors/config.ini`.
For a missing product ID, see `/example_errors/data_product/unbookmark_data_product_missing_id.py`
and enable `UNBOOKMARK_DATA_PRODUCT_MISSING_ID` in `example_errors/config.ini`.
For an empty active-draft product ID, see
`/example_errors/data_product/get_data_product_active_drafts_invalid_product_id.py`
and enable `LIST_DATA_PRODUCT_ACTIVE_DRAFTS_INVALID_PRODUCT_ID` in `example_errors/config.ini`.
For invalid related feed page size validation, see
`/example_errors/data_product/get_related_feeds_invalid_limit.py`
and enable `LIST_RELATED_FEEDS_INVALID_LIMIT` in `example_errors/config.ini`.
For invalid review item limit validation, see
`/example_errors/data_product/get_data_product_reviews_invalid_items_limit.py`
and enable `LIST_DATA_PRODUCT_REVIEWS_INVALID_ITEMS_LIMIT` in `example_errors/config.ini`.
For invalid workflow status validation, see `/example_errors/data_product/get_workflow_requests_invalid_status.py`
and enable `LIST_WORKFLOW_REQUESTS_INVALID_STATUS` in `example_errors/config.ini`.
For invalid approval comment validation, see
`/example_errors/data_product/approve_workflow_request_invalid_comment.py`
and enable `APPROVE_WORKFLOW_REQUEST_INVALID_COMMENT` in `example_errors/config.ini`.
For source name validation, see
`/example_errors/data_product/create_data_product_source_invalid_name.py`
and enable `CREATE_DATA_PRODUCT_SOURCE_INVALID_NAME` in `example_errors/config.ini`.
For invalid sync setting validation, see
`/example_errors/data_product/update_data_product_sync_config_invalid_value.py`
and enable `UPDATE_DATA_PRODUCT_SYNC_CONFIG_INVALID_VALUE` in `example_errors/config.ini`.
