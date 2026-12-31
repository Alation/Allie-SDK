"""Tests for the Data Products API data models."""

from datetime import datetime, timedelta, timezone
from typing import Any, cast

import pytest

import allie_sdk as allie
from allie_sdk.core.custom_exceptions import InvalidPostBody
from allie_sdk.models.data_product_model import (
    DataMarketplace,
    DataMarketplaceDefinition,
    DataMarketplaceLanguage,
    DataMarketplaceSpec,
    DataProduct,
    DataProductCheck,
    DataProductCheckStandard,
    DataProductDescription,
    DataProductParams,
    DataProductPermission,
    DataProductPermissionParams,
    DataProductRecordSet,
    DataProductRecordSetField,
    DataProductRecordSetSample,
    DataProductSearchQuery,
    DataProductSearchResponse,
    DataProductSearchResultItem,
    DataProductSpec,
    DataProductSpecDefinition,
    DataProductStandard,
    DataProductStandardDisplayName,
    DataProductSyncConfigUpdate,
    DataProductVersionStatusUpdate,
    DataProductWithMarketplaceInfo,
    DataProductWorkflowActionRequest,
    DataProductWorkflowAgentSummary,
    DataProductWorkflowFeedSummary,
    DataProductWorkflowProductInfo,
    DataProductWorkflowRequest,
    DataProductWorkflowRequestParams,
    DataProductWorkflowUserInfo,
)

EMPTY_MARKETPLACE_COUNTS = {"total": 0, "listed": 0, "warning": 0, "suspended": 0, "public": 0, "unrestricted": 0, "restricted": 0}
AGENT_SUMMARY = {
    "id": "f753782e-3206-4b60-9ecf-8bd568f504eb",
    "name": "Sales assistant",
    "description": "Answers questions about sales.",
    "prompt": None,
    "tags": ["sales", "finance"],
    "owner_user_id": None,
    "owner_tenant_user_id": None,
    "created_at": "2026-12-01T11:00:00Z",
    "updated_at": "2026-12-02T12:30:00+01:00",
}
STANDARD_EVALUATION = {"check": "required", "explanation": "Missing owner.", "key": "owner", "passed": True, "type": "metadata", "status": "fail"}
AVAILABLE_DOMAIN_FILTER = {"type": "domain", "fieldId": None, "name": "Domain", "source": None, "options": None, "enabled": True, "position": None}
UI_PAGE_TEMPLATE: dict[str, Any] = {
    "id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
    "external_id": "product-details",
    "name": "Product details",
    "type": "data_product",
    "spec": "# Product layout\ntemplate:\n  type: data_product\n",
    "spec_json": {"template": {"type": "data_product"}},
    "ts_created": "2026-12-01T09:00:00.123Z",
    "ts_updated": "2026-12-01T12:00:00+01:00",
}
MARKETPLACE_CUSTOM_FIELD: dict[str, Any] = {
    "id": "4459bebd-7f92-443d-b216-289148606301",
    "name": "Region",
    "type": "picklist",
    "related_field_id": "007",
    "aggregation_rule": None,
}
WORKFLOW_TIMESTAMPS = {"ts_created": "2026-12-01T09:00:00Z", "ts_updated": "2026-12-01T10:00:00Z"}
WORKFLOW_STEP = {
    **WORKFLOW_TIMESTAMPS,
    "id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
    "workflow_id": "4459bebd-7f92-443d-b216-289148606301",
    "step_order": 2,
    "step_name": None,
    "description": None,
    "required_approvals_count": 2,
}
WORKFLOW_APPROVER = {
    **WORKFLOW_TIMESTAMPS,
    "id": "9ff7c88c-b0d8-4a9c-88cd-b9811d470009",
    "workflow_step_id": WORKFLOW_STEP["id"],
    "approver_type": "user",
    "approver_id": "42",
}


