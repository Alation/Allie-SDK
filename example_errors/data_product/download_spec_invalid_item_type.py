"""Demonstrate local validation of the schema download item type.

Run from example_errors/data_product after configuring ../config.ini. Set
DOWNLOAD_SPEC_INVALID_ITEM_TYPE to True in [data_product_examples].
The download raises ValueError for the unsupported item type.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/specifications/download_spec.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "DOWNLOAD_SPEC_INVALID_ITEM_TYPE", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Downloading a schema with an intentionally invalid item type.")
    alation.data_product.download_spec(item_type="invalid")  # type: ignore[arg-type]
else:
    logging.info("Enable DOWNLOAD_SPEC_INVALID_ITEM_TYPE in ../config.ini to run this example.")
