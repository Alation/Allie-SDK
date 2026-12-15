"""Demonstrate the API error when checking an archived or cancelled version.

Run from example_errors/data_product after configuring ../config.ini. Set
DATA_PRODUCT_ID and IMMUTABLE_DATA_PRODUCT_VERSION in [data_product] to the
external IDs of an existing product and its archived or cancelled version.
Enable TRIGGER_DRIFT_CHECK_IMMUTABLE_VERSION in [data_product_examples] to
send the request and surface the HTTP 422 error.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/trigger_drift_check.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser(interpolation=None)
config.read("../config.ini")

if config.getboolean("data_product_examples", "TRIGGER_DRIFT_CHECK_IMMUTABLE_VERSION", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    product_id = config.get("data_product", "DATA_PRODUCT_ID")
    version_id = config.get("data_product", "IMMUTABLE_DATA_PRODUCT_VERSION")
    logging.info(f"Requesting a drift check for archived or cancelled version '{version_id}' of '{product_id}'.")
    alation.data_product.trigger_drift_check(product_id=product_id, version_id=version_id)
else:
    logging.info("Enable TRIGGER_DRIFT_CHECK_IMMUTABLE_VERSION in ../config.ini to run this example.")
