---
title: Data Products
parent: SDK Reference
---

# Data Products
{:.no_toc}

* TOC
{:toc}

The Data Products methods use the `/dps/integration/data-products/v1/` API namespace and cover:

- Data product CRUD
- Data product source creation
- JSON Schemas for products, marketplaces, and UI page templates
- Example YAML definitions for products and marketplaces
- Data product bookmark listing and removal
- Bookmarking and listing bookmarked data products
- Bookmarked data product listing
- Manual notification creation, notification listing and deletion, and notification settings
- Active-draft candidates for a data product
- Feeds linked to a data product
- Data product version management
- Data product sync configuration
- On-demand drift checks for data product versions
- Marketplace CRUD
- Publishing
- Pending reviews for owned products
- Approval workflow request listing and approval
- Standards checks
- Marketplace search
- Permission management

## Models

### Spec Models

Use `DataProductSpec` when creating or updating a data product. The SDK also accepts a raw `dict` or YAML `str`, but the typed model gives you payload validation before the request is sent.

Core product spec models:

| Model | Purpose |
|------|------|
| `DataProductSpec` | Wrapper for the top-level `product` block. |
| `DataProductSpecDefinition` | Main product definition including `productId`, `version`, owners, delivery systems, record sets, and metadata. |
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
| `DataProduct` | Data product returned by list, get, create, update, and version endpoints. |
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
| `MarketplaceFilterOptions` | Ordered enabled filter groups and the deprecated `badges` and `owners` lists. |
| `MarketplaceFilterGroup` | Domain, owner, badge, product name, or pick-list custom field group. |
| `ProductNameFilterOption` | Filter ID, display name, and number of listed products sharing the name. |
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
| `JobDetails` | Operation status returned by version status updates, marketplace creation and updates, publication, workflow approval, deletion, and permission methods. Version status updates store a `DataProduct` in `result`. Workflow approval stores a `DataProductWorkflowRequest` in `result`. Marketplace creation and updates store the API's success message in `msg`. |
| `DataProductMarketplaceAssociation` | Marketplace association entry attached to a `DataProduct`. |
| `DataProductVersion` | Updated version returned in `JobDetails.result` by `partial_update_data_product`. Includes display settings and release notes. |
<<<<<<< HEAD
| `DataProductVersionSummary` | Version summary returned when `group_by_product=True`. |
=======
| `DataProductVersionSummary` | Version summary returned by active-draft resolution or when `group_by_product=True`. |
>>>>>>> main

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
| `PublishedDataProductParams` | Pagination, badge, owner, pick-list custom field, and visit count options for `get_published_data_products`. |
| `DataProductPublishParams` | Optional `version` query parameter for publish/update-published calls. |
| `DataProductWorkflowRequestParams` | Optional product, marketplace, target, status, creator, and pagination filters for `get_workflow_requests`. |
| `DataProductWorkflowActionRequest` | Optional approval body with a nullable `comment` string. |
| `DataProductSyncConfigUpdate` | Request body for updating automatic sync and export settings. |
| `DataProductVersionStatusUpdate` | Request body for `update_data_product_version_status`. |
| `DataProductVersionPartialUpdate` | Optional fields to send to `partial_update_data_product`. |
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
get_data_products(query_params: DataProductParams = None) -> list[DataProduct]
create_data_product(data_product_spec: DataProductSpec | dict | str) -> DataProduct
update_data_product(data_product_spec: DataProductSpec | dict | str) -> DataProduct
partial_update_data_product(product_id: str, update: DataProductVersionPartialUpdate) -> JobDetails
<<<<<<< HEAD
get_data_product(data_product_id: str) -> DataProduct
=======
get_data_product(
    data_product_id: str,
    output_format: Literal["dataproduct", "yaml", "json"] = "dataproduct",
) -> DataProduct | str | dict[str, Any]
>>>>>>> main
delete_data_product(product_id: str) -> JobDetails
```

`get_data_product` returns a `DataProduct` with three specification fields.
The same fields are available on other product responses, including bookmarked
and published products.

| Field | Value |
|-------|-------|
| `spec` | A typed `DataProductSpec` built from the API's JSON specification when populated, or parsed from its YAML. If both are empty or absent, this field is `None`. |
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

<<<<<<< HEAD
Pass the external product ID and the settings you want to send. The SDK omits
unspecified fields and preserves `False`, empty strings, and explicit `None`
values. `None` is sent as JSON `null`.
=======
Pass the external product ID and at least one field to update. The SDK omits
unspecified fields and preserves `False`, empty strings, and explicit `None`
values. `None` is sent as JSON `null`. An empty update raises `InvalidPostBody`
before sending a request.
>>>>>>> main

| Fields | Scope |
|------|------|
| `status`, `release_notes`, `related_assets_enabled` | The latest version, which can differ from the version listed in a marketplace. |
| `chat_enabled`, `delivery_systems_enabled` | Every version, including the listed version. `delivery_systems_enabled` controls the visibility of the Get Data button. |

Pass a `DataProductVersionStatus` member when setting `status`. For example,
`DataProductVersionStatus.READY` sends `1` and `DataProductVersionStatus.DRAFT`
sends `0`. The API returns the updated `DataProductVersion` in `JobDetails.result`.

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

Pass the product's external ID to update its settings using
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

`update_data_product_version_status` returns `JobDetails` with the updated
`DataProduct` in `result`. The job's `status` describes the operation; the
product's `status` is `draft` or `ready`.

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
get_data_marketplaces(query_params: DataMarketplaceParams = None) -> list[DataMarketplace]
create_data_marketplace(marketplace_spec: DataMarketplaceSpec | dict | str) -> JobDetails | None
update_data_marketplace(marketplace_spec: DataMarketplaceSpec | dict | str) -> JobDetails
get_data_marketplace(
    marketplace_id: str,
    query_params: DataMarketplaceParams = None,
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

### Marketplace Filters

`get_marketplace_filter_options(marketplace_id)` returns `MarketplaceFilterOptions`.
Use `groups` to display the filters in the order configured by the marketplace
admin. With all filters enabled, Alation returns domains, owners, badges,
product names, then one group per pick-list custom field in alphabetical order.
The deprecated `badges` and `owners` lists are empty when their respective
group is disabled. Filter configuration controls
which options are offered. Product listings accept filter values independently
of that configuration. [Alation filter options API](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options)

The SDK represents each group as a `MarketplaceFilterGroup`. Check `group.type`
to decide how to read its options.

- `"domain"` (`DomainFilterGroup`) marks where to display the domain filter.
  `group.options` is `None`. Fetch domain choices and counts from
  `GET /dps/integration/data-products/v1/marketplace/{marketplace_id}/domains/`.
- `"productName"` (`ProductNameFilterGroup`) supplies a list of
  `ProductNameFilterOption` objects. Each option's `product_count` can exceed
  one when multiple products share a name.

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
    query_params: DataProductPublishParams = None,
) -> JobDetails
update_published_data_product(
    marketplace_id: str,
    product_id: str,
    query_params: DataProductPublishParams = None,
) -> JobDetails
unpublish_data_product(marketplace_id: str, product_id: str) -> JobDetails
bulk_publish_data_products(
    marketplace_id: str,
    bulk_publish_info: BulkPublishInfo,
) -> list[DataProduct]
```

