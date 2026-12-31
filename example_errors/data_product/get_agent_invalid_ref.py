"""Demonstrate local validation of the agent UUID before fetching a listing.

Enable FETCH_AGENT_INVALID_REF in [data_product_examples] in example_errors/config.ini.
The SDK raises InvalidPostBody before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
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

if config.getboolean("data_product_examples", "FETCH_AGENT_INVALID_REF", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Fetching an agent listing with an invalid UUID.")
    alation.data_product.get_agent(marketplace_id="finance:public", agent_ref="invalid-uuid")
else:
    logging.info(f"Enable FETCH_AGENT_INVALID_REF in {config_path} to run this example.")
