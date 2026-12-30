"""Demonstrate local validation of a marketplace custom field UUID.

Enable UPDATE_MARKETPLACE_CUSTOM_FIELD_INVALID_ID in [data_product_examples]
in example_errors/config.ini. The SDK raises InvalidPostBody before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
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

if config.getboolean("data_product_examples", "UPDATE_MARKETPLACE_CUSTOM_FIELD_INVALID_ID", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Updating a marketplace custom field with an invalid UUID.")
    alation.data_product.update_marketplace_custom_field(
        marketplace_id="finance:public",
        field_id="not-a-uuid",
        custom_field=allie.MarketplaceCustomFieldUpdate(name="Primary business purpose"),
    )
else:
    logging.info(f"Enable UPDATE_MARKETPLACE_CUSTOM_FIELD_INVALID_ID in {config_path} to run this example.")
