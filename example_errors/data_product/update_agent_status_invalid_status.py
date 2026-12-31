"""Demonstrate validation of an agent listing status that callers cannot set.

Enable UPDATE_AGENT_STATUS_INVALID_STATUS in [data_product_examples] in
example_errors/config.ini. The SDK raises InvalidPostBody before sending a PUT.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
"""

import configparser
import logging
from pathlib import Path
from typing import cast

import allie_sdk as allie

logging.basicConfig(level=logging.INFO)
config = configparser.ConfigParser(interpolation=None)
config_path = Path(__file__).resolve().parents[1] / "config.ini"
with config_path.open(encoding="utf-8") as config_file:
    config.read_file(config_file)

if config.getboolean("data_product_examples", "UPDATE_AGENT_STATUS_INVALID_STATUS", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Trying to set an agent listing to the read-only status 'overridden'.")
    alation.data_product.update_agent_status(
        marketplace_id="finance:public",
        agent_ref="f753782e-3206-4b60-9ecf-8bd568f504eb",
        status_update=allie.AgentListingStatusUpdate(status=cast(allie.WritableAgentListingStatus, "overridden")),
    )
else:
    logging.info(f"Enable UPDATE_AGENT_STATUS_INVALID_STATUS in {config_path} to run this example.")
