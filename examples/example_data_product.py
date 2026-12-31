"""Examples for every public method in the Data Products API.

Configure the ``config.ini`` file beside this script before running it:

- ``[api]``: ALATION_BASE_URL and either refresh-token or OAuth credentials.
- ``[data_product]``: schema and example item types, product/version/marketplace IDs, JSON spec definitions,
  update values, search text, pagination, bookmark, review and workflow filters,
  notification ID, content, creation options, list filters, and email settings,
  marketplace custom field definition, ID and changes, domain and listing filters, UI page template ID, name, YAML path, type filter and changes,
  agent UUID, listing and unlisting approval settings, agent listing filters and status, approval request ID and comment, and permission subject.
- ``[data_product_examples]``: switches selecting the examples to run.

HTTPS requests use the operating system's trusted certificates through Truststore.


Review the switches in config.sample.ini and disable operations you do not want
to run. Supply existing IDs for individual get/update examples.
Publishing requires a ready product version. Permission examples require an
existing test user or group with the configured subject ID.

Cleanup runs last. The cleanup switches control soft and permanent notification deletion,
bookmark removal, unpublishing, agent listing removal, and deletion of marketplace custom fields, UI page templates,
permissions, versions, products, and marketplaces. Enable cleanup switches only for disposable objects.
"""

import configparser
import json
import logging
import sys
from pathlib import Path
from typing import cast

import truststore

# Configure TLS before the SDK imports Requests.
truststore.inject_into_ssl()

import allie_sdk as allie  # noqa: E402


def approve_workflow(alation: allie.Alation, workflow_request_id: str, comment: str) -> bool:
    """Approve a workflow request and report whether all approvals are complete.

    Args:
        alation: Authenticated SDK client.
        workflow_request_id: UUID of the workflow to approve.
        comment: Approval comment, or an empty string to omit the request body.

    Returns:
        bool: Whether the workflow is approved after this request.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md
    """
    approval_job = alation.data_product.approve_workflow_request(
        workflow_request_id=workflow_request_id,
        action_request=allie.DataProductWorkflowActionRequest(comment=comment) if comment else None,
    )
    workflow = approval_job.result
    logging.info(
        f"Workflow request {workflow.id} is {workflow.status} with "
        f"{workflow.current_approval_count}/{workflow.required_approval_count} approvals."
    )
    return workflow.status == "approved"


def require_completed_publication_workflow(workflow_request_id: str | None) -> None:
    """Block dependent operations until publication or removal is approved.

    Args:
        workflow_request_id: ID of an incomplete workflow, or None when the next step can proceed.

    Returns:
        None.

    Raises:
        RuntimeError: If the workflow still needs approval.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md
    """
    if workflow_request_id:
        message = f"Workflow request {workflow_request_id} must be approved before continuing the lifecycle."
        logging.error(message)
        raise RuntimeError(message)


# ================================
# Define Logging Config
# ================================

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stdout,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logging.debug("Using the operating system trust store for HTTPS requests.")

# ================================
# Source Global Config
# ================================

config_path = Path(__file__).resolve().with_name("config.ini")
config = configparser.ConfigParser(interpolation=None)
logging.debug(f"Loading configuration from {config_path}.")
with config_path.open(encoding="utf-8") as config_file:
    config.read_file(config_file)

ALATION_USER_ID = config.get(section="api", option="ALATION_USER_ID", fallback=None)
ALATION_BASE_URL = config.get(section="api", option="ALATION_BASE_URL")
ALATION_API_REFRESH_TOKEN = config.get(section="api", option="ALATION_API_REFRESH_TOKEN", fallback=None)
ALATION_OAUTH_CLIENT_ID = config.get(section="api", option="ALATION_OAUTH_CLIENT_ID", fallback=None)
ALATION_OAUTH_CLIENT_SECRET = config.get(section="api", option="ALATION_OAUTH_CLIENT_SECRET", fallback=None)

data_product_settings = config["data_product"]
example_switches = config["data_product_examples"]

create_notification = example_switches.getboolean("CREATE_DATA_PRODUCT_NOTIFICATION", fallback=False)
remove_notification = example_switches.getboolean("DELETE_DATA_PRODUCT_NOTIFICATION", fallback=False)
purge_notification = example_switches.getboolean("PERMANENTLY_DELETE_DATA_PRODUCT_NOTIFICATION", fallback=False)
if create_notification and purge_notification and not remove_notification:
    message = "Enable DELETE_DATA_PRODUCT_NOTIFICATION before permanently deleting a notification created in this run."
    logging.error(message)
    raise ValueError(message)

DATA_PRODUCT_ID = data_product_settings["DATA_PRODUCT_ID"]
DATA_PRODUCT_VERSION = data_product_settings["DATA_PRODUCT_VERSION"]
MARKETPLACE_ID = data_product_settings["MARKETPLACE_ID"]

# ================================
# Create Session With Your Alation Instance
# ================================

if ALATION_OAUTH_CLIENT_ID and ALATION_OAUTH_CLIENT_SECRET:
    logging.info("Using OAuth client_credentials authentication")
    alation = allie.Alation(
        host=ALATION_BASE_URL,
        client_id=ALATION_OAUTH_CLIENT_ID,
        client_secret=ALATION_OAUTH_CLIENT_SECRET,
    )
else:
    logging.info("Using refresh token authentication")
    alation = allie.Alation(
        host=ALATION_BASE_URL,
        user_id=ALATION_USER_ID,
        refresh_token=ALATION_API_REFRESH_TOKEN,
    )

# ================================
# FETCH ITEM TYPE SCHEMA
# ================================

# Get the Alation data product, marketplace or template specification/schema

if example_switches.getboolean("FETCH_SPEC", fallback=False):
    item_type = data_product_settings.get("SPEC_ITEM_TYPE", fallback="product")
    schema_yaml = alation.data_product.get_spec(item_type=item_type)
    logging.info(f"Schema for {item_type}:\n{schema_yaml}")

# ================================
# DOWNLOAD ITEM TYPE SCHEMA
# ================================

# Download the Alation data product, marketplace or template specification/schema

if example_switches.getboolean("DOWNLOAD_SPEC", fallback=False):
    item_type = data_product_settings.get("SPEC_ITEM_TYPE", fallback="product")
    schema_bytes = alation.data_product.download_spec(item_type=item_type)
    schema_path = Path(f"{item_type}.yaml")
    schema_path.write_bytes(schema_bytes)
    logging.info(f"Saved the {item_type} schema to {schema_path.resolve()}.")

# ================================
# FETCH ITEM TYPE EXAMPLE
# ================================

# Get the Alation data product or marketplace example

