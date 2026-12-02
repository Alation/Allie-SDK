"""Demonstrate a workflow list request failing local status validation.

Run from example_errors/data_product after configuring ../config.ini. Enable
[data_product_examples] LIST_WORKFLOW_REQUESTS_INVALID_STATUS to run this example.
The list request raises ValueError because "pending" is not a supported status;
use "pending_approval", "approved", "rejected", or "cancelled" instead.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/list_workflow_requests.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "LIST_WORKFLOW_REQUESTS_INVALID_STATUS", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Listing workflow requests with an intentionally invalid status.")
    alation.data_product.get_workflow_requests(
        query_params=allie.DataProductWorkflowRequestParams(status="pending"),
    )
else:
    logging.info("Enable LIST_WORKFLOW_REQUESTS_INVALID_STATUS in ../config.ini to run this example.")
