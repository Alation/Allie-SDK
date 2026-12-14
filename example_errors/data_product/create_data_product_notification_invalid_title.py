"""Demonstrate manual notification title validation.

Run from example_errors/data_product after configuring ../config.ini. Set
CREATE_DATA_PRODUCT_NOTIFICATION_INVALID_TITLE to True in [data_product_examples].
The method raises InvalidPostBody because the title exceeds 200 characters.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_notification.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "CREATE_DATA_PRODUCT_NOTIFICATION_INVALID_TITLE", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Creating a manual data product notification with an intentionally long title.")
    alation.data_product.create_data_product_notification(
        product_id="last-quarter-sales",
        notification=allie.DataProductNotificationCreate(title="a" * 201),
    )
else:
    logging.info("Enable CREATE_DATA_PRODUCT_NOTIFICATION_INVALID_TITLE in ../config.ini to run this example.")
