"""Demonstrate local validation of the UI page template filter.

Enable LIST_UI_PAGE_TEMPLATES_INVALID_TYPE in [data_product_examples] in
example_errors/config.ini. The SDK raises ValueError before sending a request.

See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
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

if config.getboolean("data_product_examples", "LIST_UI_PAGE_TEMPLATES_INVALID_TYPE", fallback=False):
    alation = allie.Alation(host=config.get("api", "ALATION_BASE_URL"), disable_authentication=True)
    logging.info("Listing UI page templates with the unsupported type 'product'.")
    alation.data_product.get_ui_page_templates(query_params=allie.UIPageTemplateParams(type="product"))  # type: ignore[arg-type]
else:
    logging.info(f"Enable LIST_UI_PAGE_TEMPLATES_INVALID_TYPE in {config_path} to run this example.")