`publish_data_product`, `update_published_data_product`, and `unpublish_data_product`
return `JobDetails`. Each job's `result` is a `DataProductPublicationResponse`
containing the API's `message` and `workflow_request_id`:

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
This endpoint sends `offset` directly; it does not map that field to `skip`.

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
    instance_id: str,
    action_request: DataProductWorkflowActionRequest | None = None,
) -> JobDetails
```

Approves a request using
`POST /dps/integration/data-products/v1/workflow-requests/{instance_id}/approve`
(no trailing slash). See the
[official approval endpoint documentation](https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md).
Use the workflow instance UUID returned by a publication method in
`result.workflow_request_id`, or the `id` from `get_workflow_requests`.
The authenticated user must have approval permission.

Omit `action_request` to send no request body. Pass
`DataProductWorkflowActionRequest(comment="...")` to attach a comment.
An unset or `None` comment serializes to `{}`; an empty string is sent unchanged.

```python
approval_job = alation.data_product.approve_workflow_request(
    instance_id="4459bebd-7f92-443d-b216-289148606301",
    action_request=allie.DataProductWorkflowActionRequest(
        comment="Reviewed the specification and marketplace standards.",
    ),
)
print(approval_job.status)  # successful
workflow = approval_job.result  # DataProductWorkflowRequest
print(workflow.status)  # approved or pending_approval
print(workflow.current_approval_count, workflow.required_approval_count)

