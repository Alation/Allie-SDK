"""Demonstrate active-draft request validation with an empty product identifier.

Run from example_errors/data_product after configuring ../config.ini. Set
LIST_DATA_PRODUCT_ACTIVE_DRAFTS_INVALID_PRODUCT_ID to True in [data_product_examples].
The method raises InvalidPostBody before requesting active-draft candidates.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_active_drafts.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "LIST_DATA_PRODUCT_ACTIVE_DRAFTS_INVALID_PRODUCT_ID", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Listing active-draft candidates with an intentionally empty product identifier.")
    alation.data_product.get_data_product_active_drafts(product_id="")
else:
    logging.info("Enable LIST_DATA_PRODUCT_ACTIVE_DRAFTS_INVALID_PRODUCT_ID in ../config.ini to run this example.")