if example_switches.getboolean("FETCH_EXAMPLE", fallback=False):
    example_item_type = data_product_settings.get("EXAMPLE_ITEM_TYPE", fallback="product")
    example_yaml = alation.data_product.get_example(item_type=example_item_type)
    logging.info(f"Example {example_item_type} definition:\n{example_yaml}")

# ================================
# Build Typed Specifications From Config
# ================================

# Nested dictionaries are converted into typed descriptions, delivery systems,
# record sets, schema fields, samples, data access entries, and metrics.
data_product_spec = allie.DataProductSpec(
    product=allie.DataProductSpecDefinition(
        productId=DATA_PRODUCT_ID,
        version=DATA_PRODUCT_VERSION,
        **json.loads(data_product_settings["DATA_PRODUCT_DEFINITION"]),
    )
)

marketplace_spec = allie.DataMarketplaceSpec(
    marketplace=allie.DataMarketplaceDefinition(
        marketplaceId=MARKETPLACE_ID,
        **json.loads(data_product_settings["MARKETPLACE_DEFINITION"]),
    )
)

# ================================
# CREATE DATA PRODUCT
# ================================

if example_switches.getboolean("CREATE_DATA_PRODUCT"):
    created_data_product = alation.data_product.create_data_product(data_product_spec=data_product_spec)
    logging.info(f"Create data product result: {created_data_product}")




# ================================
# ADD A SOURCE TO A DATA PRODUCT
# ================================

if example_switches.getboolean("CREATE_DATA_PRODUCT_SOURCE", fallback=False):
    source_job = alation.data_product.create_data_product_source(
        product_id=DATA_PRODUCT_ID,
        source=allie.DataProductSourceCreate(**json.loads(data_product_settings["DATA_PRODUCT_SOURCE"])),
    )
    logging.info(f"Added a source to data product '{DATA_PRODUCT_ID}'. Result is {source_job.result}.")

# ================================
# CHECK DATA PRODUCT
# ================================

if example_switches.getboolean("CHECK_DATA_PRODUCT_AGAINST_STANDARDS"):
    checked_product = alation.data_product.check_data_product_against_standards(
        data_product_check=allie.DataProductCheck(
            product_spec=data_product_spec,
            standards=[allie.DataProductCheckStandard.from_api_response(standard) for standard in json.loads(data_product_settings["CHECK_STANDARDS"])],
        )
    )
    logging.info(f"Standards check returned {len(checked_product)} result(s).")

# ================================
# FETCH A SINGLE DATA PRODUCT
# ================================

if example_switches.getboolean("FETCH_A_SINGLE_DATA_PRODUCT"):
    data_product = alation.data_product.get_data_product(data_product_id=DATA_PRODUCT_ID)
    logging.info(f"Fetched data product {data_product.product_id} version {data_product.version_id} with status {data_product.status}.")

    if data_product.spec is not None and data_product.spec.product is not None:
        logging.info(f"Product ID in the typed specification: {data_product.spec.product.productId}")
    if data_product.spec_yaml is not None:
        logging.info(f"Data product specification as YAML:\n{data_product.spec_yaml}")
    if data_product.spec_json is not None:
        logging.info(f"Data product specification as JSON:\n{json.dumps(data_product.spec_json, indent=2, ensure_ascii=False)}")

# ================================
# PARTIALLY UPDATE THE LATEST DATA PRODUCT VERSION
# ================================

# To enable Chat with Data, set DATA_PRODUCT_PARTIAL_UPDATE_JSON to {"chat_enabled": true}.
if example_switches.getboolean("PARTIAL_UPDATE_DATA_PRODUCT", fallback='{"chat_enabled": true}'):
    setting_changes_json = data_product_settings["DATA_PRODUCT_PARTIAL_UPDATE_JSON"]
    setting_changes = json.loads(setting_changes_json)
    partial_update = allie.DataProductVersionPartialUpdate(**setting_changes)
    partial_update_job = alation.data_product.partial_update_data_product(product_id=DATA_PRODUCT_ID, update=partial_update)
    logging.info(f"Partial update of data product '{DATA_PRODUCT_ID}' version '{partial_update_job.result.version_id}': {partial_update_job.status}")

# ================================
# CREATE A MANUAL DATA PRODUCT NOTIFICATION
# ================================

notification_id = data_product_settings.get("NOTIFICATION_ID")
if create_notification:
    notification_job = alation.data_product.create_data_product_notification(
        product_id=DATA_PRODUCT_ID,
        notification=allie.DataProductNotificationCreate(
            title=data_product_settings["NOTIFICATION_TITLE"],
            body=data_product_settings.get("NOTIFICATION_BODY") or None,
            visibility=data_product_settings.get("NOTIFICATION_VISIBILITY", fallback="internal"),
            urgent=data_product_settings.getboolean("NOTIFICATION_URGENT", fallback=False),
            send_email=data_product_settings.getboolean("NOTIFICATION_SEND_EMAIL") if data_product_settings.get("NOTIFICATION_SEND_EMAIL") else None,
            status=data_product_settings.get("NOTIFICATION_STATUS", fallback="draft"),
        ),
    )
    created_notification = notification_job.result
    notification_id = created_notification.id
    logging.info(f"Created notification {created_notification.id} for {DATA_PRODUCT_ID} with status {created_notification.status}.")

# ================================
# LIST DATA PRODUCT NOTIFICATIONS
# ================================

if example_switches.getboolean("LIST_DATA_PRODUCT_NOTIFICATIONS", fallback=False):
    notifications = alation.data_product.get_data_product_notifications(
        product_id=DATA_PRODUCT_ID,
        query_params=allie.DataProductNotificationParams(
            visibility=data_product_settings.get("NOTIFICATIONS_VISIBILITY") or None,
            entry_type=data_product_settings.get("NOTIFICATIONS_ENTRY_TYPE") or None,
            status=data_product_settings.get("NOTIFICATIONS_STATUS") or None,
            read=data_product_settings.getboolean("NOTIFICATIONS_READ") if data_product_settings.get("NOTIFICATIONS_READ") else None,
            limit=data_product_settings.getint("NOTIFICATIONS_LIMIT") if data_product_settings.get("NOTIFICATIONS_LIMIT") else None,
            offset=data_product_settings.getint("NOTIFICATIONS_OFFSET") if data_product_settings.get("NOTIFICATIONS_OFFSET") else None,
        ),
    )
    logging.info(f"Fetched {len(notifications)} matching notification(s) for {DATA_PRODUCT_ID}.")
    for notification in notifications:
        logging.info(f"{notification.ts_created}: {notification.title} ({notification.entry_type}, {notification.status})")

