"""Demonstrate local validation of a replacement template with an invalid page type.

Enable UPDATE_UI_PAGE_TEMPLATE_INVALID_SPEC in [data_product_examples] in
example_errors/config.ini. The SDK raises InvalidPostBody before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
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

if config.getboolean("data_product_examples", "UPDATE_UI_PAGE_TEMPLATE_INVALID_SPEC", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Updating a UI page template with the unsupported page type 'product'.")
    alation.data_product.update_ui_page_template(
        external_id="sales:product-details",
        template=allie.UIPageTemplateUpdate(spec="template:\n  type: product\n"),
    )
else:
    logging.info(f"Enable UPDATE_UI_PAGE_TEMPLATE_INVALID_SPEC in {config_path} to run this example.")
