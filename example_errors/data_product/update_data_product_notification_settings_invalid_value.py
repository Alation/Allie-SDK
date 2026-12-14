"""Demonstrate notification settings validation for a PATCH request.

Run from example_errors/data_product after configuring ../config.ini. Set
UPDATE_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_VALUE to True in
[data_product_examples]. The method raises InvalidPostBody because the value
for email_on_version is a string.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_notification_settings.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "UPDATE_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_VALUE", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Updating data product notification settings with an intentionally invalid value.")
    alation.data_product.update_data_product_notification_settings(
        product_id="last-quarter-sales",
        settings=allie.DataProductNotificationSettingsUpdate(email_on_version="false"),  # type: ignore[arg-type]
    )
else:
    logging.info("Enable UPDATE_DATA_PRODUCT_NOTIFICATION_SETTINGS_INVALID_VALUE in ../config.ini to run this example.")
