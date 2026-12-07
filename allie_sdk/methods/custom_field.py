"""Alation REST API Custom Field Methods."""

import logging
import requests
import urllib.parse

from ..core.async_handler import AsyncHandler
from ..core.custom_exceptions import validate_query_params, validate_rest_payload
from ..models.custom_field_model import *
from ..models.job_model import *

LOGGER = logging.getLogger("allie_sdk_logger")
_CUSTOM_FIELD_VALUES_PATH = "/integration/v2/custom_field_value/"
_MAX_CUSTOM_FIELD_VALUES_BATCH_SIZE = 10000


class AlationCustomField(AsyncHandler):
    """Alation REST API Custom Field Methods."""

    def __init__(self, access_token: str, session: requests.Session, host: str):
        """Creates an instance of the CustomField object.

        Args:
            access_token (str): Alation REST API Access Token.
            session (requests.Session): Python requests common session.
            host (str): Alation URL.

        """
        super().__init__(access_token, session, host)

        self.access_token = access_token
        self.host = host
        self.session = session

    def get_custom_fields(self, query_params: CustomFieldParams = None) -> list[CustomField]:
        """Get the details of all Alation Custom Fields.

        Args:
            query_params (CustomFieldParams): REST API Get Filter Values.

        Returns:
            list: Alation Custom Fields

        Raises:
            requests.HTTPError: If the API returns a non-success status code.
        """
        validate_query_params(query_params, CustomFieldParams)
        params = query_params.generate_params_dict() if query_params else None
        
        custom_fields = self.get('/integration/v2/custom_field/', query_params=params)
        return [CustomField.from_api_response(custom_field) for custom_field in custom_fields]

    def get_custom_field_values(self, query_params: CustomFieldValueParams | None = None) -> list[CustomFieldValue]:
        """List the custom field values displayed in the Alation catalog.

        https://developer.alation.com/dev/reference/getcustomfieldvalues

        Args:
            query_params: Filters to apply to the returned custom field values.

        Returns:
            list: Alation Custom Field Values

        Raises:
            requests.HTTPError: If the API returns a non-success status code.
        """
        validate_query_params(query_params, CustomFieldValueParams)
        params = query_params.generate_params_dict() if query_params else None
        
        custom_field_values = self.get(_CUSTOM_FIELD_VALUES_PATH, query_params=params)
        return [CustomFieldValue.from_api_response(value) for value in custom_field_values]

    def get_a_builtin_custom_field(self, field_name: str) -> CustomField:
        """Get the details of a Builtin Alation Custom Field.

        Args:
            field_name (str): Name of the Builtin Custom Field.

        Returns:
            CustomField: Alation Custom Field

        Raises:
            requests.HTTPError: If the API returns a non-success status code.
        """
        url_parsed_name = urllib.parse.quote(field_name)
        
        builtin_details = self.get(f'/integration/v2/custom_field/builtin/{url_parsed_name}/')
        return CustomField.from_api_response(builtin_details)

    def get_a_custom_field(self, field_id: int) -> CustomField:
        """Get the details of an Alation Custom Field.

        Args:
            field_id (int): ID of the Alation Custom Field.

        Returns:
            CustomField: Alation Custom Field

        Raises:
            requests.HTTPError: If the API returns a non-success status code.
        """
        field_details = self.get(f'/integration/v2/custom_field/{field_id}/')
        return CustomField.from_api_response(field_details)

    def post_custom_fields(self, custom_fields: list[CustomFieldItem]) -> list[JobDetailsCustomFieldPost]:
        """Post (Create) Alation Custom Fields.

        Args:
            custom_fields (list): Alation Custom Fields to be created.

        Returns:
            List of JobDetailsCustomFieldPost: Status report of the executed background jobs

        Raises:
            requests.HTTPError: If the API returns a non-success status code.
        """
        item: CustomFieldItem
        validate_rest_payload(custom_fields, expected_types = (CustomFieldItem,))
        payload = [item.generate_api_post_payload() for item in custom_fields]
        
        async_results = self.async_post('/integration/v2/custom_field/', payload)
        return [JobDetailsCustomFieldPost.from_api_response(item) for item in async_results]

    def put_custom_field_values(
        self,
        custom_field_values: list[CustomFieldValueItem],
        batch_size: int | None = _MAX_CUSTOM_FIELD_VALUES_BATCH_SIZE,
        *,
        synchronous: bool = False,
    ) -> list[JobDetails]:
        """Insert or update Alation custom field values, using background jobs by default.

        https://developer.alation.com/dev/reference/putcustomfieldvaluesasync
        https://developer.alation.com/dev/reference/putcustomfieldvalues

        Args:
            custom_field_values: Custom field values to insert or update.
            batch_size: Requested objects per PUT request, capped at 10,000.
                Use None to use the SDK's standard page size.
            synchronous: Use the synchronous endpoint when True.

        Returns:
            Background job details or, for synchronous updates, one JobDetails per
            request with Alation's insert and update statistics in its result.

        Raises:
            ValueError: If batch_size is negative.
            requests.HTTPError: If the API returns a non-success status code.
        """
        batch_size = min(batch_size or self.page_size, _MAX_CUSTOM_FIELD_VALUES_BATCH_SIZE)
        if batch_size < 1:
            message = "batch_size must be positive."
            LOGGER.error(message)
            raise ValueError(message)

        validate_rest_payload(custom_field_values, (CustomFieldValueItem,))
        payload = [item.generate_api_put_payload() for item in custom_field_values]
        if synchronous:
            return [
                JobDetails(status="successful", result=self.put(_CUSTOM_FIELD_VALUES_PATH, body=batch))
                for batch in self._batch_objects(payload, batch_size)
            ]

        async_results = self.async_put(f"{_CUSTOM_FIELD_VALUES_PATH}async/", payload, batch_size)
        return [JobDetails.from_api_response(item) for item in async_results]
