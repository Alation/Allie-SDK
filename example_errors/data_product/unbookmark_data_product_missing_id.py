"""Demonstrate local validation of the product ID for bookmark removal.

Run from example_errors/data_product after configuring ../config.ini. Enable
UNBOOKMARK_DATA_PRODUCT_MISSING_ID in [data_product_examples]. The SDK raises
InvalidPostBody for the empty product ID before sending the DELETE request.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/unbookmark_data_product.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "UNBOOKMARK_DATA_PRODUCT_MISSING_ID", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Attempting to remove a bookmark with an empty product ID.")
    alation.data_product.unbookmark_data_product(product_id="")
else:
    logging.info("Enable UNBOOKMARK_DATA_PRODUCT_MISSING_ID in ../config.ini to run this example.")
