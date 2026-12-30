"""Demonstrate local validation of a UI page template's external ID.

Enable CREATE_UI_PAGE_TEMPLATE_INVALID_ID in [data_product_examples] in
example_errors/config.ini. The SDK raises InvalidPostBody before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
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

if config.getboolean("data_product_examples", "CREATE_UI_PAGE_TEMPLATE_INVALID_ID", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Creating a UI page template with a slash in its external ID.")
    alation.data_product.create_ui_page_template(
        template=allie.UIPageTemplateCreate(external_id="sales/overview", name="Sales overview", spec="template:\n  type: marketplace\n"),
    )
else:
    logging.info(f"Enable CREATE_UI_PAGE_TEMPLATE_INVALID_ID in {config_path} to run this example.")