# ================================
# FETCH DATA PRODUCT NOTIFICATION SETTINGS
# ================================

if example_switches.getboolean("FETCH_DATA_PRODUCT_NOTIFICATION_SETTINGS", fallback=False):
    notification_settings = alation.data_product.get_data_product_notification_settings(product_id=DATA_PRODUCT_ID)
    logging.info(f"Notification settings for {DATA_PRODUCT_ID} are {notification_settings}.")

# ================================
# UPDATE DATA PRODUCT NOTIFICATION SETTINGS
# ================================

if example_switches.getboolean("UPDATE_DATA_PRODUCT_NOTIFICATION_SETTINGS", fallback=False):
    settings_update = allie.DataProductNotificationSettingsUpdate(
        auto_email_enabled=data_product_settings.getboolean("NOTIFICATION_SETTINGS_AUTO_EMAIL_ENABLED")
        if data_product_settings.get("NOTIFICATION_SETTINGS_AUTO_EMAIL_ENABLED") else None,
        email_on_drift=data_product_settings.getboolean("NOTIFICATION_SETTINGS_EMAIL_ON_DRIFT")
        if data_product_settings.get("NOTIFICATION_SETTINGS_EMAIL_ON_DRIFT") else None,
        email_on_version=data_product_settings.getboolean("NOTIFICATION_SETTINGS_EMAIL_ON_VERSION")
        if data_product_settings.get("NOTIFICATION_SETTINGS_EMAIL_ON_VERSION") else None,
        email_on_status_change=data_product_settings.getboolean("NOTIFICATION_SETTINGS_EMAIL_ON_STATUS_CHANGE")
        if data_product_settings.get("NOTIFICATION_SETTINGS_EMAIL_ON_STATUS_CHANGE") else None,
    )
    settings_job = alation.data_product.update_data_product_notification_settings(product_id=DATA_PRODUCT_ID, settings=settings_update)
    logging.info(f"Updated notification settings for {DATA_PRODUCT_ID} to {settings_job.result}.")


# ================================
# LIST DATA PRODUCTS
# ================================

if example_switches.getboolean("LIST_DATA_PRODUCTS"):
    data_products = alation.data_product.get_data_products(
        query_params=allie.DataProductParams(
            limit=data_product_settings.getint("LIST_LIMIT"),
            group_by_product=data_product_settings.getboolean("GROUP_BY_PRODUCT"),
        )
    )
    logging.info(f"Fetched {len(data_products)} data product row(s).")

# ================================
# BOOKMARK A DATA PRODUCT
# ================================

if example_switches.getboolean("BOOKMARK_DATA_PRODUCT", fallback=False):
    bookmark_job = alation.data_product.bookmark_data_product(product_id=DATA_PRODUCT_ID)
    logging.info(f"{DATA_PRODUCT_ID}: {bookmark_job.result['message']}")

# ================================ 
# LIST BOOKMARKED DATA PRODUCTS
# ================================

if example_switches.getboolean("LIST_BOOKMARKED_DATA_PRODUCTS", fallback=False):
    bookmarks = alation.data_product.get_bookmarked_data_products(
        query_params=allie.BookmarkedDataProductParams(
            # marketplace_id=data_product_settings.get("MARKETPLACE_ID", fallback="").strip() or None, # disabling since marketplace doesn't exist yet
            show_pending_reviews=data_product_settings.getboolean("BOOKMARKS_SHOW_PENDING_REVIEWS", fallback=False),
        )
    )
    logging.info(f"Found {len(bookmarks)} bookmarked data product(s).")
    for product in bookmarks:
        logging.info(f"{product.product_id} version {product.version_id} was bookmarked on {product.bookmarked_at}.")
        if product.bookmark_count is not None:
            logging.info(f"{product.bookmark_count} user(s) in the tenant bookmarked this product.")
        if product.pending_review_count is not None:
            logging.info(f"This product has {product.pending_review_count} pending review(s).")

# ================================
# FETCH A DATA PRODUCT VERSION
# ================================

if example_switches.getboolean("FETCH_DATA_PRODUCT_VERSION"):
    data_product_version = alation.data_product.get_data_product_version(
        product_id=DATA_PRODUCT_ID,
        version_id=DATA_PRODUCT_VERSION,
    )
    logging.info(f"Fetched version {data_product_version.version_id} with status {data_product_version.status}.")

    if data_product_version.spec is not None and data_product_version.spec.product is not None:
        logging.info(f"Version in the typed specification: {data_product_version.spec.product.version}")
    if data_product_version.spec_yaml is not None:
        logging.info(f"Data product version specification as YAML:\n{data_product_version.spec_yaml}")
    if data_product_version.spec_json is not None:
        logging.info(f"Data product version specification as JSON:\n{json.dumps(data_product_version.spec_json, indent=2, ensure_ascii=False)}")

# ================================
# UPDATE DATA PRODUCT VERSION STATUS
# ================================

if example_switches.getboolean("UPDATE_DATA_PRODUCT_VERSION_STATUS"):
    update_result = alation.data_product.update_data_product_version_status(
        product_id=DATA_PRODUCT_ID,
        version_id=DATA_PRODUCT_VERSION,
        data_product_version=allie.DataProductVersionStatusUpdate(status=data_product_settings["VERSION_STATUS"]),
    )
    updated_version = update_result.result
    logging.info(f"Version status update: {update_result.status}.")
    logging.info(f"Updated version {updated_version.version_id} to status {updated_version.status}.")

# ================================
# TRIGGER A DATA PRODUCT VERSION DRIFT CHECK
# ================================

if example_switches.getboolean("TRIGGER_DRIFT_CHECK", fallback=False):
    drift_check_job = alation.data_product.trigger_drift_check(
        product_id=DATA_PRODUCT_ID,
        version_id=DATA_PRODUCT_VERSION,
    )
    logging.info(f"Drift check completed with status {drift_check_job.status}, peer_created={drift_check_job.result.peer_created}.")


# ================================
# CREATE DATA MARKETPLACE
# ================================

if example_switches.getboolean("CREATE_DATA_MARKETPLACE"):
    create_marketplace_result = alation.data_product.create_data_marketplace(marketplace_spec=marketplace_spec)
    if create_marketplace_result is not None:
        logging.info(f"Create marketplace status: {create_marketplace_result.status}. Message: {create_marketplace_result.msg}")
    else:
        logging.info("Create marketplace request succeeded with an empty response.")

# ================================
# FETCH MARKETPLACE DETAILS
# ================================

if example_switches.getboolean("FETCH_MARKETPLACE_DETAILS"):
    marketplace = alation.data_product.get_data_marketplace(marketplace_id=MARKETPLACE_ID)
    logging.info(f"Fetched marketplace {marketplace.external_marketplace_id} with {marketplace.products_total} published product(s).")