# Alternatively, approve without attaching a comment:
# approval_job = alation.data_product.approve_workflow_request(instance_id=workflow_id)
```

The job's `successful` status means the approval call succeeded. The workflow can
remain `pending_approval` until all required approvals and steps are complete.
`result` uses the same nested models and timestamp conversion as workflow listing.
For agent targets, the approval response has `agent=None`; the API requires
`GET /workflow-requests/{instance_id}` to retrieve agent details. Feed targets
include a typed `DataProductWorkflowFeedSummary` in `feed`.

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
get_permissions(query_params: DataProductPermissionParams = None) -> list[DataProductPermission]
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

## Notes

- The create and update endpoints for products and marketplaces accept either JSON or YAML. Pass a typed model or `dict` for JSON, or pass a raw YAML string when you want the request body sent as `application/x-yaml`.
- Product, marketplace, and workflow request list methods auto-paginate only when you do not set `limit` or `offset`.
- General product and marketplace query models map `offset` to the query-string key `skip`. Bookmarks and workflow requests use `offset`.

## Examples

See `/examples/example_data_product.py`.

Enable `FETCH_SPEC` in `[data_product_examples]` of `examples/config.ini` and set
`SPEC_ITEM_TYPE` in `[data_product]` to choose the schema to fetch.

Enable `DOWNLOAD_SPEC` in the same section to save the selected schema to
`{item_type}.yaml` in the working directory.

Enable `FETCH_EXAMPLE` in `[data_product_examples]` of `examples/config.ini` and set
`EXAMPLE_ITEM_TYPE` in `[data_product]` to print a product or marketplace example.

Enable `CREATE_DATA_PRODUCT_SOURCE` in `[data_product_examples]` and set
`DATA_PRODUCT_ID` and the `DATA_PRODUCT_SOURCE` JSON object in `[data_product]`.
To create a product in the same run, also enable `CREATE_DATA_PRODUCT`.
Enable `UPDATE_DATA_PRODUCT_SYNC_CONFIG` in `[data_product_examples]` of
`examples/config.ini`. Set `DATA_PRODUCT_ID`, `AUTO_SYNC_ON_MDE`, and
`AUTO_EXPORT_ON_PUBLISH` in `[data_product]` to choose the product and settings.
Enable `BOOKMARK_DATA_PRODUCT` in `[data_product_examples]` of
`examples/config.ini` and set `DATA_PRODUCT_ID` in `[data_product]` to bookmark
a product. Enable `LIST_BOOKMARKED_DATA_PRODUCTS` in the same run to see the
current user's bookmarks after the POST.

Enable `LIST_BOOKMARKED_DATA_PRODUCTS` in `[data_product_examples]` of
`examples/config.ini` to list the authenticated user's bookmarked products.
Use `BOOKMARKS_MARKETPLACE_ID` and `BOOKMARKS_SHOW_PENDING_REVIEWS` in
`[data_product]` to request marketplace context and pending review counts.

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
Enable `UNBOOKMARK_DATA_PRODUCT` in `[data_product_examples]` to remove the
authenticated user's bookmark for the product specified by `DATA_PRODUCT_ID`
in `[data_product]`.
Enable `LIST_DATA_PRODUCT_ACTIVE_DRAFTS` in `[data_product_examples]` of
`examples/config.ini` and set `DATA_PRODUCT_ID` in `[data_product]`. The example
uses `MARKETPLACE_ID` from the same section. A blank value lets Alation select
the marketplace when the tenant has exactly one.
Enable `LIST_RELATED_FEEDS` in `[data_product_examples]` of `examples/config.ini`
and set `DATA_PRODUCT_ID` in `[data_product]` to list that product's linked feeds.
Set `RELATED_FEEDS_LIMIT` or `RELATED_FEEDS_OFFSET` to request a single page.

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

Enable `LIST_WORKFLOW_REQUESTS` in `[data_product_examples]` of `examples/config.ini`
and configure the `WORKFLOW_*` filters in `[data_product]`. Defaults and available
switches are listed in `examples/config.sample.ini`.

Enable `APPROVE_WORKFLOW_REQUEST` and set `WORKFLOW_REQUEST_ID` in `[data_product]`
to run the approval example. Set `WORKFLOW_APPROVAL_COMMENT` to attach a comment,
or leave it blank to send no body.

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
