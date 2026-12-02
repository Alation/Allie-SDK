"""Demonstrate local validation failure for a workflow approval comment.

Run from example_errors/data_product after configuring ../config.ini. Enable
[data_product_examples] APPROVE_WORKFLOW_REQUEST_INVALID_COMMENT to run this
example. The integer comment intentionally raises InvalidPostBody before an
approval HTTP request is sent. Use a string or None for real approvals.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "APPROVE_WORKFLOW_REQUEST_INVALID_COMMENT", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Approving a workflow request with an intentionally invalid comment.")
    alation.data_product.approve_workflow_request(
        instance_id="4459bebd-7f92-443d-b216-289148606301",
        action_request=allie.DataProductWorkflowActionRequest(comment=42),
    )
else:
    logging.info("Enable APPROVE_WORKFLOW_REQUEST_INVALID_COMMENT in ../config.ini to run this example.")
