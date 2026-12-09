"""Demonstrate validation of the external data product identifier.

Run from example_errors/data_product after configuring ../config.ini. Enable
BOOKMARK_DATA_PRODUCT_INVALID_ID in [data_product_examples]. The bookmark call
raises InvalidPostBody because the identifier is empty.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/bookmark_data_product.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "BOOKMARK_DATA_PRODUCT_INVALID_ID", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.getint("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Bookmarking a data product with an intentionally empty identifier.")
    alation.data_product.bookmark_data_product(product_id="")
else:
    logging.info("Enable BOOKMARK_DATA_PRODUCT_INVALID_ID in ../config.ini to run this example.")
