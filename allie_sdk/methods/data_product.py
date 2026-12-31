"""Alation Data Products API methods."""
import logging
from typing import Any, Literal
from urllib.parse import quote
from uuid import UUID

import requests
import yaml

from ..core.custom_exceptions import (
    InvalidPostBody,
    UnsupportedPostBody,
    UnsupportedQueryParams,
    validate_query_params,
    validate_rest_payload,
)
from ..core.request_handler import RequestHandler
from ..models.data_product_model import (
    AgentListingApplyResponse,
    AgentListingDetail,
    AgentListingParams,
    AgentListingStatusUpdate,
    AgentListingWorkflowResponse,
    ApprovalWorkflow,
    AvailableMarketplaceFilters,
    BookmarkedDataProduct,
    BookmarkedDataProductParams,
    DataMarketplace,
    DataMarketplaceParams,
    DataMarketplaceSpec,
    DataProduct,
    DataProductActiveDraftsResponse,
    DataProductCheck,
    DataProductCheckResultItem,
    DataProductDriftCheckResponse,
    DataProductNotification,
    DataProductNotificationCreate,
    DataProductNotificationParams,
    DataProductNotificationSettings,
    DataProductNotificationSettingsUpdate,
    DataProductParams,
    DataProductPermission,
    DataProductPermissionParams,
    DataProductPublicationResponse,
    DataProductPublishParams,
    DataProductRelatedFeed,
    DataProductRelatedFeedsParams,
    DataProductReviews,
    DataProductReviewsParams,
    DataProductSearchQuery,
    DataProductSearchResponse,
    DataProductSourceCreate,
    DataProductSourceResponse,
    DataProductSpec,
    DataProductSyncConfigResponse,
    DataProductSyncConfigUpdate,
    DataProductVersion,
    DataProductVersionPartialUpdate,
    DataProductVersionStatusUpdate,
    DataProductWithMarketplaceInfo,
    DataProductWorkflowActionRequest,
    DataProductWorkflowRequest,
    DataProductWorkflowRequestParams,
    DomainProductCount,
    ListingActionBody,
    MarketplaceAdminStats,
    MarketplaceCustomField,
    MarketplaceCustomFieldCreate,
    MarketplaceCustomFieldUpdate,
    MarketplaceDomainParams,
    MarketplaceDomainsResponse,
    MarketplaceFilterOptions,
    MessageResponse,
    PublishedDataProductParams,
    UIPageTemplate,
    UIPageTemplateCreate,
    UIPageTemplateParams,
    UIPageTemplateUpdate,
)
from ..models.job_model import JobDetails

LOGGER = logging.getLogger("allie_sdk_logger")


