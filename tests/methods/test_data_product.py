"""Tests for the Data Products API methods.

Validation tests use cast on deliberately invalid inputs. This preserves the
runtime values while keeping the rest of each call type-checked.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from typing import Any, Literal, cast
from urllib.parse import parse_qs, urlsplit

import pytest
import requests
import yaml
from requests_mock import Mocker

import allie_sdk as allie
from allie_sdk.core.custom_exceptions import InvalidPostBody, UnsupportedPostBody, UnsupportedQueryParams
from allie_sdk.methods.data_product import AlationDataProduct
from allie_sdk.models.data_product_model import (
    DataMarketplace,
    DataMarketplaceDefinition,
    DataMarketplaceLanguage,
    DataMarketplaceParams,
    DataMarketplaceSpec,
    DataProduct,
    DataProductCheck,
    DataProductCheckStandard,
    DataProductDescription,
    DataProductParams,
    DataProductPermission,
    DataProductPermissionParams,
    DataProductPublishParams,
    DataProductRecordSet,
    DataProductRecordSetField,
    DataProductSearchQuery,
    DataProductSpec,
    DataProductSpecDefinition,
    DataProductSyncConfigUpdate,
    DataProductVersionStatusUpdate,
    DataProductWorkflowActionRequest,
    DataProductWorkflowFeedSummary,
    DataProductWorkflowRequest,
    DataProductWorkflowRequestParams,
    PublishedDataProductParams,
)
from allie_sdk.models.job_model import JobDetails

DATA_PRODUCT_PATH = "/dps/integration/data-products/v1/data-product"
PRODUCT_REVIEWS_PATH = "/dps/integration/data-products/v1/data-product/review"
NOTIFICATIONS_PATH = "/dps/integration/data-products/v1/data-product/finance:sales/notifications"
NOTIFICATION_SETTINGS_PATH = "/dps/integration/data-products/v1/data-product/finance:sales/notification-settings"
NOTIFICATION_ID = "4459bebd-7f92-443d-b216-289148606301"
BOOKMARKS_PATH = "/dps/integration/data-products/v1/data-product/bookmarks/"
MARKETPLACE_ADMIN_STATS_PATH = "/dps/integration/data-products/v1/marketplace/finance:public/admin/stats/"
MARKETPLACE_WORKFLOWS_PATH = "/dps/integration/data-products/v1/marketplace/finance:public/workflows"
MARKETPLACE_CUSTOM_FIELDS_PATH = "/dps/integration/data-products/v1/marketplace/finance:public/custom-fields/"
MARKETPLACE_CUSTOM_FIELD_ID = "4459bebd-7f92-443d-b216-289148606301"
MARKETPLACE_CUSTOM_FIELD_PATH = f"{MARKETPLACE_CUSTOM_FIELDS_PATH}{MARKETPLACE_CUSTOM_FIELD_ID}/"
MARKETPLACE_DOMAINS_PATH = "/dps/integration/data-products/v1/marketplace/finance:public/domains/"
AGENT_REF = "f753782e-3206-4b60-9ecf-8bd568f504eb"
AGENT_LISTINGS_PATH = "/dps/integration/data-products/v1/marketplace/finance:public/agent/"
AGENT_LISTING_PATH = f"{AGENT_LISTINGS_PATH}{AGENT_REF}/"
AGENT_LISTING_DETAIL = {
    "target_kind": "agent",
    "target_id": AGENT_REF,
    "agent_ref": AGENT_REF,
    "external_marketplace_id": "finance:public",
    "status": "suspended",
    "ts_created": "2026-12-02T12:00:00Z",
    "ts_updated": "2026-12-03T14:30:00+01:00",
    "name": None,
    "agent": None,
    "standards_evaluation": None,
    "standards_checked_at": None,
}
AGENT_SUMMARY = {
    "id": AGENT_REF,
    "name": "Sales assistant",
    "description": "Answers questions about sales.",
    "prompt": None,
    "tags": ["sales"],
    "owner_user_id": None,
    "owner_tenant_user_id": None,
    "created_at": "2026-12-01T11:00:00Z",
    "updated_at": "2026-12-02T12:30:00+01:00",
}
STANDARD_EVALUATION = {"check": "required", "explanation": "Missing owner.", "key": "owner", "passed": True, "type": "metadata", "status": "fail"}
AGENT_LISTING_WITH_METADATA = {
    **AGENT_LISTING_DETAIL,
    "status": "warning",
    "name": AGENT_SUMMARY["name"],
    "agent": AGENT_SUMMARY,
    "standards_evaluation": [STANDARD_EVALUATION],
    "standards_checked_at": "2026-12-03T14:29:55+01:00",
}
AVAILABLE_MARKETPLACE_FILTERS_PATH = "/dps/integration/data-products/v1/marketplace/finance:public/filter-options/available"
UI_PAGE_TEMPLATES_PATH = "/dps/integration/data-products/v1/templates/"
UI_PAGE_TEMPLATE_PATH = f"{UI_PAGE_TEMPLATES_PATH}sales:overview/"
UI_PAGE_TEMPLATE_PAYLOAD = {"external_id": "sales:overview", "name": "Sales overview", "spec": "template:\n  type: marketplace\n"}
UI_PAGE_TEMPLATE_RESPONSE = {
    **UI_PAGE_TEMPLATE_PAYLOAD,
    "id": "4459bebd-7f92-443d-b216-289148606301",
    "type": "marketplace",
    "spec_json": {"template": {"type": "marketplace"}},
    "ts_created": "2026-12-02T12:00:00Z",
    "ts_updated": "2026-12-03T14:30:00+01:00",
}
ACTIVE_DRAFTS_PATH = "/dps/integration/data-products/v1/data-product/last-quarter-sales/active-drafts/"
RELATED_FEEDS_PRODUCT_ID = "finance:sales#quarter"
RELATED_FEEDS_PATH = "/dps/integration/data-products/v1/data-product/finance:sales%23quarter/related-feeds/"
SPEC_PATH = "/dps/integration/data-products/v1/specs/"
EXAMPLE_PATH = "/dps/integration/data-products/v1/tools/examples/"
DRIFT_CHECK_PATH = "/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/version/1.0.0/drift-check"


def build_product_review_summary(external_product_id: str) -> dict[str, Any]:
    """Build an API response row with one pending peer revision.

    Args:
        external_product_id: External identifier of the product.

    Returns:
        Product review summary ready to include in a page response.
    """
    return {
        "external_product_id": external_product_id,
        "name": None,
        "count": 1,
        "total_count": 2,
        "items": [
            {
                "type": "enrichment",
                "created_at": "2026-11-30T10:00:00Z",
                "target_id": "4459bebd-7f92-443d-b216-289148606301",
                "external_product_id": external_product_id,
                "product_name": None,
                "version_id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
                "external_version_id": "1.0.0",
            }
        ],
    }


def build_notification(notification_id: str) -> dict[str, Any]:
    """Build an API notification with nullable fields and ISO timestamps.

    Args:
        notification_id: UUID to return in the response.

    Returns:
        Notification response fields.
    """
    return {
        "id": notification_id,
        "external_version_id": "1.0.0",
        "peer_id": None,
        "entry_type": "version_published",
        "title": "New version available",
        "body": None,
        "visibility": "consumer",
        "source": "system",
        "status": "active",
        "send_email": None,
        "urgent": True,
        "email_sent": True,
        "email_sent_at": "2026-11-30T10:30:00+01:00",
        "is_read": False,
        "created_by": None,
        "ts_created": "2026-11-30T09:00:00Z",
        "ts_updated": "2026-11-30T09:30:00.123Z",
    }


def build_data_product_spec() -> DataProductSpec:
    return DataProductSpec(
        product=DataProductSpecDefinition(
            productId="finance:last_quarter_sales",
            version="1.0.0",
            contactEmail="ann@example.com",
            contactName="Ann",
            en=DataProductDescription(
                name="Last Quarter Sales",
                description="Data about last quarter sales",
            ),
            recordSets={
                "sales": DataProductRecordSet(
                    name="sales",
                    schema=[
                        DataProductRecordSetField(
                            name="month",
                            type="date",
                        )
                    ],
                )
            },
        )
    )


def build_marketplace_spec() -> DataMarketplaceSpec:
    return DataMarketplaceSpec(
        marketplace=DataMarketplaceDefinition(
            marketplaceId="finance:public",
            contactName="Allie",
            contactEmail="allie@example.com",
            en=DataMarketplaceLanguage(
                name="Finance Marketplace",
                description="Products for finance.",
            ),
        )
    )


def build_permission() -> DataProductPermission:
    return DataProductPermission(
        subject_type="user",
        subject_id="42",
        object_type="data_product",
        object_id="finance:last_quarter_sales",
        role="product_viewer",
    )


class TestDataProductMethods:
    def setup_method(self) -> None:
        """Create a fresh Data Products client for each test.

        Returns:
            None. Stores the client on the test instance.
        """
        self.mock_data_product = AlationDataProduct(
            access_token="test-token",
            session=requests.session(),
            host="https://test.com",
        )

    @pytest.mark.parametrize(
        "catalog_fields",
        [{}, {"catalog_object_id": 42, "catalog_object_type": "semantic_model", "ds_id": 7}],
    )
    def test_create_data_product_source(self, requests_mock: Mocker, catalog_fields: dict[str, Any]) -> None:
        """Send the source payload and map the HTTP 201 response to a job result.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            catalog_fields: Optional linkage fields to include in the request.

        Returns:
            None. Checks the exact URL, authentication, JSON body, and typed result.
        """
        source_fields = {"source_name": "SV_SALES_ANALYSIS", "source_provider": "snowflake", "source_type": "semantic_view"}
        payload = {**source_fields, **catalog_fields}
        source_id = "4459bebd-7f92-443d-b216-289148606301"
        internal_product_id = "87738a62-e0c6-4968-85f8-ee51a69bb4ca"
        response_fields = {
            "id": source_id,
            "data_product_id": internal_product_id,
            "catalog_object_id": None,
            "catalog_object_type": None,
            "ds_id": None,
            **payload,
        }
        url = "https://test.com/dps/integration/data-products/v1/data-product/finance:sales%231/sources"
        request = requests_mock.post(
            url,
            status_code=201,
            json={**response_fields, "ts_created": "2026-12-14T10:00:00.123456Z", "ts_updated": "2026-12-14T11:00:00+01:00"},
        )

        source = allie.DataProductSourceCreate(
            source_name=source_fields["source_name"],
            source_provider=source_fields["source_provider"],
            source_type=source_fields["source_type"],
            **catalog_fields,
        )
        job = self.mock_data_product.create_data_product_source("finance:sales#1", source)

        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert job.msg == ""
        assert isinstance(job.result, allie.DataProductSourceResponse)
        assert asdict(job.result) == {
            **response_fields,
            "ts_created": datetime.fromisoformat("2026-12-14T10:00:00.123456+00:00"),
            "ts_updated": datetime.fromisoformat("2026-12-14T11:00:00+01:00"),
        }
        assert job.result.ts_updated.isoformat() == "2026-12-14T11:00:00+01:00"
        assert request.call_count == 1
        assert request.last_request is not None
        assert request.last_request.url == url
        assert request.last_request.headers["TOKEN"] == "test-token"
        assert request.last_request.headers["Content-Type"].startswith("application/json")
        assert request.last_request.json() == payload

    @pytest.mark.parametrize("product_id", [None, "", " ", 42])
    def test_create_data_product_source_rejects_invalid_product_id(self, requests_mock: Mocker, product_id: object) -> None:
        """Reject invalid external product IDs before sending a request.

        Args:
            requests_mock: Fixture that records outgoing requests.
            product_id: Invalid external product identifier.

        Returns:
            None. Checks for a local validation error and no HTTP calls.
        """
        source = allie.DataProductSourceCreate(source_name="SV_SALES_ANALYSIS", source_provider="snowflake", source_type="semantic_view")
        with pytest.raises(InvalidPostBody, match="product_id"):
            self.mock_data_product.create_data_product_source(cast(str, product_id), source)
        assert not requests_mock.called

    def test_create_data_product_source_rejects_wrong_body(self, requests_mock: Mocker) -> None:
        """Require a source creation model before sending the request.

        Args:
            requests_mock: Fixture that records outgoing requests.

        Returns:
            None. Checks for an unsupported body error and no HTTP calls.
        """
        with pytest.raises(UnsupportedPostBody, match="DataProductSourceCreate"):
            self.mock_data_product.create_data_product_source("finance:sales", cast(allie.DataProductSourceCreate, {}))
        assert not requests_mock.called

    @pytest.mark.parametrize("status_code", [403, 404, 422, 429])
    def test_create_data_product_source_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Keep HTTP failures available to callers.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Error status returned by the endpoint.

        Returns:
            None. Confirms the response is available on the HTTP error.
        """
        requests_mock.post(
            "/dps/integration/data-products/v1/data-product/finance:sales/sources",
            status_code=status_code,
            json={"detail": [{"loc": ["body", "source_name"], "msg": "Invalid", "type": "value_error"}]} if status_code == 422 else {"detail": "Rejected"},
        )
        source = allie.DataProductSourceCreate(source_name="SV_SALES_ANALYSIS", source_provider="snowflake", source_type="semantic_view")

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.create_data_product_source("finance:sales", source)
        assert error.value.response is not None
        assert error.value.response.status_code == status_code

    @pytest.mark.parametrize("response", ["", "[]", '{"source_name": "SV_SALES_ANALYSIS"}'])
    def test_create_data_product_source_rejects_malformed_response(self, requests_mock: Mocker, response: str) -> None:
        """Reject a successful HTTP response whose body cannot describe a source.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Empty, non-object, or incomplete response body.

        Returns:
            None. Confirms a malformed response does not produce a successful job.
        """
        requests_mock.post("/dps/integration/data-products/v1/data-product/finance:sales/sources", status_code=201, text=response)
        source = allie.DataProductSourceCreate(source_name="SV_SALES_ANALYSIS", source_provider="snowflake", source_type="semantic_view")

        with pytest.raises(ValueError, match="Invalid data product source response"):
            self.mock_data_product.create_data_product_source("finance:sales", source)

    @pytest.mark.parametrize(
        ("product_id", "path_id", "settings"),
        [
            ("finance:sales", "finance:sales", {"auto_sync_on_mde": False}),
            ("finance:sales #1?", "finance:sales%20%231%3F", {"auto_export_on_publish": None}),
        ],
    )
    def test_update_data_product_sync_config(self, requests_mock: Mocker, product_id: str, path_id: str, settings: dict[str, Any]) -> None:
        """PATCH the exact endpoint and return both updated settings in the job.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            product_id (str): External product identifier.
            path_id (str): Expected identifier in the request path.
            settings (dict[str, Any]): Settings to send in the update.

        Returns:
            None: Assertions verify the request and mapped result.
        """
        url = f"https://test.com{DATA_PRODUCT_PATH}/{path_id}/sync-config"
        response = {"auto_sync_on_mde": False, "auto_export_on_publish": True}
        requests_mock.patch(url, json=response)

        job = self.mock_data_product.update_data_product_sync_config(product_id, DataProductSyncConfigUpdate(**settings))

        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert job.result == allie.DataProductSyncConfigResponse(**response)
        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.method == "PATCH"
        assert request.url == url
        assert request.headers["Token"] == "test-token"
        assert request.headers["Content-Type"].split(";")[0] == "application/json"
        assert request.json() == settings

    @pytest.mark.parametrize("product_id", [None, "", " ", 123])
    def test_update_data_product_sync_config_rejects_invalid_id(self, requests_mock: Mocker, product_id: object) -> None:
        """Reject invalid external product IDs before sending a request.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            product_id (object): Invalid external product identifier.

        Returns:
            None: Assertions verify the exception and absence of HTTP calls.
        """
        with pytest.raises(InvalidPostBody, match="product_id"):
            self.mock_data_product.update_data_product_sync_config(cast(str, product_id), DataProductSyncConfigUpdate(auto_sync_on_mde=True))
        assert not requests_mock.called

    def test_update_data_product_sync_config_rejects_unsupported_body(self, requests_mock: Mocker) -> None:
        """Require the sync configuration request model before sending a request.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the exception and absence of HTTP calls.
        """
        unsupported_body = {"auto_sync_on_mde": True}
        with pytest.raises(UnsupportedPostBody, match="DataProductSyncConfigUpdate"):
            self.mock_data_product.update_data_product_sync_config("finance:sales", cast(DataProductSyncConfigUpdate, unsupported_body))
        assert not requests_mock.called

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_update_data_product_sync_config_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve Alation's status code and error body on a failed PATCH.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            status_code (int): HTTP error status to simulate.

        Returns:
            None: Assertions verify the original error response is still available.
        """
        error_detail = {"detail": "Rejected"}
        requests_mock.patch(f"{DATA_PRODUCT_PATH}/finance:sales/sync-config", status_code=status_code, json=error_detail)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.update_data_product_sync_config("finance:sales", DataProductSyncConfigUpdate(auto_sync_on_mde=True))

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == error_detail

    @pytest.mark.parametrize(
        "response",
        [
            [],
            "",
            {},
            {"auto_sync_on_mde": True},
            {"auto_sync_on_mde": None, "auto_export_on_publish": False},
            {"auto_sync_on_mde": True, "auto_export_on_publish": 0},
        ],
    )
    def test_update_data_product_sync_config_rejects_malformed_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject successful responses missing either required boolean setting.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            response (object): Malformed successful response body.

        Returns:
            None: An assertion verifies that invalid responses raise ValueError.
        """
        requests_mock.patch(f"{DATA_PRODUCT_PATH}/finance:sales/sync-config", json=response)
        with pytest.raises(ValueError, match="Data product sync configuration responses"):
            self.mock_data_product.update_data_product_sync_config("finance:sales", DataProductSyncConfigUpdate(auto_sync_on_mde=True))

    @pytest.mark.parametrize("item_type", ["product", "marketplace", "template"])
    def test_get_spec_preserves_yaml(self, requests_mock: Mocker, item_type: Literal["product", "marketplace", "template"]) -> None:
        """Fetch each supported item type and preserve the server's YAML text.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            item_type: Schema to retrieve.

        Returns:
            None. Checks the body, endpoint, authentication, and absence of pagination.
        """
        schema_yaml = f"# Schema for {item_type}\ntype: object\nproperties:\n  name:\n    type: string\n"
        url = f"https://test.com{SPEC_PATH}{item_type}/"
        request = requests_mock.get(url, text=schema_yaml, headers={"Content-Type": "text/x-yaml; charset=utf-8"})

        assert self.mock_data_product.get_spec(item_type=item_type) == schema_yaml
        assert request.call_count == 1
        assert request.last_request is not None
        assert request.last_request.url == url
        assert request.last_request.headers["TOKEN"] == "test-token"

    @pytest.mark.parametrize(
        "schema",
        [
            {
                "$schema": "https://json-schema.org/draft/2020-12/schema",
                "$defs": {"name": {"type": "string", "examples": ["Café", "2026-12-07"]}},
                "properties": {"name": {"$ref": "#/$defs/name"}},
                "additionalProperties": False,
            },
            {},
            False,
        ],
    )
    def test_get_spec_serializes_json_schema_as_yaml(self, requests_mock: Mocker, schema: dict[str, Any] | bool) -> None:
        """Convert a JSON response to YAML without dropping schema keywords or values.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            schema: JSON Schema document returned by the API.

        Returns:
            None. Checks that the result is YAML text equivalent to the input.
        """
        requests_mock.get(f"{SPEC_PATH}product/", json=schema, headers={"Content-Type": "application/json"})

        result = self.mock_data_product.get_spec("product")

        assert isinstance(result, str)
        assert yaml.safe_load(result) == schema

    def test_get_spec_unwraps_json_encoded_yaml(self, requests_mock: Mocker) -> None:
        """Return the YAML document when the API encodes it as a JSON string.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that the resulting YAML retains its original formatting.
        """
        schema_yaml = "# Marketplace schema\ntype: object\n"
        requests_mock.get(f"{SPEC_PATH}marketplace/", json=schema_yaml, headers={"Content-Type": "application/json"})

        assert self.mock_data_product.get_spec("marketplace") == schema_yaml

    @pytest.mark.parametrize("item_type", ["invalid", "", " ", None, 42])
    def test_spec_methods_reject_invalid_item_type(self, requests_mock: Mocker, item_type: object) -> None:
        """Reject unsupported item types before making a request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            item_type: Invalid item type to reject.

        Returns:
            None. Checks the validation error and absence of HTTP calls.
        """
        invalid_item_type = cast(Literal["product", "marketplace", "template"], item_type)
        with pytest.raises(ValueError, match="item_type"):
            self.mock_data_product.get_spec(invalid_item_type)
        with pytest.raises(ValueError, match="item_type"):
            self.mock_data_product.download_spec(invalid_item_type)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("response_body", [b"", b"null", b"[]", b"42", b"unexpected", b"properties: [", b"\xff"])
    def test_get_spec_rejects_invalid_response(self, requests_mock: Mocker, response_body: bytes) -> None:
        """Reject empty, malformed, or unexpected success bodies.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response_body: Invalid success body to reject.

        Returns:
            None. Checks that invalid responses raise ValueError.
        """
        requests_mock.get(f"{SPEC_PATH}product/", content=response_body)

        with pytest.raises(ValueError, match="Invalid schema response for item type 'product'"):
            self.mock_data_product.get_spec("product")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_spec_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Keep the original HTTP error and response when a request fails.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP status returned by the API.

        Returns:
            None. Checks the status and error details remain available.
        """
        requests_mock.get(f"{SPEC_PATH}template/", status_code=status_code, json={"detail": "Rejected"})

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_spec("template")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == {"detail": "Rejected"}

    @pytest.mark.parametrize("item_type", ["product", "marketplace", "template"])
    def test_download_spec_returns_attachment_bytes(self, requests_mock: Mocker, item_type: Literal["product", "marketplace", "template"]) -> None:
        """Download each schema through its authenticated download route.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            item_type: Schema to download.

        Returns:
            None. Checks the exact bytes, URL, and authentication header.
        """
        schema_bytes = f"# Schéma for {item_type}\r\ntype: object\r\n".encode("utf-8-sig")
        url = f"https://test.com{SPEC_PATH}{item_type}/download/"
        request = requests_mock.get(
            url,
            content=schema_bytes,
            headers={"Content-Type": "text/x-yaml", "Content-Disposition": f'attachment; filename="{item_type}.yaml"'},
        )

        assert self.mock_data_product.download_spec(item_type=item_type) == schema_bytes
        assert request.call_count == 1
        assert request.last_request is not None
        assert request.last_request.url == url
        assert request.last_request.headers["TOKEN"] == "test-token"

    def test_download_spec_preserves_json_compatible_yaml(self, requests_mock: Mocker) -> None:
        """Keep the response bytes even when the attachment can be decoded as JSON.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that the attachment retains its original formatting.
        """
        schema_bytes = b'{ "type": "object" }\r\n'
        requests_mock.get(f"{SPEC_PATH}product/download/", content=schema_bytes, headers={"Content-Type": "application/json"})

        assert self.mock_data_product.download_spec("product") == schema_bytes

    def test_download_spec_rejects_empty_attachment(self, requests_mock: Mocker) -> None:
        """Raise a validation error when the download succeeds without file content.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that no empty attachment is returned.
        """
        requests_mock.get(f"{SPEC_PATH}product/download/", content=b"", headers={"Content-Type": "text/x-yaml"})

        with pytest.raises(ValueError, match="schema attachment for item type 'product' is empty"):
            self.mock_data_product.download_spec("product")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_download_spec_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate documented API errors without returning the error body as a file.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Failure status to return from the download endpoint.

        Returns:
            None. Checks that the error includes the original response.
        """
        requests_mock.get(f"{SPEC_PATH}product/download/", status_code=status_code, json={"detail": "Rejected"})

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.download_spec("product")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == {"detail": "Rejected"}

    @pytest.mark.parametrize("item_type", ["product", "marketplace"])
    def test_get_example_preserves_yaml(self, requests_mock: Mocker, item_type: Literal["product", "marketplace"]) -> None:
        """Fetch each example through its authenticated route and preserve the YAML.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            item_type: Example to retrieve.

        Returns:
            None. Checks the document, URL, and authentication header.
        """
        example_yaml = f"# Example {item_type}\r\n{item_type}:\r\n  en:\r\n    name: Café Sales\r\n"
        url = f"https://test.com{EXAMPLE_PATH}{item_type}/"
        request = requests_mock.get(
            url,
            content=example_yaml.encode("utf-8"),
            headers={"Content-Type": "text/x-yaml", "Content-Disposition": f'attachment; filename="{item_type}_example.yaml"'},
        )

        assert self.mock_data_product.get_example(item_type=item_type) == example_yaml
        assert request.call_count == 1
        assert request.last_request is not None
        assert request.last_request.url == url
        assert request.last_request.headers["TOKEN"] == "test-token"

    def test_get_example_preserves_yaml_that_is_also_json(self, requests_mock: Mocker) -> None:
        """Keep format and spacing when Alation sends YAML in JSON-compatible syntax.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that the YAML body is returned verbatim.
        """
        example_yaml = '{ "product": { "version": "1.0.0" } }\n'
        requests_mock.get(f"{EXAMPLE_PATH}product/", text=example_yaml, headers={"Content-Type": "text/x-yaml"})

        assert self.mock_data_product.get_example("product") == example_yaml

    def test_get_example_converts_json_object_to_yaml(self, requests_mock: Mocker) -> None:
        """Serialize a JSON example to YAML while preserving extension fields.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that the YAML represents the same definition.
        """
        definition = {"product": {"version": "1.0.0", "x-labels": ["Café", "001"]}}
        requests_mock.get(f"{EXAMPLE_PATH}product/", json=definition, headers={"Content-Type": "application/json; charset=utf-8"})

        result = self.mock_data_product.get_example("product")

        assert isinstance(result, str)
        assert yaml.safe_load(result) == definition

    def test_get_example_preserves_json_encoded_yaml(self, requests_mock: Mocker) -> None:
        """Return the original YAML document when the API wraps it in a JSON string.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that comments and line endings are preserved.
        """
        example_yaml = "# Example marketplace\nmarketplace: {marketplaceId: finance}\n"
        requests_mock.get(f"{EXAMPLE_PATH}marketplace/", json=example_yaml, headers={"Content-Type": "application/json"})

        assert self.mock_data_product.get_example("marketplace") == example_yaml

    @pytest.mark.parametrize("item_type", ["template", "unexpected", "", None, 42])
    def test_get_example_rejects_unsupported_item_types(self, requests_mock: Mocker, item_type: object) -> None:
        """Reject item types outside the example endpoint's contract before requesting.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            item_type: Unsupported value passed to the SDK.

        Returns:
            None. Checks the validation error and absence of HTTP calls.
        """
        with pytest.raises(ValueError, match="'item_type' must be 'product' or 'marketplace'"):
            self.mock_data_product.get_example(cast(Literal["product", "marketplace"], item_type))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("response_body", [b"", b" \n", b"null", b"{}", b"[]", b"product: [", b"\xff"])
    def test_get_example_rejects_invalid_yaml(self, requests_mock: Mocker, response_body: bytes) -> None:
        """Reject empty, malformed, and non-mapping examples.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response_body: Invalid successful response to reject.

        Returns:
            None. Checks that the invalid example raises ValueError.
        """
        requests_mock.get(f"{EXAMPLE_PATH}product/", content=response_body, headers={"Content-Type": "text/x-yaml"})

        with pytest.raises(ValueError, match="Invalid example response for item type 'product'"):
            self.mock_data_product.get_example("product")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_example_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Return HTTP failures through the shared request error handling.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Failure status to return from the endpoint.

        Returns:
            None. Checks that the error retains the original response.
        """
        requests_mock.get(f"{EXAMPLE_PATH}marketplace/", status_code=status_code, json={"detail": "Rejected"})

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_example("marketplace")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == {"detail": "Rejected"}

    def test_create_data_product_notification_returns_typed_result(self, requests_mock: Mocker) -> None:
        """Post the notification fields and map the created entry into a job result.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the encoded path, JSON payload, and typed job result.
        """
        notification_id = "4459bebd-7f92-443d-b216-289148606301"
        path = "/dps/integration/data-products/v1/data-product/finance:sales%2Fsummary%3F/notifications"
        payload: dict[str, Any] = {
            "title": "Planned maintenance",
            "body": "Refreshes resume tomorrow.",
            "visibility": "internal",
            "urgent": True,
            "send_email": False,
            "status": "draft",
        }
        response = {
            **build_notification(notification_id),
            **payload,
            "entry_type": "manual",
            "source": "user",
            "external_version_id": None,
            "email_sent": False,
            "email_sent_at": None,
            "created_by": 42,
        }
        requests_mock.post(path, status_code=201, json=response)

        job = self.mock_data_product.create_data_product_notification(
            product_id="finance:sales/summary?",
            notification=allie.DataProductNotificationCreate(**payload),
        )

        request = requests_mock.last_request
        assert requests_mock.call_count == 1
        assert request is not None
        assert urlsplit(request.url).path == path
        assert request.headers["TOKEN"] == "test-token"
        assert request.json() == payload
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert isinstance(job.result, allie.DataProductNotification)
        assert vars(job.result) == {
            **response,
            "ts_created": datetime(2026, 11, 30, 9, tzinfo=timezone.utc),
            "ts_updated": datetime(2026, 11, 30, 9, 30, 0, 123000, tzinfo=timezone.utc),
        }

    def test_create_data_product_notification_validates_arguments(self, requests_mock: Mocker) -> None:
        """Reject invalid product IDs and request bodies before calling Alation.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks exception types and the absence of HTTP requests.
        """
        notification = allie.DataProductNotificationCreate(title="Maintenance")

        with pytest.raises(InvalidPostBody, match="'product_id'"):
            self.mock_data_product.create_data_product_notification(" ", notification)
        with pytest.raises(UnsupportedPostBody, match="DataProductNotificationCreate"):
            self.mock_data_product.create_data_product_notification("finance:sales", cast(allie.DataProductNotificationCreate, None))
        notification.title = "a" * 201
        with pytest.raises(InvalidPostBody, match="'title'"):
            self.mock_data_product.create_data_product_notification("finance:sales", notification)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        ("status_code", "response"),
        [
            (403, {"detail": "Forbidden"}),
            (404, {"detail": "Product not found"}),
            (422, {"detail": [{"loc": ["body", "title"], "msg": "Invalid title", "type": "value_error"}]}),
        ],
    )
    def test_create_data_product_notification_propagates_http_errors(self, requests_mock: Mocker, status_code: int, response: dict[str, Any]) -> None:
        """Propagate an unsuccessful creation response with its HTTP status.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Error status returned by the endpoint.
            response: Alation error response body.

        Returns:
            None. Checks that the original HTTP response is attached to the error.
        """
        requests_mock.post(NOTIFICATIONS_PATH, status_code=status_code, json=response)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.create_data_product_notification("finance:sales", allie.DataProductNotificationCreate(title="Maintenance"))
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == response

    @pytest.mark.parametrize("response", [[], {"id": "4459bebd-7f92-443d-b216-289148606301"}])
    def test_create_data_product_notification_rejects_malformed_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject non-object and incomplete notification responses.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Malformed response returned with status 201.

        Returns:
            None. Checks that the response raises ValueError.
        """
        requests_mock.post(NOTIFICATIONS_PATH, status_code=201, json=response)

        with pytest.raises(ValueError, match="Invalid created data product notification response"):
            self.mock_data_product.create_data_product_notification("finance:sales", allie.DataProductNotificationCreate(title="Maintenance"))

    @pytest.mark.parametrize("bounds", [{"limit": 1}, {"offset": 0}, {"limit": 1, "offset": 0}])
    def test_get_data_product_notifications_returns_one_page(self, requests_mock: Mocker, bounds: dict[str, int]) -> None:
        """Send all filters and return only the requested page's notifications.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            bounds: Explicit bounds that select a single page.

        Returns:
            None. Checks the query string, authentication, and typed response.
        """
        notification_id = "4459bebd-7f92-443d-b216-289148606301"
        response_item = build_notification(notification_id)
        requests_mock.get(NOTIFICATIONS_PATH, json={"data": [response_item], "total": 9, "unread_count": 3})

        notifications = self.mock_data_product.get_data_product_notifications(
            "finance:sales",
            query_params=allie.DataProductNotificationParams(
                visibility="consumer", entry_type="version_published", status="active", read=False, **bounds
            ),
        )

        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert parse_qs(urlsplit(requests_mock.last_request.url).query) == {
            "visibility": ["consumer"],
            "entry_type": ["version_published"],
            "status": ["active"],
            "read": ["False"],
            **{name: [str(value)] for name, value in bounds.items()},
        }
        assert requests_mock.last_request.headers["TOKEN"] == self.mock_data_product.access_token
        assert isinstance(notifications, list)
        (notification,) = notifications
        assert isinstance(notification, allie.DataProductNotification)
        assert vars(notification) == {
            **response_item,
            "email_sent_at": datetime(2026, 11, 30, 9, 30, tzinfo=timezone.utc),
            "ts_created": datetime(2026, 11, 30, 9, tzinfo=timezone.utc),
            "ts_updated": datetime(2026, 11, 30, 9, 30, 0, 123000, tzinfo=timezone.utc),
        }
        assert notification.email_sent_at is not None and notification.email_sent_at.isoformat() == "2026-11-30T10:30:00+01:00"

    def test_get_data_product_notifications_paginates_by_offset(self, requests_mock: Mocker) -> None:
        """Keep filters across pages and stop at the first page's total.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks both requests and the combined results.
        """
        first = build_notification("4459bebd-7f92-443d-b216-289148606301")
        second = build_notification("87738a62-e0c6-4968-85f8-ee51a69bb4ca")
        second["email_sent"] = False
        second["email_sent_at"] = None
        requests_mock.get(f"{NOTIFICATIONS_PATH}?visibility=consumer&read=False&limit=500", complete_qs=True, json={"data": [first], "total": 2, "unread_count": 2})
        requests_mock.get(
            f"{NOTIFICATIONS_PATH}?visibility=consumer&read=False&limit=500&offset=1", complete_qs=True, json={"data": [second], "total": 3, "unread_count": 1}
        )

        notifications = self.mock_data_product.get_data_product_notifications(
            "finance:sales", query_params=allie.DataProductNotificationParams(visibility="consumer", read=False)
        )

        assert requests_mock.call_count == 2
        assert isinstance(notifications, list)
        assert [notification.id for notification in notifications] == [first["id"], second["id"]]
        assert notifications[1].email_sent_at is None

    @pytest.mark.parametrize("response", [{"data": []}, {"data": [], "total": 0}, {"data": [], "total": 0, "unread_count": None}])
    def test_get_data_product_notifications_returns_empty_list(self, requests_mock: Mocker, response: dict[str, Any]) -> None:
        """Return an empty list with or without counts and encode the product ID.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Empty notification page returned by Alation.

        Returns:
            None. Checks the escaped path and empty result.
        """
        requests_mock.get(NOTIFICATIONS_PATH.replace("finance:sales", "finance:sales%20%3F%23"), json=response)

        notifications = self.mock_data_product.get_data_product_notifications("finance:sales ?#")

        assert requests_mock.call_count == 1
        assert notifications == []

    @pytest.mark.parametrize("status_code", [200, 403, 404, 422])
    def test_get_data_product_notifications_propagates_page_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Reject an incomplete result when a later page fails or is unexpectedly empty.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP status for the second page.

        Returns:
            None. Checks that the SDK raises the applicable exception.
        """
        first = build_notification("4459bebd-7f92-443d-b216-289148606301")
        requests_mock.get(f"{NOTIFICATIONS_PATH}?limit=500", complete_qs=True, json={"data": [first], "total": 2, "unread_count": None})
        requests_mock.get(f"{NOTIFICATIONS_PATH}?limit=500&offset=1", complete_qs=True, status_code=status_code, json={"data": [], "total": 2, "unread_count": None})

        if status_code == 200:
            with pytest.raises(ValueError, match="empty page before reaching 'total'"):
                self.mock_data_product.get_data_product_notifications("finance:sales")
        else:
            with pytest.raises(requests.HTTPError) as error:
                self.mock_data_product.get_data_product_notifications("finance:sales")
            assert error.value.response is not None
            assert error.value.response.status_code == status_code
        assert requests_mock.call_count == 2

    @pytest.mark.parametrize(
        "body",
        [
            [],
            {},
            {"data": None},
            {"data": {}},
            {"data": [None]},
            {"data": [], "total": -1},
            {"data": [{}], "total": 1, "unread_count": None},
            {
                "data": [{**build_notification("4459bebd-7f92-443d-b216-289148606301"), "ts_created": None}],
                "total": 1,
                "unread_count": None,
            },
        ],
    )
    def test_get_data_product_notifications_rejects_malformed_response(self, requests_mock: Mocker, body: object) -> None:
        """Reject invalid envelopes and notification objects missing required fields.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            body: Malformed response body.

        Returns:
            None. Checks that the successful HTTP response raises ValueError.
        """
        requests_mock.get(NOTIFICATIONS_PATH, json=body)

        with pytest.raises(ValueError, match="Invalid data product notifications response"):
            self.mock_data_product.get_data_product_notifications("finance:sales")

    def test_get_data_product_notifications_validates_arguments(self, requests_mock: Mocker) -> None:
        """Validate arguments before making the request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the exceptions and absence of HTTP requests.
        """
        with pytest.raises(InvalidPostBody, match="product_id"):
            self.mock_data_product.get_data_product_notifications(" ")
        with pytest.raises(UnsupportedQueryParams, match="DataProductNotificationParams"):
            self.mock_data_product.get_data_product_notifications("finance:sales", cast(allie.DataProductNotificationParams, DataProductParams()))
        with pytest.raises(ValueError, match="'limit'"):
            self.mock_data_product.get_data_product_notifications("finance:sales", allie.DataProductNotificationParams(limit=501))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("options", [{}, {"permanent": False}, {"permanent": True}])
    def test_delete_data_product_notification_returns_success(self, requests_mock: Mocker, options: dict[str, bool]) -> None:
        """Send a bodyless DELETE and map a 204 response to a successful job.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            options: Explicit permanent flag or no flag to exercise the default.

        Returns:
            None. Checks the URL, request body, and job result.
        """
        path = NOTIFICATIONS_PATH.replace("finance:sales", "finance:sales%2Fsummary%3F")
        query = "?permanent=true" if options.get("permanent") else ""
        requests_mock.delete(f"{path}/{NOTIFICATION_ID}{query}", complete_qs=True, status_code=204)

        job = self.mock_data_product.delete_data_product_notification("finance:sales/summary?", NOTIFICATION_ID, **options)

        assert job == JobDetails(status="successful", msg="")
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.body is None
        assert urlsplit(requests_mock.last_request.url).query == query.removeprefix("?")

    @pytest.mark.parametrize("notification_id", ["", "not-a-uuid", None, 42])
    def test_delete_data_product_notification_rejects_invalid_uuid(self, requests_mock: Mocker, notification_id: str | int | None) -> None:
        """Reject missing or invalid notification UUIDs before making a request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            notification_id: Invalid path argument supplied by the caller.

        Returns:
            None. Checks the validation error and that no request was made.
        """
        with pytest.raises(InvalidPostBody, match="'notification_id'"):
            self.mock_data_product.delete_data_product_notification("finance:sales", cast(str, notification_id))
        assert requests_mock.call_count == 0

    def test_delete_data_product_notification_validates_product_and_permanent(self, requests_mock: Mocker) -> None:
        """Reject a blank product ID and an incorrectly typed permanent flag.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks validation errors and that no request was made.
        """
        with pytest.raises(InvalidPostBody, match="'product_id'"):
            self.mock_data_product.delete_data_product_notification(" ", NOTIFICATION_ID)
        with pytest.raises(ValueError, match="'permanent'"):
            self.mock_data_product.delete_data_product_notification("finance:sales", NOTIFICATION_ID, permanent=cast(bool, "false"))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        ("status_code", "response"),
        [
            (403, {"detail": "Forbidden"}),
            (404, {"detail": "Notification not found"}),
            (422, {"detail": [{"loc": ["query", "permanent"], "msg": "Invalid request", "type": "value_error"}]}),
        ],
    )
    def test_delete_data_product_notification_propagates_http_errors(self, requests_mock: Mocker, status_code: int, response: dict[str, Any]) -> None:
        """Propagate an unsuccessful deletion response with its HTTP status and body.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Error status returned by the endpoint.
            response: Alation error response body.

        Returns:
            None. Checks that the original HTTP response is attached to the error.
        """
        requests_mock.delete(f"{NOTIFICATIONS_PATH}/{NOTIFICATION_ID}?permanent=true", complete_qs=True, status_code=status_code, json=response)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.delete_data_product_notification("finance:sales", NOTIFICATION_ID, permanent=True)
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == response

    def test_get_data_product_notification_settings_returns_typed_settings(self, requests_mock: Mocker) -> None:
        """Fetch settings with an encoded product ID and preserve boolean values.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the authenticated request and all four settings.
        """
        path = NOTIFICATION_SETTINGS_PATH.replace("finance:sales", "finance:sales%2Fsummary%3F")
        payload = {
            "auto_email_enabled": True,
            "email_on_drift": False,
            "email_on_version": True,
            "email_on_status_change": False,
        }
        requests_mock.get(path, complete_qs=True, json=payload)

        settings = self.mock_data_product.get_data_product_notification_settings("finance:sales/summary?")

        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.headers["TOKEN"] == "test-token"
        assert settings == allie.DataProductNotificationSettings(**payload)

    def test_get_data_product_notification_settings_rejects_blank_id(self, requests_mock: Mocker) -> None:
        """Reject a blank product ID before sending a request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the exception and absence of HTTP requests.
        """
        with pytest.raises(InvalidPostBody, match="product_id"):
            self.mock_data_product.get_data_product_notification_settings(" ")
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("status_code", [403, 404])
    def test_get_data_product_notification_settings_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Surface authorization or missing-product errors from Alation.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Error status returned by the endpoint.

        Returns:
            None. Checks that HTTPError retains the original response status.
        """
        requests_mock.get(NOTIFICATION_SETTINGS_PATH, status_code=status_code, json={"detail": "Settings unavailable"})

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_data_product_notification_settings("finance:sales")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code

    @pytest.mark.parametrize("response", [[], {"auto_email_enabled": False}])
    def test_get_data_product_notification_settings_rejects_malformed_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject non-object and incomplete notification settings responses.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Malformed response returned with status 200.

        Returns:
            None. Checks that the response raises ValueError.
        """
        requests_mock.get(NOTIFICATION_SETTINGS_PATH, json=response)

        with pytest.raises(ValueError, match="Invalid data product notification settings response"):
            self.mock_data_product.get_data_product_notification_settings("finance:sales")

    @pytest.mark.parametrize("payload", [{"email_on_drift": False, "email_on_version": True}, {}])
    def test_update_data_product_notification_settings_returns_typed_result(self, requests_mock: Mocker, payload: dict[str, bool]) -> None:
        """Patch selected settings and return all settings in the job result.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            payload: Selected notification settings, which can be empty.

        Returns:
            None. Checks the encoded path, partial JSON body, and typed job result.
        """
        path = NOTIFICATION_SETTINGS_PATH.replace("finance:sales", "finance:sales%2Fsummary%3F")
        response = {"auto_email_enabled": True, "email_on_drift": True, "email_on_version": False, "email_on_status_change": False, **payload}
        requests_mock.patch(path, complete_qs=True, json=response)

        job = self.mock_data_product.update_data_product_notification_settings(
            product_id="finance:sales/summary?",
            settings=allie.DataProductNotificationSettingsUpdate(**payload),
        )

        request = requests_mock.last_request
        assert requests_mock.call_count == 1
        assert request is not None
        assert urlsplit(request.url).path == path
        assert request.headers["TOKEN"] == "test-token"
        assert request.headers["Content-Type"].partition(";")[0] == "application/json"
        assert request.json() == payload
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert job.result == allie.DataProductNotificationSettings(**response)

    def test_update_data_product_notification_settings_validates_arguments(self, requests_mock: Mocker) -> None:
        """Reject invalid identifiers and settings before issuing the PATCH request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks exception types and the absence of HTTP requests.
        """
        settings = allie.DataProductNotificationSettingsUpdate(email_on_version=True)
        with pytest.raises(InvalidPostBody, match="'product_id'"):
            self.mock_data_product.update_data_product_notification_settings(" ", settings)
        with pytest.raises(UnsupportedPostBody, match="DataProductNotificationSettingsUpdate"):
            self.mock_data_product.update_data_product_notification_settings("finance:sales", cast(allie.DataProductNotificationSettingsUpdate, None))
        settings.email_on_version = cast(bool, "true")
        with pytest.raises(InvalidPostBody, match="'email_on_version'"):
            self.mock_data_product.update_data_product_notification_settings("finance:sales", settings)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        ("status_code", "response"),
        [
            (403, {"detail": "Forbidden"}),
            (404, {"detail": "Product not found"}),
            (422, {"detail": [{"loc": ["body", "email_on_version"], "msg": "Invalid value", "type": "value_error"}]}),
        ],
    )
    def test_update_data_product_notification_settings_propagates_http_errors(
        self, requests_mock: Mocker, status_code: int, response: dict[str, Any]
    ) -> None:
        """Surface update errors with their original HTTP responses.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Error status returned by the endpoint.
            response: Alation error response body.

        Returns:
            None. Checks that HTTPError preserves the status and body.
        """
        requests_mock.patch(NOTIFICATION_SETTINGS_PATH, status_code=status_code, json=response)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.update_data_product_notification_settings(
                "finance:sales", allie.DataProductNotificationSettingsUpdate(email_on_version=True)
            )
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == response

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"auto_email_enabled": False},
            {"auto_email_enabled": True, "email_on_drift": "false", "email_on_version": True, "email_on_status_change": False},
        ],
    )
    def test_update_data_product_notification_settings_rejects_malformed_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject non-object, incomplete, and non-boolean settings responses.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Malformed response returned with status 200.

        Returns:
            None. Checks that the response raises ValueError.
        """
        requests_mock.patch(NOTIFICATION_SETTINGS_PATH, json=response)

        with pytest.raises(ValueError, match="Invalid data product notification settings response"):
            self.mock_data_product.update_data_product_notification_settings(
                "finance:sales", allie.DataProductNotificationSettingsUpdate(email_on_version=True)
            )
    @pytest.mark.parametrize(
        ("product_id", "encoded_product_id", "message"),
        [
            ("finance:sales", "finance:sales", "Data product bookmarked."),
            ("sales?region#uk", "sales%3Fregion%23uk", "Data product already bookmarked."),
        ],
    )
    def test_bookmark_data_product(self, requests_mock: Mocker, product_id: str, encoded_product_id: str, message: str) -> None:
        """Send an authenticated, bodyless POST and preserve Alation's confirmation.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            product_id: External identifier passed to the SDK.
            encoded_product_id: Identifier as it should appear in the request path.
            message: Confirmation for a new or existing bookmark.

        Returns:
            None.
        """
        url = f"https://test.com/dps/integration/data-products/v1/data-product/{encoded_product_id}/bookmark/"
        response = {"message": message}
        requests_mock.post(url, json=response)

        job = self.mock_data_product.bookmark_data_product(product_id=product_id)

        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert job.result == response
        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == url
        assert request.qs == {}
        assert request.body is None
        assert request.headers["Token"] == "test-token"

    @pytest.mark.parametrize("product_id", [None, "", " ", ".", "..", 42])
    def test_bookmark_data_product_rejects_invalid_id(self, requests_mock: Mocker, product_id: object) -> None:
        """Reject invalid identifiers before calling Alation.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            product_id: Invalid external identifier.

        Returns:
            None.
        """
        with pytest.raises(InvalidPostBody, match="product_id"):
            self.mock_data_product.bookmark_data_product(product_id=cast(str, product_id))

        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("response", [None, [], {}, {"message": 42}])
    def test_bookmark_data_product_rejects_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject successful responses that lack the documented message.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            response: Malformed response body.

        Returns:
            None.
        """
        requests_mock.post("/dps/integration/data-products/v1/data-product/finance:sales/bookmark/", json=response)

        with pytest.raises(ValueError, match="Invalid bookmark data product response"):
            self.mock_data_product.bookmark_data_product(product_id="finance:sales")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_bookmark_data_product_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve the HTTP status and response details when bookmarking fails.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            status_code: Error status returned by Alation.

        Returns:
            None.
        """
        response = {"detail": "Bookmark request failed."}
        requests_mock.post("/dps/integration/data-products/v1/data-product/finance:sales/bookmark/", status_code=status_code, json=response)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.bookmark_data_product(product_id="finance:sales")

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == response
        assert requests_mock.call_count == 1

    @pytest.mark.parametrize("bound", [{"limit": 1}, {"offset": 0}])
    def test_get_bookmarked_data_products_returns_one_page(self, requests_mock: Mocker, bound: dict[str, int]) -> None:
        """Return the bookmarked products from one page when a bound is set.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            bound: Explicit page limit or offset.

        Returns:
            None. Checks the page, query string, and authentication header.
        """
        next_link = f"{BOOKMARKS_PATH}?limit=1&offset=1"
        previous_link = f"{BOOKMARKS_PATH}?limit=1&offset=0"
        requests_mock.get(
            f"https://test.com{BOOKMARKS_PATH}",
            json={
                "count": 3,
                "next": next_link,
                "previous": previous_link,
                "results": [{"product_id": "finance:sales", "version_id": "1.0.0", "bookmark_count": 7}],
            },
        )

        response = self.mock_data_product.get_bookmarked_data_products(
            allie.BookmarkedDataProductParams(marketplace_id="finance:public", show_pending_reviews=False, **bound)
        )

        assert response == [allie.BookmarkedDataProduct(product_id="finance:sales", version_id="1.0.0", bookmark_count=7)]
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.headers["TOKEN"] == "test-token"
        assert requests_mock.last_request.qs == {
            "marketplace_id": ["finance:public"],
            "show_pending_reviews": ["false"],
            **{key: [str(value)] for key, value in bound.items()},
        }

    def test_get_bookmarked_data_products_follows_next_links(self, requests_mock: Mocker) -> None:
        """Combine pages in API order while keeping filters in subsequent requests.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the aggregate response and request history.
        """
        filters = "marketplace_id=finance%3Apublic&show_pending_reviews=true"
        requests_mock.get(
            f"https://test.com{BOOKMARKS_PATH}",
            [
                {
                    "json": {
                        "count": 3,
                        "next": f"?offset=1&{filters}",
                        "previous": None,
                        "results": [{"product_id": "newest", "bookmark_count": 3, "pending_review_count": 0}],
                    },
                },
                {
                    "json": {
                        "count": 3,
                        "next": f"https://test.com{BOOKMARKS_PATH}?offset=2&{filters}",
                        "previous": BOOKMARKS_PATH,
                        "results": [{"product_id": "previous", "bookmark_count": 8, "pending_review_count": None}],
                    },
                },
                {
                    "json": {
                        "count": 3,
                        "next": None,
                        "previous": f"?offset=1&{filters}",
                        "results": [{"product_id": "oldest", "bookmark_count": 5, "pending_review_count": 2}],
                    },
                },
            ],
        )

        response = self.mock_data_product.get_bookmarked_data_products(
            allie.BookmarkedDataProductParams(marketplace_id="finance:public", show_pending_reviews=True)
        )

        assert response == [
            allie.BookmarkedDataProduct(product_id="newest", bookmark_count=3, pending_review_count=0),
            allie.BookmarkedDataProduct(product_id="previous", bookmark_count=8),
            allie.BookmarkedDataProduct(product_id="oldest", bookmark_count=5, pending_review_count=2),
        ]
        assert [request.qs.get("offset") for request in requests_mock.request_history] == [None, ["1"], ["2"]]
        assert all(request.qs["marketplace_id"] == ["finance:public"] for request in requests_mock.request_history)
        assert all(request.qs["show_pending_reviews"] == ["true"] for request in requests_mock.request_history)

    def test_get_bookmarked_data_products_empty(self, requests_mock: Mocker) -> None:
        """Use API defaults and return an empty list for a user with no bookmarks.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the empty list and default request.
        """
        requests_mock.get(f"https://test.com{BOOKMARKS_PATH}", json={"count": 0, "next": None, "previous": None, "results": []})

        assert self.mock_data_product.get_bookmarked_data_products() == []
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {}

    @pytest.mark.parametrize(
        "response_body",
        [
            [],
            {},
            {"count": 1, "next": None, "previous": None, "results": ["invalid"]},
            {"count": 2, "next": "/other-path/?offset=1", "previous": None, "results": [{"product_id": "first"}]},
        ],
    )
    def test_get_bookmarked_data_products_rejects_invalid_response(self, requests_mock: Mocker, response_body: object) -> None:
        """Raise for a malformed results envelope or a link to another endpoint.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response_body: Malformed API response.

        Returns:
            None. Checks that the method raises a contextual ValueError.
        """
        requests_mock.get(f"https://test.com{BOOKMARKS_PATH}", json=response_body)

        with pytest.raises(ValueError, match="Invalid bookmarked data products response"):
            self.mock_data_product.get_bookmarked_data_products()

        assert requests_mock.call_count == 1

    def test_get_bookmarked_data_products_propagates_page_error(self, requests_mock: Mocker) -> None:
        """Raise the HTTP error if a later page request fails.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the propagated status code.
        """
        requests_mock.get(
            f"https://test.com{BOOKMARKS_PATH}",
            [
                {"json": {"count": 2, "next": "?offset=1", "previous": None, "results": [{"product_id": "first"}]}},
                {"status_code": 403, "json": {"detail": "Forbidden"}},
            ],
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_bookmarked_data_products()

        assert error.value.response is not None
        assert error.value.response.status_code == 403
        assert requests_mock.call_count == 2

    def test_get_bookmarked_data_products_rejects_wrong_parameter_model(self, requests_mock: Mocker) -> None:
        """Reject query parameters for the general product list before sending a request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the parameter error and request count.
        """
        with pytest.raises(UnsupportedQueryParams, match="BookmarkedDataProductParams"):
            self.mock_data_product.get_bookmarked_data_products(cast(allie.BookmarkedDataProductParams, DataProductParams(limit=1)))

        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("product_id, path_id", [("finance:sales", "finance:sales"), ("finance:sales#daily", "finance:sales%23daily")])
    def test_unbookmark_data_product(self, requests_mock: Mocker, product_id: str, path_id: str) -> None:
        """Send an authenticated DELETE and preserve the API acknowledgement.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            product_id: External product identifier passed to the method.
            path_id: Expected URL representation of the product identifier.

        Returns:
            None. Checks the wire request and returned job.
        """
        response = {"message": "Bookmark removed successfully."}
        endpoint = f"https://test.com/dps/integration/data-products/v1/data-product/{path_id}/bookmark/"
        request_matcher = requests_mock.delete(endpoint, json=response, status_code=200, complete_qs=True)

        job = self.mock_data_product.unbookmark_data_product(product_id=product_id)

        assert job == JobDetails(status="successful", msg=response["message"], result=response)
        assert request_matcher.call_count == 1
        assert request_matcher.last_request is not None
        assert request_matcher.last_request.headers["TOKEN"] == "test-token"
        assert request_matcher.last_request.body is None

    @pytest.mark.parametrize("product_id", [None, ""])
    def test_unbookmark_data_product_requires_id(self, requests_mock: Mocker, product_id: str | None) -> None:
        """Reject a missing product ID before sending a request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            product_id: Missing identifier to validate.

        Returns:
            None. Checks the validation error and request count.
        """
        with pytest.raises(InvalidPostBody, match="'product_id' must be provided"):
            self.mock_data_product.unbookmark_data_product(product_id=cast(str, product_id))

        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("status_code", [401, 403, 404, 429, 500])
    def test_unbookmark_data_product_propagates_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate failures from the bookmark removal endpoint.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Simulated HTTP error status from the endpoint.

        Returns:
            None. Checks the status on the propagated error.
        """
        requests_mock.delete(
            "https://test.com/dps/integration/data-products/v1/data-product/finance:sales/bookmark/",
            status_code=status_code,
            json={"detail": "Bookmark removal failed."},
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.unbookmark_data_product(product_id="finance:sales")

        assert error.value.response is not None
        assert error.value.response.status_code == status_code

    @pytest.mark.parametrize("response_body", [[], {}, {"message": None}])
    def test_unbookmark_data_product_requires_message(self, requests_mock: Mocker, response_body: object) -> None:
        """Reject a successful HTTP response without a string confirmation.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response_body: Response body with a missing or invalid message.

        Returns:
            None. Checks the validation error for the response body.
        """
        requests_mock.delete(
            "https://test.com/dps/integration/data-products/v1/data-product/finance:sales/bookmark/",
            json=response_body,
        )

        with pytest.raises(ValueError, match="Expected a string 'message'"):
            self.mock_data_product.unbookmark_data_product(product_id="finance:sales")
    def test_get_data_product_active_drafts_with_marketplace(self, requests_mock: Mocker) -> None:
        """Send the marketplace scope and preserve the API's candidate order.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the encoded request, authentication, and resolved candidates.
        """
        encoded_path = ACTIVE_DRAFTS_PATH.replace("last-quarter-sales", "finance%3Alast-quarter-sales")
        version_ids = ["10.0.0", "2.0.0", "nightly"]
        requests_mock.get(
            f"https://test.com{encoded_path}",
            json={
                "marketplace_id": "finance:research & development",
                "resolved_version_id": "10.0.0",
                "candidates": [
                    {
                        "version_id": version_id,
                        "name": "Last Quarter Sales",
                        "status": 0,
                        "ts_created": "2026-11-30T10:00:00Z",
                        "ts_updated": "2026-11-30T10:00:00Z",
                        "is_peer_minted": False,
                        "marketplace_associations": [],
                    }
                    for version_id in version_ids
                ],
            },
        )

        response = self.mock_data_product.get_data_product_active_drafts(
            product_id="finance:last-quarter-sales",
            marketplace_id="finance:research & development",
        )

        assert isinstance(response, allie.DataProductActiveDraftsResponse)
        assert response.marketplace_id == "finance:research & development"
        assert response.resolved_version_id == "10.0.0"
        assert [candidate.version_id for candidate in response.candidates] == version_ids
        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.headers["TOKEN"] == "test-token"
        assert parse_qs(urlsplit(request.url).query) == {"marketplace_id": ["finance:research & development"]}

    def test_get_data_product_active_drafts_without_marketplace(self, requests_mock: Mocker) -> None:
        """Let Alation pick the marketplace and keep its empty resolution.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the default request and the empty typed response.
        """
        requests_mock.get(
            f"https://test.com{ACTIVE_DRAFTS_PATH}",
            json={"marketplace_id": "finance:public", "resolved_version_id": None, "candidates": []},
        )

        response = self.mock_data_product.get_data_product_active_drafts(product_id="last-quarter-sales")

        assert response == allie.DataProductActiveDraftsResponse(marketplace_id="finance:public", resolved_version_id=None, candidates=[])
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.url == f"https://test.com{ACTIVE_DRAFTS_PATH}"

    @pytest.mark.parametrize("status_code", [403, 404, 422])
    def test_get_data_product_active_drafts_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Keep Alation's HTTP error and response available to callers.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Error status returned by the active-drafts endpoint.

        Returns:
            None. Checks the HTTP error carries the original status and body.
        """
        error_body = {"detail": "Active-draft resolution failed."}
        requests_mock.get(f"https://test.com{ACTIVE_DRAFTS_PATH}", status_code=status_code, json=error_body)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_data_product_active_drafts(product_id="last-quarter-sales")

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == error_body

    @pytest.mark.parametrize("response_body", [[], {}, {"marketplace_id": "finance:public", "resolved_version_id": None, "candidates": [None]}])
    def test_get_data_product_active_drafts_rejects_invalid_response(self, requests_mock: Mocker, response_body: object) -> None:
        """Report malformed draft resolution responses as ValueError.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response_body: Malformed JSON returned by the endpoint.

        Returns:
            None. Checks that the exception identifies the active-drafts response.
        """
        matcher = requests_mock.get(f"https://test.com{ACTIVE_DRAFTS_PATH}", json=response_body)

        with pytest.raises(ValueError, match="Invalid active-drafts response"):
            self.mock_data_product.get_data_product_active_drafts(product_id="last-quarter-sales")

        assert matcher.called_once

    @pytest.mark.parametrize("product_id", ["", " ", "..", None, 123])
    def test_get_data_product_active_drafts_rejects_invalid_product_id(self, requests_mock: Mocker, product_id: object) -> None:
        """Check that invalid identifiers fail before a request is made.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            product_id: Invalid product identifier supplied by the caller.

        Returns:
            None. Checks the validation error and absence of HTTP requests.
        """
        with pytest.raises(InvalidPostBody, match="product_id"):
            self.mock_data_product.get_data_product_active_drafts(product_id=cast(str, product_id))

        assert requests_mock.call_count == 0

    def test_get_data_product_active_drafts_rejects_invalid_marketplace_id(self, requests_mock: Mocker) -> None:
        """Check that an invalid marketplace identifier type fails locally.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the validation error and absence of HTTP requests.
        """
        with pytest.raises(ValueError, match="marketplace_id"):
            self.mock_data_product.get_data_product_active_drafts(product_id="last-quarter-sales", marketplace_id=cast(str, 123))

        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("bounds", [{"limit": 1}, {"offset": 0}, {"limit": 1, "offset": 0}])
    def test_get_related_feeds_returns_one_page(self, requests_mock: Mocker, bounds: dict[str, int]) -> None:
        """Use the encoded external ID and send explicit pagination bounds.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            bounds: Explicit feed page bounds to serialize.

        Returns:
            None. Checks the route, query, and typed response.
        """
        requests_mock.get(
            f"https://test.com{RELATED_FEEDS_PATH}",
            json={"count": 2, "next": "?offset=1", "previous": None, "results": [{"id": "feed-uuid", "external_feed_id": "sales-feed"}]},
        )

        feeds = self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID, query_params=allie.DataProductRelatedFeedsParams(**bounds))

        assert feeds == [allie.DataProductRelatedFeed(id="feed-uuid", external_feed_id="sales-feed")]
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {name: [str(value)] for name, value in bounds.items()}

    @pytest.mark.parametrize("next_link", [None, "?limit=1&offset=1", f"https://test.com{RELATED_FEEDS_PATH}?limit=1&offset=1"])
    def test_get_related_feeds_fetches_all_pages(self, requests_mock: Mocker, next_link: str | None) -> None:
        """Follow page links or advance the offset when the API omits a link.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            next_link: Page link to return for the first response, if any.

        Returns:
            None. Checks that all feeds are returned in server order.
        """
        requests_mock.get(
            f"https://test.com{RELATED_FEEDS_PATH}",
            [
                {"json": {"count": 2, "next": next_link, "previous": None, "results": [{"id": "first-id", "external_feed_id": "first"}]}},
                {"json": {"count": 2, "next": None, "previous": "?offset=0", "results": [{"id": "second-id", "external_feed_id": "second"}]}},
            ],
        )

        feeds = self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID, query_params=allie.DataProductRelatedFeedsParams())

        assert feeds == [
            allie.DataProductRelatedFeed(id="first-id", external_feed_id="first"),
            allie.DataProductRelatedFeed(id="second-id", external_feed_id="second"),
        ]
        assert [request.qs for request in requests_mock.request_history] == [{}, parse_qs(urlsplit(next_link or "?offset=1").query)]

    def test_get_related_feeds_advances_offset_after_page_links_end(self, requests_mock: Mocker) -> None:
        """Use the number of feeds from all linked pages to calculate the fallback offset.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Asserts that link and offset requests return all feeds in order.
        """
        url = f"https://test.com{RELATED_FEEDS_PATH}"
        requests_mock.get(
            url,
            complete_qs=True,
            json={"count": 3, "next": "?offset=1&limit=1", "previous": None, "results": [{"id": "first-id", "external_feed_id": "first"}]},
        )
        requests_mock.get(
            f"{url}?offset=1&limit=1",
            complete_qs=True,
            json={"count": 3, "next": None, "previous": "?offset=0&limit=1", "results": [{"id": "second-id", "external_feed_id": "second"}]},
        )
        requests_mock.get(
            f"{url}?offset=2",
            complete_qs=True,
            json={"count": 3, "next": None, "previous": "?offset=1", "results": [{"id": "third-id", "external_feed_id": "third"}]},
        )

        feeds = self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID)

        assert [feed.external_feed_id for feed in feeds] == ["first", "second", "third"]
        assert requests_mock.call_count == 3

    @pytest.mark.parametrize("response", [{"results": []}, {"count": 0, "next": None, "previous": None, "results": []}])
    def test_get_related_feeds_returns_empty_list(self, requests_mock: Mocker, response: dict[str, Any]) -> None:
        """Return an empty list when no linked feeds are visible.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Empty feed page with or without pagination metadata.

        Returns:
            None. Checks the empty list and number of requests.
        """
        requests_mock.get(f"https://test.com{RELATED_FEEDS_PATH}", json=response)

        assert self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID) == []
        assert requests_mock.call_count == 1

    @pytest.mark.parametrize(
        "response_body",
        [[], {}, {"results": None}, {"results": {}}, {"results": [None]}, {"results": [{}]}, {"count": -1, "results": []}, {"count": 1, "results": []}],
    )
    def test_get_related_feeds_rejects_malformed_response(self, requests_mock: Mocker, response_body: object) -> None:
        """Raise a contextual error for an invalid feed response.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response_body: Malformed response to return from Alation.

        Returns:
            None. Checks that the response raises ValueError.
        """
        requests_mock.get(f"https://test.com{RELATED_FEEDS_PATH}", json=response_body)

        with pytest.raises(ValueError, match="Invalid related feeds response"):
            self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID)

    def test_get_related_feeds_rejects_off_endpoint_next_link(self, requests_mock: Mocker) -> None:
        """Reject a page link that changes the requested product.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that the link is rejected before a second request is sent.
        """
        requests_mock.get(
            f"https://test.com{RELATED_FEEDS_PATH}",
            json={"count": 2, "next": RELATED_FEEDS_PATH.replace("finance:sales%23quarter", "another-product") + "?offset=1", "previous": None, "results": []},
        )

        with pytest.raises(ValueError, match="invalid or repeated next page link"):
            self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID)

        assert requests_mock.call_count == 1

    def test_get_related_feeds_propagates_not_found(self, requests_mock: Mocker) -> None:
        """Propagate the HTTP error for an unknown product.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the reported status code.
        """
        requests_mock.get(f"https://test.com{RELATED_FEEDS_PATH}", status_code=404, json={"detail": "Data product not found"})

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID)

        assert error.value.response is not None
        assert error.value.response.status_code == 404

    def test_get_related_feeds_rejects_invalid_inputs(self, requests_mock: Mocker) -> None:
        """Reject missing identifiers, the wrong parameter model, and invalid limits locally.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that argument validation makes no requests.
        """
        with pytest.raises(ValueError, match="external_product_id"):
            self.mock_data_product.get_related_feeds(" ")
        with pytest.raises(UnsupportedQueryParams, match="DataProductRelatedFeedsParams"):
            self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID, query_params=cast(allie.DataProductRelatedFeedsParams, DataProductParams(limit=1)))
        with pytest.raises(ValueError, match="limit"):
            self.mock_data_product.get_related_feeds(RELATED_FEEDS_PRODUCT_ID, query_params=allie.DataProductRelatedFeedsParams(limit=201))

        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("bound", [{"limit": 1}, {"offset": 0}])
    def test_get_data_product_reviews_returns_one_page(self, requests_mock: Mocker, bound: dict[str, int]) -> None:
        """Return only the requested page's products when a bound is set.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            bound: Explicit page limit or offset.

        Returns:
            None. Assertions verify the response, query parameters, and authentication.
        """
        next_page = "?limit=1&offset=1&items_limit=1&include_contract_alerts=false"
        requests_mock.get(
            PRODUCT_REVIEWS_PATH,
            json={
                "data": [build_product_review_summary("finance:sales")],
                "total": 2,
                "total_pending_count": 4,
                "next": next_page,
                "previous": None,
            },
        )

        reviews = self.mock_data_product.get_data_product_reviews(
            allie.DataProductReviewsParams(**bound, items_limit=1, include_contract_alerts=False)
        )

        assert isinstance(reviews, list)
        assert len(reviews) == 1
        assert isinstance(reviews[0], allie.DataProductReviews)
        assert (reviews[0].external_product_id, reviews[0].count, reviews[0].total_count) == ("finance:sales", 1, 2)
        assert isinstance(reviews[0].items[0], allie.DataProductPeerReviewItem)
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.path == PRODUCT_REVIEWS_PATH
        assert requests_mock.last_request.headers["Token"] == "test-token"
        assert requests_mock.last_request.qs == {**{name: [str(value)] for name, value in bound.items()}, "items_limit": ["1"], "include_contract_alerts": ["false"]}

    def test_get_data_product_reviews_follows_next_links(self, requests_mock: Mocker) -> None:
        """Combine products from every linked page into one ordered list.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. Assertions verify pagination, query strings, and typed rows.
        """
        filters = "items_limit=1&include_contract_alerts=false"
        first_page = {"total": 3, "total_pending_count": 6, "previous": None}
        pages = [
            {**first_page, "data": [build_product_review_summary("first")], "next": f"{PRODUCT_REVIEWS_PATH}?limit=1&offset=1&{filters}"},
            {**first_page, "data": [build_product_review_summary("second")], "next": f"https://test.com{PRODUCT_REVIEWS_PATH}?limit=1&offset=2&{filters}"},
            {**first_page, "data": [build_product_review_summary("third")], "next": None, "previous": PRODUCT_REVIEWS_PATH, "total_pending_count": 7},
        ]
        requests_mock.get(PRODUCT_REVIEWS_PATH, [{"json": page} for page in pages])

        reviews = self.mock_data_product.get_data_product_reviews(allie.DataProductReviewsParams(items_limit=1, include_contract_alerts=False))

        assert isinstance(reviews, list)
        assert [product.external_product_id for product in reviews] == ["first", "second", "third"]
        assert all(isinstance(product.items[0], allie.DataProductPeerReviewItem) for product in reviews)
        assert requests_mock.call_count == 3
        for index, request in enumerate(requests_mock.request_history):
            expected_params = {"items_limit": ["1"], "include_contract_alerts": ["false"]}
            if index:
                expected_params.update(limit=["1"], offset=[str(index)])
            assert request.qs == expected_params
            assert request.headers["Token"] == "test-token"

    @pytest.mark.parametrize("response", [{"data": []}, {"data": [], "total": 0, "total_pending_count": 0, "next": None, "previous": None}])
    def test_get_data_product_reviews_returns_empty_list(self, requests_mock: Mocker, response: dict[str, Any]) -> None:
        """Return an empty list with or without page metadata.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            response: Empty review page returned by Alation.

        Returns:
            None. Assertions verify the empty response and omission of default filters.
        """
        requests_mock.get(PRODUCT_REVIEWS_PATH, json=response)

        assert self.mock_data_product.get_data_product_reviews() == []
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {}

    @pytest.mark.parametrize("response", [[], {}, {"data": None}, {"data": {}}, {"data": [None]}, {"data": [{}]}, {"data": [], "next": 2}])
    def test_get_data_product_reviews_rejects_bad_response(self, requests_mock: Mocker, response: object) -> None:
        """Raise for a malformed review envelope instead of returning partial results.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            response: Malformed payload returned by Alation.

        Returns:
            None. An assertion checks the response error.
        """
        requests_mock.get(PRODUCT_REVIEWS_PATH, json=response)

        with pytest.raises(ValueError, match="Invalid product reviews response"):
            self.mock_data_product.get_data_product_reviews()

    @pytest.mark.parametrize(
        "next_link, call_count",
        [(f"https://other.example{PRODUCT_REVIEWS_PATH}?offset=1", 1), ("/another-endpoint?offset=1", 1), ("?offset=1", 2)],
    )
    def test_get_data_product_reviews_rejects_invalid_next_links(self, requests_mock: Mocker, next_link: str, call_count: int) -> None:
        """Reject links to other endpoints and detect repeated links.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            next_link: Link to another endpoint or relative link repeated by every page.
            call_count: Number of successful page requests before rejection.

        Returns:
            None. Assertions verify the error and the requests sent.
        """
        requests_mock.get(PRODUCT_REVIEWS_PATH, json={"data": [], "total": 0, "total_pending_count": 0, "next": next_link, "previous": None})

        with pytest.raises(ValueError, match="invalid or repeated next page link"):
            self.mock_data_product.get_data_product_reviews()
        assert requests_mock.call_count == call_count

    def test_get_data_product_reviews_propagates_page_errors(self, requests_mock: Mocker) -> None:
        """Raise an HTTP error if a later product review page fails.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. An assertion verifies the HTTP status on the exception.
        """
        first_page = {"data": [build_product_review_summary("first")], "total": 2, "total_pending_count": 4, "next": "?offset=1", "previous": None}
        requests_mock.get(PRODUCT_REVIEWS_PATH, [{"json": first_page}, {"status_code": 403, "json": {"detail": "Forbidden"}}])

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_data_product_reviews()
        assert error.value.response is not None
        assert error.value.response.status_code == 403

    def test_get_data_product_reviews_rejects_wrong_query_type(self, requests_mock: Mocker) -> None:
        """Check that a different SDK query model fails before making an HTTP call.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. Assertions verify local type validation and the lack of HTTP calls.
        """
        with pytest.raises(UnsupportedQueryParams, match="DataProductReviewsParams"):
            self.mock_data_product.get_data_product_reviews(cast(allie.DataProductReviewsParams, DataProductParams(limit=1)))
        assert requests_mock.call_count == 0

    def test_get_workflow_requests(self, requests_mock: Mocker) -> None:
        """Retrieve typed workflow requests using all filters and Token auth.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify request filters and nested response mapping.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/workflow-requests/",
            json=[
                {
                    "id": "4459bebd-7f92-443d-b216-289148606301",
                    "status": "pending_approval",
                    "product": {"external_product_id": "finance:sales", "data_product_version": "2.0.0"},
                    "initiator_info": {"id": 42},
                    "required_approval_count": 2,
                    "current_approval_count": 0,
                }
            ],
        )
        params = DataProductWorkflowRequestParams(
            data_product_id="finance:sales",
            marketplace_id="finance:public",
            target_id="87738a62-e0c6-4968-85f8-ee51a69bb4ca",
            status="pending_approval",
            created_by_me=False,
            limit=1,
            offset=0,
        )

        workflows = self.mock_data_product.get_workflow_requests(params)

        assert len(workflows) == 1
        assert isinstance(workflows[0], DataProductWorkflowRequest)
        assert workflows[0].product is not None
        assert workflows[0].product.external_product_id == "finance:sales"
        assert workflows[0].product.data_product_version == "2.0.0"
        assert workflows[0].initiator_info is not None
        assert workflows[0].initiator_info.id == 42
        assert workflows[0].required_approval_count == 2
        assert workflows[0].current_approval_count == 0
        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.headers["Token"] == "test-token"
        assert "Authorization" not in request.headers
        assert request.qs == {name: [str(value).lower()] for name, value in params.generate_params_dict().items()}

    @pytest.mark.parametrize("params", [None, DataProductWorkflowRequestParams(), DataProductWorkflowRequestParams(status="approved", created_by_me=True)])
    @pytest.mark.parametrize("last_page", [[{"id": "third"}], []])
    def test_get_workflow_requests_paginates(self, requests_mock: Mocker, params: DataProductWorkflowRequestParams | None, last_page: list[dict[str, str]]) -> None:
        """Fetch full pages until a short or empty page, preserving filters.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            params (DataProductWorkflowRequestParams | None): Unbounded filters.
            last_page (list[dict[str, str]]): Short or empty terminal page.

        Returns:
            None: Assertions verify offsets, complete results, and unchanged input.
        """
        self.mock_data_product.page_size = 2
        requests_mock.get(
            "/dps/integration/data-products/v1/workflow-requests/",
            [
                {"json": [{"id": "first"}, {"id": "second"}]},
                {"json": last_page},
            ],
        )
        original_params = params.generate_params_dict() if params is not None else {}

        workflows = self.mock_data_product.get_workflow_requests(params)

        assert [workflow.id for workflow in workflows] == ["first", "second"] + [item["id"] for item in last_page]
        assert requests_mock.call_count == 2
        first_query = {name: [str(value).lower()] for name, value in original_params.items()} | {"limit": ["2"]}
        assert requests_mock.request_history[0].qs == first_query
        assert requests_mock.request_history[1].qs == first_query | {"offset": ["2"]}
        if params is not None:
            assert params.generate_params_dict() == original_params

    @pytest.mark.parametrize("params", [DataProductWorkflowRequestParams(limit=1), DataProductWorkflowRequestParams(offset=0), DataProductWorkflowRequestParams(offset=5)])
    def test_get_workflow_requests_with_bounds(self, requests_mock: Mocker, params: DataProductWorkflowRequestParams) -> None:
        """Treat either explicit pagination bound as a request for one page.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            params (DataProductWorkflowRequestParams): Explicit pagination bound.

        Returns:
            None: Assertions verify bounds and only one HTTP request.
        """
        self.mock_data_product.page_size = 1
        requests_mock.get("/dps/integration/data-products/v1/workflow-requests/", json=[{"id": "first"}])

        assert len(self.mock_data_product.get_workflow_requests(params)) == 1
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {name: [str(value)] for name, value in params.generate_params_dict().items()}

    def test_get_workflow_requests_empty_and_page_limit(self, requests_mock: Mocker) -> None:
        """Return an empty list and cap the shared page size at the API maximum.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the empty result and limit=100.
        """
        requests_mock.get("/dps/integration/data-products/v1/workflow-requests/", json=[])

        assert self.mock_data_product.get_workflow_requests() == []
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {"limit": ["100"]}

    @pytest.mark.parametrize("response", [{}, {"results": []}, [None], ["invalid"], "invalid"])
    def test_get_workflow_requests_rejects_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed workflow response bodies.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            response (object): Invalid response body to return.

        Returns:
            None: An assertion verifies a clear response validation error.
        """
        requests_mock.get("/dps/integration/data-products/v1/workflow-requests/", json=response)
        with pytest.raises(ValueError, match="Workflow request responses must be a list of objects"):
            self.mock_data_product.get_workflow_requests()

    @pytest.mark.parametrize("second_page", [{"status_code": 403, "json": {"detail": "Forbidden"}}, {"json": {"results": []}}])
    def test_get_workflow_requests_propagates_later_page_errors(self, requests_mock: Mocker, second_page: dict[str, Any]) -> None:
        """Raise on failed later pages instead of returning partial results.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            second_page (dict[str, Any]): HTTP failure or invalid second page.

        Returns:
            None: Assertions verify errors propagate after the first page.
        """
        self.mock_data_product.page_size = 1
        requests_mock.get("/dps/integration/data-products/v1/workflow-requests/", [{"json": [{"id": "first"}]}, second_page])

        with pytest.raises(requests.HTTPError if "status_code" in second_page else ValueError):
            self.mock_data_product.get_workflow_requests()
        assert requests_mock.call_count == 2

    @pytest.mark.parametrize("status_code", [401, 403, 422])
    def test_get_workflow_requests_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate authentication, permission, and API validation failures.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            status_code (int): Failed API response status.

        Returns:
            None: An assertion verifies the original HTTP status is retained.
        """
        requests_mock.get("/dps/integration/data-products/v1/workflow-requests/", status_code=status_code, json={"detail": "Rejected"})
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_workflow_requests()
        assert error.value.response is not None
        assert error.value.response.status_code == status_code

    @pytest.mark.parametrize("params", [{}, {"status": "approved"}, DataProductParams(), "invalid"])
    def test_get_workflow_requests_rejects_wrong_query_type(self, requests_mock: Mocker, params: object) -> None:
        """Reject unsupported query parameter types before making HTTP requests.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            params (object): Invalid query parameter object.

        Returns:
            None: Assertions verify the exception type and absence of HTTP calls.
        """
        with pytest.raises(UnsupportedQueryParams, match="DataProductWorkflowRequestParams"):
            self.mock_data_product.get_workflow_requests(cast(DataProductWorkflowRequestParams, params))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        "params",
        [DataProductWorkflowRequestParams(status="invalid"), DataProductWorkflowRequestParams(limit=101), DataProductWorkflowRequestParams(offset=-1)],
    )
    def test_get_workflow_requests_validates_filters(self, requests_mock: Mocker, params: DataProductWorkflowRequestParams) -> None:
        """Reject invalid workflow filters before making HTTP requests.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            params (DataProductWorkflowRequestParams): Invalid filters.

        Returns:
            None: Assertions verify validation occurs before HTTP requests.
        """
        with pytest.raises(ValueError, match="Workflow"):
            self.mock_data_product.get_workflow_requests(params)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("status", ["approved", "pending_approval"])
    @pytest.mark.parametrize(
        "action_request, expected_body",
        [
            (None, None),
            (DataProductWorkflowActionRequest(), {}),
            (DataProductWorkflowActionRequest(comment=""), {"comment": ""}),
            (DataProductWorkflowActionRequest(comment="Reviewed — ready to publish"), {"comment": "Reviewed — ready to publish"}),
        ],
    )
    def test_approve_workflow_request(
        self,
        requests_mock: Mocker,
        status: str,
        action_request: DataProductWorkflowActionRequest | None,
        expected_body: dict[str, str] | None,
    ) -> None:
        """Approve with optional comments and retain the updated workflow state.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            status (str): Workflow status after recording the approval.
            action_request (DataProductWorkflowActionRequest | None): Optional body.
            expected_body (dict[str, str] | None): Expected JSON or absent body.

        Returns:
            None: Assertions verify the wire request, job, and typed workflow.
        """
        instance_id = "4459bebd-7f92-443d-b216-289148606301"
        url = f"https://test.com/dps/integration/data-products/v1/workflow-requests/{instance_id}/approve"
        response = {
            "id": instance_id,
            "workflow_id": "b0838f50-a82f-462b-93a1-68eb0f09357e",
            "product": {"external_product_id": "finance:sales", "data_product_version": "2.0.0", "chat_enabled": False},
            "external_marketplace_id": "finance:public",
            "status": status,
            "current_step_order": 0,
            "required_approval_count": 2,
            "current_approval_count": 1 if status == "pending_approval" else 2,
            "action_type": "list",
            "action_payload": '{"version": "2.0.0"}',
            "comments": "Please review",
            "initiator_info": {"id": 42, "display_name": "Reviewer"},
            "initiated_at": "2026-11-30T10:00:00Z",
            "completed_at": "2026-11-30T11:00:00Z" if status == "approved" else None,
            "ts_updated": "2026-11-30T12:00:00+01:00",
            "standards_evaluation": [{"passed": True, "custom": {"score": 98.5}}],
        }
        requests_mock.post(url, json=response)

        job = self.mock_data_product.approve_workflow_request(workflow_request_id=instance_id, action_request=action_request)

        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        workflow = job.result
        assert isinstance(workflow, DataProductWorkflowRequest)
        assert workflow.id == instance_id
        assert workflow.workflow_id == response["workflow_id"]
        assert workflow.status == status
        assert workflow.current_step_order == 0
        assert workflow.current_approval_count == response["current_approval_count"]
        assert workflow.required_approval_count == 2
        assert workflow.product is not None
        assert workflow.product.external_product_id == "finance:sales"
        assert workflow.product.data_product_version == "2.0.0"
        assert workflow.product.chat_enabled is False
        assert workflow.external_marketplace_id == "finance:public"
        assert workflow.initiator_info is not None
        assert workflow.initiator_info.display_name == "Reviewer"
        assert workflow.initiated_at == datetime(2026, 11, 30, 10, tzinfo=timezone.utc)
        assert workflow.ts_updated is not None
        assert workflow.ts_updated.utcoffset() == timedelta(hours=1)
        assert workflow.completed_at == (datetime(2026, 11, 30, 11, tzinfo=timezone.utc) if status == "approved" else None)
        assert workflow.action_payload == response["action_payload"]
        assert workflow.standards_evaluation == response["standards_evaluation"]
        assert workflow.comments == "Please review"
        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.method == "POST"
        assert request.url == url
        assert request.qs == {}
        assert request.headers["Token"] == "test-token"
        assert request.headers["Content-Type"].split(";")[0] == "application/json"
        assert "Authorization" not in request.headers
        if expected_body is None:
            assert request.body in (None, "", b"")
        else:
            assert request.json() == expected_body

    @pytest.mark.parametrize("target_kind", ["agent", "feed"])
    def test_approve_workflow_request_non_product_targets(self, requests_mock: Mocker, target_kind: str) -> None:
        """Preserve null agent details and hydrate feed approval details.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            target_kind (str): Non-product target being approved.

        Returns:
            None: Assertions verify nullable targets and typed feed details.
        """
        instance_id = "4459bebd-7f92-443d-b216-289148606301"
        requests_mock.post(
            f"/dps/integration/data-products/v1/workflow-requests/{instance_id}/approve",
            json={
                "id": instance_id,
                "target_kind": target_kind,
                "target_id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
                "data_product_id": None,
                "data_product_version_id": None,
                "product": {"external_product_id": None},
                "agent": None,
                "feed": {"external_feed_id": "sales-feed", "page_count": 2, "created_by_info": {"id": 42}} if target_kind == "feed" else None,
                "status": "approved",
            },
        )

        workflow = self.mock_data_product.approve_workflow_request(instance_id).result

        assert isinstance(workflow, DataProductWorkflowRequest)
        assert workflow.target_kind == target_kind
        assert workflow.target_id == "87738a62-e0c6-4968-85f8-ee51a69bb4ca"
        assert workflow.data_product_id is None
        assert workflow.data_product_version_id is None
        assert workflow.product is not None
        assert workflow.product.external_product_id is None
        assert workflow.agent is None
        if target_kind == "feed":
            assert isinstance(workflow.feed, DataProductWorkflowFeedSummary)
            assert workflow.feed.external_feed_id == "sales-feed"
            assert workflow.feed.page_count == 2
            assert workflow.feed.created_by_info is not None
            assert workflow.feed.created_by_info.id == 42
        else:
            assert workflow.feed is None

    @pytest.mark.parametrize("instance_id", [None, "", " ", "not-a-uuid", "../approve", 42, True])
    def test_approve_workflow_request_rejects_invalid_id(self, requests_mock: Mocker, instance_id: object) -> None:
        """Reject missing or invalid workflow UUIDs before sending a request.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            instance_id (object): Invalid workflow request identifier.

        Returns:
            None: Assertions verify validation prevents HTTP calls.
        """
        with pytest.raises(InvalidPostBody, match="instance_id"):
            self.mock_data_product.approve_workflow_request(cast(str, instance_id))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("action_request", [{}, {"comment": "Reviewed"}, "Reviewed", [], False, DataProductVersionStatusUpdate(status="ready")])
    def test_approve_workflow_request_rejects_wrong_body(self, requests_mock: Mocker, action_request: object) -> None:
        """Reject unsupported body types, including falsey values.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            action_request (object): Unsupported action body.

        Returns:
            None: Assertions verify body type validation prevents HTTP calls.
        """
        with pytest.raises(UnsupportedPostBody, match="DataProductWorkflowActionRequest"):
            self.mock_data_product.approve_workflow_request("4459bebd-7f92-443d-b216-289148606301", cast(DataProductWorkflowActionRequest, action_request))
        assert requests_mock.call_count == 0

    def test_approve_workflow_request_rejects_invalid_comment(self, requests_mock: Mocker) -> None:
        """Revalidate a mutated comment before submitting an approval.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify invalid comments prevent HTTP calls.
        """
        action_request = DataProductWorkflowActionRequest(comment="Reviewed")
        action_request.comment = cast(str, 42)
        with pytest.raises(InvalidPostBody, match="comment"):
            self.mock_data_product.approve_workflow_request("4459bebd-7f92-443d-b216-289148606301", action_request)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_approve_workflow_request_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate documented API failures with their response details.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            status_code (int): Failed API response status.

        Returns:
            None: Assertions verify the original HTTP error remains available.
        """
        instance_id = "4459bebd-7f92-443d-b216-289148606301"
        requests_mock.post(f"/dps/integration/data-products/v1/workflow-requests/{instance_id}/approve", status_code=status_code, json={"detail": "Rejected"})
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.approve_workflow_request(instance_id)
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == {"detail": "Rejected"}
        assert requests_mock.call_count == 1

    @pytest.mark.parametrize("response", [None, [], {}, "", "unexpected", 42])
    def test_approve_workflow_request_rejects_malformed_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject empty or non-object success bodies instead of losing content.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            response (object): Invalid successful response body.

        Returns:
            None: An assertion verifies malformed results raise ValueError.
        """
        instance_id = "4459bebd-7f92-443d-b216-289148606301"
        requests_mock.post(f"/dps/integration/data-products/v1/workflow-requests/{instance_id}/approve", json=response)
        with pytest.raises(ValueError, match="Workflow approval responses"):
            self.mock_data_product.approve_workflow_request(instance_id)

    @pytest.mark.parametrize("specification_format", ["json", "yaml", None])
    def test_get_data_products(self, requests_mock: Mocker, specification_format: Literal["json", "yaml"] | None) -> None:
        """List products with typed specifications when the API supplies them.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            specification_format: Specification format supplied by the API, or None.

        Returns:
            None. Checks specification fields, authentication, and query parameters.
        """
        specification = build_data_product_spec()
        specification_fields: dict[str, str | dict[str, Any]] = {}
        if specification_format == "json":
            specification_fields["spec_json"] = specification.generate_api_payload()
        elif specification_format == "yaml":
            specification_fields["spec_yaml"] = yaml.safe_dump(specification.generate_api_payload())

        requests_mock.register_uri(
            method="GET",
            url="/dps/integration/data-products/v1/data-product/",
            json={
                "count": 1,
                "next": None,
                "previous": None,
                "results": [
                    {
                        "product_id": "finance:last_quarter_sales",
                        "version_id": "1.0.0",
                        "status": "draft",
                        **specification_fields,
                    }
                ],
            },
            status_code=200,
        )

        result = self.mock_data_product.get_data_products(
            DataProductParams(
                limit=50,
                offset=5,
                product_ids=["finance:last_quarter_sales"],
                group_by_product=True,
            )
        )

        assert len(result) == 1
        product = result[0]
        assert product.product_id == "finance:last_quarter_sales"
        assert product.spec == (specification if specification_fields else None)
        assert product.spec_json == specification_fields.get("spec_json")
        assert product.spec_yaml == specification_fields.get("spec_yaml")
        request = requests_mock.request_history[0]
        assert request.headers["Token"] == "test-token"
        assert "Authorization" not in request.headers
        assert request.qs["limit"] == ["50"]
        assert request.qs["skip"] == ["5"]
        assert request.qs["product_ids"] == ["finance:last_quarter_sales"]
        assert request.qs["group_by_product"][0].lower() == "true"

    @pytest.mark.parametrize("version_id", [None, "2.0.0"])
    def test_get_data_product_returns_model(self, requests_mock: Mocker, version_id: str | None) -> None:
        """Retrieve a product or version with its typed and original specifications.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            version_id: Version to request, or None to fetch the product.

        Returns:
            None. Checks the response fields and the request.
        """
        product_id = "finance:last_quarter_sales"
        specification_json = build_data_product_spec().generate_api_payload()
        specification_json["product"]["version"] = "2.0.0"
        specification_json["product"]["x-description"] = "Ventes réalisées"
        specification_json["x-custom"] = {"enabled": True, "values": [None, 42, "001"]}
        specification_yaml = "# Sales specification\nproduct:\n  version: '1.0.0'\n  x-custom: true\n"
        path = f"/dps/integration/data-products/v1/data-product/{product_id}/"
        if version_id is not None:
            path += f"version/{version_id}/"
        requests_mock.get(
            path,
            json={
                "product_id": product_id,
                "version_id": "2.0.0",
                "status": "ready",
                "spec_json": specification_json,
                "spec_yaml": specification_yaml,
            },
        )

        if version_id is None:
            result = self.mock_data_product.get_data_product(product_id)
        else:
            result = self.mock_data_product.get_data_product_version(product_id, version_id)

        assert isinstance(result, DataProduct)
        assert result.product_id == product_id
        assert result.version_id == "2.0.0"
        assert result.status == "ready"
        assert result.spec_yaml == specification_yaml
        assert result.spec_json == specification_json
        assert isinstance(result.spec, DataProductSpec)
        assert isinstance(result.spec.product, DataProductSpecDefinition)
        assert result.spec.product.version == "2.0.0"
        assert isinstance(result.spec.product.en, DataProductDescription)
        assert result.spec.product.en.name == "Last Quarter Sales"
        assert result.spec.product.extensions == {"x-description": "Ventes réalisées"}
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {}

    @pytest.mark.parametrize("specification_json", [None, {}])
    def test_get_data_product_version_maps_yaml_only_specification(
        self, requests_mock: Mocker, specification_json: dict[str, Any] | None
    ) -> None:
        """Populate the typed specification from YAML when JSON is unavailable.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            specification_json: Missing or empty JSON specification.

        Returns:
            None. Checks the parsed model and the original specification fields.
        """
        specification_yaml = "# Sales specification\nproduct:\n  productId: finance:last_quarter_sales\n  version: '1.0.0'\n"
        requests_mock.get(
            "/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/version/1.0.0/",
            json={"spec_yaml": specification_yaml, "spec_json": specification_json},
        )

        result = self.mock_data_product.get_data_product_version("finance:last_quarter_sales", "1.0.0")

        assert result.spec_yaml == specification_yaml
        assert result.spec_json == specification_json
        assert isinstance(result.spec, DataProductSpec)
        assert isinstance(result.spec.product, DataProductSpecDefinition)
        assert result.spec.product.productId == "finance:last_quarter_sales"
        assert result.spec.product.version == "1.0.0"

    @pytest.mark.parametrize("specification_fields", [{}, {"spec_yaml": " \n", "spec_json": {}}, {"spec_yaml": "# No specification\n"}])
    def test_get_data_product_version_handles_empty_specification(self, requests_mock: Mocker, specification_fields: dict[str, Any]) -> None:
        """Return version metadata when the available specification fields are empty.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            specification_fields: Empty specification fields returned by Alation.

        Returns:
            None. Checks that the original values are preserved and spec is None.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/version/1.0.0/",
            json={"version_id": "1.0.0", **specification_fields},
        )

        result = self.mock_data_product.get_data_product_version("finance:last_quarter_sales", "1.0.0")

        assert result.version_id == "1.0.0"
        assert result.spec is None
        assert result.spec_yaml == specification_fields.get("spec_yaml")
        assert result.spec_json == specification_fields.get("spec_json")

    def test_get_data_product_propagates_http_errors(self, requests_mock: Mocker) -> None:
        """Propagate the HTTP error returned for a missing product.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. Checks the API error's status code.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/",
            json={"message": "Product not found."},
            status_code=404,
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_data_product("finance:last_quarter_sales")

        assert error.value.response is not None
        assert error.value.response.status_code == 404

    def test_get_data_product_version_propagates_http_errors(self, requests_mock: Mocker) -> None:
        """Propagate the HTTP error returned for a missing version.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. Checks the API error's status code.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/version/1.0.0/",
            json={"message": "Version not found."},
            status_code=404,
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_data_product_version("finance:last_quarter_sales", "1.0.0")

        assert error.value.response is not None
        assert error.value.response.status_code == 404

    @pytest.mark.parametrize(
        ("product_id", "version_id", "missing_field"),
        [(None, "1.0.0", "product_id"), ("", "1.0.0", "product_id"), ("sales", None, "version_id"), ("sales", "", "version_id")],
    )
    def test_get_data_product_version_requires_identifiers(
        self, requests_mock: Mocker, product_id: str | None, version_id: str | None, missing_field: str
    ) -> None:
        """Validate both identifiers before requesting a version.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            product_id: Product identifier supplied by the caller.
            version_id: Version identifier supplied by the caller.
            missing_field: Identifier expected in the validation error.

        Returns:
            None. Checks that validation fails before a network request.
        """
        with pytest.raises(InvalidPostBody, match=f"'{missing_field}' must be provided"):
            self.mock_data_product.get_data_product_version(cast(str, product_id), cast(str, version_id))

        assert not requests_mock.called

    def test_create_data_product_from_model(self, requests_mock: Mocker) -> None:
        """Create a product from a typed specification and preserve its response in a job.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the successful job, response payload, and sent specification.
        """
        response_body = {
            "product_id": "finance:last_quarter_sales",
            "version_id": "1.0.0",
            "status": "draft",
        }
        requests_mock.register_uri(
            method="POST",
            url="/dps/integration/data-products/v1/data-product/",
            json=response_body,
            status_code=201,
        )

        result = self.mock_data_product.create_data_product(build_data_product_spec())

        assert result == JobDetails(status="successful", msg="", result=response_body)
        request = requests_mock.request_history[0]
        payload = json.loads(request.text)
        assert payload["product"]["productId"] == "finance:last_quarter_sales"
        assert payload["product"]["recordSets"]["sales"]["schema"][0]["name"] == "month"

    def test_create_data_product_from_yaml_string(self, requests_mock: Mocker) -> None:
        """Verify that product creation sends the original YAML string unchanged.

        Args:
            requests_mock: Fixture intercepting the creation request.

        Returns:
            None. Checks the request body and YAML content type.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_data_product
        """
        requests_mock.register_uri(
            method="POST",
            url="/dps/integration/data-products/v1/data-product/",
            json={
                "product_id": "finance:last_quarter_sales",
                "version_id": "1.0.0",
                "status": "draft",
            },
            status_code=201,
        )

        yaml_payload = "product:\n  productId: finance:last_quarter_sales\n  version: 1.0.0\n"
        self.mock_data_product.create_data_product(yaml_payload)

        request = requests_mock.request_history[0]
        assert request.headers["Content-Type"] == "application/x-yaml; charset=utf-8"
        assert request.text == yaml_payload

    def test_partial_update_data_product(self, requests_mock: Mocker) -> None:
        """Verify the latest-version PATCH sends only supplied fields and maps the response.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. Assertions check the PATCH request and the returned version.
        """
        endpoint = requests_mock.patch(
            "/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/",
            json={
                "id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
                "product_id": "finance:last_quarter_sales",
                "version_id": "2.0.0",
                "status": 1,
                "chat_enabled": False,
                "related_assets_enabled": True,
                "delivery_systems_enabled": False,
                "release_notes": None,
                "spec_json": build_data_product_spec().generate_api_payload(),
            },
        )

        job = self.mock_data_product.partial_update_data_product(
            product_id="finance:last_quarter_sales",
            update=allie.DataProductVersionPartialUpdate(
                status=allie.DataProductVersionStatus.READY,
                chat_enabled=False,
                delivery_systems_enabled=False,
                release_notes=None,
            ),
        )

        assert endpoint.call_count == 1
        assert endpoint.last_request is not None
        assert endpoint.last_request.headers["Content-Type"].startswith("application/json")
        assert endpoint.last_request.json() == {
            "status": 1,
            "chat_enabled": False,
            "delivery_systems_enabled": False,
            "release_notes": None,
        }
        assert job.status == "successful"
        assert isinstance(job.result, allie.DataProductVersion)
        assert job.result.product_id == "finance:last_quarter_sales"
        assert job.result.version_id == "2.0.0"
        assert job.result.status == 1
        assert job.result.chat_enabled is False
        assert job.result.related_assets_enabled is True
        assert job.result.delivery_systems_enabled is False
        assert job.result.release_notes is None
        assert isinstance(job.result.spec, DataProductSpec)
        assert job.result.spec_json == build_data_product_spec().generate_api_payload()

    def test_partial_update_data_product_rejects_empty_update(self, requests_mock: Mocker, caplog: pytest.LogCaptureFixture) -> None:
        """Verify that an empty update logs a warning and makes no request.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            caplog: Fixture capturing log records.

        Returns:
            None. Assertions check the exception, warning, and absence of a request.
        """
        with pytest.raises(InvalidPostBody, match="must include at least one field"):
            self.mock_data_product.partial_update_data_product("sales", allie.DataProductVersionPartialUpdate())

        assert any(record.levelname == "WARNING" and "must include at least one field" in record.message for record in caplog.records)
        assert not requests_mock.called

    @pytest.mark.parametrize(
        ("product_id", "update", "error", "message"),
        [
            ("", allie.DataProductVersionPartialUpdate(), InvalidPostBody, "'product_id' must be provided"),
            ("sales", None, InvalidPostBody, "'update' is required"),
            ("sales", {"chat_enabled": False}, UnsupportedPostBody, "DataProductVersionPartialUpdate"),
        ],
    )
    def test_partial_update_data_product_validates_arguments(
        self,
        requests_mock: Mocker,
        product_id: str,
        update: allie.DataProductVersionPartialUpdate | dict[str, bool] | None,
        error: type[Exception],
        message: str,
    ) -> None:
        """Reject missing or unsupported arguments before making a request.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            product_id: Product identifier supplied by the caller.
            update: Payload supplied by the caller.
            error: Expected exception class.
            message: Expected pattern in the error message.

        Returns:
            None. Assertions check the local error and absence of a request.
        """
        with pytest.raises(error, match=message):
            self.mock_data_product.partial_update_data_product(product_id, cast(allie.DataProductVersionPartialUpdate, update))

        assert not requests_mock.called

    @pytest.mark.parametrize("status_code", [403, 404, 422])
    def test_partial_update_data_product_raises_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate a PATCH error for an external ID requiring URL encoding.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            status_code: Error status returned by Alation.

        Returns:
            None. The assertion checks the error status seen by the caller.
        """
        requests_mock.patch(
            "/dps/integration/data-products/v1/data-product/finance:sales%2Fnorth%3Fdraft/",
            json={"detail": "Update rejected."},
            status_code=status_code,
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.partial_update_data_product(
                "finance:sales/north?draft", allie.DataProductVersionPartialUpdate(related_assets_enabled=False)
            )

        assert error.value.response is not None
        assert error.value.response.status_code == status_code

    def test_partial_update_data_product_rejects_non_object_response(self, requests_mock: Mocker) -> None:
        """Reject a successful HTTP response with a body that is not a product version object.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. The assertion checks the response shape error.
        """
        requests_mock.patch("/dps/integration/data-products/v1/data-product/sales/", json=[])

        with pytest.raises(TypeError, match="Expected a data product version as a JSON object"):
            self.mock_data_product.partial_update_data_product("sales", allie.DataProductVersionPartialUpdate(release_notes="Updated notes"))

    @pytest.mark.parametrize(("product_status", "status_code"), [("ready", 201), ("draft", 200)])
    def test_update_data_product_version_status(self, requests_mock: Mocker, product_status: str, status_code: int) -> None:
        """Verify version status updates return a job containing the typed product.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            product_status (str): Product version status to request and return.
            status_code (int): Successful HTTP response status to exercise.

        Returns:
            None: Assertions verify operation status, product details, and payload.
        """
        requests_mock.register_uri(
            method="PUT",
            url="/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/version/1.0.0/",
            json={
                "product_id": "finance:last_quarter_sales",
                "version_id": "1.0.0",
                "status": product_status,
                "spec_json": build_data_product_spec().generate_api_payload(),
            },
            status_code=status_code,
        )

        result = self.mock_data_product.update_data_product_version_status(
            "finance:last_quarter_sales",
            "1.0.0",
            DataProductVersionStatusUpdate(status=product_status),
        )

        assert isinstance(result, JobDetails)
        assert result.status == "successful"
        assert result.msg == ""
        assert isinstance(result.result, DataProduct)
        assert result.result.product_id == "finance:last_quarter_sales"
        assert result.result.version_id == "1.0.0"
        assert result.result.status == product_status
        assert isinstance(result.result.spec, DataProductSpec)
        assert isinstance(result.result.spec.product, DataProductSpecDefinition)
        assert isinstance(result.result.spec.product.en, DataProductDescription)
        assert result.result.spec.product.en.name == "Last Quarter Sales"
        assert result.result.spec_json == build_data_product_spec().generate_api_payload()
        assert result.result.spec_yaml is None
        assert json.loads(requests_mock.request_history[0].text) == {"status": product_status}

    def test_update_data_product_version_status_raises_http_error(self, requests_mock: Mocker) -> None:
        """Verify a rejected version update raises instead of returning a success job.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the API error propagates to the caller.
        """
        requests_mock.put(
            "/dps/integration/data-products/v1/data-product/finance:last_quarter_sales/version/1.0.0/",
            json={"message": "Permission denied."},
            status_code=403,
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.update_data_product_version_status(
                "finance:last_quarter_sales",
                "1.0.0",
                DataProductVersionStatusUpdate(status="ready"),
            )

        assert error.value.response is not None
        assert error.value.response.status_code == 403

    @pytest.mark.parametrize(
        ("version_id", "path", "peer_created"),
        [("1.0.0", DRIFT_CHECK_PATH, True), ("1.0.0+metadata", DRIFT_CHECK_PATH.replace("1.0.0", "1.0.0%2Bmetadata"), False)],
    )
    def test_trigger_drift_check(self, requests_mock: Mocker, version_id: str, path: str, peer_created: bool) -> None:
        """Send a bodyless POST and map both possible drift check outcomes.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            version_id: External version identifier to check.
            path: Expected path with the version identifier encoded.
            peer_created: Boolean returned by Alation.

        Returns:
            None. Assertions verify the request and typed result.
        """
        url = f"https://test.com{path}"
        request = requests_mock.post(url, json={"peer_created": peer_created})

        job = self.mock_data_product.trigger_drift_check(product_id="finance:last_quarter_sales", version_id=version_id)

        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert isinstance(job.result, allie.DataProductDriftCheckResponse)
        assert job.result.peer_created is peer_created
        assert request.call_count == 1
        assert request.last_request is not None
        assert request.last_request.url == url
        assert request.last_request.headers["TOKEN"] == "test-token"
        assert request.last_request.body is None

    @pytest.mark.parametrize(
        ("product_id", "version_id", "missing_field"),
        [(None, "1.0.0", "product_id"), ("", "1.0.0", "product_id"), ("sales", None, "version_id"), ("sales", "", "version_id")],
    )
    def test_trigger_drift_check_requires_identifiers(
        self, requests_mock: Mocker, product_id: str | None, version_id: str | None, missing_field: str
    ) -> None:
        """Reject missing external identifiers before sending the POST.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            product_id: External product identifier or a missing value.
            version_id: External version identifier or a missing value.
            missing_field: Identifier expected in the validation error.

        Returns:
            None. Assertions verify the validation error and absence of HTTP requests.
        """
        with pytest.raises(InvalidPostBody, match=f"'{missing_field}' must be provided"):
            self.mock_data_product.trigger_drift_check(cast(str, product_id), cast(str, version_id))

        assert not requests_mock.called

    @pytest.mark.parametrize(
        ("status_code", "detail"),
        [(403, "Update permission required"), (404, "Version not found"), (422, "The version is archived")],
    )
    def test_trigger_drift_check_propagates_http_errors(self, requests_mock: Mocker, status_code: int, detail: str) -> None:
        """Preserve the HTTP status and details when Alation rejects the check.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            status_code: Failed API response status.
            detail: Error message sent by Alation.

        Returns:
            None. Assertions verify the original response is available on the error.
        """
        requests_mock.post(DRIFT_CHECK_PATH, json={"detail": detail}, status_code=status_code)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.trigger_drift_check("finance:last_quarter_sales", "1.0.0")

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == {"detail": detail}

    @pytest.mark.parametrize("response", [[], {}, {"peer_created": "false"}, {"peer_created": 0}, {"peer_created": None}])
    def test_trigger_drift_check_rejects_invalid_outcome(self, requests_mock: Mocker, response: object) -> None:
        """Reject a success response with a missing or invalid drift outcome.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            response: Malformed JSON response body.

        Returns:
            None. An assertion verifies the malformed response raises ValueError.
        """
        requests_mock.post(DRIFT_CHECK_PATH, json=response)

        with pytest.raises(ValueError, match="boolean 'peer_created'"):
            self.mock_data_product.trigger_drift_check("finance:last_quarter_sales", "1.0.0")

    def test_get_and_delete_marketplace(self, requests_mock: Mocker) -> None:
        """Verify marketplace listing and deletion.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the returned models and query parameters.
        """
        requests_mock.register_uri(
            method="GET",
            url="/dps/integration/data-products/v1/marketplace/",
            json=[
                {
                    "external_marketplace_id": "finance:public",
                    "products_total": 1,
                }
            ],
            status_code=200,
        )
        requests_mock.register_uri(
            method="DELETE",
            url="/dps/integration/data-products/v1/marketplace/finance:public/",
            text="",
            status_code=204,
        )

        marketplaces = self.mock_data_product.get_data_marketplaces(
            DataMarketplaceParams(limit=20, offset=0)
        )
        deleted = self.mock_data_product.delete_data_marketplace("finance:public")

        assert marketplaces[0].external_marketplace_id == "finance:public"
        assert deleted.status == "successful"
        assert requests_mock.request_history[0].qs["skip"] == ["0"]

    @pytest.mark.parametrize("query_params", [None, DataMarketplaceParams()])
    def test_get_data_marketplace_fetches_all_product_pages(
        self, requests_mock: Mocker, query_params: DataMarketplaceParams | None
    ) -> None:
        """Verify marketplace detail requests collect products across pages.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            query_params: Omitted or empty pagination parameters.

        Returns:
            None. Assertions verify product order, offsets, and marketplace details.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/finance:public/",
            [
                {
                    "json": {
                        "external_marketplace_id": "finance:public",
                        "spec": build_marketplace_spec().generate_api_payload(),
                        "products_total": 4,
                        "products": [{"product_id": "finance:sales"}, {"product_id": "finance:budget"}],
                    },
                },
                {"json": {"products": [{"product_id": "finance:revenue"}]}},
                {"json": {"products": [{"product_id": "finance:expenses"}]}},
            ],
        )

        marketplace = self.mock_data_product.get_data_marketplace("finance:public", query_params)

        assert marketplace.external_marketplace_id == "finance:public"
        assert isinstance(marketplace.spec, DataMarketplaceSpec)
        assert isinstance(marketplace.spec.marketplace, DataMarketplaceDefinition)
        assert isinstance(marketplace.spec.marketplace.en, DataMarketplaceLanguage)
        assert marketplace.spec.marketplace.en.name == "Finance Marketplace"
        assert marketplace.products_total == 4
        assert [product.product_id for product in marketplace.products] == [
            "finance:sales",
            "finance:budget",
            "finance:revenue",
            "finance:expenses",
        ]
        limit = [str(self.mock_data_product.page_size)]
        assert [request.qs for request in requests_mock.request_history] == [
            {"limit": limit},
            {"limit": limit, "skip": ["2"]},
            {"limit": limit, "skip": ["3"]},
        ]

    @pytest.mark.parametrize(
        ("query_params", "expected_query"),
        [
            (DataMarketplaceParams(limit=1), {"limit": ["1"]}),
            (DataMarketplaceParams(offset=0), {"skip": ["0"]}),
            (DataMarketplaceParams(limit=1, offset=2), {"limit": ["1"], "skip": ["2"]}),
        ],
    )
    def test_get_data_marketplace_with_bounds_fetches_one_product_page(
        self, requests_mock: Mocker, query_params: DataMarketplaceParams, expected_query: dict[str, list[str]]
    ) -> None:
        """Verify either explicit pagination parameter limits the request to one page.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            query_params: Explicit limit, offset, or both.
            expected_query: Query parameters expected on the request.

        Returns:
            None. Assertions verify the requested page and its query parameters.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/finance:public/",
            json={"products_total": 4, "products": [{"product_id": "finance:sales"}]},
        )

        marketplace = self.mock_data_product.get_data_marketplace("finance:public", query_params)

        assert marketplace.products_total == 4
        assert [product.product_id for product in marketplace.products] == ["finance:sales"]
        assert [request.qs for request in requests_mock.request_history] == [expected_query]

    def test_get_data_marketplace_rejects_incomplete_product_pagination(self, requests_mock: Mocker) -> None:
        """Reject an empty page when the count indicates more products should exist.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. Assertions verify that incomplete pagination raises an error.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/finance:public/",
            [
                {"json": {"products_total": 2, "products": [{"product_id": "finance:sales"}]}},
                {"json": {"products_total": 2, "products": []}},
            ],
        )

        with pytest.raises(ValueError, match="empty page before reaching 'products_total'"):
            self.mock_data_product.get_data_marketplace("finance:public")

        assert requests_mock.call_count == 2

    @pytest.mark.parametrize(
        "query_params",
        [None, DataMarketplaceParams(), DataMarketplaceParams(limit=20), DataMarketplaceParams(offset=0)],
    )
    def test_get_data_marketplaces_with_data_envelope(
        self, requests_mock: Mocker, query_params: DataMarketplaceParams | None
    ) -> None:
        """Verify marketplace envelopes are converted into a list of models.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            query_params (DataMarketplaceParams | None): Optional pagination bounds.

        Returns:
            None: Assertions verify marketplace details and request parameters.
        """
        marketplace_spec = build_marketplace_spec().generate_api_payload()
        specification_yaml = "marketplace:\n  marketplaceId: finance:public\n"
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/",
            json={
                "data": [
                    {
                        "id": "bad823ca-e618-4b54-8a1a-c201c2aeb4e3",
                        "defaultMarketplaceTemplate": "mp-tpl-default",
                        "external_marketplace_id": "finance:public",
                        "products": [{"product_id": "finance:last_quarter_sales"}],
                        "products_total": 1,
                        "spec": marketplace_spec,
                        "spec_yaml": specification_yaml,
                    },
                    {"external_marketplace_id": "sales:public", "products": [], "products_total": 0},
                ],
                "total": 2,
            },
        )

        marketplaces = self.mock_data_product.get_data_marketplaces(query_params)

        assert len(marketplaces) == 2
        assert all(isinstance(marketplace, DataMarketplace) for marketplace in marketplaces)
        assert marketplaces[0].external_marketplace_id == "finance:public"
        assert isinstance(marketplaces[0].spec, DataMarketplaceSpec)
        assert isinstance(marketplaces[0].spec.marketplace, DataMarketplaceDefinition)
        assert isinstance(marketplaces[0].spec.marketplace.en, DataMarketplaceLanguage)
        assert marketplaces[0].spec.marketplace.en.name == "Finance Marketplace"
        assert marketplaces[0].spec_yaml == specification_yaml
        assert marketplaces[0].products[0].product_id == "finance:last_quarter_sales"
        assert marketplaces[0].products_total == 1
        assert marketplaces[1].external_marketplace_id == "sales:public"
        assert marketplaces[1].products == []
        assert requests_mock.call_count == 1
        request = requests_mock.request_history[0]
        assert request.headers["Token"] == "test-token"
        assert "Authorization" not in request.headers
        if query_params is not None and query_params.offset is not None:
            assert request.qs == {"skip": ["0"]}
        else:
            expected_limit = query_params.limit if query_params is not None and query_params.limit is not None else self.mock_data_product.page_size
            assert request.qs == {"limit": [str(expected_limit)]}

    def test_get_data_marketplaces_paginates_data_envelopes(self, requests_mock: Mocker) -> None:
        """Verify unbounded listings fetch all marketplaces using total and skip.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify all pages are mapped and pagination advances.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/",
            [
                {"json": {"data": [{"external_marketplace_id": "finance:public"}], "total": 2}},
                {"json": {"data": [{"external_marketplace_id": "sales:public"}], "total": 2}},
            ],
        )

        marketplaces = self.mock_data_product.get_data_marketplaces()

        assert [marketplace.external_marketplace_id for marketplace in marketplaces] == ["finance:public", "sales:public"]
        assert requests_mock.call_count == 2
        assert requests_mock.request_history[0].qs == {"limit": [str(self.mock_data_product.page_size)]}
        assert requests_mock.request_history[1].qs == {"limit": [str(self.mock_data_product.page_size)], "skip": ["1"]}

    def test_get_data_marketplaces_with_bounds_fetches_one_page(self, requests_mock: Mocker) -> None:
        """Verify explicit pagination bounds prevent automatic page requests.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify only the requested page is fetched.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/",
            json={"data": [{"external_marketplace_id": "finance:public"}], "total": 10},
        )

        marketplaces = self.mock_data_product.get_data_marketplaces(DataMarketplaceParams(limit=1, offset=5))

        assert marketplaces[0].external_marketplace_id == "finance:public"
        assert requests_mock.call_count == 1
        assert requests_mock.request_history[0].qs == {"limit": ["1"], "skip": ["5"]}

    def test_get_data_marketplaces_with_empty_data_envelope(self, requests_mock: Mocker) -> None:
        """Verify an empty marketplace envelope returns an empty list.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the empty result requires only one request.
        """
        requests_mock.get("/dps/integration/data-products/v1/marketplace/", json={"data": [], "total": 0})

        assert self.mock_data_product.get_data_marketplaces() == []
        assert requests_mock.call_count == 1

    @pytest.mark.parametrize(
        "response",
        [
            {},
            {"data": None, "total": 0},
            {"data": {}, "total": 0},
            {"data": ["finance:public"], "total": 1},
            {"data": [], "total": "0"},
            {"data": [], "total": False},
            {"data": [], "total": -1},
        ],
    )
    def test_get_data_marketplaces_rejects_invalid_responses(self, requests_mock: Mocker, response: dict[str, object]) -> None:
        """Verify malformed responses raise a clear validation error.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            response (dict[str, object]): Invalid marketplace response to return.

        Returns:
            None: Assertions verify malformed responses are rejected immediately.
        """
        requests_mock.get("/dps/integration/data-products/v1/marketplace/", json=response)

        with pytest.raises(ValueError, match="Marketplace response"):
            self.mock_data_product.get_data_marketplaces()

        assert requests_mock.call_count == 1

    @pytest.mark.parametrize(
        "second_page, expected_error",
        [
            ({"json": {"data": [], "total": 2}}, ValueError),
            ({"json": {"detail": "Forbidden"}, "status_code": 403}, requests.HTTPError),
        ],
    )
    def test_get_data_marketplaces_raises_on_incomplete_pagination(
        self, requests_mock: Mocker, second_page: dict[str, object], expected_error: type[Exception]
    ) -> None:
        """Verify failed pagination raises instead of returning incomplete data.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            second_page (dict[str, object]): Empty or failed second-page response.
            expected_error (type[Exception]): Error expected from the second page.

        Returns:
            None: Assertions verify errors propagate without further requests.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/",
            [
                {"json": {"data": [{"external_marketplace_id": "finance:public"}], "total": 2}},
                second_page,
            ],
        )

        with pytest.raises(expected_error):
            self.mock_data_product.get_data_marketplaces()

        assert requests_mock.call_count == 2

    @pytest.mark.parametrize("payload_format", ["model", "dict", "yaml"])
    def test_create_data_marketplace_returns_message(self, requests_mock: Mocker, payload_format: str) -> None:
        """Verify marketplace creation returns the API message for each spec format.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            payload_format (str): Model, dictionary, or YAML request format.

        Returns:
            None: Assertions verify the success message and submitted specification.
        """
        message = "Marketplace with ID: finance:public successfully created."
        requests_mock.register_uri(
            method="POST",
            url="/dps/integration/data-products/v1/marketplace/",
            json={"message": message},
            status_code=201,
        )
        marketplace_spec: DataMarketplaceSpec | dict[str, object] | str = build_marketplace_spec()
        if payload_format == "dict":
            marketplace_spec = build_marketplace_spec().generate_api_payload()
        elif payload_format == "yaml":
            marketplace_spec = (
                "marketplace:\n"
                "  marketplaceId: finance:public\n"
                "  contactName: Allie\n"
                "  contactEmail: allie@example.com\n"
                "  en:\n"
                "    name: Finance Marketplace\n"
                "    description: Products for finance.\n"
            )

        result = self.mock_data_product.create_data_marketplace(marketplace_spec)

        assert result == JobDetails(status="successful", msg=message)
        request = requests_mock.request_history[0]
        if payload_format == "yaml":
            assert request.headers["Content-Type"] == "application/x-yaml; charset=utf-8"
            assert request.text == marketplace_spec
        else:
            assert json.loads(request.text) == build_marketplace_spec().generate_api_payload()

    def test_create_data_marketplace_with_empty_response(self, requests_mock: Mocker) -> None:
        """Verify marketplace creation handles an empty successful response.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: An assertion verifies the method returns None without a body.
        """
        requests_mock.register_uri(
            method="POST",
            url="/dps/integration/data-products/v1/marketplace/",
            text="",
            status_code=201,
        )

        assert self.mock_data_product.create_data_marketplace(build_marketplace_spec()) is None

    @pytest.mark.parametrize("payload_format", ["model", "dict", "yaml"])
    def test_update_data_marketplace_returns_job(self, requests_mock: Mocker, payload_format: str) -> None:
        """Verify marketplace updates preserve response fields when the API omits the message.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            payload_format (str): Model, dictionary, or YAML request format.

        Returns:
            None: Assertions verify the job status, response payload, and submitted specification.
        """
        specification = build_marketplace_spec()
        specification_yaml = "marketplace:\n  marketplaceId: finance:public\n"
        response_body = {
            "external_marketplace_id": "finance:public",
            "name": "Finance Marketplace",
            "spec": specification.generate_api_payload(),
            "spec_yaml": specification_yaml,
            "products": [{"product_id": "finance:last_quarter_sales", "version_id": "1.0.0"}],
            "products_total": 1,
        }
        requests_mock.put(
            "/dps/integration/data-products/v1/marketplace/",
            json=response_body,
            status_code=200,
        )
        marketplace_spec: DataMarketplaceSpec | dict[str, object] | str = specification
        if payload_format == "dict":
            marketplace_spec = specification.generate_api_payload()
        elif payload_format == "yaml":
            marketplace_spec = specification_yaml

        result = self.mock_data_product.update_data_marketplace(marketplace_spec)

        assert result == JobDetails(status="successful", msg="", result=response_body)
        request = requests_mock.request_history[0]
        if payload_format == "yaml":
            assert request.headers["Content-Type"] == "application/x-yaml; charset=utf-8"
            assert request.text == specification_yaml
        else:
            assert json.loads(request.text) == specification.generate_api_payload()

    @pytest.mark.parametrize("details", [{}, {"external_marketplace_id": "finance:public"}])
    def test_update_data_marketplace_returns_message(self, requests_mock: Mocker, details: dict[str, str]) -> None:
        """Verify the update message is separate from any marketplace details.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            details (dict[str, str]): Additional fields returned alongside the message.

        Returns:
            None: Assertions verify the job message and remaining result fields.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-marketplaces/update_data_marketplace
        """
        message = "Marketplace with ID: finance:public successfully updated."
        requests_mock.put("/dps/integration/data-products/v1/marketplace/", json={"message": message, **details})

        job = self.mock_data_product.update_data_marketplace(build_marketplace_spec())

        assert job == JobDetails(status="successful", msg=message, result=details or None)

    def test_update_data_marketplace_raises_http_error(self, requests_mock: Mocker) -> None:
        """Verify a rejected marketplace update raises an HTTP error.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the API error propagates to the caller.
        """
        requests_mock.put(
            "/dps/integration/data-products/v1/marketplace/",
            json={"message": "Permission denied."},
            status_code=403,
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.update_data_marketplace(build_marketplace_spec())

        assert error.value.response is not None
        assert error.value.response.status_code == 403

    @pytest.mark.parametrize("owner_deactivated", [2, 0, None])
    def test_get_marketplace_admin_stats(self, requests_mock: Mocker, owner_deactivated: int | None) -> None:
        """Fetch marketplace counts in a single authenticated request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            owner_deactivated: Number of affected listings or None if unavailable.

        Returns:
            None. Checks the encoded path, absence of query parameters, and typed counts.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
        """
        counts = {
            "total": 42,
            "listed": 32,
            "warning": 7,
            "suspended": 3,
            "public": 33,
            "unrestricted": 4,
            "restricted": 5,
            "owner_deactivated": owner_deactivated,
        }
        url = "https://test.com/dps/integration/data-products/v1/marketplace/finance:public%2FUS%23east/admin/stats/"
        requests_mock.get(url, json={"product_counts": counts})

        statistics = self.mock_data_product.get_marketplace_admin_stats(marketplace_id="finance:public/US#east")

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == url
        assert request.headers["TOKEN"] == "test-token"
        assert isinstance(statistics, allie.MarketplaceAdminStats)
        assert isinstance(statistics.product_counts, allie.MarketplaceProductCounts)
        assert asdict(statistics.product_counts) == counts

    @pytest.mark.parametrize("marketplace_id", [None, 123, "", "  ", ".", ".."])
    def test_get_marketplace_admin_stats_rejects_invalid_id(self, requests_mock: Mocker, marketplace_id: object) -> None:
        """Reject invalid marketplace identifiers before contacting Alation.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            marketplace_id: Invalid external identifier.

        Returns:
            None. Checks that validation prevents the request.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.get_marketplace_admin_stats(cast(str, marketplace_id))

        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("response", [[], {}, {"product_counts": None}, {"product_counts": []}, {"product_counts": {"total": 1}}])
    def test_get_marketplace_admin_stats_rejects_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed statistics instead of treating missing counts as zero.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Malformed response from the statistics endpoint.

        Returns:
            None. Checks that the exception identifies the response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
        """
        requests_mock.get(MARKETPLACE_ADMIN_STATS_PATH, json=response)

        with pytest.raises(ValueError, match="Invalid marketplace statistics response"):
            self.mock_data_product.get_marketplace_admin_stats("finance:public")

    @pytest.mark.parametrize("status_code", [403, 404])
    def test_get_marketplace_admin_stats_propagates_http_errors(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve permission and missing marketplace errors for callers.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP status returned by Alation.

        Returns:
            None. Checks the original HTTP status and error details.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
        """
        body = {"detail": "Marketplace statistics unavailable."}
        requests_mock.get(MARKETPLACE_ADMIN_STATS_PATH, status_code=status_code, json=body)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_marketplace_admin_stats("finance:public")

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    def test_get_marketplace_approval_workflows(self, requests_mock: Mocker) -> None:
        """Fetch configured workflows with one authenticated, unpaginated GET.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the exact URL, workflow order, global settings, and nested records.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        marketplace_id = "finance:public/US#east"
        url = "https://test.com/dps/integration/data-products/v1/marketplace/finance:public%2FUS%23east/workflows"
        timestamps = {"ts_created": "2026-12-01T09:00:00Z", "ts_updated": "2026-12-01T11:30:00.123+02:00"}
        workflow_id = "4459bebd-7f92-443d-b216-289148606301"
        step_id = "87738a62-e0c6-4968-85f8-ee51a69bb4ca"
        approver = {
            "id": "9ff7c88c-b0d8-4a9c-88cd-b9811d470009",
            "workflow_step_id": step_id,
            "approver_type": "role",
            "approver_id": "marketplace_admin",
            **timestamps,
        }
        step = {
            "id": step_id,
            "workflow_id": workflow_id,
            "step_order": 1,
            "step_name": "Technical review",
            "description": None,
            "required_approvals_count": 1,
            "approvers": [approver],
            **timestamps,
        }
        workflow = {
            "id": workflow_id,
            "name": "Finance review",
            "description": None,
            "marketplace_id": "c754181c-8e96-4928-ac8d-2d8560d3ee46",
            "external_marketplace_id": marketplace_id,
            "action_types": ["list", "unlist", "edit"],
            "is_active": True,
            "is_default": False,
            "can_be_deleted": True,
            "created_by": 42,
            "steps": [step],
            **timestamps,
        }
        global_workflow = {
            **workflow,
            "id": "4f915e62-630a-4098-ae82-639776510370",
            "name": None,
            "marketplace_id": None,
            "external_marketplace_id": None,
            "is_active": False,
            "is_default": None,
            "can_be_deleted": None,
            "created_by": None,
            "steps": list[dict[str, object]](),
        }
        requests_mock.get(url, json=[workflow, global_workflow], headers={"X-Next-Page": "/unexpected"})

        local, shared = self.mock_data_product.get_marketplace_approval_workflows(marketplace_id=marketplace_id)

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == url
        assert request.headers["TOKEN"] == "test-token"
        assert isinstance(local, allie.ApprovalWorkflow)
        assert local.id == workflow_id
        assert local.marketplace_id == workflow["marketplace_id"]
        assert local.external_marketplace_id == marketplace_id
        assert local.action_types == ["list", "unlist", "edit"]
        assert local.is_default is False
        assert isinstance(local.steps[0], allie.ApprovalWorkflowStep)
        assert local.steps[0].required_approvals_count == 1
        assignment = local.steps[0].approvers[0]
        assert isinstance(assignment, allie.ApprovalWorkflowStepApprover)
        assert assignment.approver_type == "role"
        assert assignment.approver_id == "marketplace_admin"
        for record in (local, local.steps[0], assignment):
            assert record.ts_created == datetime(2026, 12, 1, 9, tzinfo=timezone.utc)
            assert record.ts_updated.isoformat() == "2026-12-01T11:30:00.123000+02:00"
        assert shared.marketplace_id is None and shared.external_marketplace_id is None
        assert shared.is_active is False
        assert shared.is_default is None and shared.can_be_deleted is None
        assert shared.steps == []

    def test_get_marketplace_approval_workflows_empty(self, requests_mock: Mocker) -> None:
        """Handle a marketplace with no configured workflows.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that an empty array yields an empty list.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        requests_mock.get(MARKETPLACE_WORKFLOWS_PATH, json=[])
        assert self.mock_data_product.get_marketplace_approval_workflows("finance:public") == []

    @pytest.mark.parametrize("marketplace_id", [None, 123, "", "  ", ".", ".."])
    def test_get_marketplace_approval_workflows_invalid_id(self, requests_mock: Mocker, marketplace_id: object) -> None:
        """Reject invalid marketplace IDs before making a request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            marketplace_id: Invalid external marketplace identifier.

        Returns:
            None. Verifies that validation happens locally.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.get_marketplace_approval_workflows(cast(str, marketplace_id))
        assert not requests_mock.called

    @pytest.mark.parametrize("response", [{"data": []}, [None], [{}], "unexpected text"])
    def test_get_marketplace_approval_workflows_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed workflow arrays and incomplete workflow objects.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Invalid response body.

        Returns:
            None. Checks that parsing errors identify the endpoint.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        requests_mock.get(MARKETPLACE_WORKFLOWS_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid marketplace approval workflows response"):
            self.mock_data_product.get_marketplace_approval_workflows("finance:public")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_marketplace_approval_workflows_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate Alation errors with the original status and body.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP error code from Alation.

        Returns:
            None. Checks the exception response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        body = {"detail": "Approval workflows unavailable."}
        requests_mock.get(MARKETPLACE_WORKFLOWS_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_marketplace_approval_workflows("finance:public")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    @pytest.mark.parametrize(
        "optional_fields",
        [{}, {"related_field_id": "007", "aggregation_rule": {"type": "union", "params": {"include": ["tables", "columns"]}}}],
    )
    def test_create_marketplace_custom_field(self, requests_mock: Mocker, optional_fields: dict[str, Any]) -> None:
        """Create a field and map the complete HTTP 201 response into the job result.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            optional_fields: Optional linkage and aggregation settings to send.

        Returns:
            None. Checks the authenticated POST, encoded URL, JSON body and typed result.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        url = "https://test.com/dps/integration/data-products/v1/marketplace/finance:public%2FUS%23east/custom-fields/"
        payload = {"name": "Region", "type": "picklist", **optional_fields}
        response = {"id": "4459bebd-7f92-443d-b216-289148606301", "related_field_id": None, "aggregation_rule": None, **payload}
        requests_mock.post(url, status_code=201, json=response)

        job = self.mock_data_product.create_marketplace_custom_field(
            marketplace_id="finance:public/US#east",
            custom_field=allie.MarketplaceCustomFieldCreate(name="Region", type="picklist", **optional_fields),
        )

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == url
        assert request.headers["TOKEN"] == "test-token"
        assert request.json() == payload
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert isinstance(job.result, allie.MarketplaceCustomField)
        assert asdict(job.result) == response
        if optional_fields:
            assert isinstance(job.result.aggregation_rule, allie.MarketplaceAggregationRule)

    def test_create_marketplace_custom_field_invalid_arguments(self, requests_mock: Mocker) -> None:
        """Reject invalid identifiers, unsupported models and bad fields before sending a POST.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that validation errors prevent HTTP requests.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        custom_field = allie.MarketplaceCustomFieldCreate(name="Region", type="picklist")
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.create_marketplace_custom_field("..", custom_field)
        with pytest.raises(UnsupportedPostBody, match="MarketplaceCustomFieldCreate"):
            self.mock_data_product.create_marketplace_custom_field("finance:public", cast(allie.MarketplaceCustomFieldCreate, None))
        custom_field.name = ""
        with pytest.raises(InvalidPostBody, match="name"):
            self.mock_data_product.create_marketplace_custom_field("finance:public", custom_field)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"id": "4459bebd-7f92-443d-b216-289148606301"},
            {
                "id": "4459bebd-7f92-443d-b216-289148606301",
                "name": "Region",
                "type": "picklist",
                "related_field_id": None,
                "aggregation_rule": {"type": "union"},
            },
        ],
    )
    def test_create_marketplace_custom_field_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed creation responses, including incomplete aggregation rules.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Invalid JSON value returned with status 201.

        Returns:
            None. Checks that the SDK reports an invalid response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        requests_mock.post(MARKETPLACE_CUSTOM_FIELDS_PATH, status_code=201, json=response)
        with pytest.raises(ValueError, match="Invalid marketplace custom field creation response"):
            self.mock_data_product.create_marketplace_custom_field("finance:public", allie.MarketplaceCustomFieldCreate(name="Region", type="picklist"))

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_create_marketplace_custom_field_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve Alation's error information when field creation fails.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP error status returned by Alation.

        Returns:
            None. Checks the original status code and response body.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        body = (
            {"detail": [{"loc": ["body", "type"], "msg": "Invalid type", "type": "value_error"}]}
            if status_code == 422
            else {"detail": "Creation failed."}
        )
        requests_mock.post(MARKETPLACE_CUSTOM_FIELDS_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.create_marketplace_custom_field("finance:public", allie.MarketplaceCustomFieldCreate(name="Region", type="picklist"))
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    def test_get_marketplace_custom_fields(self, requests_mock: Mocker) -> None:
        """Fetch field definitions with a single authenticated GET and no query parameters.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks path encoding, field order, and nested rules.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        url = "https://test.com/dps/integration/data-products/v1/marketplace/finance:public%2FUS%23east/custom-fields/"
        fields = [
            {
                "id": "4459bebd-7f92-443d-b216-289148606301",
                "name": "Region",
                "type": "picklist",
                "related_field_id": "007",
                "aggregation_rule": {"type": "union", "params": {"source": {"include": ["tables", "columns"]}}},
            },
            {
                "id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
                "name": "Business purpose",
                "type": "text",
                "related_field_id": None,
                "aggregation_rule": None,
            },
        ]
        requests_mock.get(url, json=fields, headers={"X-Next-Page": "/unexpected"})

        definitions = self.mock_data_product.get_marketplace_custom_fields(marketplace_id="finance:public/US#east")

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == url
        assert request.headers["TOKEN"] == "test-token"
        assert all(isinstance(definition, allie.MarketplaceCustomField) for definition in definitions)
        assert [asdict(definition) for definition in definitions] == fields
        assert isinstance(definitions[0].aggregation_rule, allie.MarketplaceAggregationRule)

    def test_get_marketplace_custom_fields_empty(self, requests_mock: Mocker) -> None:
        """Handle a marketplace without custom fields.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that an empty array yields an empty list.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        requests_mock.get(MARKETPLACE_CUSTOM_FIELDS_PATH, json=[])
        assert self.mock_data_product.get_marketplace_custom_fields("finance:public") == []

    @pytest.mark.parametrize("marketplace_id", [None, 123, "", "  ", ".", ".."])
    def test_get_marketplace_custom_fields_invalid_id(self, requests_mock: Mocker, marketplace_id: object) -> None:
        """Reject invalid marketplace identifiers before sending a request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            marketplace_id: Invalid external marketplace identifier.

        Returns:
            None. Checks that invalid input fails locally.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.get_marketplace_custom_fields(cast(str, marketplace_id))
        assert not requests_mock.called

    @pytest.mark.parametrize("response", [{"results": []}, "unexpected text", [None], [{}]])
    def test_get_marketplace_custom_fields_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed custom field arrays and incomplete definitions.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Invalid API response.

        Returns:
            None. Checks that the error identifies the endpoint.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        requests_mock.get(MARKETPLACE_CUSTOM_FIELDS_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid marketplace custom fields response"):
            self.mock_data_product.get_marketplace_custom_fields("finance:public")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_marketplace_custom_fields_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve the server response when listing custom fields fails.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP error status returned by Alation.

        Returns:
            None. Checks the original status code and response body.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        body = {"detail": "Custom fields unavailable."}
        requests_mock.get(MARKETPLACE_CUSTOM_FIELDS_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_marketplace_custom_fields("finance:public")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    @pytest.mark.parametrize(
        "changes",
        [
            {"name": "Sales region"},
            {"related_field_id": None, "aggregation_rule": None},
            {"type": "picklist", "related_field_id": "007", "aggregation_rule": {"type": "union", "params": {"include": ["tables"]}}},
        ],
    )
    def test_update_marketplace_custom_field(self, requests_mock: Mocker, changes: dict[str, Any]) -> None:
        """Send only the changes and map the entire HTTP 200 field definition.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            changes: Properties supplied for the partial update.

        Returns:
            None. Checks the authenticated PUT, encoded path, body and typed job result.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        url = f"https://test.com/dps/integration/data-products/v1/marketplace/finance:public%2FUS%23east/custom-fields/{MARKETPLACE_CUSTOM_FIELD_ID}/"
        response = {"id": MARKETPLACE_CUSTOM_FIELD_ID, "name": "Region", "type": "text", "related_field_id": "12", "aggregation_rule": None, **changes}
        requests_mock.put(url, status_code=200, json=response)

        job = self.mock_data_product.update_marketplace_custom_field(
            marketplace_id="finance:public/US#east",
            field_id=MARKETPLACE_CUSTOM_FIELD_ID,
            custom_field=allie.MarketplaceCustomFieldUpdate(**changes),
        )

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == url
        assert request.headers["TOKEN"] == "test-token"
        assert request.json() == changes
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert isinstance(job.result, allie.MarketplaceCustomField)
        assert asdict(job.result) == response
        if response["aggregation_rule"] is not None:
            assert isinstance(job.result.aggregation_rule, allie.MarketplaceAggregationRule)

    @pytest.mark.parametrize("field_id", [None, 42, "", " ", "not-a-uuid", "../another-field"])
    def test_update_marketplace_custom_field_invalid_id(self, requests_mock: Mocker, field_id: object) -> None:
        """Reject malformed custom field identifiers before issuing the PUT.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            field_id: Invalid identifier supplied in place of a UUID string.

        Returns:
            None. Checks that the SDK fails locally.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        with pytest.raises(InvalidPostBody, match="field_id"):
            self.mock_data_product.update_marketplace_custom_field("finance:public", cast(str, field_id), allie.MarketplaceCustomFieldUpdate(name="Region"))
        assert requests_mock.call_count == 0

    def test_update_marketplace_custom_field_invalid_arguments(self, requests_mock: Mocker) -> None:
        """Validate the marketplace identifier, request model and field properties before sending a PUT.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that invalid updates cannot reach the server.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        update = self.mock_data_product.update_marketplace_custom_field
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            update("..", MARKETPLACE_CUSTOM_FIELD_ID, allie.MarketplaceCustomFieldUpdate(name="Region"))
        creation = allie.MarketplaceCustomFieldCreate(name="Region", type="text")
        with pytest.raises(UnsupportedPostBody, match="MarketplaceCustomFieldUpdate"):
            update("finance:public", MARKETPLACE_CUSTOM_FIELD_ID, cast(allie.MarketplaceCustomFieldUpdate, creation))
        with pytest.raises(InvalidPostBody, match="name"):
            update("finance:public", MARKETPLACE_CUSTOM_FIELD_ID, allie.MarketplaceCustomFieldUpdate(name=""))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"id": MARKETPLACE_CUSTOM_FIELD_ID, "name": "Region", "type": "text"},
            {"id": MARKETPLACE_CUSTOM_FIELD_ID, "name": "Region", "type": "text", "related_field_id": None, "aggregation_rule": {"type": "union"}},
        ],
    )
    def test_update_marketplace_custom_field_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject incomplete field definitions and malformed aggregation rules.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Invalid JSON value returned with status 200.

        Returns:
            None. Checks that the response error identifies the update operation.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        requests_mock.put(MARKETPLACE_CUSTOM_FIELD_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid marketplace custom field update response"):
            self.mock_data_product.update_marketplace_custom_field("finance:public", MARKETPLACE_CUSTOM_FIELD_ID, allie.MarketplaceCustomFieldUpdate(name="Region"))

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_update_marketplace_custom_field_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve the status and error details returned by Alation.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Documented HTTP error status for the update.

        Returns:
            None. Checks the response attached to the HTTP error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        body = {"detail": [{"loc": ["body", "type"], "msg": "Invalid type", "type": "value_error"}]} if status_code == 422 else {"detail": "Update failed."}
        requests_mock.put(MARKETPLACE_CUSTOM_FIELD_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.update_marketplace_custom_field("finance:public", MARKETPLACE_CUSTOM_FIELD_ID, allie.MarketplaceCustomFieldUpdate(type="text"))
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    def test_delete_marketplace_custom_field(self, requests_mock: Mocker) -> None:
        """Delete one field using the encoded marketplace ID and canonical UUID.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the authenticated, bodyless DELETE and the HTTP 204 job.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_marketplace_custom_field.md
        """
        url = f"https://test.com/dps/integration/data-products/v1/marketplace/finance:public%2FUS%23east/custom-fields/{MARKETPLACE_CUSTOM_FIELD_ID}/"
        requests_mock.delete(url, status_code=204)

        job = self.mock_data_product.delete_marketplace_custom_field(
            marketplace_id="finance:public/US#east",
            field_id=MARKETPLACE_CUSTOM_FIELD_ID.upper(),
        )

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == url
        assert request.headers["TOKEN"] == "test-token"
        assert request.body is None
        assert job == JobDetails(status="successful", msg="", result=None)

    @pytest.mark.parametrize(
        ("marketplace_id", "field_id", "invalid_argument"),
        [
            (" ", MARKETPLACE_CUSTOM_FIELD_ID, "marketplace_id"),
            ("..", MARKETPLACE_CUSTOM_FIELD_ID, "marketplace_id"),
            (None, MARKETPLACE_CUSTOM_FIELD_ID, "marketplace_id"),
            ("finance:public", None, "field_id"),
            ("finance:public", 42, "field_id"),
            ("finance:public", "", "field_id"),
            ("finance:public", "not-a-uuid", "field_id"),
            ("finance:public", "../another-field", "field_id"),
        ],
    )
    def test_delete_marketplace_custom_field_invalid_id(self, requests_mock: Mocker, marketplace_id: object, field_id: object, invalid_argument: str) -> None:
        """Reject invalid identifiers before sending a DELETE.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            marketplace_id: External marketplace identifier to test.
            field_id: Custom field identifier to test.
            invalid_argument: Name of the argument that should fail validation.

        Returns:
            None. Checks the validation error and that no request was made.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_marketplace_custom_field.md
        """
        with pytest.raises(InvalidPostBody, match=invalid_argument):
            self.mock_data_product.delete_marketplace_custom_field(cast(str, marketplace_id), cast(str, field_id))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_delete_marketplace_custom_field_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Keep the original HTTP response when a marketplace field deletion fails.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Documented error status returned by Alation.

        Returns:
            None. Checks the status, error details and any retry delay.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_marketplace_custom_field.md
        """
        body = {"detail": [{"loc": ["path", "field_id"], "msg": "Invalid UUID", "type": "uuid_parsing"}]} if status_code == 422 else {"detail": "Deletion failed."}
        headers = {"Retry-After": "30"} if status_code == 429 else {}
        requests_mock.delete(MARKETPLACE_CUSTOM_FIELD_PATH, status_code=status_code, json=body, headers=headers)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.delete_marketplace_custom_field("finance:public", MARKETPLACE_CUSTOM_FIELD_ID)

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body
        if status_code == 429:
            assert error.value.response.headers["Retry-After"] == "30"

    @pytest.mark.parametrize("next_link", [None, "?limit=2&offset=1&domain_id=34&domain_id=12&domain_id=99"])
    def test_get_marketplace_domains_paginates(self, requests_mock: Mocker, next_link: str | None) -> None:
        """Follow page links or advance by offset while retaining explicit domain IDs.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            next_link: Optional link to the second page.

        Returns:
            None. Checks API order, alias groups, and an unknown requested ID.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        alias = {"domain_ids": [12, 34], "name": "Finance", "ancestor_titles": list[str](), "product_count": 5}
        unknown = {"domain_id": 99, "domain_ids": [99], "name": None, "ancestor_titles": list[str](), "product_count": 0}
        requests_mock.get(
            MARKETPLACE_DOMAINS_PATH,
            [
                {"json": {"count": 3, "next": next_link, "previous": None, "results": [{"domain_id": 34, **alias}]}},
                {"json": {"count": 3, "next": None, "previous": "?offset=0", "results": [{"domain_id": 12, **alias}, unknown]}},
            ],
        )
        params = allie.MarketplaceDomainParams(domain_id=[34, 12, 99])
        domains = self.mock_data_product.get_marketplace_domains("finance:public", query_params=params)

        assert [domain.domain_id for domain in domains] == [34, 12, 99]
        assert all(isinstance(domain, allie.DomainProductCount) for domain in domains)
        assert domains[0].domain_ids == domains[1].domain_ids == [12, 34]
        assert domains[0].product_count == domains[1].product_count == 5
        assert domains[2].name is None and domains[2].product_count == 0
        first, second = requests_mock.request_history
        assert first.qs == {"domain_id": ["34", "12", "99"]}
        assert second.qs == (parse_qs(urlsplit(next_link).query) if next_link else {**first.qs, "offset": ["1"]})
        assert params.offset is None

    @pytest.mark.parametrize("bounds", [{"limit": 1}, {"offset": 0}, {"limit": 1, "offset": 2}])
    def test_get_marketplace_domains_explicit_page(self, requests_mock: Mocker, bounds: dict[str, Any]) -> None:
        """Send filters and an encoded external ID, stopping at one requested page.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            bounds: Explicit page size or offset.

        Returns:
            None. Checks the URL, authentication, query values, and domain path.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        path = "/dps/integration/data-products/v1/marketplace/finance:public%2FUS%23east/domains/"
        row = {"domain_id": 7, "domain_ids": [7], "name": "Payroll", "ancestor_titles": ["Company", "Finance"], "product_count": 2}
        requests_mock.get(path, json={"count": 4, "next": "?offset=3", "previous": None, "results": [row]})
        params = allie.MarketplaceDomainParams(order_by="mostPopular", listing_status="all", use_spec_selection=True, **bounds)
        domains = self.mock_data_product.get_marketplace_domains(marketplace_id="finance:public/US#east", query_params=params)

        assert [asdict(domain) for domain in domains] == [row]
        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.headers["TOKEN"] == "test-token"
        assert urlsplit(request.url).path == path
        assert parse_qs(urlsplit(request.url).query) == {
            "order_by": ["mostPopular"],
            "listing_status": ["all"],
            "use_spec_selection": ["true"],
            **{key: [str(value)] for key, value in bounds.items()},
        }

    @pytest.mark.parametrize("offset", [None, 10])
    def test_get_marketplace_domains_empty(self, requests_mock: Mocker, offset: int | None) -> None:
        """Accept an empty marketplace or an offset beyond the last match.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            offset: Requested offset, or None for an unfiltered request.

        Returns:
            None. Checks that empty results need no additional requests.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        requests_mock.get(MARKETPLACE_DOMAINS_PATH, json={"count": 0 if offset is None else 3, "next": None, "previous": None, "results": []})
        params = None if offset is None else allie.MarketplaceDomainParams(offset=offset)
        assert self.mock_data_product.get_marketplace_domains("finance:public", params) == []
        assert requests_mock.call_count == 1
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == ({} if offset is None else {"offset": [str(offset)]})

    def test_get_marketplace_domains_invalid_inputs(self, requests_mock: Mocker) -> None:
        """Reject invalid identifiers, filter types, and bounds before sending a request.

        Args:
            requests_mock: Fixture recording any unexpected HTTP requests.

        Returns:
            None. Checks the SDK's validation exceptions.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.get_marketplace_domains("  ")
        with pytest.raises(UnsupportedQueryParams, match="MarketplaceDomainParams"):
            self.mock_data_product.get_marketplace_domains("finance:public", cast(allie.MarketplaceDomainParams, DataMarketplaceParams()))
        with pytest.raises(ValueError, match="limit"):
            self.mock_data_product.get_marketplace_domains("finance:public", allie.MarketplaceDomainParams(limit=501))
        assert not requests_mock.called

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"results": []},
            {"count": True, "results": []},
            {"count": -1, "results": []},
            {"count": 0, "previous": 1, "results": []},
            {"count": 0, "results": {}},
            {"count": 1, "results": [None]},
            {"count": 1, "results": [{"domain_id": 12}]},
            {"count": 1, "results": []},
            {"count": 1, "next": "/another/endpoint/?offset=1", "results": []},
        ],
    )
    def test_get_marketplace_domains_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed pages, incomplete rows, and invalid pagination.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Invalid response body.

        Returns:
            None. Checks that invalid pages stop pagination with an error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        requests_mock.get(MARKETPLACE_DOMAINS_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid marketplace domains response"):
            self.mock_data_product.get_marketplace_domains("finance:public")
        assert requests_mock.call_count == 1

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_marketplace_domains_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate Alation's HTTP errors with their original details.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP error returned by the marketplace.

        Returns:
            None. Verifies the response attached to the exception.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        body = {"detail": "Marketplace domains unavailable."}
        requests_mock.get(MARKETPLACE_DOMAINS_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_marketplace_domains("finance:public")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    @pytest.mark.parametrize("page_type", ["data_product", "marketplace"])
    def test_create_ui_page_template(self, requests_mock: Mocker, page_type: allie.UIPageTemplateType) -> None:
        """Post the original YAML in JSON and return the complete created template.

        Args:
            requests_mock: Fixture intercepting the POST to Alation.
            page_type: Page kind declared only in the YAML.

        Returns:
            None. Checks authentication, the exact request and the typed job result.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        spec = f"# Sales layout\ntemplate:\n  type: {page_type}\n  panels:\n    mainPanel:\n      - type: heading\n        content: '# Sales'\n"
        payload = {**UI_PAGE_TEMPLATE_PAYLOAD, "spec": spec}
        response = {
            **payload,
            "id": "4459bebd-7f92-443d-b216-289148606301",
            "type": page_type,
            "spec_json": yaml.safe_load(spec),
            "ts_created": "2026-12-02T12:00:00Z",
            "ts_updated": "2026-12-02T12:00:00Z",
        }
        requests_mock.post(UI_PAGE_TEMPLATES_PATH, status_code=201, json=response)

        job = self.mock_data_product.create_ui_page_template(template=allie.UIPageTemplateCreate(**payload))

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{UI_PAGE_TEMPLATES_PATH}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.headers["Content-Type"].startswith("application/json")
        assert request.json() == payload
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert isinstance(job.result, allie.UIPageTemplate)
        created_at = datetime(2026, 12, 2, 12, tzinfo=timezone.utc)
        assert asdict(job.result) == {**response, "ts_created": created_at, "ts_updated": created_at}

    def test_create_ui_page_template_invalid_arguments(self, requests_mock: Mocker) -> None:
        """Reject unsupported bodies and invalid templates before making a request.

        Args:
            requests_mock: Fixture intercepting any unintended HTTP requests.

        Returns:
            None. Checks the exception types and that no request was sent.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        with pytest.raises(UnsupportedPostBody, match="UIPageTemplateCreate"):
            self.mock_data_product.create_ui_page_template(cast(allie.UIPageTemplateCreate, UI_PAGE_TEMPLATE_PAYLOAD))
        template = allie.UIPageTemplateCreate(**UI_PAGE_TEMPLATE_PAYLOAD)
        template.spec = "template: {type: product}"
        with pytest.raises(InvalidPostBody, match=r"template\.type"):
            self.mock_data_product.create_ui_page_template(template)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize("response", [[], {"id": "4459bebd-7f92-443d-b216-289148606301"}])
    def test_create_ui_page_template_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed HTTP 201 responses before returning a successful job.

        Args:
            requests_mock: Fixture intercepting the POST to Alation.
            response: Unexpected JSON value or incomplete template.

        Returns:
            None. Checks that the error identifies the failed operation.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        requests_mock.post(UI_PAGE_TEMPLATES_PATH, status_code=201, json=response)
        with pytest.raises(ValueError, match="Invalid UI page template creation response"):
            self.mock_data_product.create_ui_page_template(allie.UIPageTemplateCreate(**UI_PAGE_TEMPLATE_PAYLOAD))

    @pytest.mark.parametrize("status_code", [401, 403, 422, 429, 500])
    def test_create_ui_page_template_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve Alation's error details when template creation fails.

        Args:
            requests_mock: Fixture intercepting the POST to Alation.
            status_code: Documented error status returned by Alation.

        Returns:
            None. Checks the original status code and error body.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        body = (
            {"detail": [{"loc": ["body", "spec"], "msg": "Invalid layout", "type": "value_error"}]}
            if status_code == 422
            else {"detail": "Template creation failed."}
        )
        requests_mock.post(UI_PAGE_TEMPLATES_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.create_ui_page_template(allie.UIPageTemplateCreate(**UI_PAGE_TEMPLATE_PAYLOAD))
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    def test_get_ui_page_templates(self, requests_mock: Mocker) -> None:
        """Fetch both page types in API order in one authenticated request.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks the exact URL, authentication, and response mapping.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        templates = [
            {
                "id": "4459bebd-7f92-443d-b216-289148606301",
                "external_id": "sales-overview",
                "name": "Sales overview",
                "type": "marketplace",
                "spec": "template:\n  type: marketplace\n",
                "spec_json": {"template": {"type": "marketplace"}},
                "ts_created": "2026-12-02T12:00:00Z",
                "ts_updated": "2026-12-02T12:00:00Z",
            },
            {
                "id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
                "external_id": "product-details",
                "name": "Product details",
                "type": "data_product",
                "spec": "template:\n  type: data_product\n",
                "spec_json": {"template": {"type": "data_product"}},
                "ts_created": "2026-12-01T12:00:00Z",
                "ts_updated": "2026-12-03T12:00:00Z",
            },
        ]
        requests_mock.get(UI_PAGE_TEMPLATES_PATH, json=templates, headers={"X-Next-Page": "/unexpected"})

        result = self.mock_data_product.get_ui_page_templates()

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{UI_PAGE_TEMPLATES_PATH}"
        assert request.headers["TOKEN"] == "test-token"
        assert all(isinstance(template, allie.UIPageTemplate) for template in result)
        assert [template.external_id for template in result] == ["sales-overview", "product-details"]
        assert [template.type for template in result] == ["marketplace", "data_product"]

    @pytest.mark.parametrize("page_type", [None, "data_product", "marketplace"])
    def test_get_ui_page_templates_empty(self, requests_mock: Mocker, page_type: allie.UIPageTemplateType | None) -> None:
        """Send only the optional type filter and handle an empty result.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            page_type: Page type to request, or None for all templates.

        Returns:
            None. Checks the query string and empty list.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        requests_mock.get(UI_PAGE_TEMPLATES_PATH, json=[])
        params = allie.UIPageTemplateParams(type=page_type)
        assert self.mock_data_product.get_ui_page_templates(query_params=params) == []
        assert requests_mock.last_request is not None
        expected_query = f"?type={page_type}" if page_type is not None else ""
        assert requests_mock.last_request.url == f"https://test.com{UI_PAGE_TEMPLATES_PATH}{expected_query}"

    def test_get_ui_page_templates_invalid_filters(self, requests_mock: Mocker) -> None:
        """Reject unrelated query models and unsupported page types locally.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks that neither invalid input sends a request.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        with pytest.raises(UnsupportedQueryParams, match="UIPageTemplateParams"):
            self.mock_data_product.get_ui_page_templates(cast(allie.UIPageTemplateParams, DataMarketplaceParams()))
        with pytest.raises(ValueError, match="type"):
            self.mock_data_product.get_ui_page_templates(allie.UIPageTemplateParams(type=cast(allie.UIPageTemplateType, "product")))
        assert not requests_mock.called

    @pytest.mark.parametrize("response", [{"results": []}, "unexpected text", [None], [{}]])
    def test_get_ui_page_templates_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject an invalid response shape or a template missing required fields.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Invalid response from the endpoint.

        Returns:
            None. Checks that the error identifies the endpoint.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        requests_mock.get(UI_PAGE_TEMPLATES_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid UI page templates response"):
            self.mock_data_product.get_ui_page_templates()

    @pytest.mark.parametrize("status_code", [401, 403, 422, 429, 500])
    def test_get_ui_page_templates_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve Alation's error response when listing templates fails.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: HTTP error status returned by Alation.

        Returns:
            None. Checks the original status code and response body.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        body = {"detail": "Templates unavailable."}
        requests_mock.get(UI_PAGE_TEMPLATES_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_ui_page_templates()
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    @pytest.mark.parametrize(
        ("page_type", "external_id", "path"),
        [
            ("marketplace", "sales:overview", UI_PAGE_TEMPLATE_PATH),
            ("data_product", "sales:Q1/Q2 ?#%", f"{UI_PAGE_TEMPLATES_PATH}sales:Q1%2FQ2%20%3F%23%25/"),
        ],
    )
    def test_get_ui_page_template(self, requests_mock: Mocker, page_type: allie.UIPageTemplateType, external_id: str, path: str) -> None:
        """Fetch one template by external ID and preserve the complete layout.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.
            page_type: Kind of page described by the template.
            external_id: Unencoded identifier supplied by the caller.
            path: Expected path with the identifier encoded as a single segment.

        Returns:
            None. Checks authentication, the exact URL, and the typed result.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_template.md
        """
        spec = f"# Sales layout\ntemplate:\n  type: {page_type}\n  panels:\n    mainPanel:\n      - type: heading\n        content: '# Sales'\n"
        response = {
            **UI_PAGE_TEMPLATE_RESPONSE,
            "external_id": external_id,
            "type": page_type,
            "spec": spec,
            "spec_json": yaml.safe_load(spec),
        }
        requests_mock.get(path, json=response, headers={"X-Next-Page": "/unexpected"})

        template = self.mock_data_product.get_ui_page_template(external_id=external_id)

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert isinstance(template, allie.UIPageTemplate)
        assert asdict(template) == {
            **response,
            "ts_created": datetime(2026, 12, 2, 12, tzinfo=timezone.utc),
            "ts_updated": datetime.fromisoformat("2026-12-03T14:30:00+01:00"),
        }

    @pytest.mark.parametrize("external_id", [None, 42, "", "  ", ".", ".."])
    def test_ui_page_template_invalid_id(self, requests_mock: Mocker, external_id: object) -> None:
        """Reject invalid template identifiers before sending a GET, PUT or DELETE.

        Args:
            requests_mock: Fixture intercepting any unintended requests.
            external_id: Invalid identifier for the template lookup, update or deletion.

        Returns:
            None. Checks the validation error and absence of HTTP calls.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_template.md
        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_template.md
        """
        with pytest.raises(InvalidPostBody, match="external_id"):
            self.mock_data_product.get_ui_page_template(cast(str, external_id))
        with pytest.raises(InvalidPostBody, match="external_id"):
            self.mock_data_product.update_ui_page_template(cast(str, external_id), allie.UIPageTemplateUpdate(name="Sales"))
        with pytest.raises(InvalidPostBody, match="external_id"):
            self.mock_data_product.delete_ui_page_template(cast(str, external_id))
        assert not requests_mock.called

    @pytest.mark.parametrize("response", [[], "unexpected text", {}, {**UI_PAGE_TEMPLATE_RESPONSE, "spec_json": {"template": {"type": "data_product"}}}])
    def test_get_ui_page_template_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed successful responses to a template lookup.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.
            response: Unexpected JSON value, missing fields, or a mismatched page type.

        Returns:
            None. Checks that the error identifies the failed lookup.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_template.md
        """
        requests_mock.get(UI_PAGE_TEMPLATE_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid UI page template lookup response"):
            self.mock_data_product.get_ui_page_template("sales:overview")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_ui_page_template_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve Alation's response when a template lookup fails.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.
            status_code: HTTP error status documented for this endpoint.

        Returns:
            None. Checks the original status code and response body.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_template.md
        """
        body = (
            {"detail": [{"loc": ["path", "external_id"], "msg": "Invalid identifier", "type": "value_error"}]}
            if status_code == 422
            else {"detail": "Template unavailable."}
        )
        requests_mock.get(UI_PAGE_TEMPLATE_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_ui_page_template("sales:overview")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    @pytest.mark.parametrize(
        ("external_id", "path", "changes"),
        [
            ("sales:overview", UI_PAGE_TEMPLATE_PATH, {"name": "Sales dashboard"}),
            ("sales:overview", UI_PAGE_TEMPLATE_PATH, {"spec": "# Product layout\ntemplate:\n  type: data_product\n  panels:\n    mainPanel:\n      - type: heading\n"}),
            ("sales:Q1/Q2 ?#%", f"{UI_PAGE_TEMPLATES_PATH}sales:Q1%2FQ2%20%3F%23%25/", {"name": "Quarterly sales", "spec": "template: {type: marketplace}\n"}),
        ],
    )
    def test_update_ui_page_template(self, requests_mock: Mocker, external_id: str, path: str, changes: dict[str, str]) -> None:
        """Send only supplied changes and return the entire updated template.

        Args:
            requests_mock: Fixture intercepting the PUT to Alation.
            external_id: Immutable template identifier supplied by the caller.
            path: Expected request path with the identifier encoded.
            changes: Display name, replacement YAML or both.

        Returns:
            None. Checks the request and the server's layout, page type and timestamps.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        layout = yaml.safe_load(changes.get("spec", UI_PAGE_TEMPLATE_PAYLOAD["spec"]))
        response = {
            **UI_PAGE_TEMPLATE_RESPONSE,
            **changes,
            "external_id": external_id,
            "type": layout["template"]["type"],
            "spec_json": layout,
        }
        requests_mock.put(path, json=response)

        job = self.mock_data_product.update_ui_page_template(external_id=external_id, template=allie.UIPageTemplateUpdate(**changes))

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.headers["Content-Type"].startswith("application/json")
        assert request.json() == changes
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert isinstance(job.result, allie.UIPageTemplate)
        assert asdict(job.result) == {
            **response,
            "ts_created": datetime(2026, 12, 2, 12, tzinfo=timezone.utc),
            "ts_updated": datetime.fromisoformat("2026-12-03T14:30:00+01:00"),
        }

    def test_update_ui_page_template_invalid_body(self, requests_mock: Mocker) -> None:
        """Reject creation models and invalid replacement YAML locally.

        Args:
            requests_mock: Fixture intercepting unintended requests.

        Returns:
            None. Checks the validation errors and absence of HTTP requests.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        creation = allie.UIPageTemplateCreate(**UI_PAGE_TEMPLATE_PAYLOAD)
        with pytest.raises(UnsupportedPostBody, match="UIPageTemplateUpdate"):
            self.mock_data_product.update_ui_page_template("sales:overview", cast(allie.UIPageTemplateUpdate, creation))
        with pytest.raises(InvalidPostBody, match=r"template\.type"):
            self.mock_data_product.update_ui_page_template("sales:overview", allie.UIPageTemplateUpdate(spec="template: {type: product}"))
        assert not requests_mock.called

    @pytest.mark.parametrize("response", [[], {}, {**UI_PAGE_TEMPLATE_RESPONSE, "ts_updated": "invalid"}])
    def test_update_ui_page_template_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject a malformed successful PUT response before creating a job.

        Args:
            requests_mock: Fixture intercepting the PUT to Alation.
            response: Unexpected JSON value, incomplete template or invalid timestamp.

        Returns:
            None. Checks that the error identifies the template update.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        requests_mock.put(UI_PAGE_TEMPLATE_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid UI page template update response"):
            self.mock_data_product.update_ui_page_template("sales:overview", allie.UIPageTemplateUpdate(name="Sales"))

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_update_ui_page_template_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve Alation's response when a template update fails.

        Args:
            requests_mock: Fixture intercepting the PUT to Alation.
            status_code: HTTP error status documented for the update endpoint.

        Returns:
            None. Checks the original status code and response body.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        body: dict[str, Any] = {"detail": "Template update failed."}
        if status_code == 403:
            body["missing"] = [{"type": "role", "object_type": "marketplace", "one_of": ["marketplace_admin"]}]
        elif status_code == 422:
            body["detail"] = [{"loc": ["body", "spec"], "msg": "Invalid layout", "type": "value_error"}]
        headers = {"Retry-After": "30"} if status_code == 429 else {}
        requests_mock.put(UI_PAGE_TEMPLATE_PATH, status_code=status_code, json=body, headers=headers)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.update_ui_page_template("sales:overview", allie.UIPageTemplateUpdate(spec=UI_PAGE_TEMPLATE_PAYLOAD["spec"]))
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body
        if status_code == 429:
            assert error.value.response.headers["Retry-After"] == "30"

    @pytest.mark.parametrize(
        ("external_id", "path"),
        [
            ("sales:overview", UI_PAGE_TEMPLATE_PATH),
            ("sales:Q1/Q2 ?#%", f"{UI_PAGE_TEMPLATES_PATH}sales:Q1%2FQ2%20%3F%23%25/"),
        ],
    )
    def test_delete_ui_page_template(self, requests_mock: Mocker, external_id: str, path: str) -> None:
        """Delete one template by external ID and map HTTP 204 to a successful job.

        Args:
            requests_mock: Fixture intercepting the DELETE to Alation.
            external_id: Unencoded template identifier supplied by the caller.
            path: Expected request path with the identifier encoded as one segment.

        Returns:
            None. Checks authentication, the exact URL, the empty body and the job.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_template.md
        """
        requests_mock.delete(path, status_code=204)

        job = self.mock_data_product.delete_ui_page_template(external_id=external_id)

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.body is None
        assert job == JobDetails(status="successful", msg="", result=None)

    @pytest.mark.parametrize(
        ("status_code", "body"),
        [
            (401, {"detail": "Not authenticated."}),
            (403, {"detail": "Forbidden.", "missing": [{"type": "role", "object_type": "marketplace", "one_of": ["marketplace_admin"]}]}),
            (404, {"detail": "Template not found."}),
            (422, {"detail": "A marketplace uses this template as its default data product template."}),
            (422, {"detail": [{"loc": ["path", "external_id"], "msg": "Invalid identifier", "type": "value_error"}]}),
            (429, {"detail": "Rate limit exceeded."}),
            (500, {"detail": "Unexpected server error."}),
        ],
    )
    def test_delete_ui_page_template_http_error(self, requests_mock: Mocker, status_code: int, body: dict[str, object]) -> None:
        """Preserve Alation's response when a template deletion fails.

        Args:
            requests_mock: Fixture intercepting the DELETE to Alation.
            status_code: Documented error status returned by Alation.
            body: Error details returned for the failed deletion.

        Returns:
            None. Checks the original status, error details and any retry delay.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_template.md
        """
        headers = {"Retry-After": "30"} if status_code == 429 else {}
        requests_mock.delete(UI_PAGE_TEMPLATE_PATH, status_code=status_code, json=body, headers=headers)

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.delete_ui_page_template("sales:overview")

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body
        if status_code == 429:
            assert error.value.response.headers["Retry-After"] == "30"

    @pytest.mark.parametrize("status", ["listed", "warning", "suspended", "overridden"])
    def test_list_agent_immediate(self, requests_mock: Mocker, status: allie.MarketplaceListingStatus) -> None:
        """List an agent without a body and preserve the marketplace status.

        Args:
            requests_mock: Fixture intercepting the POST to Alation.
            status: Listing status returned by Alation.

        Returns:
            None. Checks the encoded path, authentication and typed result.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        path = f"/dps/integration/data-products/v1/marketplace/finance:US%2FUK%20%3F%23%25/agent/{AGENT_REF}/"
        response = {"message": "Listing applied.", "agent_ref": AGENT_REF, "status": status}
        requests_mock.post(path, json=response)

        job = self.mock_data_product.list_agent(marketplace_id="finance:US/UK ?#%", agent_ref=AGENT_REF.upper())

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.body is None
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert job.msg == response["message"]
        assert isinstance(job.result, allie.AgentListingApplyResponse)
        assert asdict(job.result) == response

    @pytest.mark.parametrize(
        "payload",
        [{}, {"comment": ""}, {"comment": "Please review.", "workflow_id": "b0838f50-a82f-462b-93a1-68eb0f09357e"}],
    )
    def test_list_agent_pending_approval(self, requests_mock: Mocker, payload: dict[str, str]) -> None:
        """Send listing options and return the newly created approval request ID.

        Args:
            requests_mock: Fixture intercepting the POST to Alation.
            payload: Optional approval fields supplied for the listing.

        Returns:
            None. Verifies the JSON body and the pending approval response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        response = {"message": "Approval required.", "workflow_request_id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca"}
        requests_mock.post(AGENT_LISTING_PATH, json=response)

        job = self.mock_data_product.list_agent("finance:public", AGENT_REF, listing_action=allie.ListingActionBody(**payload))

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{AGENT_LISTING_PATH}"
        assert request.json() == payload
        assert job.status == "successful"
        assert job.msg == response["message"]
        assert isinstance(job.result, allie.AgentListingWorkflowResponse)
        assert asdict(job.result) == response

    def test_list_agent_invalid_inputs(self, requests_mock: Mocker) -> None:
        """Reject invalid path identifiers and listing options before posting.

        Args:
            requests_mock: Fixture recording any outgoing requests.

        Returns:
            None. Verifies the exception types and that no request was sent.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.list_agent("  ", AGENT_REF)
        with pytest.raises(InvalidPostBody, match="agent_ref"):
            self.mock_data_product.list_agent("finance:public", "invalid/agent")
        with pytest.raises(UnsupportedPostBody, match="ListingActionBody"):
            self.mock_data_product.list_agent("finance:public", AGENT_REF, cast(allie.ListingActionBody, {}))
        with pytest.raises(InvalidPostBody, match="workflow_id"):
            self.mock_data_product.list_agent("finance:public", AGENT_REF, allie.ListingActionBody(workflow_id="invalid"))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {},
            {"message": "Listed.", "agent_ref": AGENT_REF},
            {"message": "Listed.", "agent_ref": AGENT_REF, "status": "unknown"},
            {"message": "Listed.", "agent_ref": "invalid", "status": "listed"},
            {"message": "Pending.", "workflow_request_id": None},
            {"message": None, "workflow_request_id": AGENT_REF},
            {"message": "Ambiguous.", "workflow_request_id": AGENT_REF, "agent_ref": AGENT_REF, "status": "listed"},
        ],
    )
    def test_list_agent_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed or contradictory listing results.

        Args:
            requests_mock: Fixture intercepting the POST to Alation.
            response: Invalid success response.

        Returns:
            None. Checks the endpoint-specific validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        requests_mock.post(AGENT_LISTING_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid agent listing response"):
            self.mock_data_product.list_agent("finance:public", AGENT_REF)

    @pytest.mark.parametrize(
        ("status_code", "detail"),
        [
            (401, "Not authenticated."),
            (403, "Missing list_to_marketplace permission."),
            (404, "Agent not found."),
            (422, "Agent already listed."),
            (422, [{"loc": ["body", "workflow_id"], "msg": "Invalid workflow", "type": "value_error"}]),
            (422, {"code": "agent_standards_failed", "message": "Missing owner.", "full_evaluation": [{"key": "owner", "passed": False}]}),
            (429, "Rate limit exceeded."),
            (500, "Unexpected server error."),
            (503, {"code": "agent_standards_unchecked", "message": "Retry later.", "unchecked_keys": ["owner"], "full_evaluation": []}),
        ],
    )
    def test_list_agent_http_error(self, requests_mock: Mocker, status_code: int, detail: object) -> None:
        """Keep the original Alation error, including standards evaluation details.

        Args:
            requests_mock: Fixture intercepting the POST to Alation.
            status_code: HTTP failure status.
            detail: String, validation errors or a structured standards failure.

        Returns:
            None. Checks that callers can inspect the original error response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        requests_mock.post(AGENT_LISTING_PATH, status_code=status_code, json={"detail": detail})
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.list_agent("finance:public", AGENT_REF)

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == {"detail": detail}

    def test_get_agents_paginates(self, requests_mock: Mocker) -> None:
        """Keep filters and API order across partially and fully hidden pages.

        Args:
            requests_mock: Fixture intercepting requests to Alation.

        Returns:
            None. Checks offsets, listing metadata, standards and nullable fields.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        self.mock_data_product.page_size = 2
        other_ref = "4459bebd-7f92-443d-b216-289148606301"
        other_listing = {**AGENT_LISTING_DETAIL, "target_id": other_ref, "agent_ref": other_ref, "status": "overridden"}
        requests_mock.get(
            AGENT_LISTINGS_PATH,
            [
                {"json": {"data": [AGENT_LISTING_WITH_METADATA], "total": 5}},
                {"json": {"data": [], "total": 5}},
                {"json": {"data": [other_listing], "total": 5}},
            ],
        )
        params = allie.AgentListingParams(order_by="-status", listing_status="all")
        listings = self.mock_data_product.get_agents("finance:public", query_params=params)

        filters = {"limit": ["2"], "order_by": ["-status"], "listing_status": ["all"]}
        assert [request.qs for request in requests_mock.request_history] == [filters, {**filters, "offset": ["2"]}, {**filters, "offset": ["4"]}]
        assert params.limit is None and params.offset is None
        assert [listing.agent_ref for listing in listings] == [AGENT_REF, other_ref]
        first, second = listings
        assert isinstance(first, allie.AgentListingDetail)
        assert isinstance(first.agent, allie.AgentSummary)
        assert first.agent.name == "Sales assistant"
        assert first.ts_updated.utcoffset() == timedelta(hours=1)
        assert first.standards_evaluation is not None
        (evaluation,) = first.standards_evaluation
        assert isinstance(evaluation, allie.StandardEvaluationResult)
        assert asdict(evaluation) == STANDARD_EVALUATION
        assert second.status == "overridden"
        assert second.agent is None and second.standards_evaluation is None

    @pytest.mark.parametrize("bounds", [{"limit": 1}, {"offset": 0}, {"limit": 2, "offset": 3}])
    def test_get_agents_explicit_page(self, requests_mock: Mocker, bounds: dict[str, Any]) -> None:
        """Request one page with an encoded marketplace ID and explicit bounds.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.
            bounds: Explicit limit, offset or both.

        Returns:
            None. Checks the path, parameters, authentication and page count.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        marketplace_id = "finance:US/UK ?#%"
        path = "/dps/integration/data-products/v1/marketplace/finance:US%2FUK%20%3F%23%25/agent/"
        row = {**AGENT_LISTING_DETAIL, "external_marketplace_id": marketplace_id}
        requests_mock.get(path, json={"data": [row], "total": 12}, headers={"X-Next-Page": "/unexpected/"})
        params = allie.AgentListingParams(listing_status="suspended", **bounds)
        (listing,) = self.mock_data_product.get_agents(marketplace_id=marketplace_id, query_params=params)

        assert listing.agent_ref == AGENT_REF
        (request,) = requests_mock.request_history
        assert urlsplit(request.url).path == path
        assert request.headers["TOKEN"] == "test-token"
        assert request.body is None
        assert request.qs == {"listing_status": ["suspended"], **{name: [str(value)] for name, value in bounds.items()}}

    def test_get_agents_empty(self, requests_mock: Mocker) -> None:
        """Use the API's default filters and cap automatic requests at 1000.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.

        Returns:
            None. Checks the empty result and outgoing query.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        self.mock_data_product.page_size = 2000
        requests_mock.get(AGENT_LISTINGS_PATH, json={"data": [], "total": 0})
        assert self.mock_data_product.get_agents("finance:public") == []
        (request,) = requests_mock.request_history
        assert request.qs == {"limit": ["1000"]}

    def test_get_agents_invalid_inputs(self, requests_mock: Mocker) -> None:
        """Reject invalid marketplace identifiers and query parameters locally.

        Args:
            requests_mock: Fixture recording any unexpected HTTP requests.

        Returns:
            None. Checks exception types and that no requests were sent.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.get_agents(" ")
        with pytest.raises(UnsupportedQueryParams, match="AgentListingParams"):
            self.mock_data_product.get_agents("finance:public", cast(allie.AgentListingParams, {}))
        with pytest.raises(ValueError, match="limit"):
            self.mock_data_product.get_agents("finance:public", allie.AgentListingParams(limit=1001))
        assert not requests_mock.called

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"total": 0},
            {"data": {}, "total": 0},
            {"data": []},
            {"data": [], "total": None},
            {"data": [], "total": True},
            {"data": [], "total": -1},
            {"data": [None], "total": 1},
            {"data": [{}], "total": 1},
            {"data": [{**AGENT_LISTING_DETAIL, "agent": {"id": AGENT_REF}}], "total": 1},
        ],
    )
    def test_get_agents_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Validate the page and nested listings even for single-page requests.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.
            response: Invalid page or listing.

        Returns:
            None. Checks that malformed data raises a validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        requests_mock.get(AGENT_LISTINGS_PATH, json=response)
        with pytest.raises(ValueError, match=r"[Aa]gent listing"):
            self.mock_data_product.get_agents("finance:public", allie.AgentListingParams(offset=0))

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_agents_later_page_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate an HTTP failure without returning a partial list.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Documented error status for the second page.

        Returns:
            None. Checks that callers can inspect the original HTTP error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        self.mock_data_product.page_size = 1
        body = {"detail": "Cannot fetch agent listings."}
        requests_mock.get(AGENT_LISTINGS_PATH, [{"json": {"data": [AGENT_LISTING_WITH_METADATA], "total": 2}}, {"status_code": status_code, "json": body}])
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_agents("finance:public")
        assert requests_mock.call_count == 2
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    def test_get_agent(self, requests_mock: Mocker) -> None:
        """Fetch one listing with agent metadata and a stored standards check.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.

        Returns:
            None. Checks the request path, authentication and typed response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
        """
        marketplace_id = "finance:US/UK ?#%"
        path = f"/dps/integration/data-products/v1/marketplace/finance:US%2FUK%20%3F%23%25/agent/{AGENT_REF}/"
        response = {**AGENT_LISTING_WITH_METADATA, "external_marketplace_id": marketplace_id}
        requests_mock.get(path, json=response, headers={"X-Next-Page": "/unexpected/"})

        listing = self.mock_data_product.get_agent(marketplace_id=marketplace_id, agent_ref=AGENT_REF.upper())

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.body is None
        assert isinstance(listing, allie.AgentListingDetail)
        assert listing.external_marketplace_id == marketplace_id
        assert listing.status == "warning"
        assert listing.ts_updated.utcoffset() == timedelta(hours=1)
        assert isinstance(listing.agent, allie.AgentSummary)
        assert listing.agent.id == listing.agent_ref == AGENT_REF
        assert listing.agent.name == listing.name == "Sales assistant"
        assert listing.agent.tags == ["sales"]
        assert listing.agent.created_at == datetime(2026, 12, 1, 11, tzinfo=timezone.utc)
        assert listing.standards_checked_at == datetime(2026, 12, 3, 14, 29, 55, tzinfo=timezone(timedelta(hours=1)))
        assert listing.standards_evaluation is not None
        (check,) = listing.standards_evaluation
        assert isinstance(check, allie.StandardEvaluationResult)
        assert asdict(check) == STANDARD_EVALUATION

    def test_get_agent_nullable_fields(self, requests_mock: Mocker) -> None:
        """Preserve nullable fields and a read-only listing status.

        Args:
            requests_mock: Fixture returning a listing without metadata or checks.

        Returns:
            None. Checks that null fields remain None.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
        """
        requests_mock.get(AGENT_LISTING_PATH, json={**AGENT_LISTING_DETAIL, "status": "overridden"})

        listing = self.mock_data_product.get_agent("finance:public", AGENT_REF)

        assert listing.status == "overridden"
        assert listing.name is None
        assert listing.agent is None
        assert listing.standards_evaluation is None
        assert listing.standards_checked_at is None

    def test_get_agent_invalid_identifiers(self, requests_mock: Mocker) -> None:
        """Reject invalid marketplace IDs and agent references before the GET.

        Args:
            requests_mock: Fixture recording any outgoing requests.

        Returns:
            None. Checks that validation fails locally.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.get_agent("..", AGENT_REF)
        with pytest.raises(InvalidPostBody, match="agent_ref"):
            self.mock_data_product.get_agent("finance:public", "invalid/agent")
        assert not requests_mock.called

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"data": [AGENT_LISTING_DETAIL], "total": 1},
            {**AGENT_LISTING_DETAIL, "target_kind": "feed"},
            {**AGENT_LISTING_DETAIL, "agent": {"id": AGENT_REF}},
            {**AGENT_LISTING_DETAIL, "standards_evaluation": [None]},
            {**AGENT_LISTING_DETAIL, "standards_checked_at": "invalid"},
        ],
    )
    def test_get_agent_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed single-listing responses.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.
            response: Invalid JSON value returned with HTTP 200.

        Returns:
            None. Checks that the lookup reports a validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
        """
        requests_mock.get(AGENT_LISTING_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid agent listing lookup response"):
            self.mock_data_product.get_agent("finance:public", AGENT_REF)

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_agent_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Propagate HTTP failures, including a missing or inaccessible agent.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.
            status_code: Documented HTTP error status.

        Returns:
            None. Checks that callers can inspect the original error response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
        """
        body = {"detail": "Agent not found." if status_code == 404 else "Cannot fetch agent listing."}
        requests_mock.get(AGENT_LISTING_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_agent("finance:public", AGENT_REF)

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    @pytest.mark.parametrize(("requested", "applied"), [("listed", "warning"), ("warning", "listed"), ("suspended", "suspended")])
    def test_update_agent_status(self, requests_mock: Mocker, requested: allie.WritableAgentListingStatus, applied: allie.MarketplaceListingStatus) -> None:
        """Send a status-only PUT and return the listing status applied by Alation.

        Args:
            requests_mock: Fixture intercepting the PUT to Alation.
            requested: Status supplied by the caller.
            applied: Effective status returned by the marketplace.

        Returns:
            None. Checks the request, job and nullable listing fields.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        marketplace_id = "finance:US/UK ?#%"
        path = f"/dps/integration/data-products/v1/marketplace/finance:US%2FUK%20%3F%23%25/agent/{AGENT_REF}/"
        response = {**AGENT_LISTING_DETAIL, "external_marketplace_id": marketplace_id, "status": applied}
        requests_mock.put(path, json=response)

        job = self.mock_data_product.update_agent_status(
            marketplace_id=marketplace_id,
            agent_ref=AGENT_REF.upper(),
            status_update=allie.AgentListingStatusUpdate(status=requested),
        )

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.headers["Content-Type"].startswith("application/json")
        assert request.json() == {"status": requested}
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert isinstance(job.result, allie.AgentListingDetail)
        assert job.result.ts_updated.utcoffset() == timedelta(hours=1)
        assert asdict(job.result) == {
            **response,
            "ts_created": datetime(2026, 12, 2, 12, tzinfo=timezone.utc),
            "ts_updated": datetime(2026, 12, 3, 14, 30, tzinfo=timezone(timedelta(hours=1))),
        }

    def test_update_agent_status_invalid_inputs(self, requests_mock: Mocker) -> None:
        """Reject invalid identifiers, body types and read-only statuses locally.

        Args:
            requests_mock: Fixture recording any outgoing requests.

        Returns:
            None. Checks that validation precedes the PUT.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        update = allie.AgentListingStatusUpdate(status="listed")
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.update_agent_status("..", AGENT_REF, update)
        with pytest.raises(InvalidPostBody, match="agent_ref"):
            self.mock_data_product.update_agent_status("finance:public", "invalid/agent", update)
        with pytest.raises(UnsupportedPostBody, match="AgentListingStatusUpdate"):
            self.mock_data_product.update_agent_status("finance:public", AGENT_REF, cast(allie.AgentListingStatusUpdate, {"status": "listed"}))
        invalid_update = allie.AgentListingStatusUpdate(status=cast(allie.WritableAgentListingStatus, "overridden"))
        with pytest.raises(InvalidPostBody, match="status"):
            self.mock_data_product.update_agent_status("finance:public", AGENT_REF, invalid_update)
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"message": "Approval required.", "workflow_request_id": AGENT_REF},
            {**AGENT_LISTING_DETAIL, "target_kind": "feed"},
            {**AGENT_LISTING_DETAIL, "target_id": "4459bebd-7f92-443d-b216-289148606301"},
            {**AGENT_LISTING_DETAIL, "agent_ref": "invalid"},
            {**AGENT_LISTING_DETAIL, "status": "pending"},
            {**AGENT_LISTING_DETAIL, "ts_created": None},
            {**AGENT_LISTING_DETAIL, "ts_updated": "invalid"},
            {**AGENT_LISTING_DETAIL, "standards_checked_at": 123},
            {**AGENT_LISTING_DETAIL, "agent": []},
            {**AGENT_LISTING_DETAIL, "agent": {"id": AGENT_REF}},
            {**AGENT_LISTING_DETAIL, "standards_evaluation": {}},
            {**AGENT_LISTING_DETAIL, "standards_evaluation": [None]},
            {**AGENT_LISTING_DETAIL, "standards_evaluation": [{"passed": True}]},
        ],
    )
    def test_update_agent_status_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed listing details including incomplete nested objects.

        Args:
            requests_mock: Fixture intercepting the PUT to Alation.
            response: Malformed success response.

        Returns:
            None. Checks that callers receive a contextual error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        requests_mock.put(AGENT_LISTING_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid agent listing status update response"):
            self.mock_data_product.update_agent_status("finance:public", AGENT_REF, allie.AgentListingStatusUpdate(status="suspended"))

    @pytest.mark.parametrize(
        ("status_code", "detail"),
        [
            (401, "Not authenticated."),
            (403, "Missing list_to_marketplace permission."),
            (404, "Agent listing not found."),
            (422, "Invalid marketplace specification."),
            (422, [{"loc": ["body", "status"], "msg": "Invalid status", "type": "value_error"}]),
            (422, {"code": "agent_standards_failed", "message": "Missing owner.", "full_evaluation": [{"key": "owner", "passed": False}]}),
            (429, "Rate limit exceeded."),
            (500, "Unexpected server error."),
            (503, {"code": "agent_standards_unchecked", "message": "Retry later.", "unchecked_keys": ["owner"], "full_evaluation": []}),
        ],
    )
    def test_update_agent_status_http_error(self, requests_mock: Mocker, status_code: int, detail: object) -> None:
        """Preserve the API error and standards details when re-listing fails.

        Args:
            requests_mock: Fixture intercepting the PUT to Alation.
            status_code: HTTP failure status.
            detail: Message, validation errors or structured standards failure.

        Returns:
            None. Checks the original response on the exception.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        requests_mock.put(AGENT_LISTING_PATH, status_code=status_code, json={"detail": detail})
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.update_agent_status("finance:public", AGENT_REF, allie.AgentListingStatusUpdate(status="listed"))
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == {"detail": detail}

    def test_remove_agent_immediate(self, requests_mock: Mocker) -> None:
        """Remove a listing immediately using the marketplace defaults.

        Args:
            requests_mock: Fixture intercepting the DELETE to Alation.

        Returns:
            None. Checks the encoded URL, authentication, empty body and acknowledgement.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        path = f"/dps/integration/data-products/v1/marketplace/finance:US%2FUK%20%3F%23%25/agent/{AGENT_REF}/"
        response = {"message": "Agent listing removed."}
        requests_mock.delete(path, json=response)

        job = self.mock_data_product.remove_agent(marketplace_id="finance:US/UK ?#%", agent_ref=AGENT_REF.upper())

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.body is None
        assert isinstance(job, JobDetails)
        assert job.status == "successful"
        assert job.msg == response["message"]
        assert isinstance(job.result, allie.MessageResponse)
        assert asdict(job.result) == response

    @pytest.mark.parametrize("workflow_id", [None, "6ba7b810-9dad-11d1-80b4-00c04fd430c8", "b0838f50-a82f-462b-93a1-68eb0f09357e"])
    def test_remove_agent_pending_approval(self, requests_mock: Mocker, workflow_id: str | None) -> None:
        """Keep the optional workflow selection separate from the new approval request.

        Args:
            requests_mock: Fixture intercepting the DELETE to Alation.
            workflow_id: Workflow UUID of any version, or None for the marketplace default.

        Returns:
            None. Checks the query parameter, empty body and pending approval result.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        response = {"message": "Awaiting removal approval.", "workflow_request_id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca"}
        requests_mock.delete(AGENT_LISTING_PATH, json=response)

        job = self.mock_data_product.remove_agent("finance:public", AGENT_REF, workflow_id=workflow_id)

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.qs == ({"workflow_id": [workflow_id]} if workflow_id else {})
        assert request.body is None
        assert job.status == "successful"
        assert job.msg == response["message"]
        assert isinstance(job.result, allie.AgentListingWorkflowResponse)
        assert asdict(job.result) == response

    def test_remove_agent_invalid_inputs(self, requests_mock: Mocker) -> None:
        """Reject invalid identifiers before attempting to remove a listing.

        Args:
            requests_mock: Fixture recording any outgoing requests.

        Returns:
            None. Checks the invalid argument names and absence of HTTP requests.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.remove_agent("..", AGENT_REF)
        with pytest.raises(InvalidPostBody, match="agent_ref"):
            self.mock_data_product.remove_agent("finance:public", "invalid/agent")
        for invalid_workflow in ("", "invalid", 123):
            with pytest.raises(InvalidPostBody, match="workflow_id"):
                self.mock_data_product.remove_agent("finance:public", AGENT_REF, workflow_id=cast(str, invalid_workflow))
        assert requests_mock.call_count == 0

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {},
            {"message": None},
            {"workflow_request_id": AGENT_REF},
            {"message": "Pending.", "workflow_request_id": None},
            {"message": "Pending.", "workflow_request_id": "invalid"},
            {"message": "Pending.", "workflow_request_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8"},
            {"message": "Listed.", "agent_ref": AGENT_REF, "status": "listed"},
            {"message": "Pending.", "workflow_request_id": AGENT_REF, "status": "listed"},
        ],
    )
    def test_remove_agent_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Reject malformed results without reporting a completed removal.

        Args:
            requests_mock: Fixture intercepting the DELETE to Alation.
            response: Body that matches neither documented success schema.

        Returns:
            None. Checks the endpoint-specific validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        requests_mock.delete(AGENT_LISTING_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid agent listing removal response"):
            self.mock_data_product.remove_agent("finance:public", AGENT_REF)

    @pytest.mark.parametrize(
        ("status_code", "body"),
        [
            (401, {"detail": "Not authenticated."}),
            (403, {"detail": "Missing list_to_marketplace permission.", "missing": [{"type": "license", "one_of": ["ADMIN"]}]}),
            (404, {"detail": "Agent listing not found."}),
            (422, {"detail": [{"loc": ["query", "workflow_id"], "msg": "Invalid workflow", "type": "value_error"}]}),
            (429, {"detail": "Rate limit exceeded."}),
            (500, {"detail": "Unexpected server error."}),
        ],
    )
    def test_remove_agent_http_error(self, requests_mock: Mocker, status_code: int, body: dict[str, object]) -> None:
        """Preserve Alation's error details when removal fails.

        Args:
            requests_mock: Fixture intercepting the DELETE to Alation.
            status_code: Documented HTTP error status.
            body: Error response returned by Alation.

        Returns:
            None. Checks the original HTTP response and any retry delay.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        headers = {"Retry-After": "30"} if status_code == 429 else {}
        requests_mock.delete(AGENT_LISTING_PATH, status_code=status_code, json=body, headers=headers)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.remove_agent("finance:public", AGENT_REF)

        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body
        if status_code == 429:
            assert error.value.response.headers["Retry-After"] == "30"

    def test_get_available_marketplace_filters(self, requests_mock: Mocker) -> None:
        """Fetch all filters in API order, including disabled and custom filters.

        Args:
            requests_mock: Fixture intercepting the GET to Alation.

        Returns:
            None. Checks the encoded path, authentication and complete typed response.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        path = "/dps/integration/data-products/v1/marketplace/finance:US%2FUK%20%3F%23%25/filter-options/available"
        built_in = {"fieldId": None, "source": None}
        filters = [
            {**built_in, "type": "domain", "name": "Domains", "options": None, "enabled": True, "position": 1},
            {**built_in, "type": "owner", "name": "Owners", "options": ["Sales Team"], "enabled": False, "position": None},
            {**built_in, "type": "badge", "name": "Badges", "options": [], "enabled": False, "position": None},
            {**built_in, "type": "productName", "name": "Products", "options": ["Sales"], "enabled": True, "position": 2},
            {"type": "customField", "fieldId": "007", "name": "Area", "source": "catalog", "options": None, "enabled": False, "position": None},
            {"type": "customField", "fieldId": "x-tier", "name": "Tier", "source": "template", "options": ["Gold", " Silver"], "enabled": True, "position": 0},
        ]
        body = {"mode": "selected", "filters": filters}
        requests_mock.get(path, json=body)

        available = self.mock_data_product.get_available_marketplace_filters(marketplace_id="finance:US/UK ?#%")

        assert requests_mock.call_count == 1
        request = requests_mock.last_request
        assert request is not None
        assert request.url == f"https://test.com{path}"
        assert request.headers["TOKEN"] == "test-token"
        assert request.body is None
        assert isinstance(available, allie.AvailableMarketplaceFilters)
        assert all(isinstance(item, allie.AvailableMarketplaceFilter) for item in available.filters)
        assert asdict(available) == body

    @pytest.mark.parametrize("marketplace_id", [None, 123, "", "  ", ".", ".."])
    def test_get_available_marketplace_filters_invalid_id(self, requests_mock: Mocker, marketplace_id: object) -> None:
        """Reject invalid marketplace IDs before requesting available filters.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            marketplace_id: Invalid external marketplace identifier.

        Returns:
            None. Verifies that validation prevents the request.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        with pytest.raises(InvalidPostBody, match="marketplace_id"):
            self.mock_data_product.get_available_marketplace_filters(cast(str, marketplace_id))
        assert not requests_mock.called

    @pytest.mark.parametrize(
        "response",
        [
            [],
            {"mode": "all"},
            {"filters": []},
            {"mode": "unknown", "filters": []},
            {"mode": "none", "filters": None},
            {"mode": "all", "filters": ["domain"]},
            {"mode": "selected", "filters": [{"type": "domain"}]},
        ],
    )
    def test_get_available_marketplace_filters_invalid_response(self, requests_mock: Mocker, response: object) -> None:
        """Report malformed filter responses with endpoint context.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            response: Invalid response body returned with HTTP 200.

        Returns:
            None. Checks that malformed responses raise ValueError.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        requests_mock.get(AVAILABLE_MARKETPLACE_FILTERS_PATH, json=response)
        with pytest.raises(ValueError, match="Invalid available marketplace filters response"):
            self.mock_data_product.get_available_marketplace_filters("finance:public")

    @pytest.mark.parametrize("status_code", [401, 403, 404, 422, 429, 500])
    def test_get_available_marketplace_filters_http_error(self, requests_mock: Mocker, status_code: int) -> None:
        """Preserve Alation's HTTP errors when listing available filters.

        Args:
            requests_mock: Fixture intercepting requests to Alation.
            status_code: Documented HTTP failure status.

        Returns:
            None. Checks that the original response and error details are available.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        body = {"detail": "Marketplace filters unavailable."}
        requests_mock.get(AVAILABLE_MARKETPLACE_FILTERS_PATH, status_code=status_code, json=body)
        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_available_marketplace_filters("finance:public")
        assert error.value.response is not None
        assert error.value.response.status_code == status_code
        assert error.value.response.json() == body

    @pytest.mark.parametrize("show_badges", [True, False])
    def test_get_marketplace_filter_options(self, requests_mock: Mocker, show_badges: bool) -> None:
        """Parse configured groups and legacy options in the order returned by Alation.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            show_badges: Whether the marketplace enables the badge filter group.

        Returns:
            None.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options.md
        """
        badge = allie.BadgeFilterOption(id="Certified", name="Certified", icon=None, product_count=0)
        owner = allie.OwnerFilterOption(
            id="Finance Team",
            name="Finance Team",
            kinds=["group", "contact"],
            user_ids=[],
            group_ids=["42"],
            product_count=3,
        )
        custom_group = allie.MarketplaceFilterGroup(
            type="customField",
            fieldId="x-consumption-pattern",
            name="Consumption pattern",
            source="template",
            options=[
                allie.CustomFieldFilterOption(value="  Dashboard", product_count=3),
                allie.CustomFieldFilterOption(value="API", product_count=0),
            ],
        )
        product_names = [
            allie.ProductNameFilterOption(id="annual sales", name="Annual Sales", product_count=2),
            allie.ProductNameFilterOption(id="forecasts", name="Forecasts", product_count=1),
        ]
        groups: list[Mapping[str, object]] = [
            asdict(custom_group),
            {"type": "owner", "name": "Owners", "options": [asdict(owner)]},
            {"type": "domain", "name": "Domains"},
            {"type": "productName", "name": "Product names", "options": [asdict(option) for option in product_names]},
        ]
        if show_badges:
            groups.append({"type": "badge", "name": "Badges", "options": [asdict(badge)]})
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/finance:public/filter-options/",
            json={"groups": groups, "badges": [asdict(badge)] if show_badges else [], "owners": [asdict(owner)]},
        )

        options = self.mock_data_product.get_marketplace_filter_options("finance:public")

        assert isinstance(options, allie.MarketplaceFilterOptions)
        assert [group.type for group in options.groups] == [group["type"] for group in groups]
        assert options.groups[0] == custom_group
        assert options.groups[1].options == options.owners == [owner]
        assert options.groups[2].name == "Domains"
        assert options.groups[2].options is None
        assert options.groups[3].options == product_names
        if show_badges:
            assert options.groups[4].options == options.badges == [badge]
        else:
            assert options.badges == []
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {}

    def test_get_marketplace_filter_options_accepts_legacy_response(self, requests_mock: Mocker) -> None:
        """Parse the options an older server returns without the groups field.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None.
        """
        badge = {"id": "Certified", "name": "Certified", "icon": "check", "product_count": 1}
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/finance:public/filter-options/",
            json={"badges": [badge], "owners": []},
        )

        options = self.mock_data_product.get_marketplace_filter_options("finance:public")

        assert options == allie.MarketplaceFilterOptions(badges=[allie.BadgeFilterOption(**badge)])

    def test_get_published_marketplace_products(self, requests_mock: Mocker) -> None:
        """Verify published products are returned as product models.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the published product identifier.
        """
        requests_mock.register_uri(
            method="GET",
            url="/dps/integration/data-products/v1/marketplace/finance:public/data-product/",
            json=[
                {
                    "product_id": "finance:last_quarter_sales",
                    "version_id": "1.0.0",
                    "status": "ready",
                }
            ],
            status_code=200,
        )
        published = self.mock_data_product.get_published_data_products(
            "finance:public",
            PublishedDataProductParams(limit=10, offset=0),
        )
        assert published[0].product_id == "finance:last_quarter_sales"
        assert published[0].count is None
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs == {"limit": ["10"], "offset": ["0"]}

    def test_get_published_products_sends_filters_and_returns_visit_counts(self, requests_mock: Mocker) -> None:
        """Send repeated listing filters and preserve literal custom values and visit counts.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None.
        """
        badges = ["Certified", "Undefined Badge"]
        owners = ["Finance Team", "Taylor & Co."]
        custom_fields = ["x-consumption-pattern:  Dashboard + QA & 50%: Café ", "x-consumption-pattern:API"]
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/finance:public/data-product/",
            json=[{"product_id": "sales", "count": 42}, {"product_id": "forecasts", "count": 0}],
        )

        products = self.mock_data_product.get_published_data_products(
            "finance:public",
            PublishedDataProductParams(limit=5, offset=2, badge=badges, owner=owners, custom_field=custom_fields, count=True),
        )

        assert requests_mock.last_request is not None
        assert parse_qs(urlsplit(requests_mock.last_request.url).query) == {
            "limit": ["5"],
            "offset": ["2"],
            "badge": badges,
            "owner": owners,
            "custom_field": custom_fields,
            "count": ["true"],
        }
        assert [(product.product_id, product.count) for product in products] == [("sales", 42), ("forecasts", 0)]

    @pytest.mark.parametrize(("custom_fields", "status"), [(["missing-colon"], 400), ([f"x-field:{index}" for index in range(51)], 422)])
    def test_get_published_products_propagates_custom_filter_errors(self, requests_mock: Mocker, custom_fields: list[str], status: int) -> None:
        """Preserve the API's validation status for rejected custom field filters.

        Args:
            requests_mock: Fixture intercepting HTTP requests.
            custom_fields: Invalid custom field selections to send.
            status: Alation's HTTP status for those selections.

        Returns:
            None.
        """
        requests_mock.get(
            "/dps/integration/data-products/v1/marketplace/finance:public/data-product/",
            status_code=status,
            json={"detail": "Invalid custom field filters."},
        )

        with pytest.raises(requests.HTTPError) as error:
            self.mock_data_product.get_published_data_products("finance:public", PublishedDataProductParams(custom_field=custom_fields))

        assert error.value.response is not None
        assert error.value.response.status_code == status
        assert requests_mock.last_request is not None
        assert requests_mock.last_request.qs["custom_field"] == custom_fields

    @pytest.mark.parametrize(
        ("method_name", "http_method", "version"),
        [
            ("publish_data_product", "POST", None),
            ("publish_data_product", "POST", "2.0.0"),
            ("update_published_data_product", "PUT", None),
            ("update_published_data_product", "PUT", "2.0.0"),
            ("unpublish_data_product", "DELETE", None),
        ],
    )
    def test_publication_methods_return_job_details(self, requests_mock: Mocker, method_name: str, http_method: str, version: str | None) -> None:
        """Verify publication jobs preserve the approval message and workflow ID.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            method_name (str): SDK publication method to exercise.
            http_method (str): HTTP method expected for the publication request.
            version (str | None): Explicit version to publish, or None for the API default.

        Returns:
            None: Assertions verify the typed response and version query parameter.
        """
        workflow_request_id = "4459bebd-7f92-443d-b216-289148606301"
        message = f"Approval required to update product 'last-quarter-sales' in marketplace 'acme-market-2'. Workflow request created with ID: {workflow_request_id}"
        requests_mock.register_uri(
            http_method,
            "/dps/integration/data-products/v1/marketplace/acme-market-2/data-product/last-quarter-sales/",
            json={"message": message, "workflow_request_id": workflow_request_id},
            status_code=200,
        )
        query_params = DataProductPublishParams(version=version) if version is not None else None

        publication_method = getattr(self.mock_data_product, method_name)
        if http_method == "DELETE":
            result = publication_method("acme-market-2", "last-quarter-sales")
        else:
            result = publication_method("acme-market-2", "last-quarter-sales", query_params)

        assert isinstance(result, JobDetails)
        assert result.status == "successful"
        assert result.msg == ""
        assert isinstance(result.result, allie.DataProductPublicationResponse)
        assert result.result.message == message
        assert result.result.workflow_request_id == workflow_request_id
        assert requests_mock.call_count == 1
        request = requests_mock.request_history[0]
        assert request.qs == ({"version": [version]} if version is not None else {})
        if http_method != "DELETE":
            assert json.loads(request.text) == {}

    @pytest.mark.parametrize(
        ("method_name", "http_method"),
        [
            ("publish_data_product", "POST"),
            ("update_published_data_product", "PUT"),
            ("unpublish_data_product", "DELETE"),
        ],
    )
    @pytest.mark.parametrize("message", [None, "Publication request accepted."])
    def test_publication_methods_handle_missing_workflow_id(self, requests_mock: Mocker, method_name: str, http_method: str, message: str | None) -> None:
        """Verify message-only and empty responses still yield typed job results.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            method_name (str): SDK publication method to exercise.
            http_method (str): HTTP method expected for the publication request.
            message (str | None): Message-only payload, or None for an empty body.

        Returns:
            None: Assertions verify optional approval fields in the typed result.
        """
        path = "/dps/integration/data-products/v1/marketplace/acme-market-2/data-product/last-quarter-sales/"
        if message is None:
            requests_mock.register_uri(http_method, path, text="", status_code=204)
        else:
            requests_mock.register_uri(http_method, path, json={"message": message}, status_code=200)

        result = getattr(self.mock_data_product, method_name)("acme-market-2", "last-quarter-sales")

        assert isinstance(result, JobDetails)
        assert result.status == "successful"
        assert isinstance(result.result, allie.DataProductPublicationResponse)
        assert result.result.message == message
        assert result.result.workflow_request_id is None

    @pytest.mark.parametrize(
        ("method_name", "http_method"),
        [
            ("publish_data_product", "POST"),
            ("update_published_data_product", "PUT"),
            ("unpublish_data_product", "DELETE"),
        ],
    )
    def test_publication_methods_raise_http_errors(self, requests_mock: Mocker, method_name: str, http_method: str) -> None:
        """Verify rejected publication requests propagate the HTTP error.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            method_name (str): SDK publication method to exercise.
            http_method (str): HTTP method expected for the publication request.

        Returns:
            None: Assertions verify no success job is returned for a rejected request.
        """
        requests_mock.register_uri(
            http_method,
            "/dps/integration/data-products/v1/marketplace/acme-market-2/data-product/last-quarter-sales/",
            json={"message": "Permission denied."},
            status_code=403,
        )

        with pytest.raises(requests.HTTPError) as error:
            getattr(self.mock_data_product, method_name)("acme-market-2", "last-quarter-sales")

        assert error.value.response is not None
        assert error.value.response.status_code == 403

    @pytest.mark.parametrize(
        ("method_name", "http_method"),
        [
            ("publish_data_product", "POST"),
            ("update_published_data_product", "PUT"),
            ("unpublish_data_product", "DELETE"),
        ],
    )
    def test_publication_methods_reject_invalid_response(self, requests_mock: Mocker, method_name: str, http_method: str) -> None:
        """Verify invalid publication payloads fail instead of losing response data.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            method_name (str): SDK publication method to exercise.
            http_method (str): HTTP method expected for the publication request.

        Returns:
            None: Assertions verify an unexpected response type raises ValueError.
        """
        requests_mock.register_uri(
            http_method,
            "/dps/integration/data-products/v1/marketplace/acme-market-2/data-product/last-quarter-sales/",
            json=[{"message": "Unexpected list response."}],
            status_code=200,
        )

        with pytest.raises(ValueError, match="publication responses must be an object or empty"):
            getattr(self.mock_data_product, method_name)("acme-market-2", "last-quarter-sales")

    def test_check_and_search_data_products(self, requests_mock: Mocker) -> None:
        """Parse the standards evaluation envelope and search for matching products.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the evaluation outcome, search matches, and search payload.
        """
        requests_mock.register_uri(
            method="POST",
            url="/dps/integration/data-products/v1/data-product-check/",
            json={
                "evaluations": [
                    {
                        "key": "product.contactEmail",
                        "check": "Has contact email",
                        "type": "static",
                        "passed": True,
                        "explanation": "Found contact email.",
                    }
                ]
            },
            status_code=200,
        )
        requests_mock.register_uri(
            method="POST",
            url="/dps/integration/data-products/v1/search-internally/finance:public/",
            json={
                "results": [
                    {
                        "product": {
                            "product_id": "finance:last_quarter_sales",
                            "version_id": "1.0.0",
                            "status": "ready",
                        },
                        "suggestion": "",
                    }
                ],
                "search_id": "13f1a755-f671-4bb4-abaa-4fb88b499c73",
            },
            status_code=200,
        )

        check_results = self.mock_data_product.check_data_product_against_standards(
            DataProductCheck(
                product_spec=build_data_product_spec(),
                standards=[
                    DataProductCheckStandard(
                        type="static",
                        check="Has contact email",
                        key="product.contactEmail",
                    )
                ],
            )
        )
        search_results = self.mock_data_product.search_data_products_in_marketplace(
            "finance:public",
            DataProductSearchQuery(user_query="Which products have recent sales information?"),
        )

        assert check_results[0].passed is True
        assert isinstance(search_results.results[0].product, allie.DataProductWithMarketplaceInfo)
        assert search_results.results[0].product.product_id == "finance:last_quarter_sales"
        assert json.loads(requests_mock.request_history[1].text) == {
            "user_query": "Which products have recent sales information?"
        }

    def test_check_data_product_sends_new_standards_and_preserves_result_order(self, requests_mock: Mocker) -> None:
        """Send template field and domain standards and parse their ordered results.

        Args:
            requests_mock: Fixture intercepting HTTP requests.

        Returns:
            None. Assertions verify the request body and ordered result list.
        """
        product_spec = build_data_product_spec().generate_api_payload()
        product_spec["product"]["x-classification"] = "internal"
        template_standard = {
            "type": "template_field",
            "check": "Uses an allowed classification",
            "key": "x-classification",
            "oneOf": ["internal", "public"],
        }
        domains_standard = {
            "type": "domains",
            "check": "Belongs to the Finance domain",
            "key": "domains",
        }
        expected_payload = {
            "product_spec": product_spec,
            "standards": [template_standard, domains_standard],
            "marketplace_id": "finance:public",
            "product_id": "finance:last_quarter_sales",
        }
        evaluations = [
            {
                "type": "template_field",
                "check": "Uses an allowed classification",
                "key": "x-classification",
                "passed": True,
                "explanation": "Internal is an allowed classification.",
            },
            {
                "type": "domains",
                "check": "Belongs to the Finance domain",
                "key": "domains",
                "passed": False,
                "explanation": "The product is not assigned to Finance.",
            },
        ]
        requests_mock.post(
            "/dps/integration/data-products/v1/data-product-check/",
            json={"evaluations": evaluations},
        )

        results = self.mock_data_product.check_data_product_against_standards(
            DataProductCheck.from_api_response(expected_payload)
        )

        assert requests_mock.last_request is not None
        assert requests_mock.last_request.json() == expected_payload
        assert all(isinstance(result, allie.DataProductCheckResultItem) for result in results)
        assert [asdict(result) for result in results] == evaluations

    def test_search_data_products_in_marketplace(self, requests_mock: Mocker) -> None:
        """Verify marketplace search returns typed matches and the search identifier.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the response wrapper and submitted query.
        """
        search_id = "13f1a755-f671-4bb4-abaa-4fb88b499c73"
        requests_mock.post(
            "/dps/integration/data-products/v1/search-internally/finance:public/",
            json={
                "results": [
                    {
                        "product": {
                            "product_id": "last-quarter-sales",
                            "version_id": "2.0.0",
                            "status": 1,
                            "marketplace_context": None,
                            "versions_details": None,
                        },
                        "suggestion": "",
                    },
                    {
                        "product": {"product_id": "annual-sales", "version_id": "1.0.0"},
                        "suggestion": "Consider annual sales for a longer time range.",
                    },
                ],
                "search_id": search_id,
            },
        )

        response = self.mock_data_product.search_data_products_in_marketplace(
            "finance:public",
            DataProductSearchQuery(user_query="Which products contain sales data?"),
        )

        assert isinstance(response, allie.DataProductSearchResponse)
        assert response.search_id == search_id
        assert len(response.results) == 2
        match = response.results[0]
        assert isinstance(match, allie.DataProductSearchResultItem)
        assert isinstance(match.product, allie.DataProductWithMarketplaceInfo)
        assert match.product.product_id == "last-quarter-sales"
        assert match.product.version_id == "2.0.0"
        assert match.product.marketplace_context is None
        assert match.suggestion == ""
        assert isinstance(response.results[1].product, allie.DataProductWithMarketplaceInfo)
        assert response.results[1].product.product_id == "annual-sales"
        assert response.results[1].suggestion == "Consider annual sales for a longer time range."
        assert requests_mock.call_count == 1
        request = requests_mock.request_history[0]
        assert request.headers["Token"] == "test-token"
        assert "Authorization" not in request.headers
        assert json.loads(request.text) == {"user_query": "Which products contain sales data?"}

    def test_search_data_products_in_marketplace_without_matches(self, requests_mock: Mocker) -> None:
        """Verify an empty results list retains the API search identifier.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.

        Returns:
            None: Assertions verify the empty typed search response.
        """
        search_id = "13f1a755-f671-4bb4-abaa-4fb88b499c73"
        requests_mock.post(
            "/dps/integration/data-products/v1/search-internally/finance:public/",
            json={"results": [], "search_id": search_id},
        )

        response = self.mock_data_product.search_data_products_in_marketplace(
            "finance:public",
            DataProductSearchQuery(user_query="Products with no matches"),
        )

        assert isinstance(response, allie.DataProductSearchResponse)
        assert response.results == []
        assert response.search_id == search_id

    @pytest.mark.parametrize("response_body", [{}, {"results": None}, {"results": {}}, []])
    def test_search_data_products_in_marketplace_rejects_invalid_response(
        self, requests_mock: Mocker, response_body: dict[str, object] | list[object]
    ) -> None:
        """Verify malformed search responses raise an explicit error.

        Args:
            requests_mock (Mocker): Fixture intercepting HTTP requests.
            response_body (dict[str, object] | list[object]): Invalid API response.

        Returns:
            None: An assertion verifies the response shape error.
        """
        requests_mock.post(
            "/dps/integration/data-products/v1/search-internally/finance:public/",
            json=response_body,
        )

        with pytest.raises(ValueError, match="containing a 'results' list"):
            self.mock_data_product.search_data_products_in_marketplace(
                "finance:public", DataProductSearchQuery(user_query="Sales data")
            )

    def test_permission_endpoints(self, requests_mock: Mocker) -> None:
        """Exercise permission listing, creation, updates, deletion and effective access.

        Args:
            requests_mock: Fixture intercepting the permission requests.

        Returns:
            None. Checks roles, job statuses, filters and the assignment payload.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/list_permissions
        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/get_user_permissions
        """
        requests_mock.register_uri(
            method="GET",
            url="/dps/integration/data-products/v1/data-products/permissions/",
            json=[
                {
                    "subject_type": "user",
                    "subject_id": "42",
                    "object_type": "data_product",
                    "object_id": "finance:last_quarter_sales",
                    "role": "product_viewer",
                }
            ],
            status_code=200,
        )
        requests_mock.register_uri(
            method="POST",
            url="/dps/integration/data-products/v1/data-products/permissions/",
            text="",
            status_code=201,
        )
        requests_mock.register_uri(
            method="PUT",
            url="/dps/integration/data-products/v1/data-products/permissions/",
            text="",
            status_code=200,
        )
        requests_mock.register_uri(
            method="DELETE",
            url="/dps/integration/data-products/v1/data-products/permissions/",
            text="",
            status_code=204,
        )
        requests_mock.register_uri(
            method="GET",
            url="/dps/integration/data-products/v1/data-products/check-permissions/",
            json=[
                {
                    "subject_type": "everyone",
                    "subject_id": "everyone",
                    "object_type": "app",
                    "object_id": "data_products",
                    "role": "app_viewer",
                }
            ],
            status_code=200,
        )

        permissions = self.mock_data_product.get_permissions(
            DataProductPermissionParams(
                subject_type="user",
                subject_id="42",
                object_type="data_product",
                object_id="finance:last_quarter_sales",
                role="product_viewer",
            )
        )
        created = self.mock_data_product.create_permission(build_permission())
        updated = self.mock_data_product.update_permission(build_permission())
        deleted = self.mock_data_product.delete_permission(build_permission())
        current_user_permissions = self.mock_data_product.get_user_permissions()

        assert permissions[0].role == "product_viewer"
        assert created.status == "successful"
        assert updated.status == "successful"
        assert deleted.status == "successful"
        assert current_user_permissions[0].role == "app_viewer"
        assert requests_mock.request_history[0].qs["role"] == ["product_viewer"]
        assert json.loads(requests_mock.request_history[1].text)["subject_id"] == "42"
