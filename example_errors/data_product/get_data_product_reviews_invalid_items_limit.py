"""Demonstrate local validation of the maximum number of review items per product.

Run from example_errors/data_product after configuring ../config.ini. Set
LIST_DATA_PRODUCT_REVIEWS_INVALID_ITEMS_LIMIT to True in [data_product_examples].
The list call raises ValueError because items_limit must be between 1 and 200.

Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_product_reviews.md
"""

import configparser
import logging
import sys

import allie_sdk as allie

logging.basicConfig(level=logging.INFO, stream=sys.stdout, format="%(asctime)s - %(levelname)s - %(message)s")
config = configparser.ConfigParser()
config.read("../config.ini")

if config.getboolean("data_product_examples", "LIST_DATA_PRODUCT_REVIEWS_INVALID_ITEMS_LIMIT", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.get("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Listing data product reviews with an intentionally invalid item limit.")
    alation.data_product.get_data_product_reviews(query_params=allie.DataProductReviewsParams(items_limit=0))
else:
    logging.info("Enable LIST_DATA_PRODUCT_REVIEWS_INVALID_ITEMS_LIMIT in ../config.ini to run this example.")
