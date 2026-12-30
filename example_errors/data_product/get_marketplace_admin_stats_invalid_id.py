"""Demonstrate marketplace statistics validation with a blank marketplace ID.

Enable FETCH_MARKETPLACE_ADMIN_STATS_INVALID_ID in the [data_product_examples]
section of example_errors/config.ini. The SDK raises InvalidPostBody before
sending the statistics request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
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

if config.getboolean("data_product_examples", "FETCH_MARKETPLACE_ADMIN_STATS_INVALID_ID", fallback=False):
    alation = allie.Alation(
        host=config.get("api", "ALATION_BASE_URL"),
        user_id=config.getint("api", "ALATION_USER_ID"),
        refresh_token=config.get("api", "ALATION_API_REFRESH_TOKEN"),
    )
    logging.info("Fetching product statistics with a blank marketplace ID.")
    alation.data_product.get_marketplace_admin_stats(marketplace_id=" ")
else:
    logging.info(f"Enable FETCH_MARKETPLACE_ADMIN_STATS_INVALID_ID in {config_path} to run this example.")
