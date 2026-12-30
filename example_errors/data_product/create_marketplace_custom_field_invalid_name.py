"""Demonstrate local validation of an oversized marketplace custom field name.

Enable CREATE_MARKETPLACE_CUSTOM_FIELD_INVALID_NAME in [data_product_examples]
in example_errors/config.ini. The SDK raises InvalidPostBody before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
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

if config.getboolean("data_product_examples", "CREATE_MARKETPLACE_CUSTOM_FIELD_INVALID_NAME", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Creating a marketplace custom field with a name longer than 255 characters.")
    alation.data_product.create_marketplace_custom_field(
        marketplace_id="finance:public",
        custom_field=allie.MarketplaceCustomFieldCreate(name="X" * 256, type="text"),
    )
else:
    logging.info(f"Enable CREATE_MARKETPLACE_CUSTOM_FIELD_INVALID_NAME in {config_path} to run this example.")
