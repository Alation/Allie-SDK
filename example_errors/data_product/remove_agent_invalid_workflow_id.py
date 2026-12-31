"""Demonstrate validation of the workflow UUID before removing a listing.

Enable REMOVE_AGENT_INVALID_WORKFLOW_ID in [data_product_examples] in
example_errors/config.ini. The SDK raises InvalidPostBody before sending a DELETE.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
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

if config.getboolean("data_product_examples", "REMOVE_AGENT_INVALID_WORKFLOW_ID", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Trying to remove an agent listing with an invalid workflow UUID.")
    alation.data_product.remove_agent(
        marketplace_id="finance:public",
        agent_ref="f753782e-3206-4b60-9ecf-8bd568f504eb",
        workflow_id="invalid-uuid",
    )
else:
    logging.info(f"Enable REMOVE_AGENT_INVALID_WORKFLOW_ID in {config_path} to run this example.")