# ================================
# LIST DATA MARKETPLACES
# ================================

if example_switches.getboolean("LIST_DATA_MARKETPLACES"):
    marketplaces = alation.data_product.get_data_marketplaces(
        query_params=allie.DataMarketplaceParams(limit=data_product_settings.getint("LIST_LIMIT")),
    )
    logging.info(f"Fetched {len(marketplaces)} marketplace(s).")

# ================================
# UPDATE DATA MARKETPLACE
# ================================

if example_switches.getboolean("UPDATE_DATA_MARKETPLACE"):
    marketplace_spec.marketplace.en.description = data_product_settings["UPDATED_MARKETPLACE_DESCRIPTION"]
    update_result = alation.data_product.update_data_marketplace(marketplace_spec=marketplace_spec)
    logging.info(f"Marketplace update status: {update_result.status}. Message: {update_result.msg}")

# ================================
# PUBLISH PRODUCT TO MARKETPLACE
# ================================

pending_publication_workflow_id = None
publish_data_product = example_switches.getboolean("PUBLISH_DATA_PRODUCT_TO_MARKETPLACE")
if publish_data_product:
    publication_job = alation.data_product.publish_data_product(
        marketplace_id=MARKETPLACE_ID,
        product_id=DATA_PRODUCT_ID,
        query_params=allie.DataProductPublishParams(version=DATA_PRODUCT_VERSION),
    )
    logging.info(f"Publish request status: {publication_job.status}")
    logging.info(f"Publish response: {publication_job.result.message}")
    pending_publication_workflow_id = publication_job.result.workflow_request_id
    logging.info(f"Approval workflow request ID: {pending_publication_workflow_id}")

# ================================
# GET WORKFLOW REQUESTS
# ================================

workflow_requests: list[allie.DataProductWorkflowRequest] = []
if example_switches.getboolean("LIST_WORKFLOW_REQUESTS", fallback=False):
    workflow_requests = alation.data_product.get_workflow_requests(
        query_params=allie.DataProductWorkflowRequestParams(
            data_product_id=DATA_PRODUCT_ID,
            marketplace_id=MARKETPLACE_ID,
            status=data_product_settings.get("WORKFLOW_STATUS", fallback="pending_approval") or None,
            created_by_me=data_product_settings.getboolean("WORKFLOW_CREATED_BY_ME", fallback=False),
            limit=data_product_settings.getint("LIST_LIMIT"),
            offset=data_product_settings.getint("WORKFLOW_OFFSET", fallback=0),
        )
    )
    logging.info(f"Fetched {len(workflow_requests)} workflow request(s).")
    for workflow_request in workflow_requests:
        logging.info(
            f"Workflow request {workflow_request.id}: {workflow_request.status}; "
            f"approvals {workflow_request.current_approval_count}/{workflow_request.required_approval_count}; "
            f"target {workflow_request.target_kind} {workflow_request.target_id}."
        )

# ================================
# APPROVE WORKFLOW REQUESTS
# ================================

# Set WORKFLOW_REQUEST_ID to approve an existing request by ID. The authenticated
# user must be an approver.
if example_switches.getboolean("APPROVE_WORKFLOW_REQUEST", fallback=False):
    workflow_request_id = pending_publication_workflow_id or data_product_settings.get("WORKFLOW_REQUEST_ID", fallback="").strip()
    if not workflow_request_id and not publish_data_product:
        pending_workflow_ids = [
            request.id for request in workflow_requests if request.id and request.status == "pending_approval"
        ]
        if len(pending_workflow_ids) != 1:
            message = "Set WORKFLOW_REQUEST_ID or list a single pending workflow request for this product and marketplace."
            logging.error(message)
            raise ValueError(message)
        workflow_request_id = pending_workflow_ids[0]

    if workflow_request_id:
        approval_comment = data_product_settings.get("WORKFLOW_APPROVAL_COMMENT", fallback="")
        workflow_approved = approve_workflow(alation, workflow_request_id, approval_comment)
        if workflow_approved and workflow_request_id == pending_publication_workflow_id:
            pending_publication_workflow_id = None
    else:
        logging.info("Publishing returned no approval workflow request.")

# ================================
# FETCH MARKETPLACE PRODUCT STATISTICS
# ================================

if example_switches.getboolean("FETCH_MARKETPLACE_ADMIN_STATS", fallback=False):
    statistics = alation.data_product.get_marketplace_admin_stats(marketplace_id=MARKETPLACE_ID)
    counts = statistics.product_counts
    logging.info(f"Marketplace {MARKETPLACE_ID} has {counts.total} products ({counts.listed} listed, {counts.warning} warning, {counts.suspended} suspended).")
    logging.info(f"Privacy modes: {counts.public} public, {counts.unrestricted} unrestricted, {counts.restricted} restricted.")
    affected = counts.owner_deactivated if counts.owner_deactivated is not None else "unavailable"
    logging.info(f"Listed or warning products with a missing or deactivated owner: {affected}.")

# ================================
# LIST MARKETPLACE APPROVAL WORKFLOWS
# ================================

if example_switches.getboolean("LIST_MARKETPLACE_APPROVAL_WORKFLOWS", fallback=False):
    workflows = alation.data_product.get_marketplace_approval_workflows(marketplace_id=MARKETPLACE_ID)
    logging.info(f"Approval workflows for {MARKETPLACE_ID} (total={len(workflows)})")
    for workflow in workflows:
        actions = ", ".join(workflow.action_types) or "none"
        logging.info(f"{workflow.name or workflow.id} (active={workflow.is_active}, actions={actions})")
        for step in workflow.steps:
            approvers = ", ".join(f"{item.approver_type} {item.approver_id}" for item in step.approvers) or "none"
            logging.info(f"Step {step.step_order} {step.step_name or step.id} (required approvals={step.required_approvals_count}, approvers={approvers})")

# ================================
# LIST MARKETPLACE DOMAINS
# ================================

if example_switches.getboolean("LIST_MARKETPLACE_DOMAINS", fallback=False):
    domains = alation.data_product.get_marketplace_domains(
        marketplace_id=MARKETPLACE_ID,
        query_params=allie.MarketplaceDomainParams(**json.loads(data_product_settings.get("MARKETPLACE_DOMAIN_PARAMS", "{}"))),
    )
    logging.info(f"Domains returned for marketplace {MARKETPLACE_ID} (count={len(domains)})")
    for domain in domains:
        domain_path = " / ".join([*domain.ancestor_titles, domain.name or f"Domain {domain.domain_id}"])
        logging.info(f"{domain_path} (ID {domain.domain_id}, group {domain.domain_ids}, visible products={domain.product_count})")

