"""Demonstrate validation of the external product ID for a partial update.

Configure ../config.ini and enable PARTIAL_UPDATE_DATA_PRODUCT_INVALID_ID in
[data_product_examples]. Run this script from example_errors/data_product.
The method raises InvalidPostBody before sending a PATCH request.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/partial_update_data_product.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser(interpolation=None)
config.read("../config.ini")

if config.getboolean("data_product_examples", "PARTIAL_UPDATE_DATA_PRODUCT_INVALID_ID", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    alation.data_product.partial_update_data_product(
        product_id="",
        update=allie.DataProductVersionPartialUpdate(release_notes="Updated notes."),
    )
else:
    logging.info("Enable PARTIAL_UPDATE_DATA_PRODUCT_INVALID_ID in ../config.ini to run this example.")