class AlationDataProduct(RequestHandler):
    """Interact with the Alation Data Products API endpoints."""

    def __init__(self, access_token: str, session: requests.Session, host: str) -> None:
        """Initialize a client for the Alation Data Products API.

        Args:
            access_token (str): Alation REST API access token used to authenticate
                requests.
            session (requests.Session): Shared HTTP session used for API calls.
            host (str): Base URL of the Alation server.

        Returns:
            None: Initializes the client's connection and authentication settings.
        """
        super().__init__(session=session, host=host, access_token=access_token)

    @staticmethod
    def _validate_identifier(value: str, field_name: str) -> None:
        """Ensure a required identifier is present before building a request URL.

        Args:
            value (str): Identifier to validate; must not be None or an empty string.
            field_name (str): Parameter name to include in the validation error.

        Returns:
            None: Returns without a value when the identifier is present.

        Raises:
            InvalidPostBody: If the identifier is None or an empty string.
        """
        if value is None or value == "":
            raise InvalidPostBody(f"'{field_name}' must be provided for the Data Products request.")

    @staticmethod
    def _validate_spec_item_type(item_type: str) -> None:
        """Validate the item type before building a specification request URL.

        Args:
            item_type: Item type requested by the caller.

        Returns:
            None. Returns normally for a supported item type.

        Raises:
            ValueError: If the item type is unsupported.
        """
        if item_type not in ("product", "marketplace", "template"):
            message = "'item_type' must be 'product', 'marketplace', or 'template'."
            LOGGER.error(message)
            raise ValueError(message)

    @staticmethod
    def _prepare_spec_payload(
        spec_payload: DataProductSpec | DataMarketplaceSpec | dict[str, Any] | str,
        expected_type: type[DataProductSpec] | type[DataMarketplaceSpec],
        payload_name: str,
    ) -> tuple[dict[str, Any] | str, dict[str, str] | None]:
        """Prepare a product or marketplace specification for an API request.

        Dictionaries are converted to the expected model and validated alongside
        model instances. YAML strings are passed through without local validation.

        Args:
            spec_payload (DataProductSpec | DataMarketplaceSpec | dict[str, Any] | str):
                Specification as a model, dictionary, or YAML string.
            expected_type (type[DataProductSpec] | type[DataMarketplaceSpec]): Model
                class required by the endpoint and used to convert dictionaries.
            payload_name (str): Argument name to include in validation errors.

        Returns:
            tuple[dict[str, Any] | str, dict[str, str] | None]: Request body and
            optional headers. YAML bodies have an application/x-yaml Content-Type
            header; model and dictionary bodies are serialized to dictionaries
            with no header override.

        Raises:
            InvalidPostBody: If the specification is missing or its model fields
                fail payload validation.
            UnsupportedPostBody: If the payload is not the expected model, a
                dictionary, or a string.
        """
        if spec_payload is None:
            raise InvalidPostBody(f"'{payload_name}' is required for the Data Products request.")

        if isinstance(spec_payload, str):
            return spec_payload, {"Content-Type": "application/x-yaml; charset=utf-8"}

        if isinstance(spec_payload, dict):
            spec_payload = expected_type.from_api_response(spec_payload)

        if not isinstance(spec_payload, expected_type):
            raise UnsupportedPostBody(
                f"Unsupported type '{type(spec_payload)}' was passed for API Body Payload\n"
                f"Please use:\n - {'.'.join((expected_type.__module__, expected_type.__qualname__))}\n"
                " - dict\n - str"
            )

        validate_rest_payload(payload=[spec_payload], expected_types=(expected_type,))
        return spec_payload.generate_api_payload(), None

    @staticmethod
    def _paginate_when_unbounded(
        query_params: (
            AgentListingParams
            | BookmarkedDataProductParams
            | DataProductParams
            | DataMarketplaceParams
            | PublishedDataProductParams
            | DataProductReviewsParams
            | DataProductNotificationParams
            | DataProductRelatedFeedsParams
            | DataProductWorkflowRequestParams
            | MarketplaceDomainParams
            | None
        ),
    ) -> bool:
        """Determine whether a list request should automatically fetch more pages.

        Args:
            query_params: Optional query parameters whose limit and offset control pagination.

        Returns:
            bool: True when no parameters are supplied or both limit and offset
            are None; False when either pagination bound is explicitly set.
        """
        if query_params is None:
            return True
        return getattr(query_params, "limit", None) is None and getattr(query_params, "offset", None) is None

    @staticmethod
    def _parse_publication_job(response: dict[str, Any]) -> JobDetails:
        """Convert a publication job's result into its approval response model.

        Args:
            response (dict[str, Any]): Job status, message, and publication payload.

        Returns:
            JobDetails: Job containing a DataProductPublicationResponse in result.
                Empty response bodies produce a model with None-valued fields.

        Raises:
            ValueError: If the publication payload is neither an object nor empty.
        """
        publication_response = response.get("result")
        if publication_response is None or publication_response == "":
            publication_response = dict[str, object]()
        if not isinstance(publication_response, dict):
            message = "Data product publication responses must be an object or empty."
            LOGGER.error(message)
            raise ValueError(message)

        LOGGER.debug("Mapping data product publication response to job details.")
        job_details = JobDetails.from_api_response(response)
        job_details.result = DataProductPublicationResponse.from_api_response(publication_response)
        return job_details

    def get_workflow_requests(
        self,
        query_params: DataProductWorkflowRequestParams | None = None,
    ) -> list[DataProductWorkflowRequest]:
        """List approval workflow requests with optional filters.

        Fetch all pages unless limit or offset is explicitly set. Unbounded
        requests use at most 100 items per page and advance offset until a short
        or empty page is returned. No response envelope or page links are used.

        Args:
            query_params (DataProductWorkflowRequestParams | None): External
                product/marketplace IDs, internal target UUID, status, creator
                filter, and pagination bounds. Defaults to None.

        Returns:
            list[DataProductWorkflowRequest]: Typed workflow requests with nested
            product, initiator, agent, or feed details; [] when none match.

        Raises:
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If filters or the response shape are invalid.
            requests.HTTPError: If any page request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/list_workflow_requests.md
        """
        if query_params is not None and not isinstance(query_params, DataProductWorkflowRequestParams):
            message = "'query_params' must be a DataProductWorkflowRequestParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)
        params = query_params.generate_params_dict() if query_params is not None else {}
        paginate = self._paginate_when_unbounded(query_params)
        if paginate:
            params["limit"] = min(self.page_size, 100)

        LOGGER.info("Fetching data product approval workflow requests.")
        workflow_requests: list[DataProductWorkflowRequest] = []
        for response in self._iter_offset_pages(
            url="/dps/integration/data-products/v1/workflow-requests/", query_params=params, pagination=paginate
        ):
            if not isinstance(response, list) or any(not isinstance(item, dict) for item in response):
                message = "Workflow request responses must be a list of objects."
                LOGGER.error(message)
                raise ValueError(message)

            workflow_requests.extend(DataProductWorkflowRequest.from_api_response(item) for item in response)
        return workflow_requests

    def approve_workflow_request(
        self,
        workflow_request_id: str,
        action_request: DataProductWorkflowActionRequest | None = None,
    ) -> JobDetails:
        """Approve a workflow request, optionally attaching a comment.

        Args:
            workflow_request_id (str): Workflow request UUID returned as id by
                get_workflow_requests or workflow_request_id by publication.
            action_request (DataProductWorkflowActionRequest | None): Optional
                comment body. Defaults to None to send no request body.

        Returns:
            JobDetails: Successful operation with the updated
            DataProductWorkflowRequest in result. Its workflow status may still
            be pending_approval when further approvals are required. For agent
            targets, agent is None; feed targets include feed details.

        Raises:
            InvalidPostBody: If instance_id is not a UUID string or the comment
                is neither a string nor None.
            UnsupportedPostBody: If action_request has an unsupported type.
            ValueError: If the response is not a non-empty object.
            requests.HTTPError: If the approval request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md
        """
        try:
            UUID(workflow_request_id)
        except (ValueError, TypeError, AttributeError) as error:
            message = "'instance_id' must be a valid workflow request UUID string."
            LOGGER.error(message)
            raise InvalidPostBody(message) from error

        body = None
        if action_request is not None:
            if not isinstance(action_request, DataProductWorkflowActionRequest):
                message = "'action_request' must be a DataProductWorkflowActionRequest instance or None."
                LOGGER.error(message)
                raise UnsupportedPostBody(message)
            body = action_request.generate_api_payload()

        LOGGER.info(f"Approving workflow request '{workflow_request_id}'.")
        response = self.post(
            url=f"/dps/integration/data-products/v1/workflow-requests/{workflow_request_id}/approve",
            body=body,
        )
        if not isinstance(response, dict) or not response:
            message = "Workflow approval responses must be a non-empty object."
            LOGGER.error(message)
            raise ValueError(message)

        job_details = JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=response))
        job_details.result = DataProductWorkflowRequest.from_api_response(response)
        return job_details

    def get_data_products(
        self,
        query_params: DataProductParams | None = None,
    ) -> list[DataProduct]:
        """List data products (latest version) with optional filtering, ordering, and grouping.

        All result pages are fetched unless query_params explicitly sets a limit
        or offset.

        Args:
            query_params (DataProductParams, optional): Product IDs, role and action
                filters, sort order, grouping, and pagination bounds. Defaults to
                None to use the API defaults and fetch all pages.

        Returns:
            list[DataProduct]: Matching products, including version summaries when
            grouping is requested. Each product's spec contains a DataProductSpec
            when Alation supplies a specification, and None otherwise. Returns an
            empty list if no products are found.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_data_products
        """

        validate_query_params(query_params, DataProductParams)
        params = query_params.generate_params_dict() if query_params else None
        paginate = self._paginate_when_unbounded(query_params)

        LOGGER.info("Fetching data products.")
        response = self.get_nested_results(
            url="/dps/integration/data-products/v1/data-product/",
            query_params=params,
            pagination=paginate,
        )

        if response:
            return [DataProduct.from_api_response(item) for item in response]
        return []

    def bookmark_data_product(self, product_id: str) -> JobDetails:
        """Bookmark a data product for the authenticated user.

        Repeating the request for the same product leaves it bookmarked.

        Args:
            product_id: External identifier of the data product to bookmark.

        Returns:
            JobDetails: A successful operation with the API response in result.
            Read the confirmation message from result["message"].

        Raises:
            InvalidPostBody: If the product identifier is invalid.
            ValueError: If the response does not contain a string message.
            requests.HTTPError: If the request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/bookmark_data_product.md
        """
        if not isinstance(product_id, str) or not product_id.strip() or product_id in (".", ".."):
            message = "'product_id' must be a non-blank external data product identifier."
            LOGGER.error(message)
            raise InvalidPostBody(message)

        encoded_product_id = quote(product_id, safe=":")
        LOGGER.info("Bookmarking data product '%s' for the authenticated user.", product_id)
        response = self.post(
            url=f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/bookmark/",
            body=None,
        )
        if not isinstance(response, dict) or not isinstance(response.get("message"), str):
            message = "Invalid bookmark data product response. Expected an object with a string 'message'."
            LOGGER.error(message)
            raise ValueError(message)

        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=response))

    def get_bookmarked_data_products(
        self,
        query_params: BookmarkedDataProductParams | None = None,
    ) -> list[BookmarkedDataProduct]:
        """List the latest version of each bookmarked product for the authenticated user.

        Results are ordered by most recently bookmarked. Fetch all pages unless
        limit or offset is explicitly set.

        Args:
            query_params: Optional marketplace context and pending
                review count flag.

        Returns:
            list[BookmarkedDataProduct]: Product versions with bookmark details.
            Returns an empty list when there are no matching bookmarks.

        Raises:
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If parameters, a response, or a next page link are invalid.
            requests.HTTPError: If any page request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_bookmarked_data_products.md
        """
        if query_params is not None and not isinstance(query_params, BookmarkedDataProductParams):
            message = "'query_params' must be a BookmarkedDataProductParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)

        params = query_params.generate_params_dict() if query_params is not None else {}
        LOGGER.info("Fetching bookmarked data products for the authenticated user.")
        try:
            bookmarks = self.get_nested_results(
                url="/dps/integration/data-products/v1/data-product/bookmarks/",
                query_params={"limit": None, **params},
                pagination=self._paginate_when_unbounded(query_params),
                require_same_path=True,
            )
            if any(not isinstance(bookmark, dict) for bookmark in bookmarks):
                raise ValueError("Bookmarked products response 'results' must be a list of objects.")
            return [BookmarkedDataProduct.from_api_response(bookmark) for bookmark in bookmarks]
        except (TypeError, ValueError) as error:
            LOGGER.error("Invalid bookmarked data products response: %s", error)
            raise ValueError(f"Invalid bookmarked data products response: {error}") from error

    def unbookmark_data_product(self, product_id: str) -> JobDetails:
        """Remove the authenticated user's bookmark for a data product.

        This operation also succeeds if the product is already unbookmarked.

        Args:
            product_id: Non-empty external identifier of the data product.

        Returns:
            JobDetails: Successful status with the confirmation in msg and the
            API response dictionary in result.

        Raises:
            InvalidPostBody: If the product identifier is missing.
            TypeError: If the request handler returns an invalid job dictionary.
            ValueError: If the successful response lacks a string message.
            requests.HTTPError: If the API rejects the request.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/unbookmark_data_product.md
        """
        self._validate_identifier(product_id, "product_id")

        LOGGER.info("Removing the authenticated user's bookmark for data product '%s'.", product_id)
        encoded_product_id = quote(product_id, safe=":")
        response = self.delete(
            url=f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/bookmark/",
        )
        if not isinstance(response, dict):
            raise TypeError(f"Expected a dictionary, got {type(response).__name__}")

        job = JobDetails.from_api_response(response)
        message = job.result.get("message") if isinstance(job.result, dict) else None
        if not isinstance(message, str):
            error_message = "Invalid data product bookmark removal response. Expected a string 'message'."
            LOGGER.error(error_message)
            raise ValueError(error_message)
        job.msg = message
        return job
    def get_data_product_active_drafts(
        self,
        product_id: str,
        marketplace_id: str | None = None,
    ) -> DataProductActiveDraftsResponse:
        """List unlisted product versions eligible to become the next marketplace listing.
        This is basically any draft that has not been published yet. The draft can be based on an already published 
        data product.

        Args:
            product_id: External identifier of the data product.
            marketplace_id: External identifier of the marketplace to resolve against.
                If omitted, Alation uses the tenant's marketplace when there is exactly one. If there's more than
                one marketplace, you have to explicitely state the desired marketplace here.

        Returns:
            DataProductActiveDraftsResponse: The marketplace, the version Alation would
            select, and eligible candidates in resolver priority order. If no version
            is eligible, the resolved version ID is None and the candidate list is empty.

        Raises:
            InvalidPostBody: If product_id is invalid.
            ValueError: If marketplace_id has the wrong type or the response is malformed.
            requests.HTTPError: If Alation rejects the request, including a 422 when
                marketplace_id is omitted for a tenant with multiple marketplaces.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_active_drafts.md
        """
        if not isinstance(product_id, str) or not product_id.strip() or product_id in (".", ".."):
            message = "'product_id' must be a valid non-empty data product identifier."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        if marketplace_id is not None and not isinstance(marketplace_id, str):
            message = "'marketplace_id' must be a string or None."
            LOGGER.error(message)
            raise ValueError(message)

        LOGGER.info(f"Fetching active-draft candidates for data product '{product_id}'.")
        encoded_product_id = quote(product_id, safe="")
        response = self.get(
            url=f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/active-drafts/",
            query_params={"marketplace_id": marketplace_id} if marketplace_id is not None else None,
            pagination=False,
        )
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            return DataProductActiveDraftsResponse.from_api_response(response)
        except (TypeError, ValueError) as error:
            LOGGER.error(f"Invalid active-drafts response for data product '{product_id}': {error}")
            raise ValueError(f"Invalid active-drafts response: {error}") from error

    def get_data_product_reviews(
        self,
        query_params: DataProductReviewsParams | None = None,
    ) -> list[DataProductReviews]:
        """List pending reviews for products the authenticated user owns and can view.

        Follow product page links until complete unless limit or offset is set.
        The per-product items_limit applies on every page.

        Args:
            query_params: Optional product page bounds, per-product item limit,
                and contract alert filter.

        Returns:
            list[DataProductReviews]: One entry per product with its pending
            review items and counts. Returns an empty list when no products match.

        Raises:
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If parameters, a response, or a next page link are invalid.
            requests.HTTPError: If any page request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_product_reviews
        """
        if query_params is not None and not isinstance(query_params, DataProductReviewsParams):
            message = "'query_params' must be a DataProductReviewsParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)

        params = query_params.generate_params_dict() if query_params is not None else {}
        LOGGER.info("Fetching pending reviews for owned data products.")
        try:
            products = self.get_nested_results(
                url="/dps/integration/data-products/v1/data-product/review",
                query_params={"limit": None, **params},
                pagination=self._paginate_when_unbounded(query_params),
                items_key="data",
                require_same_path=True,
            )
            if any(not isinstance(product, dict) for product in products):
                raise ValueError("Product reviews response 'data' must be a list of objects.")
            return [DataProductReviews.from_api_response(product) for product in products]
        except (TypeError, ValueError) as error:
            LOGGER.error(f"Invalid product reviews response: {error}")
            raise ValueError(f"Invalid product reviews response: {error}") from error

    @staticmethod
    def _notification_path(product_id: str, resource: Literal["notifications", "notification-settings"]) -> str:
        """Build the path for a data product notification resource.

        Args:
            product_id: External identifier of the data product.
            resource: Notification resource to request.

        Returns:
            Resource path with the product ID encoded as one path segment.

        Raises:
            InvalidPostBody: If the product identifier is missing or invalid.
        """
        if not isinstance(product_id, str) or not product_id.strip():
            message = "'product_id' must be a non-empty external data product identifier."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        encoded_product_id = quote(product_id, safe=":")
        return f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/{resource}"

    def create_data_product_notification(
        self,
        product_id: str,
        notification: DataProductNotificationCreate,
    ) -> JobDetails:
        """Create a manual notification for a data product.

        Args:
            product_id: External identifier of the data product.
            notification: Title, optional body, visibility, urgency, email
                override, and lifecycle status of the notification.

        Returns:
            Successful JobDetails with a DataProductNotification in result.

        Raises:
            InvalidPostBody: If the product identifier or notification fields are invalid.
            UnsupportedPostBody: If notification is not a DataProductNotificationCreate.
            ValueError: If Alation returns a malformed notification.
            requests.HTTPError: If the creation request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_notification.md
        """
        url = self._notification_path(product_id, "notifications")
        validate_rest_payload(payload=[notification], expected_types=(DataProductNotificationCreate,))
        body = notification.generate_api_payload()

        LOGGER.info(f"Creating a manual notification for data product {product_id!r}.")
        response = self.post(url=url, body=body)
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            created_notification = DataProductNotification.from_api_response(response)
        except (TypeError, ValueError) as error:
            LOGGER.error(f"Invalid created data product notification response: {error}")
            raise ValueError(f"Invalid created data product notification response: {error}") from error

        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=created_notification))

    def get_data_product_notifications(
        self,
        product_id: str,
        query_params: DataProductNotificationParams | None = None,
    ) -> list[DataProductNotification]:
        """List notifications for a data product with optional consumer read state.

        Fetch all matching pages by offset unless limit or offset is explicitly set.

        Args:
            product_id: External identifier of the data product.
            query_params: Optional visibility, entry type, status, read state, and
                pagination bounds.

        Returns:
            list[DataProductNotification]: Matching notifications in API order.
            Returns an empty list when no notifications match.

        Raises:
            InvalidPostBody: If the product identifier is missing or invalid.
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If parameters or a response are invalid, or pagination
                returns an empty page before reaching the total.
            requests.HTTPError: If any page request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_notifications.md
        """
        url = self._notification_path(product_id, "notifications")
        if query_params is not None and not isinstance(query_params, DataProductNotificationParams):
            message = "'query_params' must be a DataProductNotificationParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)

        params = query_params.generate_params_dict() if query_params is not None else {}
        paginate = self._paginate_when_unbounded(query_params)
        if paginate:
            params["limit"] = min(self.page_size, 500)

        LOGGER.info(f"Fetching notifications for data product {product_id!r}.")
        notifications: list[DataProductNotification] = []
        try:
            for page in self._iter_offset_pages(
                url=url,
                query_params=params,
                pagination=paginate,
                items_key="data",
                total_key="total",
                use_first_page_total=True,
            ):
                if not isinstance(page, dict):
                    raise ValueError("Expected a JSON object.")
                items = page.get("data")
                if not isinstance(items, list) or any(not isinstance(item, dict) for item in items):
                    raise ValueError("Notification response 'data' must be a list of objects.")
                notifications.extend(DataProductNotification.from_api_response(item) for item in items)
            return notifications
        except (TypeError, ValueError) as error:
            LOGGER.error(f"Invalid data product notifications response: {error}")
            raise ValueError(f"Invalid data product notifications response: {error}") from error

    def delete_data_product_notification(
        self,
        product_id: str,
        notification_id: str,
        permanent: bool = False,
    ) -> JobDetails:
        """Mark a data product notification as removed or permanently delete it.

        Args:
            product_id: External identifier of the data product.
            notification_id: Notification UUID returned as DataProductNotification.id.
            permanent: Permanently delete an already-removed notification when True.
                Defaults to False, which sets the notification status to removed.

        Returns:
            Successful JobDetails with result set to None for the empty response.

        Raises:
            InvalidPostBody: If the product identifier or notification UUID is invalid.
            ValueError: If permanent is not a boolean.
            requests.HTTPError: If the deletion request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/delete_notification.md
        """
        url = self._notification_path(product_id, "notifications")
        try:
            notification_uuid = UUID(notification_id)
        except (AttributeError, TypeError, ValueError) as error:
            message = "'notification_id' must be a valid notification UUID string."
            LOGGER.error(message)
            raise InvalidPostBody(message) from error

        if not isinstance(permanent, bool):
            message = "'permanent' must be a boolean."
            LOGGER.error(message)
            raise ValueError(message)

        LOGGER.info(f"Deleting notification {notification_uuid} for data product {product_id!r} (permanent={permanent}).")
        response = self.delete(url=f"{url}/{notification_uuid}", query_params={"permanent": "true"} if permanent else None)
        return self._parse_deletion_job(response)

    @staticmethod
    def _parse_deletion_job(response: object) -> JobDetails:
        """Convert a DELETE job to JobDetails, mapping an empty HTTP 204 body to None.

        Args:
            response: Job dictionary returned by the synchronous DELETE handler.

        Returns:
            JobDetails with any response content preserved in result.

        Raises:
            TypeError: If the handler did not return a job dictionary.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_marketplace_custom_field.md
        """
        if not isinstance(response, dict):
            message = "Expected a job details dictionary from the delete request handler."
            LOGGER.error(message)
            raise TypeError(message)
        if response.get("result") == "":
            response["result"] = None
        return JobDetails.from_api_response(response)

    @staticmethod
    def _parse_notification_settings_response(response: object) -> DataProductNotificationSettings:
        """Parse the response shared by the get and update notification settings endpoints.

        Args:
            response: Decoded response from Alation.

        Returns:
            Notification settings with all four boolean fields.

        Raises:
            ValueError: If the response does not contain valid notification settings.
        """
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            return DataProductNotificationSettings.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = f"Invalid data product notification settings response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    def get_data_product_notification_settings(self, product_id: str) -> DataProductNotificationSettings:
        """Get notification and email settings for a data product you can view.

        Args:
            product_id: External identifier of the data product.

        Returns:
            DataProductNotificationSettings: Automatic email and event-specific settings.

        Raises:
            InvalidPostBody: If the product identifier is missing or invalid.
            ValueError: If Alation returns malformed notification settings.
            requests.HTTPError: If the request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_notification_settings.md
        """
        url = self._notification_path(product_id, "notification-settings")
        LOGGER.info(f"Fetching notification settings for data product {product_id!r}.")
        return self._parse_notification_settings_response(self.get(url=url, pagination=False))

    def update_data_product_notification_settings(
        self,
        product_id: str,
        settings: DataProductNotificationSettingsUpdate,
    ) -> JobDetails:
        """Update selected notification and email settings for a data product.

        Requires update permission on the data product.

        Args:
            product_id: External identifier of the data product.
            settings: Boolean settings to change. Fields set to None are omitted.

        Returns:
            Successful JobDetails with the complete DataProductNotificationSettings in result.

        Raises:
            InvalidPostBody: If the product identifier or a setting is invalid.
            UnsupportedPostBody: If settings is not a DataProductNotificationSettingsUpdate.
            ValueError: If Alation returns malformed notification settings.
            requests.HTTPError: If the update request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_notification_settings.md
        """
        url = self._notification_path(product_id, "notification-settings")
        validate_rest_payload(payload=[settings], expected_types=(DataProductNotificationSettingsUpdate,))
        body = settings.generate_api_payload()

        LOGGER.info(f"Updating notification settings for data product {product_id!r}.")
        response = self.patch(url=url, body=body)
        updated_settings = self._parse_notification_settings_response(response)
        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=updated_settings))

    def get_related_feeds(
        self,
        external_product_id: str,
        query_params: DataProductRelatedFeedsParams | None = None,
    ) -> list[DataProductRelatedFeed]:
        """List active feeds linked to a data product and visible to the caller.

        Fetch all pages unless limit or offset is explicitly set.

        Args:
            external_product_id: External identifier of the data product.
            query_params: Optional feed page bounds.

        Returns:
            list[DataProductRelatedFeed]: Visible linked feeds in API order.
            Returns an empty list when no linked feeds are visible.

        Raises:
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If the product identifier, bounds, or response are invalid.
            requests.HTTPError: If any page request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_related_feeds.md
        """
        if not isinstance(external_product_id, str) or not external_product_id.strip():
            message = "'external_product_id' must be a non-empty string."
            LOGGER.error(message)
            raise ValueError(message)
        if query_params is not None and not isinstance(query_params, DataProductRelatedFeedsParams):
            message = "'query_params' must be a DataProductRelatedFeedsParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)

        encoded_product_id = quote(external_product_id, safe=":")
        path = f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/related-feeds/"
        params = query_params.generate_params_dict() if query_params is not None else None
        LOGGER.info(f"Fetching feeds linked to data product {external_product_id}.")

        feeds: list[DataProductRelatedFeed] = []
        try:
            for page in self._iter_offset_pages(
                url=path,
                query_params=params,
                pagination=self._paginate_when_unbounded(query_params),
                items_key="results",
                total_key="count",
                follow_next=True,
            ):
                results = page.get("results")
                if not isinstance(results, list) or any(not isinstance(feed, dict) for feed in results):
                    raise ValueError("Related feeds response 'results' must be a list of objects.")
                feeds.extend(DataProductRelatedFeed.from_api_response(feed) for feed in results)
            return feeds
        except (TypeError, ValueError) as error:
            LOGGER.error(f"Invalid related feeds response: {error}")
            raise ValueError(f"Invalid related feeds response: {error}") from error

    def get_spec(self, item_type: Literal["product", "marketplace", "template"]) -> str:
        """Get the JSON Schema that describes an item type.

        Args:
            item_type: Type of item to describe. Use "product", "marketplace",
                or "template" for a UI page template.

        Returns:
            str: JSON Schema as YAML text. JSON objects and booleans returned by
            the API are serialized to YAML.

        Raises:
            ValueError: If the item type is unsupported or the API response does
                not contain a YAML or JSON schema document.
            requests.HTTPError: If the API request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/specifications/get_spec.md
        """
        self._validate_spec_item_type(item_type)
        LOGGER.info(f"Fetching the specification schema for item type '{item_type}'.")
        response = self.get(url=f"/dps/integration/data-products/v1/specs/{item_type}/", pagination=False)
        if isinstance(response, (dict, bool)):
            return yaml.safe_dump(response, sort_keys=False, allow_unicode=True)

        message = f"Invalid schema response for item type '{item_type}': expected a JSON Schema object or boolean."
        if isinstance(response, str):
            try:
                schema = yaml.safe_load(response)
            except yaml.YAMLError as error:
                LOGGER.error(message)
                raise ValueError(message) from error
            if isinstance(schema, (dict, bool)):
                return response

        LOGGER.error(message)
        raise ValueError(message)

    def download_spec(self, item_type: Literal["product", "marketplace", "template"]) -> bytes:
        """Download the JSON Schema attachment for an item type.

        Args:
            item_type: Type of item to describe. Use "product", "marketplace",
                or "template" for a UI page template.

        Returns:
            bytes: Contents of the YAML attachment, which Alation names
            "{item_type}.yaml". The caller can save these bytes to a file.

        Raises:
            ValueError: If the item type is unsupported or the attachment is empty.
            requests.RequestException: If the download request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/specifications/download_spec.md
        """
        self._validate_spec_item_type(item_type)
        LOGGER.info(f"Downloading the specification schema for item type '{item_type}'.")
        response = self._api_single_get(f"{self.host}/dps/integration/data-products/v1/specs/{item_type}/download/")
        response.raise_for_status()

        content = response.content
        if not content:
            message = f"The schema attachment for item type '{item_type}' is empty."
            LOGGER.error(message)
            raise ValueError(message)
        return content

    def get_example(self, item_type: Literal["product", "marketplace"]) -> str:
        """Get a complete example YAML definition for a data product or marketplace.

        Args:
            item_type: Type of example to retrieve. Use "product" or "marketplace".

        Returns:
            str: Example definition as YAML text. A JSON object returned by the
            API is serialized to YAML.

        Raises:
            ValueError: If the item type is unsupported or the response does not
                contain a non-empty example mapping.
            requests.RequestException: If the request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/specifications/get_example.md
        """
        if item_type not in ("product", "marketplace"):
            message = "'item_type' must be 'product' or 'marketplace' to fetch an example."
            LOGGER.error(message)
            raise ValueError(message)

        LOGGER.info(f"Fetching an example YAML definition for item type '{item_type}'.")
        api_response = self._api_single_get(f"{self.host}/dps/integration/data-products/v1/tools/examples/{item_type}/")
        api_response.raise_for_status()

        content_type = api_response.headers.get("Content-Type", "").partition(";")[0].strip().lower()
        response = self._parse_response(api_response) if content_type == "application/json" else api_response.content
        if isinstance(response, dict) and response:
            return yaml.safe_dump(response, sort_keys=False, allow_unicode=True)

        message = f"Invalid example response for item type '{item_type}': expected a non-empty YAML mapping."
        try:
            if isinstance(response, bytes):
                response = response.decode("utf-8")
            if isinstance(response, str):
                definition = yaml.compose(response, Loader=yaml.SafeLoader)
                if isinstance(definition, yaml.MappingNode) and definition.value:
                    return response
        except (UnicodeDecodeError, yaml.YAMLError) as error:
            LOGGER.error(message)
            raise ValueError(message) from error

        LOGGER.error(message)
        raise ValueError(message)

    def create_data_product(
        self,
        data_product_spec: DataProductSpec | dict[str, Any] | str,
    ) -> JobDetails | None:
        """Create a data product from its specification.

        Args:
            data_product_spec (DataProductSpec | dict[str, Any] | str): Complete
                product specification as a typed model, a dictionary containing
                the product definition, or a YAML string. Models and dictionaries
                are validated locally; YAML is sent directly to the API.

        Returns:
            JobDetails | None: Operation status with the API response stored in
            result, or None if the API response is empty.

        Offical documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_data_product
        """
        payload, headers = self._prepare_spec_payload(
            spec_payload=data_product_spec,
            expected_type=DataProductSpec,
            payload_name="data_product_spec",
        )

        LOGGER.info("Creating a data product.")
        response = self.post(
            url="/dps/integration/data-products/v1/data-product/",
            body=payload,
            headers=headers,
        )
        if response:

            mapped_response = self._map_request_success_to_job_details(
                response_data=response
            )
            LOGGER.info("Data product created")
            return JobDetails.from_api_response(mapped_response)
        else:
            return None

    def create_data_product_source(self, product_id: str, source: DataProductSourceCreate) -> JobDetails:
        """Record the origin of a data product by adding a source.

        Args:
            product_id: External identifier of the data product.
            source: Source details including its name, provider, and type.

        Returns:
            Successful JobDetails with the DataProductSourceResponse in result.

        Raises:
            InvalidPostBody: If the product ID or source fields are invalid.
            UnsupportedPostBody: If source is not a DataProductSourceCreate.
            ValueError: If the API response cannot be mapped to a source.
            requests.HTTPError: If Alation rejects the request.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_source.md
        """
        if not isinstance(product_id, str) or not product_id.strip():
            message = "'product_id' must be a non-empty external data product ID."
            LOGGER.error(message)
            raise InvalidPostBody(message)

        validate_rest_payload(payload=[source], expected_types=(DataProductSourceCreate,))
        payload = source.generate_api_payload()
        encoded_product_id = quote(product_id, safe=":")

        LOGGER.info(f"Adding a source to data product '{product_id}'.")
        response = self.post(
            url=f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/sources",
            body=payload,
        )
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            created_source = DataProductSourceResponse.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = "Invalid data product source response."
            LOGGER.error(f"{message} {error}")
            raise ValueError(message) from error

        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=created_source))

    def update_data_product(
        self,
        data_product_spec: DataProductSpec | dict[str, Any] | str,
    ) -> JobDetails | None:
        """Update a data product using the identifiers in its specification.

        Args:
            data_product_spec (DataProductSpec | dict[str, Any] | str): Complete
                replacement specification as a typed model, a dictionary containing
                the product definition, or a YAML string. Models and dictionaries
                are validated locally; YAML is sent directly to the API.
                Note: You need to increase the version number in the data product spec otherwise
                you will receive an error

        Returns:
            JobDetails | None: Operation status with the API's message stored in
            msg, or None if the API response is empty.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_data_product
        """
        payload, headers = self._prepare_spec_payload(
            spec_payload=data_product_spec,
            expected_type=DataProductSpec,
            payload_name="data_product_spec",
        )

        LOGGER.info("Updating a data product.")
        response = self.put(
            url="/dps/integration/data-products/v1/data-product/",
            body=payload,
            headers=headers,
        )

        if response:
            if not isinstance(response, dict):
                raise TypeError(f"Expected a dictionary, got {type(response).__name__}")
            else:
                response_message = response.get("message")
            mapped_response = self._map_request_success_to_job_details(
                msg = response_message
            )

            return JobDetails.from_api_response(mapped_response)
        else:
            return None

    def update_data_product_sync_config(
        self,
        product_id: str,
        sync_config: DataProductSyncConfigUpdate,
    ) -> JobDetails:
        """Update automatic sync and export settings for a data product.
        Note: Sync settings require a semantic model source on the data product.

        Args:
            product_id (str): External ID of the data product.
            sync_config (DataProductSyncConfigUpdate): Settings to include in the update.

        Returns:
            JobDetails: Successful operation with a DataProductSyncConfigResponse
            containing both current settings in result.

        Raises:
            InvalidPostBody: If the product ID is blank or invalid, or a setting has an invalid value.
            UnsupportedPostBody: If sync_config is not a DataProductSyncConfigUpdate.
            ValueError: If the response does not contain both required boolean settings.
            requests.HTTPError: If the update request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_sync_config.md
        """
        if not isinstance(product_id, str) or not product_id.strip():
            message = "'product_id' must be a non-empty external data product ID string."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        validate_rest_payload(payload=[sync_config], expected_types=(DataProductSyncConfigUpdate,))
        payload = sync_config.generate_api_payload()

        LOGGER.info(f"Updating sync configuration for data product '{product_id}'.")
        encoded_product_id = quote(product_id, safe=":")
        response = self.patch(
            url=f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/sync-config",
            body=payload,
        )
        updated_config = DataProductSyncConfigResponse.from_api_response(response)
        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=updated_config))

    def partial_update_data_product(self, product_id: str, update: DataProductVersionPartialUpdate) -> JobDetails:
        """Apply specific settings to a data product's latest version.

        Status, release notes, and related asset visibility apply to the latest
        version. Chat and Get Data button visibility are synced across all versions.

        Args:
            product_id: External identifier of the data product.
            update: At least one field to include in the PATCH request.

        Returns:
            JobDetails with the updated DataProductVersion in result.

        Raises:
            InvalidPostBody: If the identifier is missing, the update is missing or empty,
                or a field is invalid.
            UnsupportedPostBody: If update is not a DataProductVersionPartialUpdate.
            requests.HTTPError: If the API rejects the request.
            TypeError: If the API does not return a JSON object.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/partial_update_data_product.md
        """
        self._validate_identifier(product_id, "product_id")
        if update is None:
            raise InvalidPostBody("'update' is required for the Data Products request.")
        validate_rest_payload(payload=[update], expected_types=(DataProductVersionPartialUpdate,))
        payload = update.generate_api_payload()
        if not payload:
            message = "'update' must include at least one field for a partial data product update."
            LOGGER.warning(message)
            raise InvalidPostBody(message)

        LOGGER.info(f"Partially updating the latest version of data product '{product_id}'.")
        encoded_product_id = quote(product_id, safe=":")
        response = self.patch(
            url=f"/dps/integration/data-products/v1/data-product/{encoded_product_id}/",
            body=payload,
        )
        if not isinstance(response, dict):
            message = f"Expected a data product version as a JSON object, got {type(response).__name__}."
            LOGGER.error(message)
            raise TypeError(message)

        updated_version = DataProductVersion.from_api_response(response)
        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=updated_version))

    def get_data_product(self, data_product_id: str) -> DataProduct:
        """Retrieve a data product by its product identifier.

        Args:
            data_product_id (str): Non-empty identifier of the product to retrieve.

        Returns:
            DataProduct: Product details with the typed specification in spec and
            the original API values in spec_yaml and spec_json.

        Raises:
            InvalidPostBody: If the product identifier is missing.
            ValueError: If the returned specification cannot be mapped.
            requests.HTTPError: If the API rejects the request.

        Official documentation: https://developer.alation.com/dev/reference/get_data_product
        """
        self._validate_identifier(data_product_id, "product_id")

        LOGGER.info(f"Fetching data product '{data_product_id}'.")
        response = self.get(
            url=f"/dps/integration/data-products/v1/data-product/{data_product_id}/",
            pagination=False,
        )
        return DataProduct.from_api_response(response)

    def delete_data_product(self, product_id: str) -> JobDetails:
        """Delete a data product by its product identifier.

        Args:
            product_id (str): Non-empty identifier of the product to delete.

        Returns:
            JobDetails: Deletion status and any response message from the API.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/delete_data_product
        """
        self._validate_identifier(product_id, "product_id")

        LOGGER.info("Deleting data product '%s'.", product_id)
        response = self.delete(
            url=f"/dps/integration/data-products/v1/data-product/{product_id}/",
        )

        if not isinstance(response, dict):
            raise TypeError(f"Expected a dictionary, got {type(response).__name__}")
        else:
            return JobDetails.from_api_response(body_params = response)

    def get_data_product_version(self, product_id: str, version_id: str) -> DataProduct:
        """Retrieve the details and specification of a particular product version.

        Args:
            product_id (str): Non-empty identifier of the data product.
            version_id (str): Non-empty identifier of the version to retrieve.

        Returns:
            DataProduct: Version details with the typed specification in spec and
            the original API values in spec_yaml and spec_json.

        Raises:
            InvalidPostBody: If the product or version identifier is missing.
            ValueError: If the returned specification cannot be mapped.
            requests.HTTPError: If the API rejects the request.

        Official documentation: https://developer.alation.com/dev/reference/get_data_product_version
        """
        self._validate_identifier(product_id, "product_id")
        self._validate_identifier(version_id, "version_id")

        LOGGER.info(f"Fetching data product '{product_id}' version '{version_id}'.")
        response = self.get(
            url=f"/dps/integration/data-products/v1/data-product/{product_id}/version/{version_id}/",
            pagination=False,
        )
        return DataProduct.from_api_response(response)

    def update_data_product_version_status(
        self,
        product_id: str,
        version_id: str,
        data_product_version: DataProductVersionStatusUpdate,
    ) -> JobDetails:
        """Change the status of a particular data product version.

        Args:
            product_id (str): Non-empty identifier of the data product.
            version_id (str): Non-empty identifier of the version to update.
            data_product_version (DataProductVersionStatusUpdate): Status update payload.
                Its status must be "draft" or "ready".

        Returns:
            JobDetails: Operation status with the updated DataProduct in result.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_data_product_version#update-a-data-product-version-status
        """
        self._validate_identifier(product_id, "product_id")
        self._validate_identifier(version_id, "version_id")
        if data_product_version is None:
            raise InvalidPostBody("'data_product_version' is required for the Data Products request.")

        validate_rest_payload(payload=[data_product_version], expected_types=(DataProductVersionStatusUpdate,))
        payload = data_product_version.generate_api_payload()

        LOGGER.info(f"Updating data product '{product_id}' version '{version_id}'.")
        response = self.put(
            url=f"/dps/integration/data-products/v1/data-product/{product_id}/version/{version_id}/",
            body=payload,
        )

        if not isinstance(response, dict):
            raise TypeError(f"Expected a dictionary, got {type(response).__name__}")
        else:
            updated_product = DataProduct.from_api_response(response)
        mapped_response = self._map_request_success_to_job_details(response_data=updated_product)
        return JobDetails.from_api_response(mapped_response)

    def trigger_drift_check(self, product_id: str, version_id: str) -> JobDetails:
        """Run a full drift check for a ready or draft data product version.

        This synchronous check detects structural and logical metadata changes.
        When it finds drift, Alation creates or updates a ``drift_heal`` peer revision.

        Args:
            product_id (str): External identifier of the data product.
            version_id (str): External identifier of the version to check.

        Returns:
            JobDetails: Successful operation with a DataProductDriftCheckResponse
            in result. Its peer_created field is the flag returned by Alation.

        Raises:
            InvalidPostBody: If the product or version identifier is missing.
            ValueError: If the response does not contain a boolean peer_created field.
            requests.HTTPError: If the API rejects the request, including HTTP 422
                for archived or cancelled versions.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/trigger_drift_check.md
        """
        self._validate_identifier(product_id, "product_id")
        self._validate_identifier(version_id, "version_id")

        LOGGER.info(f"Running a drift check for data product '{product_id}' version '{version_id}'.")
        product_path = quote(product_id, safe=":")
        version_path = quote(version_id, safe=":")
        response = self.post(
            url=f"/dps/integration/data-products/v1/data-product/{product_path}/version/{version_path}/drift-check",
            body=None,
        )
        if not isinstance(response, dict) or not isinstance(response.get("peer_created"), bool):
            message = "Drift check responses must include a boolean 'peer_created' field."
            LOGGER.error(message)
            raise ValueError(message)

        result = DataProductDriftCheckResponse.from_api_response(response)
        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=result))

    def delete_data_product_version(self, product_id: str, version_id: str) -> JobDetails:
        """Delete a particular version of a data product.

        Args:
            product_id (str): Non-empty identifier of the data product.
            version_id (str): Non-empty identifier of the version to delete.

        Returns:
            JobDetails: Version deletion status and any response message from
            the API.

        Offical documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/delete_data_product_version_endpoint
        """
        self._validate_identifier(product_id, "product_id")
        self._validate_identifier(version_id, "version_id")

        LOGGER.info("Deleting data product '%s' version '%s'.", product_id, version_id)
        response = self.delete(
            url=f"/dps/integration/data-products/v1/data-product/{product_id}/version/{version_id}/",
        )
        if not isinstance(response, dict):
            raise TypeError(f"Expected a dictionary, got {type(response).__name__}")
        else:
            return JobDetails.from_api_response(response)

    def get_data_marketplaces(
        self,
        query_params: DataMarketplaceParams | None = None,
    ) -> list[DataMarketplace]:
        """List data marketplaces, fetching all pages unless bounds are supplied.

        The API's ``data`` list is unwrapped into marketplace models. Its
        ``total`` count controls automatic pagination using ``limit`` and ``skip``.

        Args:
            query_params (DataMarketplaceParams, optional): Limit and offset for
                the request. Defaults to None. Automatic pagination is enabled
                when neither bound is set.

        Returns:
            list[DataMarketplace]: Marketplaces returned by the API, including
            any specifications and product summaries. Returns an empty list if
            no marketplaces are found.

        Raises:
            ValueError: If a response contains invalid marketplace data or a
                pagination count, or pagination stops before the total is reached.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-marketplaces/list_data_marketplaces
        """
        validate_query_params(query_params, DataMarketplaceParams)
        params = query_params.generate_params_dict() if query_params else {}

        LOGGER.info("Fetching data marketplaces.")
        marketplaces: list[DataMarketplace] = []
        for response in self._iter_offset_pages(
            url="/dps/integration/data-products/v1/marketplace/",
            query_params=params,
            pagination=self._paginate_when_unbounded(query_params),
            offset_param="skip",
            items_key="data",
            total_key="total",
        ):
            marketplace_data = response.get("data") if isinstance(response, dict) else response
            total = response.get("total") if isinstance(response, dict) else None

            if not isinstance(marketplace_data, list) or any(not isinstance(item, dict) for item in marketplace_data):
                message = "Marketplace responses must be a list of objects or a dictionary containing a 'data' list of objects."
                LOGGER.error(message)
                raise ValueError(message)
            if total is not None and (isinstance(total, bool) or not isinstance(total, int) or total < 0):
                message = "Marketplace response 'total' must be a non-negative integer."
                LOGGER.error(message)
                raise ValueError(message)

            marketplaces.extend(DataMarketplace.from_api_response(item) for item in marketplace_data)
        return marketplaces

    def create_data_marketplace(
        self,
        marketplace_spec: DataMarketplaceSpec | dict[str, Any] | str,
    ) -> JobDetails | None:
        """Create a new data marketplace from its specification.

        Args:
            marketplace_spec (DataMarketplaceSpec | dict[str, Any] | str): Complete
                marketplace specification as a typed model, a dictionary containing
                the marketplace definition, or a YAML string. Models and dictionaries
                are validated locally; YAML is sent directly to the API.

        Returns:
            JobDetails | None: Operation status with the API's message stored in
            msg, or None if the API response is empty.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-marketplaces/create_data_marketplace
        """
        payload, headers = self._prepare_spec_payload(
            spec_payload=marketplace_spec,
            expected_type=DataMarketplaceSpec,
            payload_name="marketplace_spec",
        )

        LOGGER.info("Creating a data marketplace.")
        response = self.post(
            url="/dps/integration/data-products/v1/marketplace/",
            body=payload,
            headers=headers,
        )
        if response:
            if not isinstance(response, dict):
                raise TypeError(f"Response must be a dictionary, got {type(response).__name__}")
            mapped_response = self._map_request_success_to_job_details(msg=response.get("message"))
            return JobDetails.from_api_response(mapped_response)
        return None

    def update_data_marketplace(
        self,
        marketplace_spec: DataMarketplaceSpec | dict[str, Any] | str,
    ) -> JobDetails:
        """Update a data marketplace using the identifier in its specification.

        Args:
            marketplace_spec (DataMarketplaceSpec | dict[str, Any] | str): Complete
                replacement specification as a typed model, a dictionary containing
                the marketplace definition, or a YAML string. Models and dictionaries
                are validated locally; YAML is sent directly to the API.

        Returns:
            JobDetails: Operation status with the API message in msg. The result
            contains any remaining response fields as a dictionary, or None
            when the API returns only a message.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-marketplaces/update_data_marketplace
        """
        payload, headers = self._prepare_spec_payload(
            spec_payload=marketplace_spec,
            expected_type=DataMarketplaceSpec,
            payload_name="marketplace_spec",
        )

        LOGGER.info("Updating a data marketplace.")
        response = self.put(
            url="/dps/integration/data-products/v1/marketplace/",
            body=payload,
            headers=headers,
        )
        if not isinstance(response, dict):
            raise TypeError(f"Expected a dictionary, got {type(response).__name__}")

        marketplace_details = response.copy()
        message = marketplace_details.pop("message", "")
        mapped_response = self._map_request_success_to_job_details(response_data=marketplace_details or None, msg=message)
        return JobDetails.from_api_response(mapped_response)

    def get_data_marketplace(
        self,
        marketplace_id: str,
        query_params: DataMarketplaceParams | None = None,
    ) -> DataMarketplace:
        """Retrieve a marketplace and paginate its products using the API's product count.

        Args:
            marketplace_id (str): Non-empty identifier of the marketplace to retrieve.
            query_params (DataMarketplaceParams, optional): Limit and offset to send
                with the detail request. Set either to fetch a single page. Defaults
                to None, which fetches all product pages when the API supplies a count.

        Returns:
            DataMarketplace: Marketplace details, including its specification,
            products, and product count when provided by the API.

        Raises:
            ValueError: If the response or product count is invalid, or a page is
                empty before reaching the reported product count.
            requests.HTTPError: If any page request fails.

        Official documentation: https://developer.alation.com/dev/reference/get_data_marketplace
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        validate_query_params(query_params, DataMarketplaceParams)
        params = query_params.generate_params_dict() if query_params is not None else {}

        url = f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/"
        LOGGER.info("Fetching data marketplace '%s'.", marketplace_id)
        marketplace: DataMarketplace | None = None
        for response in self._iter_offset_pages(
            url,
            query_params=params,
            pagination=self._paginate_when_unbounded(query_params),
            offset_param="skip",
            items_key="products",
            total_key="products_total",
            use_first_page_total=True,
        ):
            if not isinstance(response, dict):
                message = "Marketplace detail responses must be objects."
                LOGGER.error(message)
                raise ValueError(message)

            page = DataMarketplace.from_api_response(response)
            if marketplace is None:
                marketplace = page
            else:
                marketplace.products.extend(page.products)

        if marketplace is None:
            message = "No marketplace detail page was returned."
            LOGGER.error(message)
            raise ValueError(message)
        return marketplace

    def delete_data_marketplace(self, marketplace_id: str) -> JobDetails:
        """Delete a data marketplace by its identifier.

        Args:
            marketplace_id (str): Non-empty identifier of the marketplace to delete.

        Returns:
            JobDetails: Marketplace deletion status and any response message from
            the API.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-marketplaces/delete_data_marketplace
        """
        self._validate_identifier(marketplace_id, "marketplace_id")

        LOGGER.info("Deleting data marketplace '%s'.", marketplace_id)
        response = self.delete(
            url=f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/",
        )
        if not isinstance(response, dict):
            raise TypeError(f"Expected a dictionary, got {type(response).__name__}")
        else:
            return JobDetails.from_api_response(response)

    @staticmethod
    def _encode_marketplace_id(marketplace_id: str) -> str:
        """Validate an external marketplace ID and encode it as one URL path segment.

        Args:
            marketplace_id: External identifier of the marketplace.

        Returns:
            The encoded identifier, preserving colons in namespaced IDs.

        Raises:
            InvalidPostBody: If the ID is blank, a dot segment, or not a string.
        """
        if not isinstance(marketplace_id, str) or not marketplace_id.strip() or marketplace_id in (".", ".."):
            message = "'marketplace_id' must be a valid non-empty marketplace identifier."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        return quote(marketplace_id, safe=":")

    def get_marketplace_admin_stats(self, marketplace_id: str) -> MarketplaceAdminStats:
        """Get product counts for an entire marketplace, including products the caller cannot view.

        Requires a marketplace admin, marketplace maintainer, or server admin.

        Args:
            marketplace_id: External identifier of the marketplace.

        Returns:
            MarketplaceAdminStats: Product counts by listing status and privacy mode,
            plus the count of listings with missing or deactivated owners when available.

        Raises:
            InvalidPostBody: If the marketplace identifier is missing or invalid.
            ValueError: If the response contains missing or invalid product counts.
            requests.HTTPError: If Alation rejects the request.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        LOGGER.info(f"Fetching product statistics for marketplace {marketplace_id!r}.")
        response = self.get(
            url=f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/admin/stats/",
            pagination=False,
        )
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            return MarketplaceAdminStats.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = f"Invalid marketplace statistics response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    def get_marketplace_approval_workflows(self, marketplace_id: str) -> list[ApprovalWorkflow]:
        """List the approval workflows configured for a marketplace.

        Args:
            marketplace_id: External identifier of the marketplace.

        Returns:
            All workflow definitions with their steps and approvers in API order,
            or an empty list if no workflows are configured.

        Raises:
            InvalidPostBody: If the marketplace identifier is invalid.
            ValueError: If the response is malformed.
            requests.HTTPError: If Alation rejects the request.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        LOGGER.info(f"Fetching approval workflows for marketplace {marketplace_id!r}.")
        response = self.get(
            url=f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/workflows",
            pagination=False,
        )
        try:
            if not isinstance(response, list) or any(not isinstance(item, dict) for item in response):
                raise ValueError("Expected a list of workflow objects.")
            return [ApprovalWorkflow.from_api_response(item) for item in response]
        except (TypeError, ValueError) as error:
            message = f"Invalid marketplace approval workflows response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    def _marketplace_custom_field_job(self, response: object, operation: Literal["creation", "update"]) -> JobDetails:
        """Map the field returned by a marketplace POST or PUT to a successful job.

        Args:
            response: Decoded field definition from Alation.
            operation: Operation to identify in validation errors.

        Returns:
            JobDetails with the complete MarketplaceCustomField in result.

        Raises:
            ValueError: If the response is not a valid field definition.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a custom field object.")
            custom_field = MarketplaceCustomField.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = f"Invalid marketplace custom field {operation} response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=custom_field))

    def create_marketplace_custom_field(
        self,
        marketplace_id: str,
        custom_field: MarketplaceCustomFieldCreate,
    ) -> JobDetails:
        """Create a custom field definition for a marketplace.

        Args:
            marketplace_id: External identifier of the marketplace.
            custom_field: Field name, type, optional Alation field ID and aggregation rule.

        Returns:
            Successful JobDetails with the created MarketplaceCustomField in result.

        Raises:
            InvalidPostBody: If the marketplace identifier or field definition is invalid.
            UnsupportedPostBody: If custom_field is not a MarketplaceCustomFieldCreate.
            ValueError: If Alation returns a malformed field definition.
            requests.HTTPError: If Alation rejects the request.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        validate_rest_payload(payload=[custom_field], expected_types=(MarketplaceCustomFieldCreate,))
        body = custom_field.generate_api_payload()

        LOGGER.info(f"Creating a custom field for marketplace {marketplace_id!r}.")
        response = self.post(
            url=f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/custom-fields/",
            body=body,
        )
        return self._marketplace_custom_field_job(response, "creation")

    def get_marketplace_custom_fields(self, marketplace_id: str) -> list[MarketplaceCustomField]:
        """List all custom field definitions for a marketplace in one request.

        Args:
            marketplace_id: External identifier of the marketplace.

        Returns:
            Field definitions in API order, or an empty list if none are configured.

        Raises:
            InvalidPostBody: If the marketplace identifier is invalid.
            ValueError: If the response contains malformed fields or aggregation rules.
            requests.HTTPError: If Alation rejects the request.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        LOGGER.info(f"Fetching custom fields for marketplace {marketplace_id!r}.")
        response = self.get(
            url=f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/custom-fields/",
            pagination=False,
        )
        try:
            if not isinstance(response, list) or any(not isinstance(item, dict) for item in response):
                raise ValueError("Expected a list of custom field objects.")
            return [MarketplaceCustomField.from_api_response(item) for item in response]
        except (TypeError, ValueError) as error:
            message = f"Invalid marketplace custom fields response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    def _marketplace_custom_field_path(self, marketplace_id: str, field_id: str) -> str:
        """Build the shared path for updating or deleting a marketplace custom field.

        Args:
            marketplace_id: External identifier of the marketplace.
            field_id: UUID string from MarketplaceCustomField.id.

        Returns:
            Relative API path with the encoded marketplace ID and canonical field UUID.

        Raises:
            InvalidPostBody: If either identifier is invalid.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_marketplace_custom_field.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        try:
            field_uuid = UUID(field_id)
        except (AttributeError, TypeError, ValueError) as error:
            message = "'field_id' must be a valid custom field UUID string."
            LOGGER.error(message)
            raise InvalidPostBody(message) from error
        return f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/custom-fields/{field_uuid}/"

    def update_marketplace_custom_field(
        self,
        marketplace_id: str,
        field_id: str,
        custom_field: MarketplaceCustomFieldUpdate,
    ) -> JobDetails:
        """Update selected properties of a marketplace custom field definition.

        Args:
            marketplace_id: External identifier of the marketplace.
            field_id: UUID string from MarketplaceCustomField.id.
            custom_field: Changes to send. Omit unchanged properties and use None for JSON null.

        Returns:
            Successful JobDetails with the updated MarketplaceCustomField in result.

        Raises:
            InvalidPostBody: If an identifier or a supplied field property is invalid.
            UnsupportedPostBody: If custom_field is not a MarketplaceCustomFieldUpdate.
            ValueError: If Alation returns a malformed field definition.
            requests.HTTPError: If Alation rejects the request.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        url = self._marketplace_custom_field_path(marketplace_id, field_id)
        validate_rest_payload(payload=[custom_field], expected_types=(MarketplaceCustomFieldUpdate,))
        body = custom_field.generate_api_payload()

        LOGGER.info(f"Updating custom field {field_id!r} for marketplace {marketplace_id!r}.")
        response = self.put(url=url, body=body)
        return self._marketplace_custom_field_job(response, "update")

    def delete_marketplace_custom_field(self, marketplace_id: str, field_id: str) -> JobDetails:
        """Delete a custom field definition from a marketplace.

        Args:
            marketplace_id: External identifier of the marketplace.
            field_id: UUID string from MarketplaceCustomField.id.

        Returns:
            Successful JobDetails with result set to None for HTTP 204.

        Raises:
            InvalidPostBody: If the marketplace identifier or field UUID is invalid.
            TypeError: If the DELETE handler did not return a job dictionary.
            requests.HTTPError: If Alation rejects the deletion.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_marketplace_custom_field.md
        """
        url = self._marketplace_custom_field_path(marketplace_id, field_id)
        LOGGER.info(f"Deleting custom field {field_id!r} from marketplace {marketplace_id!r}.")
        return self._parse_deletion_job(self.delete(url=url))

    def get_marketplace_domains(
        self,
        marketplace_id: str,
        query_params: MarketplaceDomainParams | None = None,
    ) -> list[DomainProductCount]:
        """List marketplace domains and the number of distinct products visible in each.

        Fetch all pages unless limit or offset is explicitly set. By default,
        Alation returns populated domains and excludes suspended products.

        Args:
            marketplace_id: External identifier of the marketplace.
            query_params: Optional ordering, listing status, domain selection, and page bounds.

        Returns:
            Domain counts in API order, or an empty list when no domains match.

        Raises:
            InvalidPostBody: If the marketplace identifier is invalid.
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If a parameter, response, or pagination link is invalid.
            requests.HTTPError: If any page request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        if query_params is not None and not isinstance(query_params, MarketplaceDomainParams):
            message = "'query_params' must be a MarketplaceDomainParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)

        params = query_params.generate_params_dict() if query_params is not None else None
        LOGGER.info(f"Fetching domains for marketplace {marketplace_id!r}.")
        domains: list[DomainProductCount] = []
        try:
            for page in self._iter_offset_pages(
                url=f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/domains/",
                query_params=params,
                pagination=self._paginate_when_unbounded(query_params),
                items_key="results",
                total_key="count",
                follow_next=True,
            ):
                domains.extend(MarketplaceDomainsResponse.from_api_response(page).results)
        except (TypeError, ValueError) as error:
            message = f"Invalid marketplace domains response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error
        return domains

    @staticmethod
    def _parse_ui_page_template(response: object, operation: str) -> UIPageTemplate:
        """Validate a single template returned by Alation.

        Args:
            response: Decoded JSON from template creation, lookup or update.
            operation: Name of the operation to include in validation errors.

        Returns:
            The UIPageTemplate with its original YAML and parsed layout.

        Raises:
            ValueError: If the response is malformed or missing required fields.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_template.md
        """
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a UI page template object.")
            return UIPageTemplate.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = f"Invalid UI page template {operation} response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    def create_ui_page_template(self, template: UIPageTemplateCreate) -> JobDetails:
        """Create a data product or marketplace page template for the current tenant.

        Args:
            template: External ID, display name and YAML specification. Alation
                derives the page type from template.type in the YAML.

        Returns:
            Successful JobDetails with the created UIPageTemplate in result.

        Raises:
            UnsupportedPostBody: If template is not a UIPageTemplateCreate.
            InvalidPostBody: If the creation fields or YAML page type are invalid.
            ValueError: If Alation returns a malformed template.
            requests.HTTPError: If Alation rejects the request.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        validate_rest_payload(payload=[template], expected_types=(UIPageTemplateCreate,))
        body = template.generate_api_payload()
        LOGGER.info(f"Creating UI page template {template.external_id!r}.")
        response = self.post(url="/dps/integration/data-products/v1/templates/", body=body)
        created_template = self._parse_ui_page_template(response, "creation")
        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=created_template))

    def get_ui_page_templates(self, query_params: UIPageTemplateParams | None = None) -> list[UIPageTemplate]:
        """List UI page templates for the current tenant, newest first.

        Args:
            query_params: Optional filter for data product or marketplace pages.

        Returns:
            All matching templates in API order, or an empty list if none match.

        Raises:
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If the page type is unsupported or the response is malformed.
            requests.HTTPError: If Alation rejects the request.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        if query_params is not None and not isinstance(query_params, UIPageTemplateParams):
            message = "'query_params' must be a UIPageTemplateParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)

        params = query_params.generate_params_dict() if query_params is not None else None
        LOGGER.info("Fetching UI page templates for the current tenant.")
        response = self.get(
            url="/dps/integration/data-products/v1/templates/",
            query_params=params,
            pagination=False,
        )
        try:
            if not isinstance(response, list) or any(not isinstance(item, dict) for item in response):
                raise ValueError("Expected a list of UI page template objects.")
            return [UIPageTemplate.from_api_response(item) for item in response]
        except (TypeError, ValueError) as error:
            message = f"Invalid UI page templates response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    @staticmethod
    def _ui_page_template_path(external_id: str) -> str:
        """Build the path for reading, updating or deleting a UI page template.

        Args:
            external_id: External identifier assigned when creating the template.

        Returns:
            Relative API path with the external ID encoded as one segment.

        Raises:
            InvalidPostBody: If external_id is blank, a dot segment or not a string.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        if not isinstance(external_id, str) or not external_id.strip() or external_id in (".", ".."):
            message = "'external_id' must be a valid non-empty UI page template identifier."
            LOGGER.error(message)
            raise InvalidPostBody(message)

        encoded_external_id = quote(external_id, safe=":")
        return f"/dps/integration/data-products/v1/templates/{encoded_external_id}/"

    def get_ui_page_template(self, external_id: str) -> UIPageTemplate:
        """Fetch a UI page template by its external identifier.

        Args:
            external_id: The template's external_id from creation or listing.

        Returns:
            A UIPageTemplate with the original YAML, parsed layout and timestamps.

        Raises:
            InvalidPostBody: If external_id is blank, a dot segment or not a string.
            ValueError: If Alation returns a malformed template.
            requests.HTTPError: If Alation rejects the request, including HTTP 404
                for an unknown external ID.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_template.md
        """
        url = self._ui_page_template_path(external_id)
        LOGGER.info(f"Fetching UI page template {external_id!r}.")
        response = self.get(url=url, pagination=False)
        return self._parse_ui_page_template(response, "lookup")

    def update_ui_page_template(self, external_id: str, template: UIPageTemplateUpdate) -> JobDetails:
        """Rename a UI page template, replace its YAML layout or do both.

        Args:
            external_id: Immutable external identifier of the existing template.
            template: Changes to the display name or specification. Alation derives
                the page type from template.type in the replacement YAML.

        Returns:
            Successful JobDetails with the complete updated UIPageTemplate in result.

        Raises:
            InvalidPostBody: If the identifier, name or YAML specification is invalid.
            UnsupportedPostBody: If template is not a UIPageTemplateUpdate.
            ValueError: If Alation returns a malformed template.
            requests.HTTPError: If Alation rejects the update.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        url = self._ui_page_template_path(external_id)
        validate_rest_payload(payload=[template], expected_types=(UIPageTemplateUpdate,))
        body = template.generate_api_payload()
        LOGGER.info(f"Updating UI page template {external_id!r}.")
        response = self.put(url=url, body=body)
        updated_template = self._parse_ui_page_template(response, "update")
        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=updated_template))

    def delete_ui_page_template(self, external_id: str) -> JobDetails:
        """Delete a UI page template by its external identifier.

        Args:
            external_id: The template's external_id from creation or listing.

        Returns:
            Successful JobDetails with result set to None for HTTP 204.

        Raises:
            InvalidPostBody: If external_id is blank, a dot segment or not a string.
            TypeError: If the DELETE handler did not return a job dictionary.
            requests.HTTPError: If Alation rejects the deletion, including HTTP 422
                when a marketplace uses this template as its default for data products.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/delete_template.md
        """
        url = self._ui_page_template_path(external_id)
        LOGGER.info(f"Deleting UI page template {external_id!r}.")
        return self._parse_deletion_job(self.delete(url=url))

    def _agent_listing_path(self, marketplace_id: str, agent_ref: str) -> str:
        """Build the shared path for operations on an agent's marketplace listing.

        Args:
            marketplace_id: External identifier of the marketplace.
            agent_ref: UUID string identifying the agent.

        Returns:
            Relative API path with the encoded marketplace ID and canonical agent UUID.

        Raises:
            InvalidPostBody: If either identifier is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        try:
            agent_uuid = UUID(agent_ref)
        except (AttributeError, TypeError, ValueError) as error:
            message = "'agent_ref' must be a valid agent UUID string."
            LOGGER.error(message)
            raise InvalidPostBody(message) from error
        return f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/agent/{agent_uuid}/"

    def list_agent(self, marketplace_id: str, agent_ref: str, listing_action: ListingActionBody | None = None) -> JobDetails:
        """Publish an agent in a marketplace or request approval to publish it.

        Requires list_to_marketplace permission on the agent.
        If the marketplace has an approval workflow for listing, a workflow request is created and the listing takes effect once it is approved. 

        Args:
            marketplace_id: External identifier of the marketplace.
            agent_ref: UUID string identifying the agent.
            listing_action: Optional approval comment and workflow selection.
                None sends no request body and uses the marketplace defaults.

        Returns:
            JobDetails with an AgentListingApplyResponse in result for an immediate
            listing or an AgentListingWorkflowResponse when approval is pending.

        Raises:
            InvalidPostBody: If an identifier or the comment is invalid.
            UnsupportedPostBody: If listing_action has the wrong type.
            ValueError: If Alation returns a malformed listing response.
            requests.HTTPError: If Alation rejects the listing or cannot check standards.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        url = self._agent_listing_path(marketplace_id, agent_ref)
        body = None
        if listing_action is not None:
            validate_rest_payload(payload=[listing_action], expected_types=(ListingActionBody,))
            body = listing_action.generate_api_payload()

        LOGGER.info(f"Listing agent {agent_ref!r} in marketplace {marketplace_id!r}.")
        response = self.post(url=url, body=body)
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            result: AgentListingApplyResponse | AgentListingWorkflowResponse
            if "workflow_request_id" in response:
                if "agent_ref" in response or "status" in response:
                    raise ValueError("A pending approval cannot also include an applied listing.")
                result = AgentListingWorkflowResponse.from_api_response(response)
            else:
                result = AgentListingApplyResponse.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = f"Invalid agent listing response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=result, msg=result.message))

    @staticmethod
    def _parse_agent_listing_detail(response: object, operation: str) -> AgentListingDetail:
        """Validate a single listing returned by a collection, lookup or status update.

        Args:
            response: Decoded JSON returned by Alation.
            operation: Name of the operation to include in validation errors.

        Returns:
            AgentListingDetail with typed agent metadata and standards results.

        Raises:
            ValueError: If the listing or its nested fields are malformed.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
        """
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            return AgentListingDetail.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = f"Invalid agent listing {operation} response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    def get_agents(self, marketplace_id: str, query_params: AgentListingParams | None = None) -> list[AgentListingDetail]:
        """Fetch visible agent listings from a marketplace in API order.

        Alation omits deleted agents and agents the caller cannot view.
        Fetch all pages unless limit or offset is explicitly set.

        Args:
            marketplace_id: External identifier of the marketplace.
            query_params: Optional sort order, listing status and page bounds.
                Alation defaults to listed agents, most recently updated first.

        Returns:
            A list of AgentListingDetail objects with agent metadata and stored
            standards results, or an empty list when no visible agents match.

        Raises:
            InvalidPostBody: If the marketplace identifier is invalid.
            UnsupportedQueryParams: If query_params has the wrong model type.
            ValueError: If the filters, page bounds or response are invalid.
            requests.HTTPError: If any page request fails.
            requests.exceptions.RetryError: If the HTTP client's retries are exhausted.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        if query_params is not None and not isinstance(query_params, AgentListingParams):
            message = "'query_params' must be an AgentListingParams instance or None."
            LOGGER.error(message)
            raise UnsupportedQueryParams(message)

        params = query_params.generate_params_dict() if query_params is not None else {}
        paginate = self._paginate_when_unbounded(query_params)
        if paginate:
            params["limit"] = min(self.page_size, 1000)

        LOGGER.info(f"Fetching agent listings for marketplace {marketplace_id!r}.")
        listings: list[AgentListingDetail] = []
        # Alation can omit inaccessible agents from a page, so its visible row count can understate the next offset.
        for page in self._iter_offset_pages(
            url=f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/agent/",
            query_params=params,
            pagination=paginate,
            items_key="data",
            total_key="total",
            use_first_page_total=True,
            advance_by_limit=True,
        ):
            if not isinstance(page, dict) or not isinstance(page.get("data"), list):
                message = "Agent listings response 'data' must be a list."
                LOGGER.error(message)
                raise ValueError(message)
            if type(page.get("total")) is not int or page["total"] < 0:
                message = "Agent listings response 'total' must be a non-negative integer."
                LOGGER.error(message)
                raise ValueError(message)
            listings.extend(self._parse_agent_listing_detail(item, "collection") for item in page["data"])
        return listings

    def get_agent(self, marketplace_id: str, agent_ref: str) -> AgentListingDetail:
        """Fetch a single agent listing from a marketplace.

        Args:
            marketplace_id: External identifier of the marketplace.
            agent_ref: UUID string identifying the listed agent.

        Returns:
            AgentListingDetail with the listing status, timestamps, agent
            metadata and any stored standards evaluations.

        Raises:
            InvalidPostBody: If either identifier is invalid.
            ValueError: If Alation returns a malformed listing.
            requests.HTTPError: If the request fails. Alation returns HTTP 404
                when the agent no longer exists or the caller lacks view access.
            requests.exceptions.RetryError: If the HTTP client's retries are exhausted.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
        """
        url = self._agent_listing_path(marketplace_id, agent_ref)
        LOGGER.info(f"Fetching the listing for agent {agent_ref!r} in marketplace {marketplace_id!r}.")
        response = self.get(url=url, pagination=False)
        return self._parse_agent_listing_detail(response, "lookup")

    def update_agent_status(self, marketplace_id: str, agent_ref: str, status_update: AgentListingStatusUpdate) -> JobDetails:
        """Suspend or re-list an existing agent immediately, without an approval workflow.

        Requires list_to_marketplace permission on the agent. Marketplace standards
        determine the effective status when re-listing and cannot lift a manual suspension.

        Args:
            marketplace_id: External identifier of the marketplace.
            agent_ref: UUID string identifying the listed agent.
            status_update: Requested status of listed, warning or suspended.

        Returns:
            JobDetails with the updated AgentListingDetail in result, including
            the status applied by Alation and any stored standards evaluations.

        Raises:
            InvalidPostBody: If an identifier or the requested status is invalid.
            UnsupportedPostBody: If status_update is not an AgentListingStatusUpdate.
            ValueError: If Alation returns a malformed listing.
            requests.HTTPError: If Alation rejects the update or cannot check standards.
            requests.exceptions.RetryError: If the HTTP client's retries are exhausted.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        url = self._agent_listing_path(marketplace_id, agent_ref)
        validate_rest_payload(payload=[status_update], expected_types=(AgentListingStatusUpdate,))
        body = status_update.generate_api_payload()
        LOGGER.info(f"Requesting status {status_update.status!r} for agent {agent_ref!r} in marketplace {marketplace_id!r}.")
        response = self.put(url=url, body=body)
        listing = self._parse_agent_listing_detail(response, "status update")
        return JobDetails.from_api_response(self._map_request_success_to_job_details(response_data=listing))

    def remove_agent(self, marketplace_id: str, agent_ref: str, workflow_id: str | None = None) -> JobDetails:
        """Remove an agent's marketplace listing while keeping the agent itself.

        Requires list_to_marketplace permission on the agent. The listing
        stays in place while an unlisting request awaits approval.

        Args:
            marketplace_id: External identifier of the marketplace.
            agent_ref: UUID string identifying the listed agent.
            workflow_id: Optional UUID string selecting the unlisting workflow.
                Omit it to use the marketplace defaults.

        Returns:
            JobDetails with the API message in msg. The result is a MessageResponse
            for immediate removal or an AgentListingWorkflowResponse for pending approval.

        Raises:
            InvalidPostBody: If a marketplace, agent or workflow identifier is invalid.
            TypeError: If the DELETE handler did not return a job dictionary.
            ValueError: If Alation returns a malformed removal response.
            requests.HTTPError: If Alation rejects the request.
            requests.exceptions.RetryError: If the HTTP client's retries are exhausted.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        url = self._agent_listing_path(marketplace_id, agent_ref)
        query_params = None
        if workflow_id is not None:
            try:
                query_params = {"workflow_id": str(UUID(workflow_id))}
            except (AttributeError, TypeError, ValueError) as error:
                message = "'workflow_id' must be a valid workflow UUID string or None."
                LOGGER.error(message)
                raise InvalidPostBody(message) from error

        LOGGER.info(f"Requesting removal of agent {agent_ref!r} from marketplace {marketplace_id!r}.")
        job = self._parse_deletion_job(self.delete(url=url, query_params=query_params))
        try:
            if not isinstance(job.result, dict):
                raise ValueError("Expected a JSON object.")
            # Both response schemas forbid extra fields. Avoid silently dropping them.
            if "workflow_request_id" in job.result:
                job.result = AgentListingWorkflowResponse(**job.result)
            else:
                job.result = MessageResponse(**job.result)
        except (TypeError, ValueError) as error:
            message = f"Invalid agent listing removal response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

        job.msg = job.result.message
        return job

    def get_available_marketplace_filters(self, marketplace_id: str) -> AvailableMarketplaceFilters:
        """List every filter a marketplace admin can enable, including disabled filters.

        Requires permission to update marketplace.filters.

        Args:
            marketplace_id: External identifier of the marketplace.

        Returns:
            AvailableMarketplaceFilters: Effective mode and all filters in API order.
            In selected mode, each enabled filter's position gives its display order.

        Raises:
            InvalidPostBody: If the marketplace identifier is invalid.
            ValueError: If the response is malformed.
            requests.HTTPError: If Alation rejects the request.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        encoded_marketplace_id = self._encode_marketplace_id(marketplace_id)
        LOGGER.info(f"Fetching available filters for marketplace {marketplace_id!r}.")
        response = self.get(
            url=f"/dps/integration/data-products/v1/marketplace/{encoded_marketplace_id}/filter-options/available",
            pagination=False,
        )
        try:
            if not isinstance(response, dict):
                raise ValueError("Expected a JSON object.")
            return AvailableMarketplaceFilters.from_api_response(response)
        except (TypeError, ValueError) as error:
            message = f"Invalid available marketplace filters response: {error}"
            LOGGER.error(message)
            raise ValueError(message) from error

    def get_marketplace_filter_options(self, marketplace_id: str) -> MarketplaceFilterOptions:
        """Get the filter groups enabled for a marketplace, in display order.

        Args:
            marketplace_id: External identifier of the marketplace to browse.

        Returns:
            Enabled groups with their options, and the deprecated badge and owner lists.

        Raises:
            InvalidPostBody: If marketplace_id is empty or None.
            ValueError: If the response is not an object or contains an unsupported filter group.
            requests.HTTPError: If the API request fails.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        LOGGER.info("Fetching filter options for marketplace '%s'.", marketplace_id)
        response = self.get(
            url=f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/filter-options/",
            pagination=False,
        )
        if not isinstance(response, dict):
            message = "Marketplace filter options response must be an object."
            LOGGER.error(message)
            raise ValueError(message)
        return MarketplaceFilterOptions.from_api_response(response)

    def get_published_data_products(
        self,
        marketplace_id: str,
        query_params: PublishedDataProductParams | None = None,
    ) -> list[DataProductWithMarketplaceInfo]:
        """List the data products published in a particular marketplace.

        All result pages are fetched unless query_params explicitly sets a limit
        or offset.

        Args:
            marketplace_id (str): Non-empty identifier of the marketplace to browse.
            query_params: Optional pagination, badge, owner, and pick-list filters.
                Set count=True to request marketplace page-visit totals. Alation
                matches any value within a filter and combines different filters.

        Returns:
            list[DataProductWithMarketplaceInfo]: Published products with any
            marketplace context and page-visit totals supplied by the API. Returns
            an empty list if no products are found.

        Raises:
            InvalidPostBody: If marketplace_id is empty or None.
            UnsupportedQueryParams: If query_params is the wrong model type.
            requests.HTTPError: If the API request fails, including invalid filters.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/list_published_data_products
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        validate_query_params(query_params, PublishedDataProductParams)
        params = query_params.generate_params_dict() if query_params else None
        paginate = self._paginate_when_unbounded(query_params)

        LOGGER.info("Fetching published data products for marketplace '%s'.", marketplace_id)
        response = self.get(
            url=f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/data-product/",
            query_params=params,
            pagination=paginate,
        )

        if response:
            return [DataProductWithMarketplaceInfo.from_api_response(item) for item in response]
        return []

    def get_published_data_product(
        self,
        marketplace_id: str,
        product_id: str,
    ) -> DataProductWithMarketplaceInfo:
        """Retrieve a published product and its context within a marketplace.

        Args:
            marketplace_id (str): Non-empty identifier of the marketplace containing
                the published product.
            product_id (str): Non-empty identifier of the published data product.

        Returns:
            DataProductWithMarketplaceInfo: Published product details with any
            marketplace context, such as badges, supplied by the API.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/get_published_data_product
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        self._validate_identifier(product_id, "product_id")

        LOGGER.info(
            "Fetching published data product '%s' from marketplace '%s'.",
            product_id,
            marketplace_id,
        )
        response = self.get(
            url=f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/data-product/{product_id}/",
            pagination=False,
        )
        return DataProductWithMarketplaceInfo.from_api_response(response)

    def publish_data_product(
        self,
        marketplace_id: str,
        product_id: str,
        query_params: DataProductPublishParams | None = None,
    ) -> JobDetails:
        """Publish a data product in a particular marketplace.

        Args:
            marketplace_id (str): Non-empty identifier of the target marketplace.
            product_id (str): Non-empty identifier of the product to publish.
            query_params (DataProductPublishParams, optional): Version to publish.
                Defaults to None to let the API choose the version.

        Returns:
            JobDetails: Operation status with a DataProductPublicationResponse in
            result containing the API message and approval workflow request ID.
            Publication takes effect after the workflow request is approved.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/publish_data_product
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        self._validate_identifier(product_id, "product_id")
        validate_query_params(query_params, DataProductPublishParams)
        params = query_params.generate_params_dict() if query_params else None

        LOGGER.info("Publishing data product '%s' into marketplace '%s'.", product_id, marketplace_id)
        response = self.post(
            url=f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/data-product/{product_id}/",
            body={},
            query_params=params,
        )
        mapped_response = self._map_request_success_to_job_details(response_data=response)
        return self._parse_publication_job(mapped_response)

    def update_published_data_product(
        self,
        marketplace_id: str,
        product_id: str,
        query_params: DataProductPublishParams | None = None,
    ) -> JobDetails:
        """Update which version of a product is published in a marketplace.

        Args:
            marketplace_id (str): Non-empty identifier of the marketplace containing
                the published product.
            product_id (str): Non-empty identifier of the product to update.
            query_params (DataProductPublishParams, optional): Version to publish
                in place of the current version. Defaults to None to let the API
                choose the version.

        Returns:
            JobDetails: Operation status with a DataProductPublicationResponse in
            result containing the API message and approval workflow request ID.
            The new version appears in the marketplace only
            after the workflow request is approved.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/update_published_data_product

        Note: Once you call this endpoint successfully, an approval request workflow will be triggered. This one has to be
        approved and only then the new data product version will show up in the data marketplace.
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        self._validate_identifier(product_id, "product_id")
        validate_query_params(query_params, DataProductPublishParams)
        params = query_params.generate_params_dict() if query_params else None

        LOGGER.info(
            "Updating published data product '%s' in marketplace '%s'.",
            product_id,
            marketplace_id,
        )
        response = self.put(
            url=f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/data-product/{product_id}/",
            body={},
            query_params=params,
        )
        mapped_response = self._map_request_success_to_job_details(response_data=response)
        return self._parse_publication_job(mapped_response)

    def unpublish_data_product(self, marketplace_id: str, product_id: str) -> JobDetails:
        """Remove a product's publication from a particular marketplace.

        Args:
            marketplace_id (str): Non-empty identifier of the marketplace from
                which to remove the product.
            product_id (str): Non-empty identifier of the product to unpublish.

        Returns:
            JobDetails: Operation status with a DataProductPublicationResponse in
            result containing the API message and approval workflow request ID.
            Empty response bodies produce a result with None-valued fields.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/unpublish_data_product

        Note: Once you call this endpoint successfully, an approval request workflow will be triggered. This one has to be
        approved and only then the data product will be unpublished from the data marketplace.
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        self._validate_identifier(product_id, "product_id")

        LOGGER.info("Unpublishing data product '%s' from marketplace '%s'.", product_id, marketplace_id)
        response = self.delete(
            url=f"/dps/integration/data-products/v1/marketplace/{marketplace_id}/data-product/{product_id}/",
        )
        if not isinstance(response, dict):
            raise TypeError(f"Expected a dictionary, got {type(response).__name__}")
        else:
            return self._parse_publication_job(response)

    def check_data_product_against_standards(self, data_product_check: DataProductCheck) -> list[DataProductCheckResultItem]:
        """Evaluate a data product specification against supplied standards.

        Args:
            data_product_check (DataProductCheck): Product specification and a
                non-empty list of standards to evaluate. Supply marketplace_id
                and product_id to look up stored domains or custom fields.
                Template pick-list standards can supply oneOf alongside the x- key.

        Returns:
            list[DataProductCheckResultItem]: Parsed evaluation results containing
            each standard's key, check, type, pass status, and explanation in
            submission order. Returns an empty list if the API response is empty.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/check_data_product#check-a-data-product-against-standards
        """
        if data_product_check is None:
            raise InvalidPostBody("'data_product_check' is required for the Data Products request.")

        validate_rest_payload(payload=[data_product_check], expected_types=(DataProductCheck,))
        payload = data_product_check.generate_api_payload()

        LOGGER.info("Checking data product against supplied standards.")
        response = self.post(
            url="/dps/integration/data-products/v1/data-product-check/",
            body=payload,
        )

        if response:
            if not isinstance(response, dict):
                raise TypeError(f"Expected a dictionary, got {type(response).__name__}")
            else:
                # Note: Do not use `evaluation` since this got deprecated
                evaluations = response.get("evaluations")
                if not isinstance(evaluations, list):
                    raise ValueError(f"Expected 'evaluations' to be a list, got {type(evaluations).__name__}")
                else:
                    result = [DataProductCheckResultItem.from_api_response(item) for item in evaluations]

            return result
        return []

    def search_data_products_in_marketplace(
        self,
        marketplace_id: str,
        search_query: DataProductSearchQuery,
    ) -> DataProductSearchResponse:
        """Find data products in a marketplace using a natural-language query.

        Args:
            marketplace_id (str): Non-empty identifier of the marketplace to search.
            search_query (DataProductSearchQuery): Search payload whose user_query
                contains the natural-language description of the desired products.

        Returns:
            DataProductSearchResponse: Search identifier and matching results.
            Each result contains a product with any marketplace context and a
            suggestion. The results list is empty if no products are found.

        Raises:
            ValueError: If the API response is not an object containing a results list.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/search/data_product_marketplace_search#search-for-data-products-in-a-marketplace
        """
        self._validate_identifier(marketplace_id, "marketplace_id")
        if search_query is None:
            raise InvalidPostBody("'search_query' is required for the Data Products request.")

        validate_rest_payload(payload=[search_query], expected_types=(DataProductSearchQuery,))
        payload = search_query.generate_api_payload()

        LOGGER.info("Searching data products inside marketplace '%s'.", marketplace_id)
        response = self.post(
            url=f"/dps/integration/data-products/v1/search-internally/{marketplace_id}/",
            body=payload,
        )

        if not isinstance(response, dict) or not isinstance(response.get("results"), list):
            LOGGER.error("Marketplace search response must contain a 'results' list.")
            raise ValueError("Marketplace search response must be a dictionary containing a 'results' list.")

        return DataProductSearchResponse.from_api_response(response)

    def get_permissions(
        self,
        query_params: DataProductPermissionParams | None = None,
    ) -> list[DataProductPermission]:
        """List configured Data Products permissions with optional subject and object filters.

        Args:
            query_params (DataProductPermissionParams, optional): Filters for
                subject type and ID, object type and ID, and role. Subject type
                and ID must be supplied together, as must object type and ID.
                Defaults to None to retrieve permissions without these filters.

        Returns:
            list[DataProductPermission]: Matching permission assignments, each
            identifying a subject, object, and role. Returns an empty list if no
            permissions are found.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/list_permissions
        """
        validate_query_params(query_params, DataProductPermissionParams)
        params = query_params.generate_params_dict() if query_params else None

        LOGGER.info("Fetching data product permissions.")
        response = self.get(
            url="/dps/integration/data-products/v1/data-products/permissions/",
            query_params=params,
            pagination=False,
        )

        if response:
            return [DataProductPermission.from_api_response(item) for item in response]
        return []

    def create_permission(self, permission: DataProductPermission) -> JobDetails:
        """Assign a Data Products role to a subject for a particular object.

        Args:
            permission (DataProductPermission): Permission assignment containing
                subject_type, subject_id, object_type, object_id, and role.

        Returns:
            JobDetails: Creation status with any API response stored in result.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/create_permission
        """
        if permission is None:
            raise InvalidPostBody("'permission' is required for the Data Products request.")

        validate_rest_payload(payload=[permission], expected_types=(DataProductPermission,))
        payload = permission.generate_api_payload()

        LOGGER.info("Creating a data product permission.")
        response = self.post(
            url="/dps/integration/data-products/v1/data-products/permissions/",
            body=payload,
        )
        mapped_response = self._map_request_success_to_job_details(response if response else None)
        return JobDetails.from_api_response(mapped_response)

    def update_permission(self, permission: DataProductPermission) -> JobDetails:
        """Update a Data Products permission assignment for a subject and object.

        Args:
            permission (DataProductPermission): Permission assignment containing
                subject_type, subject_id, object_type, object_id, and the role
                to submit for the update.

        Returns:
            JobDetails: Update status with any API response stored in result.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/update_permission
        """
        if permission is None:
            raise InvalidPostBody("'permission' is required for the Data Products request.")

        validate_rest_payload(payload=[permission], expected_types=(DataProductPermission,))
        payload = permission.generate_api_payload()

        LOGGER.info("Updating a data product permission.")
        response = self.put(
            url="/dps/integration/data-products/v1/data-products/permissions/",
            body=payload,
        )
        mapped_response = self._map_request_success_to_job_details(response if response else None)
        return JobDetails.from_api_response(mapped_response)

    def delete_permission(self, permission: DataProductPermission) -> JobDetails:
        """Remove a Data Products permission assignment from a subject.

        Args:
            permission (DataProductPermission): Assignment to remove, identified
                by subject_type, subject_id, object_type, object_id, and role.

        Returns:
            JobDetails: Deletion status and any response message from the API.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/delete_permission
        """
        if permission is None:
            raise InvalidPostBody("'permission' is required for the Data Products request.")

        validate_rest_payload(payload=[permission], expected_types=(DataProductPermission,))
        payload = permission.generate_api_payload()

        LOGGER.info("Deleting a data product permission.")
        response = self.delete(
            url="/dps/integration/data-products/v1/data-products/permissions/",
            body=payload,
        )
        if not isinstance(response, dict):
            raise TypeError("Expected response to be a dict, received {}".format(type(response)))
        return JobDetails.from_api_response(response)

    def get_user_permissions(self) -> list[DataProductPermission]:
        """Retrieve the authenticated user's effective Data Products permissions.

        Args:
            None: Uses the access token configured on this client.

        Returns:
            list[DataProductPermission]: Effective permission assignments for the
            authenticated user. Returns an empty list if no permissions are found.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/permissions/get_user_permissions
        """
        LOGGER.info("Fetching effective data product permissions for the authenticated user.")
        response = self.get(
            url="/dps/integration/data-products/v1/data-products/check-permissions/",
            pagination=False,
        )

        if response:
            return [DataProductPermission.from_api_response(item) for item in response]
        return []