# ================================
# CREATE A MARKETPLACE CUSTOM FIELD
# ================================

custom_field_id = data_product_settings.get("MARKETPLACE_CUSTOM_FIELD_ID", "").strip()
if example_switches.getboolean("CREATE_MARKETPLACE_CUSTOM_FIELD", fallback=False):
    custom_field_job = alation.data_product.create_marketplace_custom_field(
        marketplace_id=MARKETPLACE_ID,
        custom_field=allie.MarketplaceCustomFieldCreate(**json.loads(data_product_settings["MARKETPLACE_CUSTOM_FIELD"])),
    )
    created_field = custom_field_job.result
    if not isinstance(created_field, allie.MarketplaceCustomField):
        raise TypeError("Expected a MarketplaceCustomField in the creation result.")
    custom_field_id = created_field.id
    logging.info(f"Created field {created_field.name} (ID {created_field.id}, type={created_field.type}) in marketplace {MARKETPLACE_ID}.")

# ================================
# LIST MARKETPLACE CUSTOM FIELDS
# ================================

if example_switches.getboolean("LIST_MARKETPLACE_CUSTOM_FIELDS", fallback=False):
    custom_fields = alation.data_product.get_marketplace_custom_fields(marketplace_id=MARKETPLACE_ID)
    logging.info(f"Custom fields for marketplace {MARKETPLACE_ID} (total={len(custom_fields)})")
    for custom_field in custom_fields:
        logging.info(f"{custom_field.name} (ID {custom_field.id}, type={custom_field.type}, related field ID={custom_field.related_field_id})")
        if custom_field.aggregation_rule is not None:
            rule = custom_field.aggregation_rule
            logging.info(f"Aggregation rule {rule.type} (params={rule.params})")

# ================================
# UPDATE A MARKETPLACE CUSTOM FIELD
# ================================

if example_switches.getboolean("UPDATE_MARKETPLACE_CUSTOM_FIELD", fallback=False):
    if not custom_field_id:
        message = "Set MARKETPLACE_CUSTOM_FIELD_ID or enable CREATE_MARKETPLACE_CUSTOM_FIELD to update a field."
        logging.error(message)
        raise ValueError(message)
    update_job = alation.data_product.update_marketplace_custom_field(
        marketplace_id=MARKETPLACE_ID,
        field_id=custom_field_id,
        custom_field=allie.MarketplaceCustomFieldUpdate(**json.loads(data_product_settings["MARKETPLACE_CUSTOM_FIELD_UPDATE"])),
    )
    updated_field = update_job.result
    if not isinstance(updated_field, allie.MarketplaceCustomField):
        raise TypeError("Expected a MarketplaceCustomField in the update result.")
    logging.info(f"Updated field {updated_field.name} (ID {updated_field.id}, type={updated_field.type}) in marketplace {MARKETPLACE_ID}.")

# ================================
# CREATE A UI PAGE TEMPLATE
# ================================

if example_switches.getboolean("CREATE_UI_PAGE_TEMPLATE", fallback=False):
    template_path = config_path.parent / data_product_settings["UI_PAGE_TEMPLATE_SPEC_PATH"]
    template_job = alation.data_product.create_ui_page_template(
        template=allie.UIPageTemplateCreate(
            external_id=data_product_settings["UI_PAGE_TEMPLATE_EXTERNAL_ID"],
            name=data_product_settings["UI_PAGE_TEMPLATE_NAME"],
            spec=template_path.read_text(encoding="utf-8"),
        ),
    )
    created_template = template_job.result
    if not isinstance(created_template, allie.UIPageTemplate):
        raise TypeError("Expected a UIPageTemplate in the creation result.")
    logging.info(f"Created {created_template.type} template {created_template.name} (ID {created_template.id}, external ID {created_template.external_id}).")

# ================================
# LIST UI PAGE TEMPLATES
# ================================

if example_switches.getboolean("LIST_UI_PAGE_TEMPLATES", fallback=False):
    template_type = cast(allie.UIPageTemplateType | None, data_product_settings.get("UI_PAGE_TEMPLATE_TYPE", "").strip() or None)
    templates = alation.data_product.get_ui_page_templates(query_params=allie.UIPageTemplateParams(type=template_type))
    logging.info(f"Fetched {len(templates)} UI page template(s).")
    for template in templates:
        logging.info(f"{template.name} ({template.external_id}, type={template.type}, created={template.ts_created.isoformat()})")

# ================================
# FETCH A UI PAGE TEMPLATE
# ================================

if example_switches.getboolean("FETCH_UI_PAGE_TEMPLATE", fallback=False):
    page_template = alation.data_product.get_ui_page_template(external_id=data_product_settings["UI_PAGE_TEMPLATE_EXTERNAL_ID"])
    panels = page_template.spec_json["template"].get("panels", {})
    logging.info(f"Fetched {page_template.name} ({page_template.external_id}, type={page_template.type}, updated={page_template.ts_updated.isoformat()})")
    for panel_name, components in panels.items():
        logging.info(f"{panel_name} contains {len(components)} component(s).")

# ================================
# UPDATE A UI PAGE TEMPLATE
# ================================

if example_switches.getboolean("UPDATE_UI_PAGE_TEMPLATE", fallback=False):
    new_template_name = data_product_settings.get("UI_PAGE_TEMPLATE_UPDATE_NAME", "").strip()
    new_template_path = data_product_settings.get("UI_PAGE_TEMPLATE_UPDATE_SPEC_PATH", "").strip()
    if not new_template_name and not new_template_path:
        message = "Set UI_PAGE_TEMPLATE_UPDATE_NAME or UI_PAGE_TEMPLATE_UPDATE_SPEC_PATH to update a template."
        logging.error(message)
        raise ValueError(message)

    template_changes = allie.UIPageTemplateUpdate()
    if new_template_name:
        template_changes.name = new_template_name
    if new_template_path:
        template_changes.spec = (config_path.parent / new_template_path).read_text(encoding="utf-8")
    template_update_job = alation.data_product.update_ui_page_template(
        external_id=data_product_settings["UI_PAGE_TEMPLATE_EXTERNAL_ID"],
        template=template_changes,
    )
    updated_template = template_update_job.result
    if not isinstance(updated_template, allie.UIPageTemplate):
        raise TypeError("Expected a UIPageTemplate in the update result.")
    logging.info(f"Updated {updated_template.type} template {updated_template.name} ({updated_template.external_id}, updated={updated_template.ts_updated.isoformat()})")

# ================================
# LIST AN AGENT IN A MARKETPLACE
# ================================

