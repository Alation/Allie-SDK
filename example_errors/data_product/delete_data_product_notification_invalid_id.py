"""Demonstrate notification UUID validation before deletion.

Run from example_errors/data_product after configuring ../config.ini. Set
DELETE_DATA_PRODUCT_NOTIFICATION_INVALID_ID to True in [data_product_examples].
The method raises InvalidPostBody because the notification ID is not a UUID.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/delete_notification.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "DELETE_DATA_PRODUCT_NOTIFICATION_INVALID_ID", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Deleting a data product notification with an invalid UUID.")
    alation.data_product.delete_data_product_notification(product_id="last-quarter-sales", notification_id="not-a-uuid")
else:
    logging.info("Enable DELETE_DATA_PRODUCT_NOTIFICATION_INVALID_ID in ../config.ini to run this example.")
