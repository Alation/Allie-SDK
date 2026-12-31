"""Demonstrate local validation of a blank marketplace ID when listing available filters.

Enable LIST_AVAILABLE_MARKETPLACE_FILTERS_INVALID_ID in [data_product_examples]
in example_errors/config.ini. The SDK raises InvalidPostBody before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
"""

import configparser
import logging
from pathlib import Path

import allie_sdk as allie

logging.basicConfig(level=logging.INFO)
config = configparser.ConfigParser(interpolation=None)
config_path = Path(__file__).resolve().parents[1] / "config.ini"
with config_path.open(encoding="utf-8") as config_file:
    config.read_file(config_file)

if config.getboolean("data_product_examples", "LIST_AVAILABLE_MARKETPLACE_FILTERS_INVALID_ID", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Listing available filters with a blank marketplace ID.")
    alation.data_product.get_available_marketplace_filters(marketplace_id=" ")
else:
    logging.info(f"Enable LIST_AVAILABLE_MARKETPLACE_FILTERS_INVALID_ID in {config_path} to run this example.")