agent_ref = data_product_settings.get("AGENT_REF", "").strip()
pending_agent_workflow_id = None
if example_switches.getboolean("LIST_AGENT", fallback=False):
    listing_comment = data_product_settings.get("AGENT_LISTING_COMMENT", "") or None
    listing_workflow_id = data_product_settings.get("AGENT_LISTING_WORKFLOW_ID", "").strip() or None
    listing_action = None
    if listing_comment or listing_workflow_id:
        listing_action = allie.ListingActionBody(comment=listing_comment, workflow_id=listing_workflow_id)

    listing_job = alation.data_product.list_agent(marketplace_id=MARKETPLACE_ID, agent_ref=agent_ref, listing_action=listing_action)
    listing_result = listing_job.result
    if isinstance(listing_result, allie.AgentListingApplyResponse):
        logging.info(f"Agent {listing_result.agent_ref} has status {listing_result.status} in {MARKETPLACE_ID}. {listing_result.message}")
    elif isinstance(listing_result, allie.AgentListingWorkflowResponse):
        pending_agent_workflow_id = listing_result.workflow_request_id
        logging.info(f"Agent {agent_ref} awaits approval under workflow request {pending_agent_workflow_id}. {listing_result.message}")
    else:
        raise TypeError("Expected an applied agent listing or a workflow request.")

# ================================
# FETCH AGENT LISTINGS IN A MARKETPLACE
# ================================

if example_switches.getboolean("FETCH_AGENTS", fallback=False):
    agent_listings = alation.data_product.get_agents(
        marketplace_id=MARKETPLACE_ID,
        query_params=allie.AgentListingParams(**json.loads(data_product_settings.get("AGENT_LISTING_PARAMS", "{}"))),
    )
    logging.info(f"Found {len(agent_listings)} visible agent listings in {MARKETPLACE_ID}.")
    for agent_listing in agent_listings:
        agent_name = agent_listing.agent.name if agent_listing.agent is not None else agent_listing.name
        display_name = agent_name or "Unnamed agent"
        logging.info(f"{display_name} ({agent_listing.agent_ref}) has status {agent_listing.status}, updated {agent_listing.ts_updated.isoformat()}.")

# ================================
# FETCH A SINGLE AGENT LISTING
# ================================

if example_switches.getboolean("FETCH_AGENT", fallback=False):
    require_completed_publication_workflow(pending_agent_workflow_id)
    listing = alation.data_product.get_agent(marketplace_id=MARKETPLACE_ID, agent_ref=agent_ref)
    logging.info(f"Agent {listing.agent_ref} has status {listing.status} in {listing.external_marketplace_id} (updated {listing.ts_updated.isoformat()}).")
    if listing.agent is not None:
        logging.info(f"Agent {listing.agent.name} has tags {listing.agent.tags}.")
    for evaluation in listing.standards_evaluation or []:
        logging.info(f"Standard {evaluation.key} returned {evaluation.status} (passed={evaluation.passed}). {evaluation.explanation}")

# ================================
# UPDATE AN AGENT LISTING'S STATUS
# ================================

if example_switches.getboolean("UPDATE_AGENT_STATUS", fallback=False):
    require_completed_publication_workflow(pending_agent_workflow_id)
    requested_status = cast(allie.WritableAgentListingStatus, data_product_settings["AGENT_LISTING_STATUS"].strip())
    status_job = alation.data_product.update_agent_status(
        marketplace_id=MARKETPLACE_ID,
        agent_ref=agent_ref,
        status_update=allie.AgentListingStatusUpdate(status=requested_status),
    )
    updated_listing = status_job.result
    if not isinstance(updated_listing, allie.AgentListingDetail):
        raise TypeError("Expected an AgentListingDetail in the update result.")
    logging.info(f"Requested {requested_status} for agent {updated_listing.agent_ref} in {MARKETPLACE_ID}. Alation applied {updated_listing.status}.")
    for evaluation in updated_listing.standards_evaluation or []:
        logging.info(f"Standard {evaluation.key} returned {evaluation.status} (passed={evaluation.passed}). {evaluation.explanation}")

# ================================
# LIST AVAILABLE MARKETPLACE FILTERS
# ================================

if example_switches.getboolean("LIST_AVAILABLE_MARKETPLACE_FILTERS", fallback=False):
    available_filters = alation.data_product.get_available_marketplace_filters(marketplace_id=MARKETPLACE_ID)
    logging.info(f"Marketplace {MARKETPLACE_ID} uses filter mode {available_filters.mode}.")
    for marketplace_filter in available_filters.filters:
        logging.info(
            f"{marketplace_filter.name} ({marketplace_filter.type}, fieldId={marketplace_filter.fieldId}, source={marketplace_filter.source}) "
            f"enabled={marketplace_filter.enabled}, position={marketplace_filter.position}, options={marketplace_filter.options}"
        )

# ================================
# LIST ENABLED MARKETPLACE FILTERS
# ================================

if example_switches.getboolean("LIST_MARKETPLACE_FILTER_OPTIONS", fallback=False):
    filter_options = alation.data_product.get_marketplace_filter_options(marketplace_id=MARKETPLACE_ID)
    for group in filter_options.groups:
        logging.info(f"Marketplace filter '{group.name}' ({group.type}): {group.options}")

# ================================
# LIST PUBLISHED DATA PRODUCTS
# ================================

if example_switches.getboolean("LIST_PUBLISHED_DATA_PRODUCTS"):
    published_data_products = alation.data_product.get_published_data_products(
        marketplace_id=MARKETPLACE_ID,
        query_params=allie.PublishedDataProductParams(
            limit=data_product_settings.getint("LIST_LIMIT"),
            badge=json.loads(data_product_settings.get("PUBLISHED_PRODUCT_BADGES", "[]")),
            owner=json.loads(data_product_settings.get("PUBLISHED_PRODUCT_OWNERS", "[]")),
            custom_field=json.loads(data_product_settings.get("PUBLISHED_PRODUCT_CUSTOM_FIELDS", "[]")),
            count=data_product_settings.getboolean("PUBLISHED_PRODUCT_INCLUDE_VISIT_COUNTS", fallback=None),
        ),
    )
    logging.info(f"Fetched {len(published_data_products)} published product(s).")
    for product in published_data_products:
        if product.count is not None:
            logging.info(f"Product '{product.product_id}' has {product.count} marketplace page visits.")

# ================================
# LIST PUBLISHED DATA PRODUCT
# ================================

if example_switches.getboolean("FETCH_PUBLISHED_DATA_PRODUCT"):
    published_data_product_details = alation.data_product.get_published_data_product(
        marketplace_id=MARKETPLACE_ID,
        product_id=DATA_PRODUCT_ID,
    )
    logging.info(f"Fetched published product {published_data_product_details.product_id} version {published_data_product_details.version_id}.")

