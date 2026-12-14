"""Demonstrate validation of the product ID for notification settings.

Run from example_errors/data_product after configuring ../config.ini. Set
FETCH_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_ID to True in [data_product_examples].
The method raises InvalidPostBody because the product ID is blank.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_notification_settings.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "FETCH_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_ID", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Fetching data product notification settings with a blank product ID.")
    alation.data_product.get_data_product_notification_settings(product_id=" ")
else:
    logging.info("Enable FETCH_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_ID in ../config.ini to run this example.")