class TestDataProductModels:
    def test_data_product_source_serializes_supported_limits(self) -> None:
        """Preserve strings at their maximum lengths and integer IDs of zero.

        Returns:
            None. Checks that the complete request payload is preserved.
        """
        source_fields = {
            "source_name": "n" * 500,
            "source_provider": "p" * 100,
            "source_type": "t" * 100,
            "catalog_object_type": "c" * 100,
            "catalog_object_id": 0,
            "ds_id": 0,
        }
        source = allie.DataProductSourceCreate(**source_fields)

        assert source.generate_api_payload() == source_fields

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("source_name", "n" * 501),
            ("source_name", None),
            ("source_provider", "p" * 101),
            ("source_type", "t" * 101),
            ("catalog_object_type", "c" * 101),
            ("catalog_object_type", 1),
            ("catalog_object_id", True),
            ("ds_id", "7"),
        ],
    )
    def test_data_product_source_rejects_invalid_fields(self, field_name: str, value: object) -> None:
        """Reject unsupported types and strings that exceed the endpoint limits.

        Args:
            field_name: Source field to set to an invalid value.
            value: Invalid field value.

        Returns:
            None. Checks that the error identifies the invalid field.
        """
        source = allie.DataProductSourceCreate(source_name="SV_SALES_ANALYSIS", source_provider="snowflake", source_type="semantic_view")
        setattr(source, field_name, value)

        with pytest.raises(InvalidPostBody, match=field_name):
            source.generate_api_payload()

    def test_notification_create_serializes_defaults_and_explicit_values(self) -> None:
        """Apply the documented defaults and preserve explicit falsy values.

        Returns:
            None. Checks the required title, defaults, and optional field serialization.
        """
        title = "é" * 200
        assert allie.DataProductNotificationCreate(title=title).generate_api_payload() == {
            "title": title,
            "visibility": "all",
            "urgent": False,
            "status": "active",
        }
        assert allie.DataProductNotificationCreate(
            title="Maintenance", body="", visibility="consumer", urgent=True, send_email=False, status="draft"
        ).generate_api_payload() == {
            "title": "Maintenance",
            "body": "",
            "visibility": "consumer",
            "urgent": True,
            "send_email": False,
            "status": "draft",
        }

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("title", None),
            ("title", "a" * 201),
            ("body", 1),
            ("visibility", "public"),
            ("urgent", 1),
            ("send_email", "false"),
            ("status", "removed"),
        ],
    )
    def test_notification_create_rejects_invalid_fields(self, field: str, value: object) -> None:
        """Validate the type and constraints of each manual notification field.

        Args:
            field: Name of the request field being tested.
            value: Invalid field value.

        Returns:
            None. Checks that serialization raises InvalidPostBody.
        """
        notification = allie.DataProductNotificationCreate(title="Maintenance")
        setattr(notification, field, value)

        with pytest.raises(InvalidPostBody, match=field):
            notification.generate_api_payload()

    def test_notification_parameters_serialize_explicit_values(self) -> None:
        """Check omitted defaults and preserve explicit zero and false values.

        Returns:
            None. Checks the generated notification query parameters.
        """
        assert allie.DataProductNotificationParams().generate_params_dict() == {}
        params = allie.DataProductNotificationParams(visibility="all", entry_type="listing_resumed", status="all", read=False, limit=500, offset=0)
        assert params.generate_params_dict() == {
            "visibility": "all",
            "entry_type": "listing_resumed",
            "status": "all",
            "read": False,
            "limit": 500,
            "offset": 0,
        }

    @pytest.mark.parametrize(
        ("parameter", "value"),
        [
            ("visibility", "public"),
            ("entry_type", "unknown"),
            ("status", "published"),
            ("read", "false"),
            ("limit", 0),
            ("limit", 501),
            ("limit", True),
            ("offset", -1),
            ("offset", 1.5),
            ("offset", False),
        ],
    )
    def test_notification_parameters_reject_invalid_values(self, parameter: str, value: object) -> None:
        """Reject invalid notification filters and pagination bounds.

        Args:
            parameter: Name of the parameter being tested.
            value: Invalid value to assign.

        Returns:
            None. Checks that serialization raises ValueError.
        """
        params = allie.DataProductNotificationParams()
        setattr(params, parameter, value)

        with pytest.raises(ValueError, match=parameter):
            params.generate_params_dict()

    @pytest.mark.parametrize(("field", "value"), [("data", [None]), ("total", True), ("unread_count", -1)])
    def test_notifications_response_rejects_invalid_page_data(self, field: str, value: object) -> None:
        """Validate the notification list and counters in a response.

        Args:
            field: Name of the response field being tested.
            value: Invalid field value.

        Returns:
            None. Checks that mapping raises ValueError.
        """
        with pytest.raises(ValueError, match=field):
            allie.DataProductNotificationsResponse.from_api_response({"data": [], "total": 0, "unread_count": None, field: value})

    @pytest.mark.parametrize(
        ("setting", "value"),
        [("auto_email_enabled", 1), ("email_on_drift", "false"), ("email_on_version", None), ("email_on_status_change", 0)],
    )
    def test_notification_settings_reject_non_boolean_values(self, setting: str, value: object) -> None:
        """Require an actual boolean for every notification setting.

        Args:
            setting: Name of the setting to validate.
            value: Invalid response value for that setting.

        Returns:
            None. Checks that model validation identifies the invalid setting.
        """
        payload = {
            "auto_email_enabled": True,
            "email_on_drift": False,
            "email_on_version": True,
            "email_on_status_change": False,
            setting: value,
        }
        with pytest.raises(ValueError, match=setting):
            allie.DataProductNotificationSettings.from_api_response(payload)

    def test_notification_settings_update_serializes_explicit_settings(self) -> None:
        """Omit unset fields and include all supplied boolean settings.

        Returns:
            None. Checks empty, partial, and complete update payloads.
        """
        assert allie.DataProductNotificationSettingsUpdate().generate_api_payload() == {}
        assert allie.DataProductNotificationSettingsUpdate(email_on_drift=False, email_on_version=None).generate_api_payload() == {"email_on_drift": False}
        settings = {"auto_email_enabled": False, "email_on_drift": True, "email_on_version": False, "email_on_status_change": True}
        assert allie.DataProductNotificationSettingsUpdate(**settings).generate_api_payload() == settings

    @pytest.mark.parametrize(
        ("setting", "value"),
        [("auto_email_enabled", 1), ("email_on_drift", "false"), ("email_on_version", 0), ("email_on_status_change", [])],
    )
    def test_notification_settings_update_rejects_invalid_values(self, setting: str, value: object) -> None:
        """Require true booleans for settings included in the request.

        Args:
            setting: Field to set on the update model.
            value: Invalid value to assign to the field.

        Returns:
            None. Checks that the validation error identifies the field.
        """
        settings = allie.DataProductNotificationSettingsUpdate()
        setattr(settings, setting, value)

        with pytest.raises(InvalidPostBody, match=setting):
            settings.generate_api_payload()
    @pytest.mark.parametrize(
        "settings",
        [
            {},
            {"auto_sync_on_mde": False},
            {"auto_export_on_publish": True},
            {"auto_sync_on_mde": None, "auto_export_on_publish": False},
            {"auto_export_on_publish": None},
        ],
    )
    def test_sync_config_update_payload(self, settings: dict[str, Any]) -> None:
        """Serialize the supplied settings and preserve False and explicit null.

        Args:
            settings (dict[str, Any]): Values to pass to the sync update model.

        Returns:
            None: Assertions verify the payload and public model export.
        """
        assert allie.DataProductSyncConfigUpdate is DataProductSyncConfigUpdate
        assert DataProductSyncConfigUpdate(**settings).generate_api_payload() == settings

    @pytest.mark.parametrize(
        ("name", "value"),
        [("auto_sync_on_mde", 0), ("auto_export_on_publish", "false")],
    )
    def test_sync_config_update_rejects_invalid_setting(self, name: str, value: object) -> None:
        """Reject values that cannot be represented as a boolean or null.

        Args:
            name (str): Sync configuration field to validate.
            value (object): Invalid value to assign to the field.

        Returns:
            None: An assertion verifies that validation names the invalid field.
        """
        sync_config = DataProductSyncConfigUpdate()
        setattr(sync_config, name, value)
        with pytest.raises(InvalidPostBody, match=name):
            sync_config.generate_api_payload()
    def test_active_drafts_response_maps_version_details(self) -> None:
        """Map candidate versions, timestamps, and marketplace associations.

        Returns:
            None. Checks all candidate fields and nested models.
        """
        response = allie.DataProductActiveDraftsResponse.from_api_response(
            {
                "marketplace_id": "finance:public",
                "resolved_version_id": "2.0.0",
                "candidates": [
                    {
                        "version_id": "2.0.0",
                        "name": None,
                        "status": 1,
                        "ts_created": "2026-11-30T10:00:00Z",
                        "ts_updated": "2026-12-01T10:00:00+00:00",
                        "is_peer_minted": True,
                        "marketplace_associations": [
                            {
                                "marketplace": {"external_id": "finance:internal", "name": "Finance Internal"},
                                "state": {"status": "listed", "ts_created": None, "ts_updated": "2026-12-02T10:00:00Z"},
                            }
                        ],
                    }
                ],
            }
        )

        assert response.marketplace_id == "finance:public"
        assert response.resolved_version_id == "2.0.0"
        assert response.candidates == [
            allie.DataProductVersionSummary(
                version_id="2.0.0",
                name=None,
                status=1,
                ts_created=datetime(2026, 11, 30, 10, tzinfo=timezone.utc),
                ts_updated=datetime(2026, 12, 1, 10, tzinfo=timezone.utc),
                is_peer_minted=True,
                marketplace_associations=[
                    allie.DataProductMarketplaceAssociation(
                        marketplace=allie.DataProductMarketplaceAssociationMarketplace(external_id="finance:internal", name="Finance Internal"),
                        state=allie.DataProductMarketplaceAssociationState(
                            status="listed", ts_created=None, ts_updated=datetime(2026, 12, 2, 10, tzinfo=timezone.utc)
                        ),
                    )
                ],
            )
        ]

    @pytest.mark.parametrize(
        ("field_name", "invalid_value", "error_field"),
        [
            ("marketplace_id", None, "marketplace_id"),
            ("resolved_version_id", 2, "resolved_version_id"),
            ("candidates", None, "candidates"),
            ("candidates", [{}], "version_id"),
        ],
    )
    def test_active_drafts_response_rejects_invalid_fields(self, field_name: str, invalid_value: object, error_field: str) -> None:
        """Reject invalid resolution fields instead of returning incomplete data.

        Args:
            field_name: Response field to replace.
            invalid_value: Invalid value to use for the field.
            error_field: Field name expected in the validation error.

        Returns:
            None. Checks the validation error identifies the field.
        """
        response: dict[str, Any] = {"marketplace_id": "finance:public", "resolved_version_id": None, "candidates": []}
        response[field_name] = invalid_value

        with pytest.raises(ValueError, match=error_field):
            allie.DataProductActiveDraftsResponse.from_api_response(response)

    def test_related_feed_parameters_serialize_explicit_bounds(self) -> None:
        """Preserve boundary values and omit unset query parameters.

        Returns:
            None. Checks omission and valid limit and offset values.
        """
        assert allie.DataProductRelatedFeedsParams().generate_params_dict() == {}
        assert allie.DataProductRelatedFeedsParams(limit=1).generate_params_dict() == {"limit": 1}
        assert allie.DataProductRelatedFeedsParams(limit=200, offset=0).generate_params_dict() == {"limit": 200, "offset": 0}

    @pytest.mark.parametrize(("parameter", "value"), [("limit", 0), ("limit", 201), ("limit", True), ("offset", -1), ("offset", 1.5), ("offset", False)])
    def test_related_feed_parameters_reject_invalid_bounds(self, parameter: str, value: object) -> None:
        """Raise for page bounds outside the API contract.

        Args:
            parameter: Query parameter under test.
            value: Invalid value for that parameter.

        Returns:
            None. Checks the named validation error.
        """
        params = allie.DataProductRelatedFeedsParams()
        setattr(params, parameter, value)

        with pytest.raises(ValueError, match=parameter):
            params.generate_params_dict()

    def test_related_feed_maps_nested_models_and_timestamps(self) -> None:
        """Map feed summaries and keep the latest chart renderer payload intact.

        Returns:
            None. Checks the SDK types, nulls, timestamps, and raw rendering data.
        """
        timestamp = "2026-10-02T09:00:00Z"
        expected_time = datetime(2026, 10, 2, 9, tzinfo=timezone.utc)
        creator = {"id": 5, "name": "feed-owner", "display_name": "Feed Owner", "photo_url": None, "url": None}
        rendered_component = {
            "chart_spec": {"mark": "bar"},
            "html": "<div>Sales chart</div>",
            "error": None,
            "query_errors": list[object](),
            "insights": None,
            "metric_cards": None,
        }
        feed = allie.DataProductRelatedFeed.from_api_response(
            {
                "id": "feed-uuid",
                "external_feed_id": "sales-feed",
                "privacy_mode": "public",
                "auto_publish_enabled": False,
                "schedule_enabled": True,
                "agent_config_id": None,
                "schedule_cron": "0 9 * * 1",
                "timezone": "UTC",
                "status": "active",
                "created_by": 5,
                "created_by_info": creator,
                "schedule_owner": {"id": 5, "user": creator, "since": timestamp},
                "search_context": "Weekly sales by region.",
                "page_count": 1,
                "first_page_title": "Sales",
                "first_page_description": None,
                "component_counts": {"charts": 1, "metric_cards": 0, "insights": 0, "tables": 0},
                "pages": [{"id": "page-uuid", "position": 0, "title": "Sales", "latest_run_status": "approved", "chart_count": 1}],
                "latest_chart": {
                    "id": "run-uuid",
                    "status": "approved",
                    "triggered_at": timestamp,
                    "completed_at": None,
                    "approved_at": timestamp,
                    "latest_main_component": rendered_component,
                },
                "linked_objects": [
                    {
                        "object_type": "data_product",
                        "object_id": "sales",
                        "name": "Sales product",
                        "description": None,
                        "link_metadata": {"primary": True},
                        "type_specific_data": None,
                    }
                ],
                "subscriber_count": 0,
                "bookmark_count": 1,
                "is_bookmarked": True,
                "bookmarked_at": timestamp,
                "is_subscribed": False,
                "permissions": ["view"],
                "ts_created": timestamp,
                "ts_updated": "2026-10-02T10:00:00+01:00",
            }
        )

        assert feed.created_by_info == allie.DataProductWorkflowUserInfo(**creator)
        assert feed.schedule_owner == allie.DataProductFeedScheduleOwner(id=5, user=feed.created_by_info, since=expected_time)
        assert feed.component_counts == allie.DataProductFeedComponentCounts(charts=1)
        assert feed.pages == [allie.DataProductFeedPageSummary(id="page-uuid", position=0, title="Sales", latest_run_status="approved", chart_count=1)]
        assert feed.latest_chart == allie.DataProductFeedRunChart(
            id="run-uuid", status="approved", triggered_at=expected_time, approved_at=expected_time, latest_main_component=rendered_component
        )
        assert feed.linked_objects == [allie.DataProductFeedLinkedObject(object_type="data_product", object_id="sales", name="Sales product", link_metadata={"primary": True})]
        assert isinstance(feed.ts_updated, datetime)
        assert feed.bookmarked_at == feed.ts_created == feed.ts_updated == expected_time
        assert feed.ts_updated.isoformat() == "2026-10-02T10:00:00+01:00"
        assert feed.permissions == ["view"]

    def test_bookmark_parameters_serialize_explicit_values(self) -> None:
        """Send documented parameter names and preserve False and zero values.

        Returns:
            None. Checks omitted defaults and explicit parameters.
        """
        assert allie.BookmarkedDataProductParams().generate_params_dict() == {}
        assert allie.BookmarkedDataProductParams(
            marketplace_id="finance:public", limit=500, offset=0, show_pending_reviews=False
        ).generate_params_dict() == {
            "marketplace_id": "finance:public",
            "limit": 500,
            "offset": 0,
            "show_pending_reviews": False,
        }

    @pytest.mark.parametrize(
        ("parameter", "value"),
        [("limit", 0), ("limit", 501), ("limit", True), ("offset", -1), ("offset", 1.5), ("marketplace_id", 123), ("show_pending_reviews", "true")],
    )
    def test_bookmark_parameters_reject_invalid_values(self, parameter: str, value: int | float | str) -> None:
        """Reject bookmark parameters that fail the endpoint schema.

        Args:
            parameter: Query parameter to validate.
            value: Invalid value for that parameter.

        Returns:
            None. Checks that the validation error identifies the parameter.
        """
        params = allie.BookmarkedDataProductParams()
        setattr(params, parameter, value)

        with pytest.raises(ValueError, match=parameter):
            params.generate_params_dict()

    def test_bookmarked_data_product_maps_version_and_bookmark_details(self) -> None:
        """Map timestamps and nested models while preserving marketplace context.

        Returns:
            None. Checks typed values and the API's nullable fields.
        """
        version_uuid = "87738a62-e0c6-4968-85f8-ee51a69bb4ca"
        product_uuid = "4459bebd-7f92-443d-b216-289148606301"
        marketplace_context = {"badges_computing": False, "standards_evaluation": {"passed": True}}
        association = {
            "marketplace": {"external_id": "finance:public", "name": "Finance"},
            "state": {"status": "listed", "ts_created": "2026-12-01T09:00:00Z", "ts_updated": None},
        }
        product = allie.BookmarkedDataProduct.from_api_response(
            {
                "id": version_uuid,
                "data_product_id": product_uuid,
                "product_id": "finance:sales",
                "version_id": "2.0.0",
                "status": 1,
                "spec_json": {"product": {"productId": "finance:sales", "version": "2.0.0"}},
                "spec_yaml": None,
                "ts_created": "2026-11-30T08:00:00Z",
                "ts_updated": "2026-12-01T08:00:00Z",
                "marketplace_associations": [association],
                "versions_details": [{"version_id": "2.0.0", "status": 1, "is_peer_minted": True, "marketplace_associations": [association]}],
                "marketplace_context": marketplace_context,
                "bookmarked": True,
                "bookmarked_at": "2026-12-01T10:00:00.123Z",
                "bookmark_count": 8,
                "pending_review_count": None,
                "sources": [{"source_name": "Sales", "source_provider": "snowflake", "source_type": "table", "ds_id": 42}],
            }
        )

        assert isinstance(product, allie.DataProduct)
        assert (product.id, product.data_product_id, product.status) == (version_uuid, product_uuid, 1)
        assert isinstance(product.spec, allie.DataProductSpec)
        assert isinstance(product.spec.product, DataProductSpecDefinition)
        assert product.spec.product.productId == "finance:sales"
        assert product.spec_json == {"product": {"productId": "finance:sales", "version": "2.0.0"}}
        assert product.ts_created == datetime(2026, 11, 30, 8, tzinfo=timezone.utc)
        assert product.ts_updated == datetime(2026, 12, 1, 8, tzinfo=timezone.utc)
        assert product.bookmarked is True
        assert product.bookmarked_at == datetime(2026, 12, 1, 10, 0, 0, 123000, tzinfo=timezone.utc)
        assert (product.bookmark_count, product.pending_review_count) == (8, None)
        assert product.marketplace_context == marketplace_context
        product_association = product.marketplace_associations[0]
        assert isinstance(product_association.marketplace, allie.DataProductMarketplaceAssociationMarketplace)
        assert product_association.marketplace.external_id == "finance:public"
        assert isinstance(product_association.state, allie.DataProductMarketplaceAssociationState)
        assert product_association.state.ts_created == datetime(2026, 12, 1, 9, tzinfo=timezone.utc)
        assert product.versions_details[0].is_peer_minted is True
        assert product.versions_details[0].marketplace_associations == product.marketplace_associations
        assert product.sources == [allie.DataProductSourceInfo(source_name="Sales", source_provider="snowflake", source_type="table", ds_id=42)]

    def test_product_reviews_params_serialization(self) -> None:
        """Serialize explicit review parameters and leave API defaults unset.

        Returns:
            None. Assertions verify omitted defaults and explicit false and zero values.
        """
        assert allie.DataProductReviewsParams().generate_params_dict() == {}
        assert allie.DataProductReviewsParams(limit=200, offset=0, items_limit=1, include_contract_alerts=False).generate_params_dict() == {
            "limit": 200,
            "offset": 0,
            "items_limit": 1,
            "include_contract_alerts": False,
        }

    @pytest.mark.parametrize(
        "parameter, value",
        [("limit", 0), ("limit", 201), ("limit", True), ("offset", -1), ("offset", 1.5), ("items_limit", 0), ("items_limit", 201), ("include_contract_alerts", 0)],
    )
    def test_product_reviews_params_reject_invalid_values(self, parameter: str, value: int | float | bool) -> None:
        """Reject review parameters that fall outside the endpoint schema.

        Args:
            parameter: Name of the field under validation.
            value: Invalid value for that field.

        Returns:
            None. An assertion verifies the validation error identifies the field.
        """
        params = allie.DataProductReviewsParams()
        setattr(params, parameter, value)

        with pytest.raises(ValueError, match=parameter):
            params.generate_params_dict()

    def test_product_reviews_response_maps_review_types(self) -> None:
        """Map each documented peer type and a contract alert to distinct models.

        Returns:
            None. Assertions verify the nested fields, counts, and parsed dates.
        """
        peer_types = ("drift_heal", "chat_feedback", "suggested_improvement", "enrichment")
        version_id = "87738a62-e0c6-4968-85f8-ee51a69bb4ca"
        peer_fields = {
            "created_at": "2026-11-30T10:00:00Z",
            "target_id": "4459bebd-7f92-443d-b216-289148606301",
            "external_product_id": "finance:sales",
            "product_name": None,
            "version_id": version_id,
            "external_version_id": "2.0.0",
        }
        contract_fields = {
            "type": "contract_alerts",
            "created_at": "2026-11-30T09:00:00.123+01:00",
            "version_id": version_id,
            "external_version_id": "2.0.0",
            "count": 7,
        }
        response = allie.DataProductReviewsResponse.from_api_response({
            "data": [{
                "external_product_id": "finance:sales",
                "name": None,
                "count": 5,
                "total_count": 6,
                "items": [{"type": review_type, **peer_fields} for review_type in peer_types] + [contract_fields],
            }],
            "total": 1,
            "total_pending_count": 6,
            "next": None,
            "previous": None,
        })

        product = response.data[0]
        assert isinstance(product, allie.DataProductReviews)
        assert (product.external_product_id, product.name, product.count, product.total_count) == ("finance:sales", None, 5, 6)
        assert [review.type for review in product.items] == [*peer_types, "contract_alerts"]
        for review in product.items[:-1]:
            assert isinstance(review, allie.DataProductPeerReviewItem)
            assert review.target_id == peer_fields["target_id"]
            assert review.external_product_id == peer_fields["external_product_id"]
            assert review.product_name is None
            assert review.version_id == version_id
            assert review.external_version_id == "2.0.0"
            assert review.created_at == datetime(2026, 11, 30, 10, tzinfo=timezone.utc)
        contract_review = product.items[-1]
        assert isinstance(contract_review, allie.DataProductContractReviewItem)
        assert (contract_review.count, contract_review.version_id, contract_review.external_version_id) == (7, version_id, "2.0.0")
        assert contract_review.created_at == datetime(2026, 11, 30, 8, 0, 0, 123000, tzinfo=timezone.utc)

    def test_product_reviews_rejects_unknown_review_type(self) -> None:
        """Raise when the review item discriminator cannot be mapped.

        Returns:
            None. An assertion verifies the discriminator is reported in the error.
        """
        with pytest.raises(ValueError, match="Unsupported product review item type"):
            allie.DataProductReviews.from_api_response({
                "external_product_id": "finance:sales",
                "name": None,
                "count": 1,
                "total_count": 1,
                "items": [{"type": "unknown"}],
            })

    @pytest.mark.parametrize("comment", [None, "", "Reviewed — ready to publish"])
    def test_workflow_action_request_payload(self, comment: str | None) -> None:
        """Serialize optional comments without dropping empty strings.

        Args:
            comment (str | None): Supported approval comment value.

        Returns:
            None: Assertions verify the payload and public SDK export.
        """
        action_request = DataProductWorkflowActionRequest(comment=comment)
        assert action_request.generate_api_payload() == ({"comment": comment} if comment is not None else {})
        assert allie.DataProductWorkflowActionRequest is DataProductWorkflowActionRequest

    @pytest.mark.parametrize("comment", [42, True, [], {}])
    def test_workflow_action_request_rejects_invalid_comment(self, comment: object) -> None:
        """Reject comments that do not match the nullable string API schema.

        Args:
            comment (object): Unsupported approval comment value.

        Returns:
            None: An assertion verifies invalid comments raise InvalidPostBody.
        """
        with pytest.raises(InvalidPostBody, match="comment"):
            DataProductWorkflowActionRequest(comment=cast(str, comment)).generate_api_payload()

    def test_workflow_request_maps_response(self) -> None:
        """Map workflow details while retaining IDs, payloads, and evaluations.

        Returns:
            None: Assertions verify typed nested details and lossless values.
        """
        response = {
            "id": "4459bebd-7f92-443d-b216-289148606301",
            "workflow_id": "b0838f50-a82f-462b-93a1-68eb0f09357e",
            "data_product_id": "f8133b70-aa93-41f4-aa57-fd2445e44a6f",
            "data_product_version_id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
            "product": {
                "external_product_id": "finance:sales",
                "data_product_version": "2.0.0",
                "name": "Sales",
                "contact_name": "Finance",
                "contact_email": "finance@example.com",
                "chat_enabled": False,
            },
            "marketplace_id": "798a4f76-f69b-4d5d-b1dd-d0f2bf930259",
            "external_marketplace_id": "finance:public",
            "target_kind": "data_product_version",
            "target_id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
            "agent": None,
            "feed": None,
            "action_type": "list",
            "action_payload": '{"version": "2.0.0"}',
            "status": "pending_approval",
            "current_step_order": 0,
            "required_approval_count": 2,
            "current_approval_count": 0,
            "comments": "Ready for review",
            "initiated_by": 42,
            "initiator_info": {"id": 42, "name": "reviewer", "display_name": "Reviewer", "photo_url": None, "url": "/user/42/"},
            "initiated_at": "2026-11-30T10:00:00Z",
            "completed_at": None,
            "standards_evaluation": [{"passed": True, "custom": {"score": 98.5}}],
            "ts_created": "2026-11-30T10:00:00.123456+00:00",
            "ts_updated": "2026-11-30T12:00:00+02:00",
            "future_field": "ignored",
        }

        workflow = DataProductWorkflowRequest.from_api_response(response)

        assert isinstance(workflow.product, DataProductWorkflowProductInfo)
        assert workflow.product.external_product_id == "finance:sales"
        assert workflow.product.data_product_version == "2.0.0"
        assert workflow.product.contact_email == "finance@example.com"
        assert workflow.product.chat_enabled is False
        assert isinstance(workflow.initiator_info, DataProductWorkflowUserInfo)
        assert workflow.initiator_info.id == 42
        assert workflow.initiator_info.display_name == "Reviewer"
        assert workflow.initiated_at == datetime(2026, 11, 30, 10, tzinfo=timezone.utc)
        assert isinstance(workflow.ts_created, datetime)
        assert workflow.ts_created.microsecond == 123456
        assert isinstance(workflow.ts_updated, datetime)
        assert workflow.ts_updated.utcoffset() == timedelta(hours=2)
        assert workflow.completed_at is None
        for name in (
            "id",
            "workflow_id",
            "data_product_id",
            "data_product_version_id",
            "marketplace_id",
            "external_marketplace_id",
            "target_kind",
            "target_id",
            "agent",
            "feed",
            "action_type",
            "action_payload",
            "status",
            "current_step_order",
            "required_approval_count",
            "current_approval_count",
            "comments",
            "initiated_by",
            "standards_evaluation",
        ):
            assert getattr(workflow, name) == response[name]

    def test_workflow_request_maps_agent_and_feed(self) -> None:
        """Map non-product workflow targets and their nullable user details.

        Returns:
            None: Assertions verify agent/feed models and timestamp conversion.
        """
        agent_request = DataProductWorkflowRequest.from_api_response(
            {
                "target_kind": "agent",
                "data_product_id": None,
                "product": {"external_product_id": None},
                "agent": {"id": "agent-id", "tags": ["finance"], "created_at": "2026-11-30T10:00:00Z", "owner_user_id": None},
            }
        )
        feed_request = DataProductWorkflowRequest.from_api_response(
            {
                "target_kind": "feed",
                "product": None,
                "feed": {"external_feed_id": "sales-feed", "page_count": 2, "created_by_info": {"id": None}, "ts_updated": "2026-11-30T10:00:00Z"},
            }
        )

        assert isinstance(agent_request.agent, DataProductWorkflowAgentSummary)
        assert agent_request.agent.tags == ["finance"]
        assert agent_request.agent.created_at == datetime(2026, 11, 30, 10, tzinfo=timezone.utc)
        assert agent_request.agent.owner_user_id is None
        assert agent_request.data_product_id is None
        assert isinstance(agent_request.product, DataProductWorkflowProductInfo)
        assert agent_request.product.external_product_id is None
        assert isinstance(feed_request.feed, DataProductWorkflowFeedSummary)
        assert feed_request.feed.page_count == 2
        assert feed_request.feed.external_feed_id == "sales-feed"
        assert isinstance(feed_request.feed.created_by_info, DataProductWorkflowUserInfo)
        assert feed_request.feed.created_by_info.id is None
        assert feed_request.feed.ts_updated == datetime(2026, 11, 30, 10, tzinfo=timezone.utc)
        assert feed_request.product is None
        assert feed_request.agent is None

    def test_workflow_request_preserves_typed_values_and_nulls(self) -> None:
        """Accept typed nested objects and keep independent mutable defaults.

        Returns:
            None: Assertions verify objects are preserved and exports are public.
        """
        product = DataProductWorkflowProductInfo(name="Sales")
        initiator = DataProductWorkflowUserInfo(id=42)
        agent = DataProductWorkflowAgentSummary()
        feed = DataProductWorkflowFeedSummary(created_by_info=initiator)
        timestamp = datetime(2026, 11, 30, tzinfo=timezone.utc)
        workflow = DataProductWorkflowRequest(product=product, initiator_info=initiator, agent=agent, feed=feed, completed_at=timestamp)

        assert workflow.product is product
        assert workflow.initiator_info is initiator
        assert workflow.agent is agent
        assert workflow.feed is feed
        assert workflow.feed.created_by_info is initiator
        assert workflow.completed_at is timestamp
        assert workflow.standards_evaluation is None
        agent.tags.append("sales")
        assert DataProductWorkflowAgentSummary().tags == []
        for model in (
            DataProductWorkflowRequest,
            DataProductWorkflowRequestParams,
            DataProductWorkflowProductInfo,
            DataProductWorkflowUserInfo,
            DataProductWorkflowAgentSummary,
            DataProductWorkflowFeedSummary,
        ):
            assert getattr(allie, model.__name__) is model

    def test_workflow_request_rejects_invalid_timestamp(self) -> None:
        """Reject invalid timestamps instead of silently losing API values.

        Returns:
            None: An assertion verifies timestamp parsing raises ValueError.
        """
        with pytest.raises(ValueError):
            DataProductWorkflowRequest.from_api_response({"initiated_at": "invalid"})

    @pytest.mark.parametrize("status", ["pending_approval", "approved", "rejected", "cancelled"])
    def test_workflow_request_params(self, status: str) -> None:
        """Serialize every filter with the documented offset key.

        Args:
            status (str): Supported status to include in the query.

        Returns:
            None: Assertions verify defaults, filters, False, and zero values.
        """
        values = {
            "data_product_id": "finance:sales",
            "marketplace_id": "finance:public",
            "target_id": "87738a62-e0c6-4968-85f8-ee51a69bb4ca",
            "status": status,
            "created_by_me": False,
            "limit": 100,
            "offset": 0,
        }
        assert DataProductWorkflowRequestParams(**values).generate_params_dict() == values
        assert DataProductWorkflowRequestParams().generate_params_dict() == {}

    @pytest.mark.parametrize(
        "values",
        [
            {"status": "unknown"},
            {"limit": 0},
            {"limit": 101},
            {"limit": True},
            {"limit": 1.5},
            {"limit": "50"},
            {"offset": -1},
            {"offset": False},
            {"offset": 1.5},
            {"offset": "0"},
        ],
    )
    def test_workflow_request_params_reject_invalid_values(self, values: dict[str, Any]) -> None:
        """Validate status and pagination bounds before sending a request.

        Args:
            values (dict[str, Any]): Invalid filter values to validate.

        Returns:
            None: An assertion verifies invalid parameters raise ValueError.
        """
        with pytest.raises(ValueError, match="Workflow"):
            DataProductWorkflowRequestParams(**values).generate_params_dict()

    def test_data_product_spec_generates_payload(self) -> None:
        """Serialize a product specification and load it back into typed models.

        Returns:
            None. Checks the record set, sample data and metric definition.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_data_product
        """
        spec = DataProductSpec(
            product=DataProductSpecDefinition(
                productId="finance:arr_sales_churn",
                version="1.0.0",
                contactEmail="data-products@example.com",
                contactName="Jane Doe",
                en=DataProductDescription(
                    name="ARR, Sales, and Churn",
                    shortDescription="Financial KPIs",
                ),
                recordSets={
                    "arr_metrics": DataProductRecordSet(
                        name="ARR Metrics",
                        schema=[
                            DataProductRecordSetField(
                                name="month",
                                type="date",
                                description="The month the metric applies to.",
                            )
                        ],
                        sample=DataProductRecordSetSample(
                            type="mock",
                            data="month\n2024-01-01",
                        ),
                    )
                },
                metadata=allie.DataProductMetadata(
                    metrics={
                        "numberOfCustomers": allie.DataProductMetric(
                            displayName="Number of Customers",
                            description="Tracked customers",
                            expression="COUNT(DISTINCT customer_id)",
                            columns=["customer_id"],
                        )
                    }
                ),
            )
        )

        payload = spec.generate_api_payload()

        assert payload == {
            "product": {
                "productId": "finance:arr_sales_churn",
                "version": "1.0.0",
                "contactEmail": "data-products@example.com",
                "contactName": "Jane Doe",
                "en": {
                    "name": "ARR, Sales, and Churn",
                    "shortDescription": "Financial KPIs",
                },
                "recordSets": {
                    "arr_metrics": {
                        "name": "ARR Metrics",
                        "schema": [
                            {
                                "name": "month",
                                "type": "date",
                                "description": "The month the metric applies to.",
                            }
                        ],
                        "sample": {
                            "type": "mock",
                            "data": "month\n2024-01-01",
                        },
                    }
                },
                "metadata": {
                    "metrics": {
                        "numberOfCustomers": {
                            "displayName": "Number of Customers",
                            "description": "Tracked customers",
                            "expression": "COUNT(DISTINCT customer_id)",
                            "columns": ["customer_id"],
                        }
                    }
                },
            }
        }

        assert DataProductSpec.from_api_response(payload) == spec

    def test_data_marketplace_spec_generates_payload(self) -> None:
        """Serialize a marketplace specification with badges and minimum standards.

        Returns:
            None. Checks the complete marketplace payload.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-marketplaces/create_data_marketplace
        """
        spec = DataMarketplaceSpec(
            marketplace=DataMarketplaceDefinition(
                marketplaceId="finance:public",
                contactName="Allie",
                contactEmail="allie@example.com",
                en=DataMarketplaceLanguage(
                    name="Finance Marketplace",
                    description="Products for the finance team.",
                ),
                badges=[
                    DataProductStandard(
                        type="static",
                        check="Has contact email",
                        key="product.contactEmail",
                        displayName=DataProductStandardDisplayName(en="Contact email"),
                    )
                ],
                minimumStandard=[
                    DataProductStandard(
                        type="static",
                        check="Has description",
                        key="product.en.description",
                        displayName=DataProductStandardDisplayName(en="Description"),
                        onFail="fail",
                    )
                ],
            )
        )

        payload = spec.generate_api_payload()

        assert payload == {
            "marketplace": {
                "marketplaceId": "finance:public",
                "contactName": "Allie",
                "contactEmail": "allie@example.com",
                "en": {
                    "name": "Finance Marketplace",
                    "description": "Products for the finance team.",
                },
                "badges": [
                    {
                        "type": "static",
                        "check": "Has contact email",
                        "key": "product.contactEmail",
                        "displayName": {"en": "Contact email"},
                    }
                ],
                "minimumStandard": [
                    {
                        "type": "static",
                        "check": "Has description",
                        "key": "product.en.description",
                        "displayName": {"en": "Description"},
                        "onFail": "fail",
                    }
                ],
            }
        }

    def test_data_product_response_maps_nested_models(self) -> None:
        """Verify a product response maps nested models and preserves raw JSON.

        Args:
            self: Data product model test instance.

        Returns:
            None. Checks the SDK product against the expected nested models.
        """
        api_response = {
            "product_id": "finance:last_quarter_sales",
            "version_id": "1.0.0",
            "status": "draft",
            "spec_json": {
                "product": {
                    "productId": "finance:last_quarter_sales",
                    "version": "1.0.0",
                    "contactEmail": "ann@example.com",
                    "contactName": "Ann",
                    "en": {
                        "name": "Last Quarter Sales",
                        "description": "Data about last quarter sales",
                    },
                }
            },
            "ts_created": "2025-01-24T16:01:28.000000Z",
            "ts_updated": "2025-01-24T16:07:23.000000Z",
            "versions_details": [
                {
                    "version_id": "1.0.0",
                    "name": "Last Quarter Sales",
                    "status": "draft",
                    "ts_created": "2025-01-24T16:01:28.000000Z",
                    "ts_updated": "2025-01-24T16:07:23.000000Z",
                }
            ],
            "marketplace_associations": [
                {
                    "marketplace": {
                        "external_id": "finance:public",
                        "name": "Finance Marketplace",
                    },
                    "state": {
                        "status": "listed",
                        "ts_created": "2025-01-25T10:00:00.000000Z",
                        "ts_updated": "2025-01-25T10:00:00.000000Z",
                    },
                }
            ],
        }

        result = DataProduct.from_api_response(api_response)

        assert result == DataProduct(
            product_id="finance:last_quarter_sales",
            version_id="1.0.0",
            status="draft",
            spec_json=api_response["spec_json"],
            spec=DataProductSpec(
                product=DataProductSpecDefinition(
                    productId="finance:last_quarter_sales",
                    version="1.0.0",
                    contactEmail="ann@example.com",
                    contactName="Ann",
                    en=DataProductDescription(
                        name="Last Quarter Sales",
                        description="Data about last quarter sales",
                    ),
                )
            ),
            ts_created=datetime(2025, 1, 24, 16, 1, 28),
            ts_updated=datetime(2025, 1, 24, 16, 7, 23),
            versions_details=[
                allie.DataProductVersionSummary(
                    version_id="1.0.0",
                    name="Last Quarter Sales",
                    status="draft",
                    ts_created=datetime(2025, 1, 24, 16, 1, 28),
                    ts_updated=datetime(2025, 1, 24, 16, 7, 23),
                )
            ],
            marketplace_associations=[
                allie.DataProductMarketplaceAssociation(
                    marketplace=allie.DataProductMarketplaceAssociationMarketplace(
                        external_id="finance:public",
                        name="Finance Marketplace",
                    ),
                    state=allie.DataProductMarketplaceAssociationState(
                        status="listed",
                        ts_created=datetime(2025, 1, 25, 10, 0, 0),
                        ts_updated=datetime(2025, 1, 25, 10, 0, 0),
                    ),
                )
            ],
        )

    @pytest.mark.parametrize(
        ("specification_yaml", "error_message"),
        [("product: [", "invalid YAML"), ("- product", "specification must be a mapping")],
    )
    def test_data_product_rejects_invalid_yaml_specification(self, specification_yaml: str, error_message: str) -> None:
        """Verify malformed YAML specifications raise a mapping error.

        Args:
            specification_yaml: YAML field returned by Alation.
            error_message: Expected text in the error.

        Returns:
            None. Checks the exception raised during model construction.
        """
        with pytest.raises(ValueError, match=error_message):
            DataProduct.from_api_response({"product_id": "sales", "spec_yaml": specification_yaml})

    def test_search_response_maps_nested_models(self) -> None:
        """Verify search wrappers preserve suggestions and parse nested product fields.

        Args:
            self (TestDataProductModels): Model test instance.

        Returns:
            None: Assertions verify the search ID, suggestion, and nested models.
        """
        response = DataProductSearchResponse.from_api_response(
            {
                "search_id": "13f1a755-f671-4bb4-abaa-4fb88b499c73",
                "results": [
                    {
                        "product": {
                            "product_id": "last-quarter-sales",
                            "version_id": "2.0.0",
                            "status": 1,
                            "spec_json": {"product": {"en": {"name": "Last Quarter Sales"}}},
                            "spec_yaml": "product:\n  productId: last-quarter-sales\n",
                            "ts_created": "2026-10-29T13:59:33.468410Z",
                            "versions_details": None,
                            "marketplace_context": {
                                "badges": [{"key": "product.contactEmail", "check": "Has contact email"}]
                            },
                        },
                        "suggestion": "Use this product for quarterly performance reviews.",
                    }
                ],
            }
        )

        assert response.search_id == "13f1a755-f671-4bb4-abaa-4fb88b499c73"
        assert len(response.results) == 1
        match = response.results[0]
        assert isinstance(match, DataProductSearchResultItem)
        assert match.suggestion == "Use this product for quarterly performance reviews."
        assert isinstance(match.product, DataProductWithMarketplaceInfo)
        assert match.product.product_id == "last-quarter-sales"
        assert match.product.version_id == "2.0.0"
        assert match.product.status == 1
        assert isinstance(match.product.spec, DataProductSpec)
        assert isinstance(match.product.spec.product, DataProductSpecDefinition)
        assert isinstance(match.product.spec.product.en, DataProductDescription)
        assert match.product.spec.product.en.name == "Last Quarter Sales"
        assert match.product.spec_json == {"product": {"en": {"name": "Last Quarter Sales"}}}
        assert match.product.spec_yaml == "product:\n  productId: last-quarter-sales\n"
        assert match.product.ts_created == datetime(2026, 10, 29, 13, 59, 33, 468410)
        assert match.product.versions_details == []
        assert isinstance(match.product.marketplace_context, allie.DataProductMarketplaceContext)
        assert match.product.marketplace_context.badges[0].check == "Has contact email"

    def test_search_response_preserves_model_instances(self) -> None:
        """Verify search models accept products and results that are already typed.

        Args:
            self (TestDataProductModels): Model test instance.

        Returns:
            None: Assertions verify that the supplied model instances are retained.
        """
        product = DataProductWithMarketplaceInfo(product_id="last-quarter-sales")
        match = DataProductSearchResultItem(product=product, suggestion="")

        response = DataProductSearchResponse(results=[match])

        assert response.results[0] is match
        assert match.product is product
        assert match.suggestion == ""
        assert response.search_id is None

    @pytest.mark.parametrize(
        "fields",
        [{}, {"comment": ""}, {"comment": "  Keep spacing  "}, {"workflow_id": "4459bebd-7f92-443d-b216-289148606301"}],
    )
    def test_listing_action_body(self, fields: dict[str, str]) -> None:
        """Omit unset approval options while keeping supplied strings intact.

        Args:
            fields: Optional listing fields to serialize.

        Returns:
            None. Checks the JSON payload.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        assert allie.ListingActionBody(**fields).generate_api_payload() == fields

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [("comment", False), ("workflow_id", 123), ("workflow_id", ""), ("workflow_id", "6ba7b810-9dad-11d1-80b4-00c04fd430c8")],
    )
    def test_listing_action_invalid_fields(self, field_name: str, value: object) -> None:
        """Reject non-string comments and workflow IDs that are not UUIDv4.

        Args:
            field_name: Invalid approval option.
            value: Value supplied for that option.

        Returns:
            None. Verifies that the validation error names the invalid option.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        action = allie.ListingActionBody(**{field_name: cast(str, value)})
        with pytest.raises(InvalidPostBody, match=field_name):
            action.generate_api_payload()

    def test_message_response(self) -> None:
        """Preserve the confirmation message and reject non-string values.

        Args:
            self: Data Products model test instance.

        Returns:
            None. Checks the public response model and its validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        message = "Agent listing removed."
        assert allie.MessageResponse.from_api_response({"message": message}).message == message
        with pytest.raises(ValueError, match="message"):
            allie.MessageResponse(message=cast(str, False))

    def test_agent_listing_response_uuid_versions(self) -> None:
        """Check that both listing results require UUIDv4 identifiers.

        Returns:
            None. Checks the field named in each validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        version_one_uuid = "6ba7b810-9dad-11d1-80b4-00c04fd430c8"
        with pytest.raises(ValueError, match="agent_ref"):
            allie.AgentListingApplyResponse(message="Listed.", agent_ref=version_one_uuid, status="listed")
        with pytest.raises(ValueError, match="workflow_request_id"):
            allie.AgentListingWorkflowResponse(message="Pending.", workflow_request_id=version_one_uuid)

    @pytest.mark.parametrize(
        "options",
        [
            {},
            {"order_by": "ts_created", "listing_status": "listed", "limit": 1, "offset": 0},
            {"order_by": "-ts_created", "listing_status": "warning", "limit": 1000},
            {"order_by": "ts_updated", "listing_status": "suspended", "offset": 20},
            {"order_by": "-ts_updated", "listing_status": "all"},
            {"order_by": "status"},
            {"order_by": "-status"},
        ],
    )
    def test_agent_listing_params(self, options: dict[str, Any]) -> None:
        """Serialize the supported agent filters and preserve explicit zero offsets.

        Args:
            options: Query fields provided by the caller.

        Returns:
            None. Checks that only supplied fields are sent.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        assert allie.AgentListingParams(**options).generate_params_dict() == options

    @pytest.mark.parametrize(
        "options",
        [
            {"order_by": "name"},
            {"order_by": "--status"},
            {"order_by": ""},
            {"listing_status": "overridden"},
            {"listing_status": "LISTED"},
            {"listing_status": False},
            {"limit": 0},
            {"limit": 1001},
            {"limit": True},
            {"limit": 1.5},
            {"offset": -1},
            {"offset": False},
            {"offset": "0"},
        ],
    )
    def test_agent_listing_params_invalid(self, options: dict[str, Any]) -> None:
        """Reject invalid sort keys, statuses and page bounds.

        Args:
            options: A query containing one invalid field.

        Returns:
            None. Checks that validation identifies the offending parameter.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        with pytest.raises(ValueError, match=next(iter(options))):
            allie.AgentListingParams(**options).generate_params_dict()

    @pytest.mark.parametrize("status", ["overridden", "unknown", "LISTED", "", None, False])
    def test_agent_listing_status_update_invalid_status(self, status: object) -> None:
        """Reject values outside the three writable agent listing statuses.

        Args:
            status: Invalid status supplied at runtime.

        Returns:
            None. Checks the local request validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        update = allie.AgentListingStatusUpdate(status=cast(allie.WritableAgentListingStatus, status))
        with pytest.raises(InvalidPostBody, match="status"):
            update.generate_api_payload()

    def test_agent_listing_detail(self) -> None:
        """Parse agent metadata and preserve raw outcomes alongside policy decisions.

        Returns:
            None. Checks typed nested fields, timezone offsets and empty evaluations.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        response = {
            "target_kind": "agent",
            "target_id": AGENT_SUMMARY["id"],
            "agent_ref": AGENT_SUMMARY["id"],
            "external_marketplace_id": "finance:public",
            "status": "warning",
            "ts_created": "2026-12-02T12:00:00Z",
            "ts_updated": "2026-12-03T14:30:00+01:00",
            "name": AGENT_SUMMARY["name"],
            "agent": AGENT_SUMMARY,
            "standards_evaluation": [STANDARD_EVALUATION, {**STANDARD_EVALUATION, "key": "tags", "passed": False, "status": "error"}],
            "standards_checked_at": "2026-12-03T14:29:55+01:00",
        }
        listing = allie.AgentListingDetail.from_api_response(response)

        assert isinstance(listing.agent, allie.AgentSummary)
        assert listing.agent.id == listing.agent_ref
        assert listing.agent.name == listing.name
        assert listing.agent.tags == ["sales", "finance"]
        assert listing.agent.prompt is None
        assert listing.agent.owner_user_id is None
        assert listing.agent.created_at == datetime(2026, 12, 1, 11, tzinfo=timezone.utc)
        assert listing.agent.updated_at == datetime(2026, 12, 2, 12, 30, tzinfo=timezone(timedelta(hours=1)))
        assert listing.standards_checked_at == datetime(2026, 12, 3, 14, 29, 55, tzinfo=timezone(timedelta(hours=1)))
        assert listing.standards_evaluation is not None
        warning, unchecked = listing.standards_evaluation
        assert isinstance(warning, allie.StandardEvaluationResult)
        assert warning.key == "owner" and warning.status == "fail" and warning.passed is True
        assert unchecked.key == "tags" and unchecked.status == "error" and unchecked.passed is False
        assert allie.AgentListingDetail.from_api_response({**response, "standards_evaluation": []}).standards_evaluation == []

    @pytest.mark.parametrize("changes", [{"id": "invalid"}, {"owner_user_id": "invalid"}, {"owner_tenant_user_id": True}, {"tags": [42]}, {"created_at": None}])
    def test_agent_summary_invalid_fields(self, changes: dict[str, object]) -> None:
        """Reject malformed agent metadata in an updated listing.

        Args:
            changes: Invalid fields to substitute into a valid summary.

        Returns:
            None. Checks that invalid fields raise a validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        with pytest.raises(ValueError):
            allie.AgentSummary.from_api_response({**AGENT_SUMMARY, **changes})

    @pytest.mark.parametrize("changes", [{"passed": 1}, {"key": None}, {"status": "unknown"}])
    def test_standard_evaluation_invalid_fields(self, changes: dict[str, object]) -> None:
        """Reject invalid standards metadata and outcomes.

        Args:
            changes: Invalid fields to substitute into a valid evaluation.

        Returns:
            None. Checks that invalid fields raise a validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        with pytest.raises(ValueError):
            allie.StandardEvaluationResult.from_api_response({**STANDARD_EVALUATION, **changes})

    @pytest.mark.parametrize(("mode", "enabled"), [("all", True), ("none", False)])
    def test_available_marketplace_filters_uniform_mode(self, mode: str, enabled: bool) -> None:
        """Parse filters without positions when all or none are enabled.

        Args:
            mode: Effective mode for the marketplace.
            enabled: Expected enabled state of every filter.

        Returns:
            None. Checks that unknown response keys are ignored and an empty list stays empty.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        entry = {**AVAILABLE_DOMAIN_FILTER, "enabled": enabled, "future_field": 1}
        available = allie.AvailableMarketplaceFilters.from_api_response({"mode": mode, "filters": [entry], "future_setting": True})

        assert available.mode == mode
        assert available.filters == [allie.AvailableMarketplaceFilter(type="domain", fieldId=None, name="Domain", source=None, options=None, enabled=enabled, position=None)]
        assert allie.AvailableMarketplaceFilters.from_api_response({"mode": mode, "filters": []}).filters == []

    @pytest.mark.parametrize("missing_key", ["fieldId", "source", "options", "position"])
    def test_available_marketplace_filter_requires_nullable_keys(self, missing_key: str) -> None:
        """Distinguish missing filter properties from explicit nulls.

        Args:
            missing_key: Required nullable key omitted from a domain filter.

        Returns:
            None. Checks that the exception identifies the missing field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        entry = dict(AVAILABLE_DOMAIN_FILTER)
        del entry[missing_key]
        with pytest.raises(TypeError, match=missing_key):
            allie.AvailableMarketplaceFilter.from_api_response(entry)

    @pytest.mark.parametrize(
        ("changes", "invalid_field"),
        [
            ({"type": "other"}, "type"),
            ({"name": None}, "name"),
            ({"fieldId": "x-region"}, "fieldId"),
            ({"source": "catalog"}, "source"),
            ({"type": "customField", "fieldId": 42, "source": "catalog"}, "fieldId"),
            ({"type": "customField", "fieldId": "x-region", "source": "unknown"}, "source"),
            ({"options": []}, "options"),
            ({"type": "badge", "options": "Gold"}, "options"),
            ({"type": "owner", "options": [{"name": "Sales"}]}, "options"),
            ({"enabled": 1}, "enabled"),
            ({"position": True}, "position"),
            ({"position": -1}, "position"),
        ],
    )
    def test_available_marketplace_filter_invalid_fields(self, changes: dict[str, object], invalid_field: str) -> None:
        """Reject incorrectly typed or inconsistent filter metadata.

        Args:
            changes: Properties to replace in a valid domain filter.
            invalid_field: Property expected in the validation error.

        Returns:
            None. Checks that validation identifies the invalid field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        with pytest.raises(ValueError, match=invalid_field):
            allie.AvailableMarketplaceFilter.from_api_response({**AVAILABLE_DOMAIN_FILTER, **changes})

    @pytest.mark.parametrize(
        ("mode", "enabled", "position"),
        [("all", False, None), ("none", True, None), ("all", True, 0), ("none", False, 0), ("selected", True, None), ("selected", False, 0)],
    )
    def test_available_marketplace_filters_inconsistent_mode(self, mode: str, enabled: bool, position: int | None) -> None:
        """Reject enablement or display positions that contradict the filter mode.

        Args:
            mode: Effective mode returned by Alation.
            enabled: Whether the domain filter is enabled.
            position: Display index or None.

        Returns:
            None. Checks that the conflicting setting is reported.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        entry = {**AVAILABLE_DOMAIN_FILTER, "enabled": enabled, "position": position}
        with pytest.raises(ValueError, match=r"enabled|position"):
            allie.AvailableMarketplaceFilters.from_api_response({"mode": mode, "filters": [entry]})

    @pytest.mark.parametrize(
        ("group", "error_message"),
        [
            ({"type": "domain", "name": "Domains", "options": [{"id": "finance"}]}, "domains endpoint"),
            ({"type": "unknown", "name": "Unknown"}, "Unsupported marketplace filter group type"),
        ],
    )
    def test_marketplace_filter_group_rejects_invalid_response(self, group: dict[str, Any], error_message: str) -> None:
        """Reject unknown group types and inline domain choices.

        Args:
            group: Invalid filter group returned by the marketplace.
            error_message: Expected explanation of the invalid response.

        Returns:
            None. Verifies that parsing raises a descriptive error.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options.md
        """
        with pytest.raises(ValueError, match=error_message):
            allie.MarketplaceFilterGroup.from_api_response(group)

    def test_marketplace_admin_stats_maps_empty_marketplace(self) -> None:
        """Preserve zero counts and tolerate additional response properties.

        Returns:
            None. Checks that an omitted owner count is unavailable and other counts remain zero.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
        """
        statistics = allie.MarketplaceAdminStats.from_api_response(
            {"product_counts": {**EMPTY_MARKETPLACE_COUNTS, "future_count": 0}, "future_group": {}}
        )

        assert statistics.product_counts == allie.MarketplaceProductCounts(**EMPTY_MARKETPLACE_COUNTS, owner_deactivated=None)

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [("total", -1), ("listed", None), ("warning", True), ("public", 1.5), ("restricted", "0"), ("owner_deactivated", -1)],
    )
    def test_marketplace_product_counts_rejects_invalid_values(self, field_name: str, value: object) -> None:
        """Reject invalid product counts, including booleans.

        Args:
            field_name: Count to replace in an otherwise valid response.
            value: Invalid value for that count.

        Returns:
            None. Checks that the error identifies the invalid field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
        """
        with pytest.raises(ValueError, match=field_name):
            allie.MarketplaceProductCounts.from_api_response({**EMPTY_MARKETPLACE_COUNTS, field_name: value})

    def test_approval_workflow_step_maps_users_and_groups(self) -> None:
        """Preserve assignment order, string identifiers, and nullable step names.

        Returns:
            None. Checks nested models and forward compatibility with new fields.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        user = allie.ApprovalWorkflowStepApprover.from_api_response(WORKFLOW_APPROVER)
        group = {
            **WORKFLOW_APPROVER,
            "id": "70ca2d83-b146-479e-adfe-835775a40e4e",
            "approver_type": "group",
            "approver_id": "007",
            "future_field": True,
        }
        step = allie.ApprovalWorkflowStep.from_api_response({**WORKFLOW_STEP, "approvers": [user, group]})
        assert step.step_name is None
        assert step.approvers[0] is user
        assert [(item.approver_type, item.approver_id) for item in step.approvers] == [("user", "42"), ("group", "007")]

    @pytest.mark.parametrize(
        ("field_name", "value", "invalid_field"),
        [
            ("step_order", True, "step_order"),
            ("required_approvals_count", "1", "required_approvals_count"),
            ("step_name", 123, "step_name"),
            ("approvers", None, "approvers"),
            ("approvers", ["user"], "approvers"),
            ("approvers", [{**WORKFLOW_APPROVER, "approver_type": "team"}], "approver_type"),
            ("approvers", [{**WORKFLOW_APPROVER, "approver_id": 42}], "approver_id"),
        ],
    )
    def test_approval_workflow_step_rejects_malformed_fields(self, field_name: str, value: object, invalid_field: str) -> None:
        """Identify invalid step settings and nested approver fields.

        Args:
            field_name: Step field to replace.
            value: Invalid scalar value or approver collection.
            invalid_field: Field expected in the error message.

        Returns:
            None. Checks that the error identifies the malformed field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        with pytest.raises(ValueError, match=invalid_field):
            allie.ApprovalWorkflowStep.from_api_response({**WORKFLOW_STEP, "approvers": [], field_name: value})

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("external_marketplace_id", 42),
            ("action_types", "list"),
            ("action_types", ["approve"]),
            ("is_active", 1),
            ("is_default", "false"),
            ("can_be_deleted", 0),
            ("created_by", True),
            ("steps", None),
            ("steps", ["review"]),
            ("ts_created", None),
            ("ts_updated", "invalid"),
        ],
    )
    def test_approval_workflow_rejects_malformed_fields(self, field_name: str, value: object) -> None:
        """Reject malformed values in a workflow definition.

        Args:
            field_name: Field to replace in the response.
            value: Unexpected value for that field.

        Returns:
            None. Checks that conversion raises a validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        workflow = {
            **WORKFLOW_TIMESTAMPS,
            "id": WORKFLOW_STEP["workflow_id"],
            "name": None,
            "description": None,
            "marketplace_id": None,
            "external_marketplace_id": None,
            "action_types": ["list"],
            "is_active": True,
            "is_default": None,
            "can_be_deleted": None,
            "created_by": None,
            "steps": list[dict[str, object]](),
        }
        with pytest.raises(ValueError):
            allie.ApprovalWorkflow.from_api_response({**workflow, field_name: value})

    @pytest.mark.parametrize(("name", "field_type"), [("A", "B"), ("a" * 255, "b" * 50)])
    def test_marketplace_custom_field_create_limits(self, name: str, field_type: str) -> None:
        """Accept both length boundaries and omit optional fields by default.

        Args:
            name: Field display name at a documented length boundary.
            field_type: Field type at a documented length boundary.

        Returns:
            None. Checks the minimal creation payload.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        custom_field = allie.MarketplaceCustomFieldCreate(name=name, type=field_type)
        assert custom_field.generate_api_payload() == {"name": name, "type": field_type}

    @pytest.mark.parametrize("params", [None, {}, {"priority": ["East", "West"], "include_empty": False}])
    def test_marketplace_custom_field_create_rule(self, params: dict[str, Any] | None) -> None:
        """Serialize typed and dictionary rules without losing empty or nested parameters.

        Args:
            params: Optional parameters for an aggregation rule.

        Returns:
            None. Checks that both representations produce the same JSON.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        custom_field = allie.MarketplaceCustomFieldCreate(
            name="Region",
            type="picklist",
            related_field_id="007",
            aggregation_rule=allie.MarketplaceAggregationRuleCreate(type="priority", params=params),
        )
        rule = {"type": "priority"} if params is None else {"type": "priority", "params": params}
        expected = {"name": "Region", "type": "picklist", "related_field_id": "007", "aggregation_rule": rule}
        assert custom_field.generate_api_payload() == expected
        custom_field.aggregation_rule = rule
        assert custom_field.generate_api_payload() == expected

    @pytest.mark.parametrize(
        ("field_name", "value", "invalid_field"),
        [
            ("name", "", "name"),
            ("name", "a" * 256, "name"),
            ("name", None, "name"),
            ("type", "", "type"),
            ("type", "a" * 51, "type"),
            ("type", 42, "type"),
            ("related_field_id", 7, "related_field_id"),
            ("aggregation_rule", [], "aggregation_rule"),
            ("aggregation_rule", {}, "type"),
            ("aggregation_rule", {"type": "union", "extra": True}, "aggregation_rule"),
            ("aggregation_rule", {"type": False}, "type"),
            ("aggregation_rule", {"type": "priority", "params": []}, "params"),
        ],
    )
    def test_marketplace_custom_field_create_invalid_values(self, field_name: str, value: object, invalid_field: str) -> None:
        """Reject invalid request fields and aggregation rules before serialization.

        Args:
            field_name: Property to replace in a valid request.
            value: Invalid property value.
            invalid_field: Expected error message fragment.

        Returns:
            None. Checks that the error identifies the invalid field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        fields: dict[str, Any] = {"name": "Region", "type": "picklist", field_name: value}
        with pytest.raises(InvalidPostBody, match=invalid_field):
            allie.MarketplaceCustomFieldCreate(**fields).generate_api_payload()

    @pytest.mark.parametrize(
        "changes",
        [
            {},
            {"name": "A"},
            {"type": "B"},
            {"name": "a" * 255, "type": "b" * 50, "related_field_id": "007"},
            {"name": None, "type": None, "related_field_id": None, "aggregation_rule": None},
            {"aggregation_rule": {"type": "union"}},
            {"aggregation_rule": {"type": "union", "params": None}},
            {"aggregation_rule": {"type": "union", "params": {}}},
        ],
    )
    def test_marketplace_custom_field_update_payload(self, changes: dict[str, Any]) -> None:
        """Preserve omitted, nullable and boundary values in partial updates.

        Args:
            changes: Supplied properties and their expected JSON representation.

        Returns:
            None. Checks the exact keys and values sent to Alation.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        update = allie.MarketplaceCustomFieldUpdate(**changes)
        assert update.generate_api_payload() == changes

    def test_marketplace_custom_field_update_typed_rule(self) -> None:
        """Serialize a typed aggregation rule without requiring other field properties.

        Returns:
            None. Checks that nested parameters are preserved.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        params = {"priority": ["East", "West"], "include_empty": False}
        update = allie.MarketplaceCustomFieldUpdate(aggregation_rule=allie.MarketplaceAggregationRuleCreate(type="priority", params=params))
        assert update.generate_api_payload() == {"aggregation_rule": {"type": "priority", "params": params}}

    @pytest.mark.parametrize(
        ("changes", "invalid_field"),
        [
            ({"name": ""}, "name"),
            ({"name": "a" * 256}, "name"),
            ({"name": False}, "name"),
            ({"type": ""}, "type"),
            ({"type": "b" * 51}, "type"),
            ({"type": 42}, "type"),
            ({"related_field_id": 7}, "related_field_id"),
            ({"aggregation_rule": []}, "aggregation_rule"),
            ({"aggregation_rule": {}}, "type"),
            ({"aggregation_rule": {"type": "union", "extra": True}}, "aggregation_rule"),
            ({"aggregation_rule": {"type": None}}, "type"),
            ({"aggregation_rule": {"type": "union", "params": []}}, "params"),
        ],
    )
    def test_marketplace_custom_field_update_invalid_values(self, changes: dict[str, Any], invalid_field: str) -> None:
        """Reject invalid field properties and malformed aggregation rules.

        Args:
            changes: Proposed changes containing one invalid value.
            invalid_field: Name of the property expected in the validation error.

        Returns:
            None. Checks that serialization identifies the invalid property.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        with pytest.raises(InvalidPostBody, match=invalid_field):
            allie.MarketplaceCustomFieldUpdate(**changes).generate_api_payload()

    @pytest.mark.parametrize("params", [None, {}, {"priority": ["East", "West"], "include_empty": False}])
    def test_marketplace_custom_field_aggregation_rule(self, params: dict[str, Any] | None) -> None:
        """Preserve nullable rule parameters and accept already mapped rules.

        Args:
            params: Rule parameters supplied by Alation.

        Returns:
            None. Checks that null, empty, and populated parameters stay distinct.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        rule = {"type": "priority", "params": params, "future_key": True}
        definition = allie.MarketplaceCustomField.from_api_response({**MARKETPLACE_CUSTOM_FIELD, "aggregation_rule": rule})
        assert definition.aggregation_rule == allie.MarketplaceAggregationRule(type="priority", params=params)
        mapped = allie.MarketplaceCustomField.from_api_response({**MARKETPLACE_CUSTOM_FIELD, "aggregation_rule": definition.aggregation_rule})
        assert mapped.aggregation_rule is definition.aggregation_rule

    @pytest.mark.parametrize(
        ("field_name", "value", "invalid_field"),
        [
            ("id", 42, "id"),
            ("id", "invalid", "UUID"),
            ("id", "4459bebd-7f92-143d-b216-289148606301", "UUID"),
            ("name", None, "name"),
            ("type", False, "type"),
            ("related_field_id", 7, "related_field_id"),
            ("aggregation_rule", [], "aggregation_rule"),
            ("aggregation_rule", {"type": None, "params": {}}, "type"),
            ("aggregation_rule", {"type": "priority", "params": []}, "params"),
        ],
    )
    def test_marketplace_custom_field_invalid_values(self, field_name: str, value: object, invalid_field: str) -> None:
        """Reject malformed custom fields and nested aggregation rules.

        Args:
            field_name: Property to replace in a valid field definition.
            value: Invalid property value.
            invalid_field: Expected error message fragment.

        Returns:
            None. Checks that validation identifies the invalid value.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        with pytest.raises(ValueError, match=invalid_field):
            allie.MarketplaceCustomField.from_api_response({**MARKETPLACE_CUSTOM_FIELD, field_name: value})

    @pytest.mark.parametrize("missing_key", ["related_field_id", "aggregation_rule", "params"])
    def test_marketplace_custom_field_required_nullable_keys(self, missing_key: str) -> None:
        """Distinguish missing keys from explicit null values.

        Args:
            missing_key: Nullable property omitted from the response.

        Returns:
            None. Checks that incomplete definitions raise a type error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        definition = dict(MARKETPLACE_CUSTOM_FIELD)
        if missing_key == "params":
            definition["aggregation_rule"] = {"type": "priority"}
        else:
            del definition[missing_key]
        with pytest.raises(TypeError, match=missing_key):
            allie.MarketplaceCustomField.from_api_response(definition)

    @pytest.mark.parametrize(
        "filters",
        [
            {"order_by": "product_count", "listing_status": "listed"},
            {"order_by": "mostProducts", "listing_status": "warning"},
            {"order_by": "name", "listing_status": "suspended"},
            {"order_by": "alphabetical", "listing_status": "all"},
            {"order_by": "recentlyAdded"},
            {"order_by": "mostPopular"},
        ],
    )
    def test_marketplace_domain_params(self, filters: dict[str, Any]) -> None:
        """Preserve the supported sort spellings, statuses, and boundary values.

        Args:
            filters: Valid sort order and optional listing status.

        Returns:
            None. Checks default omission, repeated IDs, false, and zero.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        assert allie.MarketplaceDomainParams().generate_params_dict() == {}
        domain_ids = list(range(1, 501))
        params = allie.MarketplaceDomainParams(**filters, domain_id=domain_ids, use_spec_selection=False, limit=500, offset=0)
        assert params.generate_params_dict() == {**filters, "domain_id": domain_ids, "use_spec_selection": "false", "limit": 500, "offset": 0}

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("order_by", "most_products"),
            ("listing_status", "active"),
            ("domain_id", "12,34"),
            ("domain_id", [12, "34"]),
            ("domain_id", [True]),
            ("domain_id", list(range(501))),
            ("use_spec_selection", 1),
            ("limit", 0),
            ("limit", 501),
            ("limit", True),
            ("offset", -1),
            ("offset", 1.5),
            ("offset", False),
        ],
    )
    def test_marketplace_domain_params_reject_invalid_values(self, field_name: str, value: object) -> None:
        """Reject filters that cannot be sent to the marketplace domains endpoint.

        Args:
            field_name: Query parameter under test.
            value: Unsupported parameter value.

        Returns:
            None. Checks the error identifies the invalid parameter.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        params = allie.MarketplaceDomainParams()
        setattr(params, field_name, value)
        with pytest.raises(ValueError, match=field_name):
            params.generate_params_dict()

    def test_marketplace_domains_response(self) -> None:
        """Map a domain page while preserving the total across all pages.

        Returns:
            None. Checks page links, typed results, and handling of extra fields.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        row = {"domain_id": 7, "domain_ids": [7], "name": "Payroll", "ancestor_titles": ["Finance"], "product_count": 3, "future_field": 1}
        page = allie.MarketplaceDomainsResponse.from_api_response({"count": 5, "next": "?offset=2", "previous": "?offset=0", "results": [row]})
        assert page.count == 5
        assert page.next == "?offset=2"
        assert page.previous == "?offset=0"
        assert page.results == [allie.DomainProductCount(domain_id=7, domain_ids=[7], name="Payroll", ancestor_titles=["Finance"], product_count=3)]

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("domain_id", True),
            ("domain_ids", []),
            ("domain_ids", [2]),
            ("domain_ids", [1, False]),
            ("name", 123),
            ("ancestor_titles", "Finance"),
            ("ancestor_titles", [None]),
            ("product_count", -1),
            ("product_count", False),
        ],
    )
    def test_domain_product_count_rejects_invalid_fields(self, field_name: str, value: object) -> None:
        """Reject malformed IDs, titles, and counts in a domain row.

        Args:
            field_name: Domain field to replace.
            value: Invalid value returned by Alation.

        Returns:
            None. Checks that the error identifies the malformed field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        row = {"domain_id": 1, "domain_ids": [1], "name": "Finance", "ancestor_titles": list[str](), "product_count": 3}
        with pytest.raises(ValueError, match=field_name):
            allie.DomainProductCount.from_api_response({**row, field_name: value})

    @pytest.mark.parametrize(("external_id", "name"), [("a", "A"), ("sales:us.v1_" + "x" * 288, "X" * 255), ("sales-details", "Sales details")])
    def test_ui_page_template_create_payload(self, external_id: str, name: str) -> None:
        """Accept the documented field limits and preserve YAML text verbatim.

        Args:
            external_id: Valid identifier including allowed punctuation.
            name: Template display name.

        Returns:
            None. Checks that only the three writable fields are serialized.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        payload = {"external_id": external_id, "name": name, "spec": UI_PAGE_TEMPLATE["spec"]}
        assert allie.UIPageTemplateCreate(**payload).generate_api_payload() == payload

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("external_id", ""),
            ("external_id", 42),
            ("external_id", "x" * 301),
            ("external_id", "sales team"),
            ("external_id", "sales/overview"),
            ("external_id", "sales\n"),
            ("name", ""),
            ("name", None),
            ("name", "X" * 256),
            ("spec", ""),
            ("spec", "  \n"),
            ("spec", {"template": {"type": "marketplace"}}),
            ("spec", "template: ["),
            ("spec", "- template"),
            ("spec", "type: marketplace"),
            ("spec", "template: {}"),
            ("spec", "template: {type: product}"),
        ],
    )
    def test_ui_page_template_create_invalid_field(self, field_name: str, value: object) -> None:
        """Validate creation fields, YAML syntax and the nested page type.

        Args:
            field_name: Request field to replace.
            value: Invalid input for that field.

        Returns:
            None. Checks that the SDK identifies the invalid field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        payload = {key: UI_PAGE_TEMPLATE[key] for key in ("external_id", "name", "spec")}
        payload[field_name] = value
        with pytest.raises(InvalidPostBody, match=field_name):
            allie.UIPageTemplateCreate(**payload).generate_api_payload()

    @pytest.mark.parametrize(
        "changes",
        [
            {},
            {"name": "A"},
            {"spec": UI_PAGE_TEMPLATE["spec"]},
            {"name": "X" * 255, "spec": "template: {type: marketplace}\n"},
            {"name": None},
            {"spec": None},
            {"name": None, "spec": None},
        ],
    )
    def test_ui_page_template_update_payload(self, changes: dict[str, str | None]) -> None:
        """Keep omitted properties distinct from explicit nulls in template updates.

        Args:
            changes: Supplied fields and their expected JSON representation.

        Returns:
            None. Checks exact keys, name boundaries and original YAML formatting.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        assert allie.UIPageTemplateUpdate(**changes).generate_api_payload() == changes

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("name", ""),
            ("name", 42),
            ("name", "X" * 256),
            ("spec", ""),
            ("spec", " \n"),
            ("spec", {"template": {"type": "data_product"}}),
            ("spec", "template: ["),
            ("spec", "template: {}"),
            ("spec", "template: {type: product}"),
        ],
    )
    def test_ui_page_template_update_invalid_field(self, field_name: str, value: object) -> None:
        """Reject invalid values for each writable property of a template.

        Args:
            field_name: Property to update.
            value: Invalid display name or replacement specification.

        Returns:
            None. Checks that validation identifies the supplied property.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        changes: dict[str, Any] = {field_name: value}
        with pytest.raises(InvalidPostBody, match=field_name):
            allie.UIPageTemplateUpdate(**changes).generate_api_payload()

    @pytest.mark.parametrize("page_type", ["product", "", " ", "MARKETPLACE", False, 1, []])
    def test_ui_page_template_params_invalid_type(self, page_type: object) -> None:
        """Reject unsupported filters, including empty values.

        Args:
            page_type: Invalid value supplied for the type parameter.

        Returns:
            None. Checks that serialization raises a validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        params = allie.UIPageTemplateParams(type=cast(allie.UIPageTemplateType, page_type))
        with pytest.raises(ValueError, match="type"):
            params.generate_params_dict()

    def test_ui_page_template_preserves_layout(self) -> None:
        """Retain the original YAML, nested layout, and timezone offsets.

        Args:
            self: Data product model test case.

        Returns:
            None. Checks the parsed template and both timestamps.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        panels = {
            "mainPanel": [
                {"type": "heading", "configuration": {"size": "large"}, "content": "# Overview"},
                {"type": "field", "id": "x-region", "fieldType": "singleSelect", "options": ["East", "West"], "en": {"label": "Region"}},
            ],
            "sidePanel": [{"type": "catalogField", "catalogFieldId": "4459bebd-7f92-443d-b216-289148606301"}],
            "hidden": [{"type": "field", "id": "x-context", "fieldType": "text", "en": {"label": "Context"}}],
        }
        specification = {"schema": "./template.yaml", "template": {"type": "data_product", "panels": panels}, "x-version": 2}
        template = allie.UIPageTemplate.from_api_response({**UI_PAGE_TEMPLATE, "spec_json": specification})

        assert template.id == UI_PAGE_TEMPLATE["id"]
        assert template.name == UI_PAGE_TEMPLATE["name"]
        assert template.spec == UI_PAGE_TEMPLATE["spec"]
        assert template.spec_json == specification
        assert template.ts_created == datetime(2026, 12, 1, 9, 0, 0, 123000, tzinfo=timezone.utc)
        assert template.ts_updated.isoformat() == "2026-12-01T12:00:00+01:00"

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("id", "87738a62-e0c6-1968-85f8-ee51a69bb4ca"),
            ("external_id", 123),
            ("name", None),
            ("type", "product"),
            ("spec", {}),
            ("spec_json", None),
            ("spec_json", {}),
            ("spec_json", {"template": {"type": "marketplace"}}),
            ("spec_json", {"template": {"type": "data_product", "panels": []}}),
            ("spec_json", {"template": {"type": "data_product", "panels": {"mainPanel": {}}}}),
            ("spec_json", {"template": {"type": "data_product", "panels": {"mainPanel": [{}]}}}),
            ("ts_created", None),
            ("ts_updated", "invalid"),
        ],
    )
    def test_ui_page_template_invalid_fields(self, field_name: str, value: object) -> None:
        """Reject malformed template metadata and layouts.

        Args:
            field_name: Response field to replace.
            value: Invalid value returned by Alation.

        Returns:
            None. Checks that malformed data raises a validation error.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        with pytest.raises(ValueError):
            allie.UIPageTemplate.from_api_response({**UI_PAGE_TEMPLATE, field_name: value})

    def test_marketplace_response_maps_nested_models(self) -> None:
        """Map a marketplace response to its specification and listed products.

        Returns:
            None. Checks the nested models and total product count.

        See https://developer.alation.com/dev/reference/get_data_marketplace
        """
        api_response = {
            "external_marketplace_id": "finance:public",
            "spec": {
                "marketplace": {
                    "marketplaceId": "finance:public",
                    "contactName": "Allie",
                    "contactEmail": "allie@example.com",
                    "en": {"name": "Finance Marketplace"},
                }
            },
            "products": [
                {
                    "product_id": "finance:last_quarter_sales",
                    "version_id": "1.0.0",
                    "status": "ready",
                }
            ],
            "products_total": 1,
        }

        result = DataMarketplace.from_api_response(api_response)

        assert result == DataMarketplace(
            external_marketplace_id="finance:public",
            spec=DataMarketplaceSpec(
                marketplace=DataMarketplaceDefinition(
                    marketplaceId="finance:public",
                    contactName="Allie",
                    contactEmail="allie@example.com",
                    en=DataMarketplaceLanguage(name="Finance Marketplace"),
                )
            ),
            products=[
                DataProduct(
                    product_id="finance:last_quarter_sales",
                    version_id="1.0.0",
                    status="ready",
                )
            ],
            products_total=1,
        )

    def test_permission_params_require_complete_pairs(self) -> None:
        """Validate subject and object identifiers in permission filters.

        Returns:
            None. Checks that incomplete filters fail and complete filters serialize.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/list_permissions
        """
        with pytest.raises(InvalidPostBody):
            DataProductPermissionParams(subject_type="user").generate_params_dict()

        params = DataProductPermissionParams(
            subject_type="user",
            subject_id="42",
            object_type="data_product",
            object_id="finance:last_quarter_sales",
            role="product_viewer",
        )

        assert params.generate_params_dict() == {
            "subject_type": "user",
            "subject_id": "42",
            "object_type": "data_product",
            "object_id": "finance:last_quarter_sales",
            "role": "product_viewer",
        }

    def test_check_request_and_search_query_require_values(self) -> None:
        """Reject a standards check without a product and a search without a query.

        Returns:
            None. Checks that both payloads raise InvalidPostBody.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/check_data_product
        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/search/data_product_marketplace_search
        """
        with pytest.raises(InvalidPostBody):
            DataProductCheck(product_spec=None, standards=[]).generate_api_payload()

        with pytest.raises(InvalidPostBody):
            DataProductSearchQuery(user_query=None).generate_api_payload()

    @pytest.mark.parametrize(
        ("values", "expected"),
        [
            ({}, {}),
            ({"status": 0, "release_notes": ""}, {"status": 0, "release_notes": ""}),
            ({"status": 2, "related_assets_enabled": False}, {"status": 2, "related_assets_enabled": False}),
            ({"status": 3, "chat_enabled": True}, {"status": 3, "chat_enabled": True}),
            ({"status": None, "delivery_systems_enabled": None}, {"status": None, "delivery_systems_enabled": None}),
        ],
    )
    def test_partial_product_version_update_serializes_supplied_fields(self, values: dict[str, Any], expected: dict[str, Any]) -> None:
        """Preserve values supplied for a version update, including explicit nulls.

        Args:
            values: Fields passed to the update model.
            expected: Expected JSON payload.

        Returns:
            None. The assertion compares the serialized payload.
        """
        assert allie.DataProductVersionPartialUpdate(**values).generate_api_payload() == expected

    @pytest.mark.parametrize(
        ("field_name", "value"),
        [
            ("status", 4),
            ("status", True),
            ("status", "ready"),
            ("chat_enabled", 0),
            ("related_assets_enabled", "false"),
            ("delivery_systems_enabled", 1),
            ("release_notes", {}),
        ],
    )
    def test_partial_product_version_update_rejects_invalid_fields(self, field_name: str, value: object) -> None:
        """Reject values outside the PATCH schema.

        Args:
            field_name: Field to test.
            value: Invalid value for that field.

        Returns:
            None. The assertion verifies the field named by the error.
        """
        update = allie.DataProductVersionPartialUpdate()
        setattr(update, field_name, value)

        with pytest.raises(InvalidPostBody, match=field_name):
            update.generate_api_payload()

    def test_version_update_and_permission_validate_allowed_values(self) -> None:
        """Validate version statuses, permission subjects and product list filters.

        Returns:
            None. Checks invalid inputs, a ready status and serialized pagination.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_data_product_version
        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/create_permission
        """
        with pytest.raises(InvalidPostBody):
            DataProductVersionStatusUpdate(status="archived").generate_api_payload()

        with pytest.raises(InvalidPostBody):
            DataProductPermission(
                subject_type="team",
                subject_id="42",
                object_type="data_product",
                object_id="finance:last_quarter_sales",
                role="product_viewer",
            ).generate_api_payload()

        assert DataProductVersionStatusUpdate(status="ready").generate_api_payload() == {"status": "ready"}
        assert DataProductParams(limit=25, offset=10, group_by_product=False).generate_params_dict() == {
            "limit": 25,
            "skip": 10,
            "group_by_product": False,
        }

    def test_check_request_generates_payload(self) -> None:
        """Serialize a product and a static standard into a check request.

        Returns:
            None. Checks the product specification and contact email standard.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/check_data_product
        """
        check = DataProductCheck(
            product_spec=DataProductSpec(
                product=DataProductSpecDefinition(
                    productId="finance:last_quarter_sales",
                    version="1.0.0",
                    contactEmail="ann@example.com",
                    contactName="Ann",
                    en=DataProductDescription(name="Last Quarter Sales"),
                )
            ),
            standards=[
                DataProductCheckStandard(
                    type="static",
                    check="Has contact email",
                    key="product.contactEmail",
                )
            ],
        )

        assert check.generate_api_payload() == {
            "product_spec": {
                "product": {
                    "productId": "finance:last_quarter_sales",
                    "version": "1.0.0",
                    "contactEmail": "ann@example.com",
                    "contactName": "Ann",
                    "en": {"name": "Last Quarter Sales"},
                }
            },
            "standards": [
                {
                    "type": "static",
                    "check": "Has contact email",
                    "key": "product.contactEmail",
                }
            ],
        }

    @pytest.mark.parametrize("options", [[], [{"const": "internal", "title": "Internal"}, {"const": "public", "title": "Public"}]])
    def test_check_standard_preserves_one_of_options(self, options: list[dict[str, str]]) -> None:
        """Serialize template options as supplied, including an empty list.

        Args:
            options: Allowed options defined for the template field.

        Returns:
            None. The payload assertion verifies exact option values and order.
        """
        standard = DataProductCheckStandard(
            type="template_field",
            check="Uses an allowed classification",
            key="x-classification",
            oneOf=options,
        )

        assert standard.generate_api_payload() == {
            "type": "template_field",
            "check": "Uses an allowed classification",
            "key": "x-classification",
            "oneOf": options,
        }