# ================================
# UPDATE DATA PRODUCT
# ================================

if example_switches.getboolean("UPDATE_DATA_PRODUCT"):
    data_product_spec.product.contactEmail = data_product_settings["UPDATED_CONTACT_EMAIL"]
    # we need to increase the version number otherwise we will receive an error
    data_product_spec.product.version = data_product_settings["UPDATED_DATA_PRODUCT_VERSION"]
    updated_data_product = alation.data_product.update_data_product(data_product_spec=data_product_spec)
    logging.info(f"Update data product result: {updated_data_product}")


# ================================
# LIST ACTIVE-DRAFT CANDIDATES
# ================================

if example_switches.getboolean("LIST_DATA_PRODUCT_ACTIVE_DRAFTS", fallback=False):
    active_drafts = alation.data_product.get_data_product_active_drafts(
        product_id=DATA_PRODUCT_ID,
        marketplace_id=MARKETPLACE_ID.strip() or None,
    )
    logging.info(f"Found {len(active_drafts.candidates)} active-draft candidate(s) in {active_drafts.marketplace_id}.")
    if active_drafts.resolved_version_id is not None:
        logging.info(f"Alation would select version {active_drafts.resolved_version_id}.")
    for candidate in active_drafts.candidates:
        logging.info(f"Candidate version {candidate.version_id} has status {candidate.status}.")


# ================================
# UPDATE DATA PRODUCT SYNC CONFIGURATION
# ================================

# Note: Sync settings require a semantic model source on this data product.

if example_switches.getboolean("UPDATE_DATA_PRODUCT_SYNC_CONFIG", fallback=False):
    sync_config_job = alation.data_product.update_data_product_sync_config(
        product_id=DATA_PRODUCT_ID,
        sync_config=allie.DataProductSyncConfigUpdate(
            auto_sync_on_mde=data_product_settings.getboolean("AUTO_SYNC_ON_MDE", fallback=True),
            auto_export_on_publish=data_product_settings.getboolean("AUTO_EXPORT_ON_PUBLISH", fallback=False),
        ),
    )
    logging.info(f"Updated sync configuration for {DATA_PRODUCT_ID}: {sync_config_job.result}")

# ================================
# UPDATE A PUBLISHED DATA PRODUCT (aka Publish Data Product Changes)
# ================================

r"""
Note: Once you call this endpoint successfully, an approval request workflow will be triggered. This one has to be 
approved and only then the new data product version will show up in the data marketplace.
"""

if example_switches.getboolean("UPDATE_PUBLISHED_DATA_PRODUCT"):
    require_completed_publication_workflow(pending_publication_workflow_id)
    publication_job = alation.data_product.update_published_data_product(
        marketplace_id=MARKETPLACE_ID,
        product_id=DATA_PRODUCT_ID,
        # query_params=allie.DataProductPublishParams(version=UPDATED_DATA_PRODUCT_VERSION),
        # this will automatically pick the latest version
    )

    pending_publication_workflow_id = publication_job.result.workflow_request_id
    logging.info(f"Publication update status: {publication_job.status}")
    logging.info(f"Publication update response: {publication_job.result.message}")
    logging.info(f"Approval workflow request ID: {pending_publication_workflow_id}")
    if pending_publication_workflow_id and approve_workflow(
            alation = alation, 
            workflow_request_id = pending_publication_workflow_id, 
            comment= "Contact email address updated."
        ):
        pending_publication_workflow_id = None


# ================================ 
# LIST OWNED PRODUCTS WITH PENDING REVIEWS
# ================================

if example_switches.getboolean("LIST_DATA_PRODUCT_REVIEWS", fallback=False):
    pending_reviews = alation.data_product.get_data_product_reviews(
        query_params=allie.DataProductReviewsParams(
            items_limit=data_product_settings.getint("REVIEWS_ITEMS_LIMIT", fallback=100),
            include_contract_alerts=data_product_settings.getboolean("REVIEWS_INCLUDE_CONTRACT_ALERTS", fallback=True),
        )
    )
    logging.info(f"Found {len(pending_reviews)} owned product(s) with pending reviews.")
    for product_reviews in pending_reviews:
        logging.info(f"{product_reviews.external_product_id} has {product_reviews.total_count} pending review item(s) and returned {product_reviews.count}.")
        for review in product_reviews.items:
            if isinstance(review, allie.DataProductContractReviewItem):
                logging.info(f"Version {review.external_version_id} has {review.count} open contract issue(s).")
            else:
                logging.info(f"Version {review.external_version_id} has a pending {review.type} peer revision ({review.target_id}).")

# ================================ 
# LIST FEEDS LINKED TO A DATA PRODUCT
# ================================

if example_switches.getboolean("LIST_RELATED_FEEDS", fallback=False):
    related_feeds = alation.data_product.get_related_feeds(
        external_product_id=DATA_PRODUCT_ID,
        query_params=allie.DataProductRelatedFeedsParams(
            limit=data_product_settings.getint("RELATED_FEEDS_LIMIT", fallback=None),
            offset=data_product_settings.getint("RELATED_FEEDS_OFFSET", fallback=None),
        ),
    )
    logging.info(f"Fetched {len(related_feeds)} visible feeds linked to {DATA_PRODUCT_ID}.")
    for feed in related_feeds:
        logging.info(f"Feed {feed.external_feed_id} has {feed.page_count} page(s).")

# ================================
# SEARCH PRODUCTS INSIDE A MARKETPLACE
# ================================

if example_switches.getboolean("SEARCH_PRODUCTS_INSIDE_A_MARKETPLACE"):
    search_response = alation.data_product.search_data_products_in_marketplace(
        marketplace_id=MARKETPLACE_ID,
        search_query=allie.DataProductSearchQuery(user_query=data_product_settings["SEARCH_QUERY"]),
    )
    logging.info(f"Marketplace search {search_response.search_id} returned {len(search_response.results)} product(s).")
    for search_result in search_response.results:
        logging.info(f"Matched product: {search_result.product.product_id}; suggestion: {search_result.suggestion}")

# ================================
# CREATE, FETCH, AND UPDATE PERMISSIONS
# ================================

permission = allie.DataProductPermission(
    subject_type=data_product_settings["PERMISSION_SUBJECT_TYPE"],
    subject_id=data_product_settings["PERMISSION_SUBJECT_ID"],
    object_type="data_product",
    object_id=DATA_PRODUCT_ID,
    role=data_product_settings["PERMISSION_ROLE"],
)

