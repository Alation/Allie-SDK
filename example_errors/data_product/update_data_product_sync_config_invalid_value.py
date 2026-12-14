"""Demonstrate validation of a non-boolean sync configuration setting.

Run from example_errors/data_product after configuring ../config.ini. Enable
UPDATE_DATA_PRODUCT_SYNC_CONFIG_INVALID_VALUE in [data_product_examples].
The SDK raises InvalidPostBody before sending the PATCH request.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_sync_config.md
"""

import configparser
import logging
import sys
from typing import Any

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "UPDATE_DATA_PRODUCT_SYNC_CONFIG_INVALID_VALUE", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Updating sync configuration with a string in a boolean field.")
    invalid_setting: Any = "false"
    alation.data_product.update_data_product_sync_config(
        product_id="last-quarter-sales",
        sync_config=allie.DataProductSyncConfigUpdate(auto_sync_on_mde=invalid_setting),
    )
else:
    logging.info("Enable UPDATE_DATA_PRODUCT_SYNC_CONFIG_INVALID_VALUE in ../config.ini to run this example.")
