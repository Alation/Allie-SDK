"""Test the Alation REST API Relational Integration Methods."""
import pytest
from requests_mock import Mocker

from allie_sdk.methods.rdbms import *
from allie_sdk.core.custom_exceptions import InvalidPostBody
from allie_sdk.models.custom_field_model import CustomFieldStringValue

class TestRDBMS:

    def setup_method(self):
        self.mock_user = AlationRDBMS(
            access_token='test',
            session=requests.session(),
            host='https://test.com'
        )

    
    @pytest.mark.parametrize(
        ("resource", "method_name"),
        [("schema", "get_schemas"), ("table", "get_tables"), ("column", "get_columns")],
    )
    def test_get_source_tag_custom_fields(self, requests_mock: Mocker, resource: str, method_name: str) -> None:
        """Check empty, populated, and legacy source tags through each relational GET.

        Args:
            requests_mock: HTTP request mock.
            resource: Alation resource path segment.
            method_name: SDK getter to call.

        Returns:
            None.
        """
        requests_mock.get(
            f"/integration/v2/{resource}/",
            json=[{
                "id": 1,
                "custom_fields": [
                    {"field_id": 101, "value": "", "applied_without_value": True},
                    {"field_id": 102, "value": [], "applied_without_value": True},
                    {"field_id": 103, "value": ["Internal", "Restricted"], "applied_without_value": True},
                    {"field_id": 104, "value": "Internal"},
                    {"field_id": 105, "value": None, "source_tag_applied_state": "applied_without_value"},
                    {"field_id": 106, "value": ""},
                ],
            }],
        )

        [catalog_object] = getattr(self.mock_user, method_name)()
        fields = catalog_object.custom_fields

        assert [item.value for item in fields] == [
            CustomFieldStringValue(value=""),
            [],
            [CustomFieldStringValue(value="Internal"), CustomFieldStringValue(value="Restricted")],
            CustomFieldStringValue(value="Internal"),
            None,
            "",
        ]
        assert [item.applied_without_value for item in fields] == [True, True, True, None, None, None]
        assert [item.source_tag_applied_state for item in fields] == [None, None, None, None, "applied_without_value", None]

    def test_success_get_schemas(self, requests_mock):

        mock_params = SchemaParams()
        mock_params.id.add(5)
        success_response = [
            {
                "id": 5,
                "name": "SUPERSTORE.PUBLIC",
                "title": "Superstore EDW",
                "description": "Test Description",
                "ds_id": 6,
                "key": "6.SUPERSTORE.PUBLIC",
                "url": "/schema/5/",
                "custom_fields": [
                    {
                        "value": [
                            {"otype": "user", "oid": 11},
                            {"otype": "user", "oid": 2},
                            {"otype": "user", "oid": 25},
                            {"otype": "user", "oid": 19},
                            {"otype": "user", "oid": 24}
                        ],
                        "field_id": 8,
                        "field_name": "Steward"
                    }
                ],
                "db_comment": None
            }
        ]
        success_schemas = [Schema.from_api_response(item) for item in success_response]
        requests_mock.register_uri('GET', '/integration/v2/schema/?id=5', json=success_response)
        schemas = self.mock_user.get_schemas(mock_params)

        assert success_schemas == schemas

    def test_success_get_schemas_with_common_query_params(self, requests_mock):

        mock_params = SchemaParams(
            order_by="name",
            fields="id,name",
            exclude_deleted_ref=True
        )
        success_response = [
            {
                "id": 5,
                "name": "SUPERSTORE.PUBLIC",
                "title": "Superstore EDW",
                "description": "Test Description",
                "ds_id": 6,
                "key": "6.SUPERSTORE.PUBLIC",
                "url": "/schema/5/",
                "custom_fields": [],
                "db_comment": None
            }
        ]
        success_schemas = [Schema.from_api_response(item) for item in success_response]
        requests_mock.register_uri(
            "GET",
            "/integration/v2/schema/?order_by=name&fields=id%2Cname&exclude_deleted_ref=True",
            json=success_response
        )

        schemas = self.mock_user.get_schemas(mock_params)

        assert success_schemas == schemas

    
    def test_failed_get_schemas(self, requests_mock):

        failed_response = {
            "detail": "Invalid query parameters: [ids]",
            "code": "400006"
        }
        requests_mock.register_uri('GET', '/integration/v2/schema/', json=failed_response, status_code=400)
        
        # The method should now raise an HTTPError for non-200 status codes
        with pytest.raises(requests.exceptions.HTTPError):
            self.mock_user.get_schemas()

    
    def test_success_post_schemas(self, requests_mock):

        mock_schema = SchemaItem()
        mock_schema.key = '1.schema.test'
        mock_schema.title = 'Test Title'
        mock_schema.description = 'Test Description'
        mock_schema_list = [mock_schema]

        async_response = {
            "job_id": 1
        }
        job_response = {
            "status": "successful",
            "msg": "Job finished in 0.335952 seconds at 2023-11-30 15:55:16.125679+00:00",
            "result": [
                {
                    "response": "Upserted 2 schema objects.",
                    "mapping": [
                        {"id": 17, "key": "9.sales"},
                        {"id": 18, "key": "9.human_resources"}
                    ],
                    "errors": []
                }
            ]
        }
        requests_mock.register_uri('POST', '/integration/v2/schema/?ds_id=1', json=async_response)
        requests_mock.register_uri('GET', '/api/v1/bulk_metadata/job/?id=1', json=job_response)
        async_result = self.mock_user.post_schemas(1, mock_schema_list)

        input_transformed = [JobDetailsRdbms(**job_response)]
        # assert async_result
        assert input_transformed == async_result

    
    def test_failed_post_schemas(self, requests_mock):
        mock_schema = SchemaItem()
        mock_schema.key = '1.schema.test'
        mock_schema.title = 'Test Title'
        mock_schema.description = 'Test Description'
        mock_schema_list = [mock_schema]

        failed_response = {
            "detail": "Incorrect input data. Please fix the errors and post the data.",
            "errors": [
                {
                    "key": [
                        "400068: API Key is a required input"
                    ]
                }
            ],
            "code": "400010"
        }
        requests_mock.register_uri('POST', '/integration/v2/schema/?ds_id=1',
                      json=failed_response, status_code=400)
        
        # Now we expect an HTTPError to be raised
        with pytest.raises(requests.exceptions.HTTPError) as context:
            self.mock_user.post_schemas(ds_id=1, schemas=mock_schema_list)

        # Verify the error response contains expected information
        assert context.value.response.status_code == 400

    
    def test_success_patch_schemas(self, requests_mock):

        schemas = [
            SchemaPatchItem(
                id=1,
                title='Updated Schema Title',
                description='Updated description for schema',
                db_comment='New database comment'
            )
        ]

        async_response = {
            "job_id": 27808
        }

        requests_mock.register_uri(
            method='PATCH',
            url='/integration/v2/schema/?ds_id=1',
            json=async_response,
            status_code=202
        )

        job_api_response = {
            "status": "successful",
            "msg": "Job finished in 5.01234 seconds at 2023-11-30 16:15:20.000000+00:00",
            "result": [
                {
                    "response": "Updated 1 schema objects.",
                    "mapping": [
                        {"id": 1, "key": "1.ORDERS"}
                    ],
                    "errors": []
                }
            ]
        }

        requests_mock.register_uri(
            method='GET',
            url='/api/v1/bulk_metadata/job/?id=27808',
            json=job_api_response
        )

        async_result = self.mock_user.patch_schemas(
            ds_id=1,
            schemas=schemas
        )

        expected_result = [
            JobDetailsRdbms(
                status="successful",
                msg="Job finished in 5.01234 seconds at 2023-11-30 16:15:20.000000+00:00",
                result=[
                    JobDetailsRdbmsResult(
                        response="Updated 1 schema objects.",
                        mapping=[
                            JobDetailsRdbmsResultMapping(
                                id=1,
                                key="1.ORDERS"
                            )
                        ],
                        errors=[]
                    )
                ]
            )
        ]

        assert expected_result == async_result

    
    def test_failed_patch_schemas(self, requests_mock):
        mock_schema = SchemaPatchItem()
        mock_schema_list = [mock_schema]

        with pytest.raises(InvalidPostBody) as context:
            self.mock_user.patch_schemas(ds_id=1, schemas=mock_schema_list)

        assert "'id' or 'key' is a required field for Schema PATCH payload body" in str(context.value)
        assert requests_mock.called is False

    
    def test_success_get_tables(self, requests_mock):

        mock_params = TableParams()
        mock_params.id.add(93)
        success_response = [
            {
                "id": 93,
                "name": "SALES_TARGETS",
                "title": "Sales Targets",
                "description": "Test Description",
                "ds_id": 6,
                "key": "6.SUPERSTORE.PUBLIC.SALES_TARGETS",
                "url": "/table/93/",
                "custom_fields": [
                    {
                        "value": [
                            {"otype": "user", "oid": 21},
                            {"otype": "user", "oid": 11},
                            {"otype": "user", "oid": 2},
                            {"otype": "user", "oid": 25}
                        ],
                        "field_id": 8,
                        "field_name": "Steward"
                    }
                ],
                "table_type": "TABLE",
                "schema_id": 5,
                "schema_name": "SUPERSTORE.PUBLIC",
                "base_table_key": None,
                "sql": None,
                "partition_columns": [],
                "partition_definition": None,
                "table_comment": "Superstore Sales Target Data"
            }
        ]
        success_tables = [Table.from_api_response(item) for item in success_response]
        requests_mock.register_uri('GET', '/integration/v2/table/?id=93', json=success_response)
        tables = self.mock_user.get_tables(mock_params)

        assert success_tables == tables

    def test_success_get_tables_with_common_query_params(self, requests_mock):

        mock_params = TableParams(
            order_by="id",
            values="id,name",
            exclude_deleted_ref=True
        )
        success_response = [
            {
                "id": 93,
                "name": "SALES_TARGETS",
                "title": "Sales Targets",
                "description": "Test Description",
                "ds_id": 6,
                "key": "6.SUPERSTORE.PUBLIC.SALES_TARGETS",
                "url": "/table/93/",
                "custom_fields": [],
                "table_type": "TABLE",
                "schema_id": 5,
                "schema_name": "SUPERSTORE.PUBLIC",
                "base_table_key": None,
                "sql": None,
                "partition_columns": [],
                "partition_definition": None,
                "table_comment": "Superstore Sales Target Data"
            }
        ]
        success_tables = [Table.from_api_response(item) for item in success_response]
        requests_mock.register_uri(
            "GET",
            "/integration/v2/table/?order_by=id&values=id%2Cname&exclude_deleted_ref=True",
            json=success_response
        )

        tables = self.mock_user.get_tables(mock_params)

        assert success_tables == tables

    
    def test_failed_get_tables(self, requests_mock):

        failed_response = {
            "detail": "Invalid query parameters: [ids]",
            "code": "400006"
        }
        requests_mock.register_uri('GET', '/integration/v2/table/', json=failed_response, status_code=400)
        
        # The method should now raise an HTTPError for non-200 status codes
        with pytest.raises(requests.exceptions.HTTPError):
            self.mock_user.get_tables()

    
    def test_success_post_tables(self, requests_mock):

        mock_table = TableItem()
        mock_table.key = '1.schema.test'
        mock_table.title = 'Test Title'
        mock_table.description = 'Test Description'
        mock_table_list = [mock_table]

        async_response = {
            "job_id": 1
        }

        job_response = {
            "status": "successful",
            "msg": "Job finished in 1.94582 seconds at 2023-11-30 16:09:48.515164+00:00",
            "result": [
                {
                    "response": "Upserted 8 table objects.",
                    "mapping": [
                        {"id": 1049, "key": "9.sales.returns"},
                        {"id": 1048, "key": "9.sales.sales_commissions"},
                        {"id": 1047, "key": "9.sales.orders"},
                        {"id": 1046, "key": "9.sales.sales_targets"},
                        {"id": 1053, "key": "9.human_resources.salaries"},
                        {"id": 1052, "key": "9.human_resources.titles"},
                        {"id": 1051, "key": "9.human_resources.employees"},
                        {"id": 1050, "key": "9.sales.executive_reporting"}
                    ],
                    "errors": []
                }
            ]
        }

        requests_mock.register_uri('POST', '/integration/v2/table/?ds_id=1', json=async_response)
        requests_mock.register_uri('GET', '/api/v1/bulk_metadata/job/?id=1', json=job_response)
        async_result = self.mock_user.post_tables(1, mock_table_list)

        input_transformed = [JobDetailsRdbms(**job_response)]
        # assert async_result
        assert input_transformed == async_result

    
    def test_failed_post_tables(self, requests_mock):
        mock_table = TableItem()
        mock_table.key = '1.schema.test'
        mock_table.title = 'Test Title'
        mock_table.description = 'Test Description'
        mock_table_list = [mock_table]

        failed_response = {
            "detail": "Incorrect input data. Please fix the errors and post the data.",
            "errors": [
                {
                    "key": [
                        "400068: API Key is a required input"
                    ]
                }
            ],
            "code": "400010"
        }
        requests_mock.register_uri('POST', '/integration/v2/table/?ds_id=1',
                      json=failed_response, status_code=400)
        
        # Now we expect an HTTPError to be raised
        with pytest.raises(requests.exceptions.HTTPError) as context:
            self.mock_user.post_tables(ds_id=1, tables=mock_table_list)

        # Verify the error response contains expected information
        assert context.value.response.status_code == 400

    
    def test_success_patch_tables(self, requests_mock):

        tables = [
            TablePatchItem(
                id=1,
                title='Updated Table Title',
                description='Updated Table Description',
                table_comment='Updated comment'
            )
        ]

        async_response = {
            "job_id": 27810
        }

        requests_mock.register_uri(
            method='PATCH',
            url='/integration/v2/table/?ds_id=1',
            json=async_response,
            status_code=202
        )

        job_api_response = {
            "status": "successful",
            "msg": "Job finished in 5.000000 seconds at 2023-11-30 16:21:37.152796+00:00",
            "result": [
                {
                    "response": "Updated 1 table objects.",
                    "mapping": [
                        {"id": 1, "key": "1.schema.table"}
                    ],
                    "errors": []
                }
            ]
        }

        requests_mock.register_uri(
            method='GET',
            url='/api/v1/bulk_metadata/job/?id=27810',
            json=job_api_response
        )

        async_result = self.mock_user.patch_tables(
            ds_id=1,
            tables=tables
        )

        expected_result = [
            JobDetailsRdbms(
                status="successful",
                msg="Job finished in 5.000000 seconds at 2023-11-30 16:21:37.152796+00:00",
                result=[
                    JobDetailsRdbmsResult(
                        response="Updated 1 table objects.",
                        mapping=[
                            JobDetailsRdbmsResultMapping(
                                id=1,
                                key="1.schema.table"
                            )
                        ],
                        errors=[]
                    )
                ]
            )
        ]

        assert expected_result == async_result

    
    def test_failed_patch_tables(self, requests_mock):
        mock_table = TablePatchItem()
        mock_table_list = [mock_table]

        with pytest.raises(InvalidPostBody) as context:
            self.mock_user.patch_tables(ds_id=1, tables=mock_table_list)

        assert "'id' or 'key' is a required field for Table PATCH payload body" in str(context.value)
        assert requests_mock.called is False

    
    def test_success_get_columns(self, requests_mock):

        mock_params = ColumnParams()
        mock_params.id.add(1613)
        success_response = [
            {
                "id": 1613,
                "name": "CUSTOMER_NAME",
                "title": "Customer Name",
                "description": "<p>This is the customer name</p>",
                "ds_id": 6,
                "key": "6.SUPERSTORE.PUBLIC.SUPERSTORE_REPORTING.CUSTOMER_NAME",
                "url": "/attribute/1613/",
                "custom_fields": [
                    {
                        "value": [{"otype": "user", "oid": 18}],
                        "field_id": 8,
                        "field_name": "Steward"
                    },
                    {
                        "value": "PII",
                        "field_id": 10087,
                        "field_name": "PII (Personally Identifiable Information)"
                    },
                    {
                        "value": "PCI",
                        "field_id": 10089,
                        "field_name": "PCI (Personal Credit Information)"
                    },
                    {
                        "value": "No",
                        "field_id": 10039,
                        "field_name": "CDE (Critical Data Element)"
                    },
                    {
                        "value": "No",
                        "field_id": 10088,
                        "field_name": "PHI (Protected Health Information)"
                    }
                ],
                "column_type": "VARCHAR(100)",
                "column_comment": None,
                "index": {"isPrimaryKey": False, "isForeignKey": False,
                          "referencedColumnId": None, "isOtherIndex": False},
                "nullable": True,
                "schema_id": 5,
                "table_id": 91,
                "table_name": "superstore.public.superstore_reporting",
                "position": 7
            }
        ]
        success_columns = [Column.from_api_response(item) for item in success_response]
        requests_mock.register_uri('GET', '/integration/v2/column/?id=1613', json=success_response)
        columns = self.mock_user.get_columns(mock_params)

        assert success_columns == columns

    def test_success_get_columns_with_common_query_params(self, requests_mock):

        mock_params = ColumnParams(
            order_by="name",
            fields="id,name,table_id",
            exclude_deleted_ref=True
        )
        success_response = [
            {
                "id": 1613,
                "name": "CUSTOMER_NAME",
                "title": "Customer Name",
                "description": "<p>This is the customer name</p>",
                "ds_id": 6,
                "key": "6.SUPERSTORE.PUBLIC.SUPERSTORE_REPORTING.CUSTOMER_NAME",
                "url": "/attribute/1613/",
                "custom_fields": [],
                "column_type": "VARCHAR(100)",
                "column_comment": None,
                "index": {"isPrimaryKey": False, "isForeignKey": False,
                          "referencedColumnId": None, "isOtherIndex": False},
                "nullable": True,
                "schema_id": 5,
                "table_id": 91,
                "table_name": "superstore.public.superstore_reporting",
                "position": 7
            }
        ]
        success_columns = [Column.from_api_response(item) for item in success_response]
        requests_mock.register_uri(
            "GET",
            "/integration/v2/column/?order_by=name&fields=id%2Cname%2Ctable_id&exclude_deleted_ref=True",
            json=success_response
        )

        columns = self.mock_user.get_columns(mock_params)

        assert success_columns == columns

    
    def test_failed_get_columns(self, requests_mock):

        failed_response = {
            "detail": "Invalid query parameters: [ids]",
            "code": "400006"
        }
        requests_mock.register_uri('GET', '/integration/v2/column/', json=failed_response, status_code=400)
        
        # The method should now raise an HTTPError for non-200 status codes
        with pytest.raises(requests.exceptions.HTTPError):
            self.mock_user.get_columns()

    def test_success_get_child_columns(self, requests_mock):

        mock_params = ChildColumnParams(paths="address.city")
        success_response = {
            "ds_id": 1,
            "parent_fully_qualified_name": "1.ORDERS.customers.address",
            "children": [
                {
                    "key": "city",
                    "type": "VARCHAR(100)",
                    "id": 2002,
                    "path": "address.city",
                    "other_metadata": {},
                    "title": "City",
                    "description": "Customer city"
                }
            ]
        }
        success_child_columns = ColumnChildren.from_api_response(success_response)
        requests_mock.register_uri(
            "GET",
            "/integration/v2/column/2001/children/?paths=address.city",
            json=success_response
        )

        child_columns = self.mock_user.get_child_columns(2001, mock_params)

        assert success_child_columns == child_columns

    def test_failed_get_child_columns(self, requests_mock):

        failed_response = {
            "detail": "Column with id 0 does not exist",
            "code": "404000"
        }
        requests_mock.register_uri(
            "GET",
            "/integration/v2/column/0/children/",
            json=failed_response,
            status_code=404
        )

        with pytest.raises(requests.exceptions.HTTPError):
            self.mock_user.get_child_columns(0)

    
    def test_success_post_columns(self, requests_mock):

        # --- PREPARE THE TEST SETUP --- #

        # payload for the main request
        columns = [
            ColumnItem(
                key=f"1.ORDERS.refunds.id"
                , column_type="INTEGER"
                , title="ID"
                , description="This is the id column of the refunds table ..."
                , index=ColumnIndex(
                    isPrimaryKey=True
                    , isForeignKey=False
                    , referencedColumnId=None
                    , isOtherIndex=False
                )
            )
        ]


        # What does the response look like for the main request?
        async_response = {
            "job_id": 27809
        }

        # Override the main API call
        requests_mock.register_uri(
            method='POST',
            url='/integration/v2/column/?ds_id=1',
            json=async_response,
            status_code=202
        )

        # What does the response look like for the Job?
        job_api_response = {
            "status": "successful",
            "msg": "Job finished in 6.076855 seconds at 2023-11-30 16:21:37.152796+00:00",
            "result": [
                {
                    "response": "Upserted 1 attribute objects.",
                    "mapping": [
                        {"id": 17634, "key": "1.ORDERS.refunds.id"}
                    ],
                    "errors": []
                }
            ]
        }

        # Override the job API call
        # Note: The id in the job URL corresponds to the task id in document_api_response defined above
        requests_mock.register_uri(
            method='GET'
            , url='/api/v1/bulk_metadata/job/?id=27809'
            , json=job_api_response
        )

        # --- TEST THE FUNCTION --- #
        async_result = self.mock_user.post_columns(
            ds_id = 1
            , columns = columns
        )

        expected_result = [
            JobDetailsRdbms(
                status = "successful"
                , msg = "Job finished in 6.076855 seconds at 2023-11-30 16:21:37.152796+00:00"
                , result = [
                    JobDetailsRdbmsResult(
                        response = "Upserted 1 attribute objects."
                        , mapping = [
                            JobDetailsRdbmsResultMapping(
                                id = 17634
                                , key = "1.ORDERS.refunds.id"
                            )
                        ]
                        , errors = []
                    )
                ]
            )
        ]
        # assert async_result
        assert expected_result == async_result

    
    def test_failed_post_columns(self, requests_mock):
        mock_column = ColumnItem()
        mock_column.key = '1.schema.test'
        mock_column.title = 'Test Title'
        mock_column.description = 'Test Description'
        mock_column.column_type = 'VARCHAR'
        mock_column_list = [mock_column]

        failed_response = {
            "detail": "Incorrect input data. Please fix the errors and post the data.",
            "errors": [
                {
                    "key": [
                        "400068: API Key is a required input"
                    ]
                }
            ],
            "code": "400010"
        }
        requests_mock.register_uri('POST', '/integration/v2/column/?ds_id=1',
                      json=failed_response, status_code=400)
        
        # Now we expect an HTTPError to be raised
        with pytest.raises(requests.exceptions.HTTPError) as context:
            self.mock_user.post_columns(ds_id=1, columns=mock_column_list)
        
        # Verify the error response contains expected information
        assert context.value.response.status_code == 400

    
    def test_success_patch_column(self, requests_mock):

        # --- PREPARE THE TEST SETUP --- #

        # payload for the main request
        columns = [
            ColumnPatchItem(
                id=1
                , title='Updated Title'
                , description="This is the id column of the refunds table ..."
                , index=ColumnIndex(
                    isPrimaryKey=True
                    , isForeignKey=False
                    , referencedColumnId=None
                    , isOtherIndex=False
                )
            )
        ]

        # What does the response look like for the main request?
        async_response = {
            "job_id": 27809
        }

        # Override the main API call
        requests_mock.register_uri(
            method='PATCH',
            url='/integration/v2/column/?ds_id=1',
            json=async_response,
            status_code=202
        )

        # What does the response look like for the Job?
        job_api_response = {
            "status": "successful",
            "msg": "Job finished in 6.076855 seconds at 2023-11-30 16:21:37.152796+00:00",
            "result": [
                {
                    "response": "Updated 1 attribute objects.",
                    "mapping": [
                        {"id": 1, "key": "1.ORDERS.refunds.id"}
                    ],
                    "errors": []
                }
            ]
        }

        # Override the job API call
        # Note: The id in the job URL corresponds to the task id in document_api_response defined above
        requests_mock.register_uri(
            method='GET'
            , url='/api/v1/bulk_metadata/job/?id=27809'
            , json=job_api_response
        )

        # --- TEST THE FUNCTION --- #

        async_result = self.mock_user.patch_columns(
            ds_id=1
            , columns = columns
        )

        expected_result = [
            JobDetailsRdbms(
                status="successful"
                , msg="Job finished in 6.076855 seconds at 2023-11-30 16:21:37.152796+00:00"
                , result=[
                    JobDetailsRdbmsResult(
                        response="Updated 1 attribute objects."
                        , mapping=[
                            JobDetailsRdbmsResultMapping(
                                id=1
                                , key="1.ORDERS.refunds.id"
                            )
                        ]
                        , errors=[]
                    )
                ]
            )
        ]

        assert expected_result == async_result

    def test_success_patch_child_columns(self, requests_mock):

        children = [
            ChildColumnPatchItem(
                key="address.city",
                title="City",
                description="Updated city description"
            )
        ]

        async_response = {
            "job_id": 27811
        }

        requests_mock.register_uri(
            method="PATCH",
            url="/integration/v2/column/2001/children/?ds_id=1",
            json=async_response,
            status_code=202
        )

        job_api_response = {
            "status": "successful",
            "msg": "Job finished in 2.150000 seconds at 2024-12-02 12:15:00.000000+00:00",
            "result": [
                {
                    "response": "Updated 1 child column objects.",
                    "mapping": [
                        {"id": 2002, "key": "1.ORDERS.customers.address.city"}
                    ],
                    "errors": []
                }
            ]
        }

        requests_mock.register_uri(
            method="GET",
            url="/api/v1/bulk_metadata/job/?id=27811",
            json=job_api_response
        )

        async_result = self.mock_user.patch_child_columns(
            ds_id=1,
            column_id=2001,
            children=children
        )

        expected_result = [
            JobDetailsRdbms(
                status="successful",
                msg="Job finished in 2.150000 seconds at 2024-12-02 12:15:00.000000+00:00",
                result=[
                    JobDetailsRdbmsResult(
                        response="Updated 1 child column objects.",
                        mapping=[
                            JobDetailsRdbmsResultMapping(
                                id=2002,
                                key="1.ORDERS.customers.address.city"
                            )
                        ],
                        errors=[]
                    )
                ]
            )
        ]

        assert expected_result == async_result
        assert requests_mock.request_history[0].json() == [
            {
                "key": "address.city",
                "title": "City",
                "description": "Updated city description"
            }
        ]

    def test_success_patch_root_child_columns(self, requests_mock):

        children = [
            RootColumnChildrenPatchItem(
                parent_key="1.ORDERS.customers.address",
                key="address.city",
                title="City",
                description="Updated city description"
            )
        ]

        async_response = {
            "job_id": 27812
        }

        requests_mock.register_uri(
            method="PATCH",
            url="/integration/v2/column/children/?ds_id=1",
            json=async_response,
            status_code=202
        )

        job_api_response = {
            "status": "successful",
            "msg": "Job finished in 2.750000 seconds at 2024-12-02 12:18:00.000000+00:00",
            "result": [
                {
                    "response": "Updated 1 root child column groups.",
                    "mapping": [
                        {"id": 2001, "key": "1.ORDERS.customers.address"}
                    ],
                    "errors": []
                }
            ]
        }

        requests_mock.register_uri(
            method="GET",
            url="/api/v1/bulk_metadata/job/?id=27812",
            json=job_api_response
        )

        async_result = self.mock_user.patch_root_child_columns(ds_id=1, children=children)

        expected_result = [
            JobDetailsRdbms(
                status="successful",
                msg="Job finished in 2.750000 seconds at 2024-12-02 12:18:00.000000+00:00",
                result=[
                    JobDetailsRdbmsResult(
                        response="Updated 1 root child column groups.",
                        mapping=[
                            JobDetailsRdbmsResultMapping(
                                id=2001,
                                key="1.ORDERS.customers.address"
                            )
                        ],
                        errors=[]
                    )
                ]
            )
        ]

        assert expected_result == async_result
        assert requests_mock.request_history[0].json() == [
            {
                "parent_key": "1.ORDERS.customers.address",
                "key": "address.city",
                "title": "City",
                "description": "Updated city description"
            }
        ]

    
    def test_failed_patch_columns(self, requests_mock):
        mock_column = ColumnPatchItem()
        mock_column_list = [mock_column]

        with pytest.raises(InvalidPostBody) as context:
            self.mock_user.patch_columns(ds_id=1, columns=mock_column_list)

        assert "'id' or 'key' is a required field for Column PATCH payload body" in str(context.value)
        assert requests_mock.called is False

    def test_failed_patch_child_columns(self, requests_mock):
        mock_child_column = ChildColumnPatchItem()
        mock_child_column_list = [mock_child_column]

        with pytest.raises(InvalidPostBody) as context:
            self.mock_user.patch_child_columns(ds_id=1, column_id=2001, children=mock_child_column_list)

        assert "'key' is a required field for Child Column PATCH payload body" in str(context.value)
        assert requests_mock.called is False

    def test_failed_patch_root_child_columns(self, requests_mock):
        mock_root_child_columns = RootColumnChildrenPatchItem()
        mock_root_child_columns_list = [mock_root_child_columns]

        with pytest.raises(InvalidPostBody) as context:
            self.mock_user.patch_root_child_columns(ds_id=1, children=mock_root_child_columns_list)

        assert "'parent_key' is a required field for Root Column Children PATCH payload body" in str(context.value)
        assert requests_mock.called is False
