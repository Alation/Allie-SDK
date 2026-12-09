"""Demonstrate local validation of the related feeds page size.

Run from example_errors/data_product after configuring ../config.ini. Set
LIST_RELATED_FEEDS_INVALID_LIMIT to True in [data_product_examples]. The call
raises ValueError because limit must be between 1 and 200.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_related_feeds.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "LIST_RELATED_FEEDS_INVALID_LIMIT", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Listing related feeds with an intentionally invalid page size.")
    alation.data_product.get_related_feeds(external_product_id="example-product", query_params=allie.DataProductRelatedFeedsParams(limit=201))
else:
    logging.info("Enable LIST_RELATED_FEEDS_INVALID_LIMIT in ../config.ini to run this example.")