if example_switches.getboolean("CREATE_PERMISSION"):
    created_permission = alation.data_product.create_permission(permission=permission)
    logging.info(f"Create permission result: {created_permission}")

if example_switches.getboolean("FETCH_PERMISSIONS"):
    query_params = allie.DataProductPermissionParams(
        subject_type=permission.subject_type,
        subject_id=permission.subject_id,
        object_type=permission.object_type,
        object_id=permission.object_id,
    )
    permissions = alation.data_product.get_permissions(
        query_params=query_params
    )
    logging.info(f"Fetched {len(permissions)} permission assignment(s).")

if example_switches.getboolean("UPDATE_PERMISSION"):
    permission.role = data_product_settings["UPDATED_PERMISSION_ROLE"]
    updated_permission = alation.data_product.update_permission(permission=permission)
    logging.info(f"Update permission result: {updated_permission}")

if example_switches.getboolean("VIEW_EFFECTIVE_PERMISSIONS"):
    user_permissions = alation.data_product.get_user_permissions()
    logging.info(f"Authenticated user has {len(user_permissions)} data product permission assignment(s).")

# ================================
# CLEANUP AFTER ALL CREATE, GET, AND UPDATE EXAMPLES
# ================================


remove_notification = example_switches.getboolean("DELETE_DATA_PRODUCT_NOTIFICATION", fallback=False)
purge_notification = example_switches.getboolean("PERMANENTLY_DELETE_DATA_PRODUCT_NOTIFICATION", fallback=False)
if remove_notification or purge_notification:
    if not notification_id:
        message = "Set NOTIFICATION_ID or enable CREATE_DATA_PRODUCT_NOTIFICATION to run the deletion examples."
        logging.error(message)
        raise ValueError(message)
    if remove_notification:
        deletion_job = alation.data_product.delete_data_product_notification(DATA_PRODUCT_ID, notification_id)
        logging.info(f"Soft deletion of notification {notification_id}: {deletion_job.status}.")
    if purge_notification:
        deletion_job = alation.data_product.delete_data_product_notification(DATA_PRODUCT_ID, notification_id, permanent=True)
        logging.info(f"Permanent deletion of notification {notification_id}: {deletion_job.status}.")
if example_switches.getboolean("UNBOOKMARK_DATA_PRODUCT", fallback=False):
    unbookmark_job = alation.data_product.unbookmark_data_product(product_id=DATA_PRODUCT_ID)
    logging.info("Remove bookmark result for %s (%s) %s", DATA_PRODUCT_ID, unbookmark_job.status, unbookmark_job.msg)

if example_switches.getboolean("UNPUBLISH_PRODUCT_FROM_MARKETPLACE"):
    require_completed_publication_workflow(pending_publication_workflow_id)
    unpublication_job = alation.data_product.unpublish_data_product(
        marketplace_id=MARKETPLACE_ID,
        product_id=DATA_PRODUCT_ID,
    )
    logging.info(f"Unpublish request status: {unpublication_job.status}")
    logging.info(f"Unpublish response: {unpublication_job.result.message}")
    pending_publication_workflow_id = unpublication_job.result.workflow_request_id
    logging.info(f"Approval workflow request ID: {pending_publication_workflow_id}")
    if pending_publication_workflow_id and approve_workflow(alation, pending_publication_workflow_id, "No longer needed."):
        pending_publication_workflow_id = None

if example_switches.getboolean("REMOVE_AGENT", fallback=False):
    require_completed_publication_workflow(pending_agent_workflow_id)
    removal_job = alation.data_product.remove_agent(
        marketplace_id=MARKETPLACE_ID,
        agent_ref=agent_ref,
        workflow_id=data_product_settings.get("AGENT_UNLISTING_WORKFLOW_ID", "").strip() or None,
    )
    removal_result = removal_job.result
    if isinstance(removal_result, allie.MessageResponse):
        logging.info(f"Removed the listing for agent {agent_ref} from {MARKETPLACE_ID}. {removal_result.message}")
    elif isinstance(removal_result, allie.AgentListingWorkflowResponse):
        pending_agent_workflow_id = removal_result.workflow_request_id
        logging.info(f"Removal of agent listing {agent_ref} awaits approval under workflow request {pending_agent_workflow_id}. {removal_result.message}")
    else:
        raise TypeError("Expected a removal confirmation or a workflow request.")

if example_switches.getboolean("DELETE_MARKETPLACE_CUSTOM_FIELD", fallback=False):
    if not custom_field_id:
        message = "Set MARKETPLACE_CUSTOM_FIELD_ID or enable CREATE_MARKETPLACE_CUSTOM_FIELD to delete a field."
        logging.error(message)
        raise ValueError(message)
    deletion_job = alation.data_product.delete_marketplace_custom_field(
        marketplace_id=MARKETPLACE_ID,
        field_id=custom_field_id,
    )
    logging.info(f"Deletion of custom field {custom_field_id} from marketplace {MARKETPLACE_ID} was {deletion_job.status}.")

if example_switches.getboolean("DELETE_UI_PAGE_TEMPLATE", fallback=False):
    template_external_id = data_product_settings["UI_PAGE_TEMPLATE_EXTERNAL_ID"]
    deletion_job = alation.data_product.delete_ui_page_template(external_id=template_external_id)
    logging.info(f"Deletion of UI page template {template_external_id!r} was {deletion_job.status}.")

if example_switches.getboolean("DELETE_PERMISSION"):
    # Use the current role, including any change made by UPDATE_PERMISSION.
    deleted_permission = alation.data_product.delete_permission(permission=permission)
    logging.info(f"Delete permission result: {deleted_permission}")

delete_version = example_switches.getboolean("DELETE_DATA_PRODUCT_VERSION")
delete_product = example_switches.getboolean("DELETE_DATA_PRODUCT")
delete_marketplace = example_switches.getboolean("DELETE_DATA_MARKETPLACE")
if delete_version or delete_product or delete_marketplace:
    require_completed_publication_workflow(pending_publication_workflow_id)

if delete_version:
    deleted_version = alation.data_product.delete_data_product_version(
        product_id=DATA_PRODUCT_ID,
        version_id=DATA_PRODUCT_VERSION,
    )
    logging.info(f"Delete product version result: {deleted_version}")

if delete_product:
    deleted_product = alation.data_product.delete_data_product(product_id=DATA_PRODUCT_ID)
    logging.info(f"Delete product result: {deleted_product}")

if delete_marketplace:
    require_completed_publication_workflow(pending_agent_workflow_id)
    deleted_marketplace = alation.data_product.delete_data_marketplace(marketplace_id=MARKETPLACE_ID)
    logging.info(f"Delete marketplace result: {deleted_marketplace}")
