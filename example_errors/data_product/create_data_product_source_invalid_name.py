"""Demonstrate how the SDK rejects an oversized data product source name.

Run from example_errors/data_product after configuring ../config.ini. Enable
CREATE_DATA_PRODUCT_SOURCE_INVALID_NAME in [data_product_examples] to raise
InvalidPostBody before the SDK sends the source creation request.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_source.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "CREATE_DATA_PRODUCT_SOURCE_INVALID_NAME", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Adding a data product source with a name longer than 500 characters.")
    alation.data_product.create_data_product_source(
        product_id="last-quarter-sales",
        source=allie.DataProductSourceCreate(
            source_name="X" * 501,
            source_provider="snowflake",
            source_type="semantic_view",
        ),
    )
else:
    logging.info("Enable CREATE_DATA_PRODUCT_SOURCE_INVALID_NAME in ../config.ini to run this example.")
