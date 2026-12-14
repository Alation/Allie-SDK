"""Demonstrate validation of the data product notifications page size.

Run from example_errors/data_product after configuring ../config.ini. Set
LIST_DATA_PRODUCT_NOTIFICATIONS_INVALID_LIMIT to True in [data_product_examples].
The call raises ValueError because limit must be between 1 and 500.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_notifications.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "LIST_DATA_PRODUCT_NOTIFICATIONS_INVALID_LIMIT", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Listing data product notifications with an intentionally invalid page size.")
    alation.data_product.get_data_product_notifications("last-quarter-sales", query_params=allie.DataProductNotificationParams(limit=501))
else:
    logging.info("Enable LIST_DATA_PRODUCT_NOTIFICATIONS_INVALID_LIMIT in ../config.ini to run this example.")
