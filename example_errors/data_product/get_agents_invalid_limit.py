"""Demonstrate local validation of the page size for marketplace agent listings.

Enable FETCH_AGENTS_INVALID_LIMIT in [data_product_examples] in example_errors/config.ini.
The SDK raises ValueError before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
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

if config.getboolean("data_product_examples", "FETCH_AGENTS_INVALID_LIMIT", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Requesting 1001 agents to demonstrate the 1000-agent page limit.")
    alation.data_product.get_agents(
        marketplace_id="finance:public",
        query_params=allie.AgentListingParams(limit=1001),
    )
else:
    logging.info(f"Enable FETCH_AGENTS_INVALID_LIMIT in {config_path} to run this example.")
