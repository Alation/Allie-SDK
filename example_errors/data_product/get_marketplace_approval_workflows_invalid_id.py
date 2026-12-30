"""Demonstrate local validation of the marketplace ID when listing approval workflows.

Enable LIST_MARKETPLACE_APPROVAL_WORKFLOWS_INVALID_ID in [data_product_examples]
in example_errors/config.ini. The blank ID raises InvalidPostBody before any HTTP request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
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

if config.getboolean("data_product_examples", "LIST_MARKETPLACE_APPROVAL_WORKFLOWS_INVALID_ID", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Listing approval workflows with a blank marketplace ID.")
    alation.data_product.get_marketplace_approval_workflows(marketplace_id=" ")
else:
    logging.info(f"Enable LIST_MARKETPLACE_APPROVAL_WORKFLOWS_INVALID_ID in {config_path} to run this example.")
