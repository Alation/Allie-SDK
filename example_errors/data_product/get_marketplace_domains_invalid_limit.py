"""Demonstrate local validation of the marketplace domain page size.

Enable LIST_MARKETPLACE_DOMAINS_INVALID_LIMIT in [data_product_examples] in
example_errors/config.ini. A limit above 500 raises ValueError before any HTTP request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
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

if config.getboolean("data_product_examples", "LIST_MARKETPLACE_DOMAINS_INVALID_LIMIT", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Requesting 501 marketplace domains to demonstrate the 500-domain page limit.")
    alation.data_product.get_marketplace_domains(
        marketplace_id="finance:public",
        query_params=allie.MarketplaceDomainParams(limit=501),
    )
else:
    logging.info(f"Enable LIST_MARKETPLACE_DOMAINS_INVALID_LIMIT in {config_path} to run this example.")
