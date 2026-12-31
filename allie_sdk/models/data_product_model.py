"""Alation Data Products API data models."""

import logging
import re
from dataclasses import dataclass, field, fields
from datetime import datetime
from enum import Enum, IntEnum
from typing import Any, Literal, Self, get_args, override
from uuid import UUID

import yaml

from ..core.custom_exceptions import InvalidPostBody, validate_rest_payload
from ..core.data_structures import BaseClass, BaseParams

LOGGER = logging.getLogger("allie_sdk_logger")


DATA_PRODUCT_PERMISSION_ROLES = {
    "product_admin",
    "product_viewer",
}
DATA_PRODUCT_PERMISSION_ACTIONS = {
    "view",
    "view_events",
    "view_stats",
    "delete",
    "update",
    "manage_roles",
}
PERMISSION_ROLES = {
    "app_admin",
    "app_user",
    "app_viewer",
    "marketplace_admin",
    "marketplace_maintainer",
    "marketplace_viewer",
    "product_admin",
    "product_viewer",
}
PERMISSION_SUBJECT_TYPES = {
    "everyone",
    "user",
    "group",
}
PERMISSION_OBJECT_TYPES = {
    "app",
    "data_product",
    "markeplace",
}
DATA_PRODUCT_VERSION_STATUSES = {
    "draft",
    "ready",
}


def _validate_extensions(extensions: dict[str, Any], field_name: str) -> None:
    """Validate custom extension properties."""

    if not extensions:
        return

    if not isinstance(extensions, dict):
        raise InvalidPostBody(f"'{field_name}' must be a dictionary of x- properties.")

    invalid_keys = [key for key in extensions if not key.startswith("x-")]
    if invalid_keys:
        raise InvalidPostBody(
            f"All custom properties in '{field_name}' must start with 'x-'. Invalid keys: {invalid_keys}"
        )


def _merge_extensions(payload: dict[str, Any], extensions: dict[str, Any], field_name: str) -> dict[str, Any]:
    """Merge custom extension properties into the payload."""

    _validate_extensions(extensions, field_name)
    if extensions:
        payload.update(extensions)
    return payload


def _convert_timestamp(value: str | datetime | None) -> datetime | None:
    """Convert API timestamp strings into ``datetime`` objects.

    Args:
        value: API timestamp, parsed datetime, or None.

    Returns:
        The parsed datetime or None. Timestamps in the legacy format retain
        their existing representation.

    Raises:
        ValueError: If a timestamp string is invalid.
    """

    if isinstance(value, str):
        return BaseClass.convert_timestamp(value) or _convert_data_product_timestamp(value)
    return value


def _map_list(items: list[Any] | None, model_class: type[BaseClass]) -> list[Any]:
    """Convert lists of dictionaries into SDK model instances."""

    if not items:
        return []

    mapped_items = []
    for item in items:
        if isinstance(item, dict):
            mapped_items.append(model_class.from_api_response(item))
        else:
            mapped_items.append(item)
    return mapped_items


def _map_dict_values(items: dict[str, Any] | None, model_class: type[BaseClass]) -> dict[str, Any]:
    """Convert dictionary values into SDK model instances."""

    if not items:
        return {}

    mapped_items = {}
    for key, value in items.items():
        if isinstance(value, dict):
            mapped_items[key] = model_class.from_api_response(value)
        else:
            mapped_items[key] = value
    return mapped_items


@dataclass(kw_only=True)
class DataProductDescription(BaseClass):
    """Localized data product properties."""

    name: str | None = field(default=None)
    description: str | None = field(default=None)
    shortDescription: str | None = field(default=None)
    logoUrl: str | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for localized product properties."""

        if self.name is None:
            raise InvalidPostBody("'name' is a required field for Data Product language payload bodies")

        payload = {"name": self.name}
        if self.description is not None:
            payload["description"] = self.description
        if self.shortDescription is not None:
            payload["shortDescription"] = self.shortDescription
        if self.logoUrl is not None:
            payload["logoUrl"] = self.logoUrl

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductAccessRequestInstruction(BaseClass):
    """Access instructions for a delivery system."""

    type: str | None = field(default=None)
    instruction: str | None = field(default=None)
    request: str | None = field(default=None)
    uri: str | None = field(default=None)
    provider: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for access request instructions."""

        if self.type is None:
            raise InvalidPostBody(
                "'type' is a required field for Data Product access request instruction payload bodies"
            )

        if self.type == "external":
            if self.uri is None:
                raise InvalidPostBody(
                    "'uri' is a required field when type='external' for Data Product access request instruction payload bodies"
                )
            if self.provider is None:
                raise InvalidPostBody(
                    "'provider' is a required field when type='external' for Data Product access request instruction payload bodies"
                )

            return {
                "type": self.type,
                "uri": self.uri,
                "provider": self.provider,
            }

        if self.instruction is None:
            raise InvalidPostBody(
                "'instruction' is a required field for manual Data Product access request instruction payload bodies"
            )

        payload = {
            "type": self.type,
            "instruction": self.instruction,
        }
        if self.request is not None:
            payload["request"] = self.request
        return payload


@dataclass(kw_only=True)
class DataProductDeliverySystem(BaseClass):
    """Delivery system definition within a data product spec."""

    type: str | None = field(default=None)
    uri: str | None = field(default=None)
    datasourceId: int | None = field(default=None)
    accessRequestInstruction: DataProductAccessRequestInstruction | None = field(default=None)

    def __post_init__(self) -> None:
        if isinstance(self.accessRequestInstruction, dict):
            self.accessRequestInstruction = DataProductAccessRequestInstruction.from_api_response(
                self.accessRequestInstruction
            )

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for delivery systems."""

        if self.type is None:
            raise InvalidPostBody("'type' is a required field for Data Product delivery system payload bodies")
        if self.uri is None:
            raise InvalidPostBody("'uri' is a required field for Data Product delivery system payload bodies")

        payload: dict[str, Any] = {
            "type": self.type,
            "uri": self.uri,
        }
        if self.datasourceId is not None:
            payload["datasourceId"] = self.datasourceId
        if self.accessRequestInstruction is not None:
            payload["accessRequestInstruction"] = self.accessRequestInstruction.generate_api_payload()
        return payload


@dataclass(kw_only=True)
class DataProductRecordSetField(BaseClass):
    """Schema field definition for a record set."""

    name: str | None = field(default=None)
    displayName: str | None = field(default=None)
    description: str | None = field(default=None)
    type: str | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for record set fields."""

        if self.name is None:
            raise InvalidPostBody("'name' is a required field for Data Product record set field payload bodies")
        if self.type is None:
            raise InvalidPostBody("'type' is a required field for Data Product record set field payload bodies")

        payload = {
            "name": self.name,
            "type": self.type,
        }
        if self.displayName is not None:
            payload["displayName"] = self.displayName
        if self.description is not None:
            payload["description"] = self.description

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductRecordSetSample(BaseClass):
    """Sample data attached to a record set."""

    type: str | None = field(default=None)
    data: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for record set samples."""

        if self.type is None:
            raise InvalidPostBody("'type' is a required field for Data Product sample payload bodies")
        if self.data is None:
            raise InvalidPostBody("'data' is a required field for Data Product sample payload bodies")
        return {
            "type": self.type,
            "data": self.data,
        }


@dataclass(kw_only=True)
class DataProductQualifiedName(BaseClass):
    """Qualified object name used in SQL data access definitions."""

    database: str | None = field(default=None)
    schema: str | None = field(default=None)
    table: str | None = field(default=None)
    column: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for qualified object names."""

        if self.schema is None:
            raise InvalidPostBody("'schema' is a required field for Data Product qualified name payload bodies")
        if self.table is None:
            raise InvalidPostBody("'table' is a required field for Data Product qualified name payload bodies")

        payload = {
            "schema": self.schema,
            "table": self.table,
        }
        if self.database is not None:
            payload["database"] = self.database
        if self.column is not None:
            payload["column"] = self.column
        return payload


@dataclass(kw_only=True)
class DataProductDataAccess(BaseClass):
    """Data access definition for a record set."""

    type: str | None = field(default=None)
    format: str | None = field(default=None)
    host: str | None = field(default=None)
    qualifiedName: DataProductQualifiedName | None = field(default=None)
    documentationUrl: str | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.qualifiedName, dict):
            self.qualifiedName = DataProductQualifiedName.from_api_response(self.qualifiedName)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for record set data access definitions."""

        if self.type is None:
            raise InvalidPostBody("'type' is a required field for Data Product data access payload bodies")

        payload:dict[str, Any] = {"type": self.type}

        if self.format is not None:
            payload["format"] = self.format
        if self.host is not None:
            payload["host"] = self.host
        if self.qualifiedName is not None:
            payload["qualifiedName"] = self.qualifiedName.generate_api_payload()
        if self.documentationUrl is not None:
            payload["documentationUrl"] = self.documentationUrl

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductRelationship(BaseClass):
    """Relationship between record sets."""

    name: str | None = field(default=None)
    rightTable: str | None = field(default=None)
    expression: str | None = field(default=None)
    sqlDialect: str | None = field(default=None)
    cardinality: str | None = field(default=None)
    leftNullable: bool | None = field(default=None)
    rightNullable: bool | None = field(default=None)
    notes: str | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for record set relationships."""

        required_fields = {
            "rightTable": self.rightTable,
            "expression": self.expression,
            "sqlDialect": self.sqlDialect,
            "cardinality": self.cardinality,
            "leftNullable": self.leftNullable,
            "rightNullable": self.rightNullable,
        }
        missing_fields = [key for key, value in required_fields.items() if value is None]
        if missing_fields:
            raise InvalidPostBody(
                f"Missing required fields for Data Product relationship payload bodies: {missing_fields}"
            )

        payload = {
            "rightTable": self.rightTable,
            "expression": self.expression,
            "sqlDialect": self.sqlDialect,
            "cardinality": self.cardinality,
            "leftNullable": self.leftNullable,
            "rightNullable": self.rightNullable,
        }
        if self.name is not None:
            payload["name"] = self.name
        if self.notes is not None:
            payload["notes"] = self.notes

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductRecordSet(BaseClass):
    """Record set definition inside a data product spec."""

    name: str | None = field(default=None)
    displayName: str | None = field(default=None)
    description: str | None = field(default=None)
    schema: list[DataProductRecordSetField] = field(default_factory=list)
    sample: DataProductRecordSetSample | None = field(default=None)
    dataAccess: list[DataProductDataAccess] = field(default_factory=list)
    relationships: list[DataProductRelationship] = field(default_factory=list)
    extensions: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.schema = _map_list(self.schema, DataProductRecordSetField)
        if isinstance(self.sample, dict):
            self.sample = DataProductRecordSetSample.from_api_response(self.sample)
        self.dataAccess = _map_list(self.dataAccess, DataProductDataAccess)
        self.relationships = _map_list(self.relationships, DataProductRelationship)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for record sets."""

        payload:dict[str, Any] = {}
        if self.name is not None:
            payload["name"] = self.name
        if self.displayName is not None:
            payload["displayName"] = self.displayName
        if self.description is not None:
            payload["description"] = self.description
        if self.schema:
            validate_rest_payload(self.schema, (DataProductRecordSetField,))
            payload["schema"] = [field_item.generate_api_payload() for field_item in self.schema]
        if self.sample is not None:
            payload["sample"] = self.sample.generate_api_payload()
        if self.dataAccess:
            validate_rest_payload(self.dataAccess, (DataProductDataAccess,))
            payload["dataAccess"] = [item.generate_api_payload() for item in self.dataAccess]
        if self.relationships:
            validate_rest_payload(self.relationships, (DataProductRelationship,))
            payload["relationships"] = [item.generate_api_payload() for item in self.relationships]

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductMetric(BaseClass):
    """Metric definition inside data product metadata."""

    displayName: str | None = field(default=None)
    description: str | None = field(default=None)
    type: str | None = field(default=None)
    expression: str | None = field(default=None)
    columns: list[str] = field(default_factory=list)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for data product metrics."""

        if self.displayName is None:
            raise InvalidPostBody("'displayName' is a required field for Data Product metric payload bodies")
        if self.description is None:
            raise InvalidPostBody("'description' is a required field for Data Product metric payload bodies")
        if self.expression is None:
            raise InvalidPostBody("'expression' is a required field for Data Product metric payload bodies")

        payload:dict[str, Any] = {
            "displayName": self.displayName,
            "description": self.description,
            "expression": self.expression,
        }
        if self.type is not None:
            payload["type"] = self.type
        if self.columns:
            payload["columns"] = self.columns
        return payload


@dataclass(kw_only=True)
class DataProductMetadata(BaseClass):
    """Metadata section inside a data product spec."""

    metrics: dict[str, DataProductMetric] = field(default_factory=dict)
    extensions: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.metrics = _map_dict_values(self.metrics, DataProductMetric)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for data product metadata."""

        payload = {}
        if self.metrics:
            payload["metrics"] = {
                key: value.generate_api_payload() if isinstance(value, DataProductMetric) else value
                for key, value in self.metrics.items()
            }
        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductSpecDefinition(BaseClass):
    """Top-level ``product`` block in a data product spec."""

    productId: str | None = field(default=None)
    version: str | None = field(default=None)
    contactEmail: str | None = field(default=None)
    contactName: str | None = field(default=None)
    en: DataProductDescription | None = field(default=None)
    deliverySystems: dict[str, DataProductDeliverySystem] = field(default_factory=dict)
    recordSets: dict[str, DataProductRecordSet] = field(default_factory=dict)
    metadata: DataProductMetadata | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    @classmethod
    @override
    def from_api_response(cls, body_params: dict[str, Any]) -> "DataProductSpecDefinition":
        """Preserve product extension values when loading a wire-format spec.

        Args:
            body_params: Product definition, including any top-level x- fields.

        Returns:
            The product definition with x- fields available in extensions.
        """
        extension_values = {key: value for key, value in body_params.items() if isinstance(key, str) and key.startswith("x-")}
        explicit_extensions = body_params.get("extensions")
        if extension_values and (explicit_extensions is None or isinstance(explicit_extensions, dict)):
            body_params = {**body_params, "extensions": {**extension_values, **(explicit_extensions or {})}}
        return super().from_api_response(body_params)

    def __post_init__(self) -> None:
        if isinstance(self.en, dict):
            self.en = DataProductDescription.from_api_response(self.en)
        self.deliverySystems = _map_dict_values(self.deliverySystems, DataProductDeliverySystem)
        self.recordSets = _map_dict_values(self.recordSets, DataProductRecordSet)
        if isinstance(self.metadata, dict):
            self.metadata = DataProductMetadata.from_api_response(self.metadata)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for the top-level product definition."""

        required_fields = {
            "productId": self.productId,
            "version": self.version,
            "contactEmail": self.contactEmail,
            "contactName": self.contactName,
            "en": self.en,
        }
        missing_fields = [key for key, value in required_fields.items() if value is None]
        if missing_fields:
            raise InvalidPostBody(
                f"Missing required fields for Data Product spec payload bodies: {missing_fields}"
            )

        # Redundant at runtime, but narrows self.en to DataProductDescription for the type checker
        if self.en is None:
            raise InvalidPostBody("'en' is a required field for Data Product spec payload bodies")

        payload: dict[str, Any] = {
            "productId": self.productId,
            "version": self.version,
            "contactEmail": self.contactEmail,
            "contactName": self.contactName,
            "en": self.en.generate_api_payload(),
        }
        if self.deliverySystems:
            payload["deliverySystems"] = {
                key: value.generate_api_payload() if isinstance(value, DataProductDeliverySystem) else value
                for key, value in self.deliverySystems.items()
            }
        if self.recordSets:
            payload["recordSets"] = {
                key: value.generate_api_payload() if isinstance(value, DataProductRecordSet) else value
                for key, value in self.recordSets.items()
            }
        if self.metadata is not None:
            payload["metadata"] = self.metadata.generate_api_payload()

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductSpec(BaseClass):
    """Typed data product specification used in requests and responses."""

    schema: str | None = field(default=None)
    product: DataProductSpecDefinition | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.product, dict):
            self.product = DataProductSpecDefinition.from_api_response(self.product)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for a data product specification."""

        if self.product is None:
            raise InvalidPostBody("'product' is a required field for Data Product spec payload bodies")

        payload:dict[str, Any] = {"product": self.product.generate_api_payload()}
        if self.schema is not None:
            payload["schema"] = self.schema
        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductStandardDisplayName(BaseClass):
    """Display name structure used by marketplace standards."""

    en: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for standard display names."""

        if self.en is None:
            raise InvalidPostBody("'en' is a required field for Data Product standard display names")
        return {"en": self.en}


@dataclass(kw_only=True)
class DataProductStandard(BaseClass):
    """Marketplace badge or standard definition."""

    type: str | None = field(default=None)
    check: str | None = field(default=None)
    key: str | None = field(default=None)
    report_key: str | None = field(default=None)
    displayName: DataProductStandardDisplayName | None = field(default=None)
    onFail: str | None = field(default=None)

    def __post_init__(self) -> None:
        if isinstance(self.displayName, dict):
            self.displayName = DataProductStandardDisplayName.from_api_response(self.displayName)

    def generate_api_payload(self, require_on_fail: bool = False) -> dict[str, Any]:
        """Generate the API payload for marketplace standards."""

        if self.type is None:
            raise InvalidPostBody("'type' is a required field for Data Product standard payload bodies")
        if self.check is None:
            raise InvalidPostBody("'check' is a required field for Data Product standard payload bodies")
        if self.displayName is None:
            raise InvalidPostBody("'displayName' is a required field for Data Product standard payload bodies")
        if self.key is None and self.report_key is None:
            raise InvalidPostBody(
                "Either 'key' or 'report_key' is required for Data Product standard payload bodies"
            )
        if require_on_fail and self.onFail is None:
            raise InvalidPostBody("'onFail' is a required field for marketplace minimum standard payload bodies")

        payload = {
            "type": self.type,
            "check": self.check,
            "displayName": self.displayName.generate_api_payload(),
        }
        if self.key is not None:
            payload["key"] = self.key
        if self.report_key is not None:
            payload["report_key"] = self.report_key
        if self.onFail is not None:
            payload["onFail"] = self.onFail
        return payload


@dataclass(kw_only=True)
class DataMarketplaceLanguage(BaseClass):
    """Localized marketplace properties."""

    name: str | None = field(default=None)
    description: str | None = field(default=None)
    shortDescription: str | None = field(default=None)
    heroImage: str | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for localized marketplace properties."""

        if self.name is None:
            raise InvalidPostBody("'name' is a required field for Data Marketplace language payload bodies")

        payload = {"name": self.name}
        if self.description is not None:
            payload["description"] = self.description
        if self.shortDescription is not None:
            payload["shortDescription"] = self.shortDescription
        if self.heroImage is not None:
            payload["heroImage"] = self.heroImage

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataMarketplaceDefinition(BaseClass):
    """Top-level ``marketplace`` block in a marketplace spec."""

    marketplaceId: str | None = field(default=None)
    contactName: str | None = field(default=None)
    contactEmail: str | None = field(default=None)
    dataProductRequirementsSchema: dict[str, Any] = field(default_factory=dict)
    heroBackgroundColor: str | None = field(default=None)
    badges: list[DataProductStandard] = field(default_factory=list)
    minimumStandard: list[DataProductStandard] = field(default_factory=list)
    en: DataMarketplaceLanguage | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.badges = _map_list(self.badges, DataProductStandard)
        self.minimumStandard = _map_list(self.minimumStandard, DataProductStandard)
        if isinstance(self.en, dict):
            self.en = DataMarketplaceLanguage.from_api_response(self.en)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for a marketplace definition."""

        required_fields = {
            "marketplaceId": self.marketplaceId,
            "contactName": self.contactName,
            "contactEmail": self.contactEmail,
            "en": self.en,
        }
        missing_fields = [key for key, value in required_fields.items() if value is None]
        if missing_fields:
            raise InvalidPostBody(
                f"Missing required fields for Data Marketplace spec payload bodies: {missing_fields}"
            )
        
        if self.en is None:  # narrows self.en to DataProductDescription for the type checker
            raise InvalidPostBody("'en' is a required field for Data Product spec payload bodies")


        payload:dict[str, Any] = {
            "marketplaceId": self.marketplaceId,
            "contactName": self.contactName,
            "contactEmail": self.contactEmail,
            "en": self.en.generate_api_payload(),
        }
        if self.dataProductRequirementsSchema:
            payload["dataProductRequirementsSchema"] = self.dataProductRequirementsSchema
        if self.heroBackgroundColor is not None:
            payload["heroBackgroundColor"] = self.heroBackgroundColor
        if self.badges:
            validate_rest_payload(self.badges, (DataProductStandard,))
            payload["badges"] = [item.generate_api_payload() for item in self.badges]
        if self.minimumStandard:
            validate_rest_payload(self.minimumStandard, (DataProductStandard,))
            payload["minimumStandard"] = [
                item.generate_api_payload(require_on_fail=True) for item in self.minimumStandard
            ]

        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataMarketplaceSpec(BaseClass):
    """Marketplace specification payload used for create and update calls."""

    schema: str | None = field(default=None)
    marketplace: DataMarketplaceDefinition | None = field(default=None)
    extensions: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.marketplace, dict):
            self.marketplace = DataMarketplaceDefinition.from_api_response(self.marketplace)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for a marketplace specification."""

        if self.marketplace is None:
            raise InvalidPostBody("'marketplace' is a required field for Data Marketplace spec payload bodies")

        payload:dict[str, Any] = {"marketplace": self.marketplace.generate_api_payload()}
        if self.schema is not None:
            payload["schema"] = self.schema
        return _merge_extensions(payload, self.extensions, "extensions")


@dataclass(kw_only=True)
class DataProductMarketplaceAssociationMarketplace(BaseClass):
    """Marketplace summary attached to a published data product."""

    external_id: str | None = field(default=None)
    name: str | None = field(default=None)


@dataclass(kw_only=True)
class DataProductMarketplaceAssociationState(BaseClass):
    """Association state for a published data product."""

    status: str | None = field(default=None)
    ts_created: datetime | None = field(default=None)
    ts_updated: datetime | None = field(default=None)

    def __post_init__(self) -> None:
        self.ts_created = _convert_timestamp(self.ts_created)
        self.ts_updated = _convert_timestamp(self.ts_updated)


@dataclass(kw_only=True)
class DataProductMarketplaceAssociation(BaseClass):
    """Marketplace association entry on a data product response."""

    marketplace: DataProductMarketplaceAssociationMarketplace | None = field(default=None)
    state: DataProductMarketplaceAssociationState | None = field(default=None)

    def __post_init__(self) -> None:
        if isinstance(self.marketplace, dict):
            self.marketplace = DataProductMarketplaceAssociationMarketplace.from_api_response(
                self.marketplace
            )
        if isinstance(self.state, dict):
            self.state = DataProductMarketplaceAssociationState.from_api_response(self.state)


@dataclass(kw_only=True)
class DataProductVersionSummary(BaseClass):
    """Version summary returned when ``group_by_product=true``."""

    version_id: str | None = field(default=None)
    name: str | None = field(default=None)
    status: int | str | None = None
    ts_created: datetime | None = field(default=None)
    ts_updated: datetime | None = field(default=None)
    is_peer_minted: bool = False
    marketplace_associations: list[DataProductMarketplaceAssociation] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Normalize version summary timestamps and marketplace associations.

        Args:
            self: Version summary to normalize.

        Returns:
            None. Updates timestamps and associations in place.
        """
        self.ts_created = _convert_timestamp(self.ts_created)
        self.ts_updated = _convert_timestamp(self.ts_updated)
        self.marketplace_associations = _map_list(self.marketplace_associations, DataProductMarketplaceAssociation)


@dataclass(kw_only=True)
class DataProductActiveDraftsResponse(BaseClass):
    """Active-draft resolution for a data product in a marketplace.

    Attributes:
        marketplace_id: External identifier of the marketplace used by the resolver.
        resolved_version_id: External identifier of the version the resolver would
            select, or None when no version is eligible.
        candidates: Eligible versions in the priority order returned by Alation.
    """

    marketplace_id: str
    resolved_version_id: str | None
    candidates: list[DataProductVersionSummary]

    def __post_init__(self) -> None:
        """Validate the response and map candidate dictionaries to version summaries.

        Args:
            self: Active-drafts response to normalize.

        Returns:
            None. Converts candidates in place and preserves their order.

        Raises:
            ValueError: If the marketplace, resolved version, or candidate fields are invalid.
        """
        if not isinstance(self.marketplace_id, str):
            raise ValueError("Active-drafts response 'marketplace_id' must be a string.")
        if self.resolved_version_id is not None and not isinstance(self.resolved_version_id, str):
            raise ValueError("Active-drafts response 'resolved_version_id' must be a string or null.")
        if not isinstance(self.candidates, list) or any(not isinstance(candidate, (dict, DataProductVersionSummary)) for candidate in self.candidates):
            raise ValueError("Active-drafts response 'candidates' must be a list of version objects.")

        self.candidates = _map_list(self.candidates, DataProductVersionSummary)
        if any(not isinstance(candidate.version_id, str) or not candidate.version_id for candidate in self.candidates):
            raise ValueError("Each active-draft candidate must have a non-empty 'version_id' string.")


@dataclass(kw_only=True)
class DataProduct(BaseClass):
    """Data product returned by the Data Products API.

    Attributes:
        spec_json: Original JSON specification dictionary supplied by Alation.
        spec_yaml: Original YAML specification text supplied by Alation.
        spec: Typed specification, populated from JSON or from YAML when JSON is absent.
    """

    product_id: str | None = field(default=None)
    version_id: str | None = field(default=None)
    status: int | str | None = None
    spec_json: dict[str, Any] | None = None
    spec_yaml: str | None = None
    spec: DataProductSpec | None = None # extra property for Allie-SDK to a convenient data class based object
    ts_created: datetime | None = field(default=None)
    ts_updated: datetime | None = field(default=None)
    marketplace_associations: list[DataProductMarketplaceAssociation] = field(default_factory=list)
    versions_details: list[DataProductVersionSummary] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Map the specification and normalize timestamps and related models.

        Args:
            self: Product response to normalize.

        Returns:
            None. Updates the typed fields in place.

        Raises:
            ValueError: If the specification is malformed YAML or is not a mapping.
        """
        specification = self.spec if self.spec is not None else self.spec_json
        if not specification and isinstance(self.spec_yaml, str) and self.spec_yaml.strip():
            try:
                specification = yaml.safe_load(self.spec_yaml)
            except yaml.YAMLError as error:
                message = f"Data product '{self.product_id}' returned invalid YAML in 'spec_yaml'."
                LOGGER.error(message)
                raise ValueError(message) from error

        if isinstance(specification, dict):
            specification = DataProductSpec.from_api_response(specification) if specification else None
        if specification is not None and not isinstance(specification, DataProductSpec):
            message = f"Data product '{self.product_id}' specification must be a mapping."
            LOGGER.error(message)
            raise ValueError(message)

        self.spec = specification
        self.ts_created = _convert_timestamp(self.ts_created)
        self.ts_updated = _convert_timestamp(self.ts_updated)
        self.marketplace_associations = _map_list(
            self.marketplace_associations,
            DataProductMarketplaceAssociation,
        )
        self.versions_details = _map_list(self.versions_details, DataProductVersionSummary)


@dataclass(kw_only=True)
class DataProductMarketplaceContext(BaseClass):
    """Marketplace-specific context returned on search and publish endpoints."""

    badges: list[DataProductStandard] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.badges = _map_list(self.badges, DataProductStandard)


@dataclass(kw_only=True)
class DataProductWithMarketplaceInfo(DataProduct):
    """Data product with marketplace context and a page-visit total when requested."""

    marketplace_context: DataProductMarketplaceContext | None = field(default=None)
    count: int | None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        if isinstance(self.marketplace_context, dict):
            self.marketplace_context = DataProductMarketplaceContext.from_api_response(
                self.marketplace_context
            )


@dataclass(kw_only=True)
class BadgeFilterOption(BaseClass):
    """Badge display details, listing filter ID, and matching product count."""

    id: str
    name: str
    product_count: int
    icon: str | None = None


@dataclass(kw_only=True)
class OwnerFilterOption(BaseClass):
    """An owner or contact name and the identities it matches."""

    id: str
    name: str
    kinds: list[Literal["user", "group", "contact"]]
    user_ids: list[str]
    group_ids: list[str]
    product_count: int


@dataclass(kw_only=True)
class ProductNameFilterOption(BaseClass):
    """A product name and the number of listed products sharing it.

    Attributes:
        id: Value accepted by the product listing's ``product_name`` filter.
        name: Display name returned by Alation.
        product_count: Number of listed products matching this name.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options.md
    """

    id: str
    name: str
    product_count: int


@dataclass(kw_only=True)
class CustomFieldFilterOption(BaseClass):
    """A case-sensitive pick-list value and its matching product count."""

    value: str
    product_count: int


WritableAgentListingStatus = Literal["listed", "warning", "suspended"]
MarketplaceListingStatus = Literal[WritableAgentListingStatus, "overridden"]
StandardEvaluationStatus = Literal["pass", "fail", "not_applicable", "error"]
_ListingStatusFilter = Literal["all", "listed", "warning", "suspended"]
_AgentListingOrderBy = Literal["ts_created", "-ts_created", "ts_updated", "-ts_updated", "status", "-status"]


@dataclass(kw_only=True)
class AgentListingParams(BaseParams):
    """Filters and page bounds for fetching a marketplace's agent listings.

    Attributes:
        order_by: Sort by creation time, update time or status. Prefix with
            a minus sign for descending order. Alation defaults to -ts_updated.
        listing_status: Request listed (default), warning, suspended or all listings.
        limit: Maximum agents per page, from 1 to 1000. Alation defaults to 100.
        offset: Number of agents to skip. Alation defaults to zero.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
    """

    order_by: _AgentListingOrderBy | None = None
    listing_status: _ListingStatusFilter | None = None
    limit: int | None = None
    offset: int | None = None

    @override
    def generate_params_dict(self) -> dict[str, str | int]:
        """Validate and serialize the query for a marketplace's agent listings.

        Args:
            self: Agent listing filters and page bounds.

        Returns:
            Explicit query parameters, including an offset of zero.

        Raises:
            ValueError: If a filter or page bound is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
        """
        message = None
        if self.order_by is not None and self.order_by not in get_args(_AgentListingOrderBy):
            message = f"Unsupported agent listing 'order_by' value {self.order_by!r}."
        elif self.listing_status is not None and self.listing_status not in get_args(_ListingStatusFilter):
            message = f"Unsupported agent 'listing_status' value {self.listing_status!r}."
        elif self.limit is not None and (type(self.limit) is not int or not 1 <= self.limit <= 1000):
            message = "'limit' must be an integer between 1 and 1000."
        elif self.offset is not None and (type(self.offset) is not int or self.offset < 0):
            message = "'offset' must be a non-negative integer."
        if message:
            LOGGER.error(message)
            raise ValueError(message)

        return {item.name: value for item in fields(self) if (value := getattr(self, item.name)) is not None}


def _parse_listing_uuid(value: object) -> UUID | None:
    """Parse a marketplace listing identifier without changing its UUID version.

    Args:
        value: Identifier supplied by the caller or returned by Alation.

    Returns:
        The UUID for a valid string, or None for an invalid identifier.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
    """
    try:
        return UUID(value) if isinstance(value, str) else None
    except ValueError:
        return None


def _is_uuid4(value: object) -> bool:
    """Check whether a marketplace listing identifier uses UUID version 4.

    Args:
        value: Identifier supplied by the caller or returned by Alation.

    Returns:
        True if the value is a UUIDv4 string.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
    """
    identifier = _parse_listing_uuid(value)
    return identifier is not None and identifier.version == 4


@dataclass(kw_only=True)
class ListingActionBody(BaseClass):
    """Optional approval settings for a marketplace listing.

    Alation ignores both fields when the listing takes effect immediately.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
    """

    comment: str | None = None
    workflow_id: str | None = None

    def generate_api_payload(self) -> dict[str, str]:
        """Build the JSON body, omitting unset fields and preserving empty comments.

        Args:
            self: Approval comment and optional workflow UUIDv4.

        Returns:
            The supplied fields, or an empty object for the marketplace defaults.

        Raises:
            InvalidPostBody: If the comment or workflow identifier is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        payload: dict[str, str] = {}
        if self.comment is not None:
            if not isinstance(self.comment, str):
                message = "'comment' must be a string or None."
                LOGGER.error(message)
                raise InvalidPostBody(message)
            payload["comment"] = self.comment
        if self.workflow_id is not None:
            if not _is_uuid4(self.workflow_id):
                message = "'workflow_id' must be a UUIDv4 string or None."
                LOGGER.error(message)
                raise InvalidPostBody(message)
            payload["workflow_id"] = self.workflow_id
        return payload


@dataclass(kw_only=True)
class AgentListingApplyResponse(BaseClass):
    """An agent listing that took effect immediately.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
    """

    message: str
    agent_ref: str
    status: MarketplaceListingStatus

    def __post_init__(self) -> None:
        """Validate the result of an immediate listing.

        Args:
            self: Message, agent UUIDv4 and marketplace status returned by Alation.

        Returns:
            None.

        Raises:
            ValueError: If any response field is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        if not isinstance(self.message, str):
            raise ValueError("'message' must be a string.")
        if not _is_uuid4(self.agent_ref):
            raise ValueError("'agent_ref' must be a UUIDv4 string.")
        if self.status not in get_args(MarketplaceListingStatus):
            raise ValueError(f"Invalid marketplace listing status {self.status!r}.")


@dataclass(kw_only=True)
class MessageResponse(BaseClass):
    """A Data Products acknowledgement containing only a message.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
    """

    message: str

    def __post_init__(self) -> None:
        """Validate the acknowledgement returned by Alation.

        Args:
            self: Response containing the confirmation message.

        Returns:
            None.

        Raises:
            ValueError: If the message is not a string.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
        """
        if not isinstance(self.message, str):
            raise ValueError("'message' must be a string.")


@dataclass(kw_only=True)
class AgentListingWorkflowResponse(BaseClass):
    """An approval request for listing or unlisting an agent.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
    and https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/remove_agent.md
    """

    message: str
    workflow_request_id: str

    def __post_init__(self) -> None:
        """Validate the approval request returned for a listing change.

        Args:
            self: Message and workflow request UUIDv4 returned by Alation.

        Returns:
            None.

        Raises:
            ValueError: If either response field is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agent.md
        """
        if not isinstance(self.message, str):
            raise ValueError("'message' must be a string.")
        if not _is_uuid4(self.workflow_request_id):
            raise ValueError("'workflow_request_id' must be a UUIDv4 string.")


@dataclass(kw_only=True)
class AgentListingStatusUpdate(BaseClass):
    """Requested status for an existing marketplace agent listing.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
    """

    status: WritableAgentListingStatus

    def generate_api_payload(self) -> dict[str, str]:
        """Validate the requested status and build the PUT body.

        Args:
            self: Status change requested by the caller.

        Returns:
            A JSON object containing only the requested status.

        Raises:
            InvalidPostBody: If the status cannot be set by this endpoint.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        if self.status not in get_args(WritableAgentListingStatus):
            message = "'status' must be 'listed', 'warning' or 'suspended'."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        return {"status": self.status}


def _require_data_product_timestamp(value: str | datetime, field_name: str) -> datetime:
    """Parse a required timestamp from a Data Products response.

    Args:
        value: Timestamp string or previously parsed datetime.
        field_name: Response field to identify in validation errors.

    Returns:
        The parsed datetime with its original timezone offset.

    Raises:
        ValueError: If the timestamp is missing or invalid.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
    """
    timestamp = _convert_data_product_timestamp(value)
    if not isinstance(timestamp, datetime):
        raise ValueError(f"'{field_name}' must be a timestamp.")
    return timestamp


@dataclass(kw_only=True)
class AgentSummary(BaseClass):
    """Agent metadata returned with a marketplace listing.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
    """

    id: str
    name: str
    description: str | None
    prompt: str | None
    tags: list[str]
    owner_user_id: str | None
    owner_tenant_user_id: int | None
    created_at: datetime
    updated_at: datetime

    def __post_init__(self) -> None:
        """Validate the agent metadata and parse its timestamps.

        Args:
            self: Agent summary returned by Alation.

        Returns:
            None. Updates both timestamps in place.

        Raises:
            ValueError: If an agent field is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        if _parse_listing_uuid(self.id) is None:
            raise ValueError("Agent 'id' must be a UUID string.")
        if not isinstance(self.name, str):
            raise ValueError("Agent 'name' must be a string.")
        if any(value is not None and not isinstance(value, str) for value in (self.description, self.prompt)):
            raise ValueError("Agent 'description' and 'prompt' must be strings or null.")
        if not isinstance(self.tags, list) or any(not isinstance(tag, str) for tag in self.tags):
            raise ValueError("Agent 'tags' must be a list of strings.")
        if self.owner_user_id is not None and _parse_listing_uuid(self.owner_user_id) is None:
            raise ValueError("Agent 'owner_user_id' must be a UUID string or null.")
        if self.owner_tenant_user_id is not None and type(self.owner_tenant_user_id) is not int:
            raise ValueError("Agent 'owner_tenant_user_id' must be an integer or null.")
        self.created_at = _require_data_product_timestamp(self.created_at, "created_at")
        self.updated_at = _require_data_product_timestamp(self.updated_at, "updated_at")


@dataclass(kw_only=True)
class StandardEvaluationResult(BaseClass):
    """A standard's raw outcome and its effect under the marketplace failure policy.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
    """

    check: str
    explanation: str
    key: str
    passed: bool
    type: str
    status: StandardEvaluationStatus | None

    def __post_init__(self) -> None:
        """Validate the check fields while keeping passed independent of status.

        Args:
            self: One standards evaluation returned by Alation.

        Returns:
            None.

        Raises:
            ValueError: If the check metadata or outcome is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        if not all(isinstance(value, str) for value in (self.check, self.explanation, self.key, self.type)):
            raise ValueError("Standard 'check', 'explanation', 'key' and 'type' must be strings.")
        if not isinstance(self.passed, bool):
            raise ValueError("Standard 'passed' must be a boolean.")
        if self.status is not None and self.status not in get_args(StandardEvaluationStatus):
            raise ValueError(f"Invalid standard evaluation status {self.status!r}.")


@dataclass(kw_only=True)
class AgentListingDetail(BaseClass):
    """A marketplace listing with its effective status, agent and stored checks.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_agents.md
    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/get_agent.md
    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
    """

    target_kind: Literal["agent"]
    target_id: str
    agent_ref: str
    external_marketplace_id: str
    status: MarketplaceListingStatus
    ts_created: datetime
    ts_updated: datetime
    name: str | None
    agent: AgentSummary | None
    standards_evaluation: list[StandardEvaluationResult] | None
    standards_checked_at: datetime | None

    def __post_init__(self) -> None:
        """Validate the listing and convert timestamps and nested response objects.

        Args:
            self: Listing returned by a collection, lookup or status update.

        Returns:
            None. Populates the typed fields in place and preserves null values.

        Raises:
            ValueError: If the listing, timestamps or nested data are invalid.
            TypeError: If a nested object lacks a required field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/update_agent_status.md
        """
        if self.target_kind != "agent":
            raise ValueError("'target_kind' must be 'agent'.")
        agent_uuid = _parse_listing_uuid(self.agent_ref)
        if agent_uuid is None or agent_uuid.version != 4 or _parse_listing_uuid(self.target_id) != agent_uuid:
            raise ValueError("'agent_ref' and 'target_id' must identify the same UUIDv4.")
        if not isinstance(self.external_marketplace_id, str) or not self.external_marketplace_id.strip():
            raise ValueError("'external_marketplace_id' must be a non-empty string.")
        if self.status not in get_args(MarketplaceListingStatus):
            raise ValueError(f"Invalid marketplace listing status {self.status!r}.")
        if self.name is not None and not isinstance(self.name, str):
            raise ValueError("'name' must be a string or null.")
        self.ts_created = _require_data_product_timestamp(self.ts_created, "ts_created")
        self.ts_updated = _require_data_product_timestamp(self.ts_updated, "ts_updated")
        if self.standards_checked_at is not None:
            self.standards_checked_at = _require_data_product_timestamp(self.standards_checked_at, "standards_checked_at")
        if isinstance(self.agent, dict):
            self.agent = AgentSummary.from_api_response(self.agent)
        elif self.agent is not None and not isinstance(self.agent, AgentSummary):
            raise ValueError("'agent' must be an object or null.")
        if self.standards_evaluation is not None:
            if not isinstance(self.standards_evaluation, list) or any(not isinstance(item, (dict, StandardEvaluationResult)) for item in self.standards_evaluation):
                raise ValueError("'standards_evaluation' must be a list of objects or null.")
            self.standards_evaluation = _map_list(self.standards_evaluation, StandardEvaluationResult)


_MarketplaceFilterType = Literal["domain", "badge", "owner", "productName", "customField"]
_MarketplaceFilterSource = Literal["catalog", "template"]
_MarketplaceFilterMode = Literal["all", "none", "selected"]


@dataclass(kw_only=True)
class AvailableMarketplaceFilter(BaseClass):
    """One built-in or pick-list filter available to a marketplace admin.

    Only custom fields have a fieldId and source. Options are plain strings.
    None means domain choices are fetched separately or catalog choices could
    not be read. An empty list means the filter has no choices.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
    """

    type: _MarketplaceFilterType
    fieldId: str | None
    name: str
    source: _MarketplaceFilterSource | None
    options: list[str] | None
    enabled: bool
    position: int | None

    def __post_init__(self) -> None:
        """Validate the filter metadata and preserve null and empty options.

        Args:
            self: Filter returned by Alation.

        Returns:
            None.

        Raises:
            ValueError: If the filter type, metadata or options are invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        if self.type not in get_args(_MarketplaceFilterType):
            raise ValueError(f"Unsupported marketplace filter type {self.type!r}.")
        if not isinstance(self.name, str):
            raise ValueError("Filter 'name' must be a string.")
        if self.type == "customField":
            if not isinstance(self.fieldId, str) or not self.fieldId.strip():
                raise ValueError("A custom field filter requires a non-empty 'fieldId'.")
            if self.source not in get_args(_MarketplaceFilterSource):
                raise ValueError("A custom field filter 'source' must be 'catalog' or 'template'.")
        elif self.fieldId is not None or self.source is not None:
            raise ValueError("Built-in filters require null 'fieldId' and 'source'.")
        if self.type == "domain" and self.options is not None:
            raise ValueError("Domain filter 'options' must be null. Use get_marketplace_domains for domain choices.")
        if self.options is not None and (not isinstance(self.options, list) or any(not isinstance(option, str) for option in self.options)):
            raise ValueError("Filter 'options' must be a list of strings or null.")
        if not isinstance(self.enabled, bool):
            raise ValueError("Filter 'enabled' must be a boolean.")
        if self.position is not None and (type(self.position) is not int or self.position < 0):
            raise ValueError("Filter 'position' must be a non-negative integer or null.")


@dataclass(kw_only=True)
class AvailableMarketplaceFilters(BaseClass):
    """Effective marketplace filter mode and all available filters in API order.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
    """

    mode: _MarketplaceFilterMode
    filters: list[AvailableMarketplaceFilter]

    def __post_init__(self) -> None:
        """Map filter entries and check their settings against the effective mode.

        Args:
            self: Available marketplace filters returned by Alation.

        Returns:
            None. Replaces filter dictionaries with typed entries in API order.

        Raises:
            ValueError: If the mode or filter settings are invalid.
            TypeError: If a filter lacks a required field.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_available_marketplace_filters.md
        """
        if self.mode not in get_args(_MarketplaceFilterMode):
            raise ValueError("Marketplace filter 'mode' must be 'all', 'none' or 'selected'.")
        if not isinstance(self.filters, list) or any(not isinstance(item, (dict, AvailableMarketplaceFilter)) for item in self.filters):
            raise ValueError("'filters' must be a list of objects.")
        self.filters = _map_list(self.filters, AvailableMarketplaceFilter)
        for item in self.filters:
            if self.mode != "selected" and item.enabled != (self.mode == "all"):
                raise ValueError(f"Filter 'enabled' conflicts with mode {self.mode!r}.")
            if (item.position is not None) != (self.mode == "selected" and item.enabled):
                raise ValueError("Only enabled filters in 'selected' mode must have a 'position'.")


@dataclass(kw_only=True)
class MarketplaceFilterGroup(BaseClass):
    """A configured filter group with its options in display order.

    A ``domain`` group only sets the filter's position. Its ``options`` are
    ``None``. Use ``get_marketplace_domains`` to fetch domain choices and counts.
    """

    type: _MarketplaceFilterType
    name: str
    options: list[BadgeFilterOption | OwnerFilterOption | ProductNameFilterOption | CustomFieldFilterOption] | None = None
    fieldId: str | None = None
    source: _MarketplaceFilterSource | None = None

    def __post_init__(self) -> None:
        """Parse each option into the SDK data model for its group type.

        Args:
            self: Filter group to normalize.

        Returns:
            None. Updates options in their original order.

        Raises:
            ValueError: If the group type is unsupported or a domain group supplies inline options.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options.md
        """
        if self.type == "domain":
            if self.options:
                message = "Unexpected inline domain filter options. Fetch domain choices from the marketplace domains endpoint."
                LOGGER.error(message)
                raise ValueError(message)
            self.options = None
            return

        # Figure out which option class to use for a filter group
        # Create a lookup table which maps each allowed group type to its option data model
        allowed_group_types: dict[str, type[BaseClass]] = {
            "badge": BadgeFilterOption,
            "owner": OwnerFilterOption,
            "productName": ProductNameFilterOption,
            "customField": CustomFieldFilterOption,
        }
        # Looks up this group's type
        # Note: type is defined as a property of this data class and restricted to certain values by `Literal`.
        required_option_model = allowed_group_types.get(self.type)
        # .get(self.type) returns the matching class. If the type isn't in the dict, it returns None and doesn't raise a KeyError.
        if required_option_model is None:
            message = f"Unsupported marketplace filter group type: {self.type!r}."
            LOGGER.error(message)
            raise ValueError(message)
        # Convert each raw option from the API response into an instance of that class.
        self.options = _map_list(self.options, required_option_model)


@dataclass(kw_only=True)
class MarketplaceFilterOptions(BaseClass):
    """Configured filter groups and the deprecated badge and owner lists.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplace-listings/list_marketplace_filter_options
    """

    groups: list[MarketplaceFilterGroup] = field(default_factory=list)
    badges: list[BadgeFilterOption] = field(default_factory=list)
    owners: list[OwnerFilterOption] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Parse enabled groups and legacy options while preserving response order.

        Args:
            self: Marketplace filter options to normalize.

        Returns:
            None. Updates groups, badges, and owners with typed objects.
        """
        self.groups = _map_list(self.groups, MarketplaceFilterGroup)
        self.badges = _map_list(self.badges, BadgeFilterOption)
        self.owners = _map_list(self.owners, OwnerFilterOption)


@dataclass(kw_only=True)
class DataProductSourceInfo(BaseClass):
    """Catalog object or semantic source linked to a data product version."""

    catalog_object_id: int | None = None
    catalog_object_type: str | None = None
    ds_id: int | None = None
    semantic_view_fqn: str | None = None
    source_name: str
    source_provider: str
    source_type: str


@dataclass(kw_only=True)
class DataProductSourceCreate(BaseClass):
    """Source details to attach to a data product.

    Attributes:
        source_name: Name of the source object.
        source_provider: Provider such as snowflake, databricks, or looker.
        source_type: Object type such as semantic_view, bi_report, or metric_view.
        catalog_object_id: Optional Alation ID of the catalog object.
        catalog_object_type: Optional Alation object type such as semantic_model.
        ds_id: Optional Alation data source ID that contains the object.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_source.md
    """

    source_name: str
    source_provider: str
    source_type: str
    catalog_object_id: int | None = None
    catalog_object_type: str | None = None
    ds_id: int | None = None

    def generate_api_payload(self) -> dict[str, str | int]:
        """Validate and serialize the source details for the create request.

        Args:
            self: Source details to serialize.

        Returns:
            JSON payload containing the required fields and any set catalog fields.

        Raises:
            InvalidPostBody: If a field has an invalid type or exceeds its maximum length.
        """
        text_fields = {
            "source_name": (self.source_name, 500),
            "source_provider": (self.source_provider, 100),
            "source_type": (self.source_type, 100),
        }
        if self.catalog_object_type is not None:
            text_fields["catalog_object_type"] = (self.catalog_object_type, 100)

        payload: dict[str, str | int] = {}
        for field_name, (value, max_length) in text_fields.items():
            if not isinstance(value, str) or len(value) > max_length:
                message = f"'{field_name}' must be a string of at most {max_length} characters."
                LOGGER.error(message)
                raise InvalidPostBody(message)
            payload[field_name] = value

        for field_name, identifier in (("catalog_object_id", self.catalog_object_id), ("ds_id", self.ds_id)):
            if identifier is None:
                continue
            if not isinstance(identifier, int) or isinstance(identifier, bool):
                message = f"'{field_name}' must be an integer or None."
                LOGGER.error(message)
                raise InvalidPostBody(message)
            payload[field_name] = identifier

        return payload


@dataclass(kw_only=True)
class DataProductSourceResponse(BaseClass):
    """Source returned by Alation after it is added to a data product.

    Attributes:
        id: UUID of the source.
        data_product_id: Internal UUID of the associated product.
        source_name: Name of the source object.
        source_provider: Provider of the source object.
        source_type: Type of the source object.
        catalog_object_id: Alation catalog object ID, if recorded.
        catalog_object_type: Alation catalog object type, if recorded.
        ds_id: Alation data source ID, if recorded.
        ts_created: Creation timestamp.
        ts_updated: Last update timestamp.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_source.md
    """

    id: str
    data_product_id: str
    source_name: str
    source_provider: str
    source_type: str
    catalog_object_id: int | None
    catalog_object_type: str | None
    ds_id: int | None
    ts_created: datetime
    ts_updated: datetime

    def __post_init__(self) -> None:
        """Parse API timestamps while preserving their timezone offsets.

        Args:
            self: Source response to normalize.

        Returns:
            None. Updates the timestamps in place.

        Raises:
            ValueError: If a timestamp is invalid.
        """
        for field_name in ("ts_created", "ts_updated"):
            timestamp = _convert_data_product_timestamp(getattr(self, field_name))
            if not isinstance(timestamp, datetime):
                raise ValueError(f"Data product source '{field_name}' must be a timestamp.")
            setattr(self, field_name, timestamp)


@dataclass(kw_only=True)
class DataProductVersion(DataProduct):
    """A single data product version with its settings and related metadata.

    Attributes:
        id: Internal UUID of the product version.
        data_product_id: Internal UUID of the parent product.
        badges: Marketplace badges granted to the version.
        chat_enabled: Whether chat is enabled for the version.
        related_assets_enabled: Whether the related assets section is shown.
        delivery_systems_enabled: Whether the Get Data button is shown.
        marketplace_context: Marketplace-specific properties returned by Alation.
        bookmarked: Whether the current user has bookmarked the product.
        bookmarked_at: When the current user bookmarked the product.
        bookmark_count: Tenant-wide bookmark count, or None when unavailable.
        pending_review_count: Pending peer revisions if requested and visible.
        ds_ids: Data source IDs referenced by the version's record sets.
        privacy_mode: Privacy mode derived from product permissions.
        owner: Owner information when populated by Alation.
        release_notes: Release notes for the version.
        auto_improvements_enabled: Whether automatic improvements are enabled.
        auto_sync_on_mde: Whether to sync from the source on metadata extraction.
        auto_export_on_publish: Whether to export when the listing is approved.
        has_unresolved_drift: Whether the product has open drift.
        latest_drift_summary: Summary of the most recent drift.
        sources: Sources linked to the product version.
    """

    id: str | None = None
    data_product_id: str | None = None
    badges: dict[str, Any] | None = None
    chat_enabled: bool = False
    related_assets_enabled: bool = True
    delivery_systems_enabled: bool = True
    marketplace_context: dict[str, Any] | None = None
    bookmarked: bool = False
    bookmarked_at: datetime | None = None
    bookmark_count: int | None = None
    pending_review_count: int | None = None
    ds_ids: list[int] | None = None
    privacy_mode: Literal["public", "private_unrestricted", "private_restricted"] | None = None
    owner: dict[str, Any] | None = None
    release_notes: str | None = None
    auto_improvements_enabled: bool | None = None
    auto_sync_on_mde: bool | None = None
    auto_export_on_publish: bool | None = None
    has_unresolved_drift: bool = False
    latest_drift_summary: str | None = None
    sources: list[DataProductSourceInfo] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Normalize product version timestamps and source information.

        Args:
            self: Product version to normalize.

        Returns:
            None. Updates timestamps and nested models in place.

        Raises:
            ValueError: If a timestamp is invalid.
        """
        super().__post_init__()
        self.bookmarked_at = _convert_data_product_timestamp(self.bookmarked_at)
        if self.bookmarked_at is not None and not isinstance(self.bookmarked_at, datetime):
            raise ValueError("'bookmarked_at' must be a timestamp or null.")
        self.sources = _map_list(self.sources, DataProductSourceInfo)


@dataclass(kw_only=True)
class BookmarkedDataProduct(DataProductVersion):
    """Latest product version returned by the bookmarked data products endpoint.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_bookmarked_data_products.md
    """


@dataclass(kw_only=True)
class BookmarkedDataProductsResponse(BaseClass):
    """Bookmarked data products with the API's pagination metadata.

    Attributes:
        count: Total number of bookmarked products before pagination.
        next: Next page URL, or None when there are no further pages.
        previous: Previous page URL, or None when there is no prior page.
        results: Latest versions of bookmarked products in API order.
    """

    count: int
    next: str | None
    previous: str | None
    results: list[BookmarkedDataProduct]

    def __post_init__(self) -> None:
        """Validate the page and map its product results to SDK models.

        Args:
            self: Page of bookmarked products to normalize.

        Returns:
            None. Replaces result dictionaries with typed products.

        Raises:
            ValueError: If the page metadata or result list is malformed.
        """
        if type(self.count) is not int or self.count < 0:
            raise ValueError("Bookmarked products response 'count' must be a non-negative integer.")
        for link in (self.next, self.previous):
            if link is not None and (not isinstance(link, str) or not link.strip()):
                raise ValueError("Bookmarked products page links must be non-empty strings or null.")
        if not isinstance(self.results, list) or any(not isinstance(product, (dict, BookmarkedDataProduct)) for product in self.results):
            raise ValueError("Bookmarked products response 'results' must be a list of objects.")
        self.results = _map_list(self.results, BookmarkedDataProduct)


@dataclass(kw_only=True)
class DataProductSearchResultItem(BaseClass):
    """Marketplace search match containing a product and its suggestion.

    Attributes:
        product (DataProductWithMarketplaceInfo | None): Matching data product.
        suggestion (str | None): Suggestion supplied by the API for this match.
    """

    product: DataProductWithMarketplaceInfo | None = field(default=None)
    suggestion: str | None = field(default=None)

    def __post_init__(self) -> None:
        """Convert the nested product payload into an SDK model.

        Args:
            self (DataProductSearchResultItem): Search match to normalize.

        Returns:
            None: Updates ``self.product`` in place when it is a dictionary.
        """
        if isinstance(self.product, dict):
            self.product = DataProductWithMarketplaceInfo.from_api_response(self.product)


@dataclass(kw_only=True)
class DataProductSearchResponse(BaseClass):
    """Response returned by a marketplace data product search.

    Attributes:
        results (list[DataProductSearchResultItem]): Matching products and suggestions.
        search_id (str | None): Identifier assigned to this search by the API.
    """

    results: list[DataProductSearchResultItem] = field(default_factory=list)
    search_id: str | None = field(default=None)

    def __post_init__(self) -> None:
        """Convert search result dictionaries into SDK models.

        Args:
            self (DataProductSearchResponse): Search response to normalize.

        Returns:
            None: Updates ``self.results`` in place with typed search matches.
        """
        self.results = _map_list(self.results, DataProductSearchResultItem)


@dataclass(kw_only=True)
class DataProductDriftCheckResponse(BaseClass):
    """Outcome of a synchronous drift check stored in ``JobDetails.result``.

    Attributes:
        peer_created (bool): Alation's flag indicating whether the check created a peer revision.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/trigger_drift_check.md
    """

    peer_created: bool


@dataclass(kw_only=True)
class DataProductPublicationResponse(BaseClass):
    """Approval response stored in a data product publication job's result.

    Attributes:
        message (str | None): API message describing a publish, update, or unpublish request.
        workflow_request_id (str | None): Identifier of the approval workflow request.
    """

    message: str | None = field(default=None)
    workflow_request_id: str | None = field(default=None)


def _convert_data_product_timestamp(value: str | datetime | None) -> datetime | None:
    """Convert an ISO 8601 timestamp from the Data Products API.

    Args:
        value (str | datetime | None): API timestamp, parsed timestamp, or null.

    Returns:
        datetime | None: Parsed timestamp, preserving its timezone, or None.

    Raises:
        ValueError: If a timestamp string is invalid.
    """
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.removesuffix("Z") + ("+00:00" if value.endswith("Z") else ""))
        except ValueError:
            LOGGER.error("Invalid Data Products timestamp: %r.", value)
            raise
    return value


@dataclass(kw_only=True)
class DataProductNotificationParams(BaseParams):
    """Optional filters and pagination bounds for data product notifications.

    Attributes:
        visibility: Consumer, internal, or all. Alation uses the editor view
            for an omitted value or internal when the caller can update the product.
        entry_type: Notification event type, such as version_published or manual.
        status: Draft, active, removed, or all.
        read: Read-state filter for the consumer view.
        limit: Notifications per page, from 1 to 500. The API defaults to 50.
        offset: Number of notifications to skip. The API defaults to 0.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_notifications.md
    """

    visibility: str | None = None
    entry_type: str | None = None
    status: str | None = None
    read: bool | None = None
    limit: int | None = None
    offset: int | None = None

    @override
    def generate_params_dict(self) -> dict[str, str | int | bool]:
        """Validate and serialize the notification filters and page bounds.

        Args:
            self: Notification query parameters to serialize.

        Returns:
            Explicit query parameters, including False and zero values.

        Raises:
            ValueError: If a parameter falls outside the documented options.
        """
        message = None
        if self.visibility is not None and self.visibility not in ("consumer", "internal", "all"):
            message = "Notification 'visibility' must be 'consumer', 'internal', or 'all'."
        elif self.entry_type is not None and self.entry_type not in (
            "version_published",
            "drift_detected",
            "drift_approved",
            "drift_dismissed",
            "dq_stale",
            "manual",
            "feed_approval_needed",
            "feed_published",
            "feed_subscribed",
            "peer_accepted",
            "peer_dismissed",
            "dp_export_failed",
            "enrichment_completed",
            "enrichment_failed",
            "listing_suspended",
            "listing_resumed",
        ):
            message = f"Unsupported notification 'entry_type': {self.entry_type!r}."
        elif self.status is not None and self.status not in ("draft", "active", "removed", "all"):
            message = "Notification 'status' must be 'draft', 'active', 'removed', or 'all'."
        elif self.read is not None and not isinstance(self.read, bool):
            message = "Notification 'read' must be a boolean."
        elif self.limit is not None and (type(self.limit) is not int or not 1 <= self.limit <= 500):
            message = "Notification 'limit' must be an integer between 1 and 500."
        elif self.offset is not None and (type(self.offset) is not int or self.offset < 0):
            message = "Notification 'offset' must be a non-negative integer."
        if message:
            LOGGER.error(message)
            raise ValueError(message)

        return {item.name: getattr(self, item.name) for item in fields(self) if getattr(self, item.name) is not None}


@dataclass(kw_only=True)
class DataProductNotificationCreate(BaseClass):
    """Request body for creating a manual data product notification.

    Attributes:
        title: Notification title of at most 200 characters.
        body: Optional notification text.
        visibility: Audience for the notification. Defaults to "all".
        urgent: Whether to mark the notification as urgent. Defaults to False.
        send_email: Email delivery override. None uses Alation's automatic behavior.
        status: Lifecycle status, either "draft" or "active". Defaults to "active".

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_notification.md
    """

    title: str
    body: str | None = None
    visibility: Literal["consumer", "internal", "all"] = "all"
    urgent: bool = False
    send_email: bool | None = None
    status: Literal["draft", "active"] = "active"

    def generate_api_payload(self) -> dict[str, Any]:
        """Validate and serialize the manual notification request.

        Args:
            self: Notification request to serialize.

        Returns:
            Request fields with unset nullable values omitted.

        Raises:
            InvalidPostBody: If a field does not meet the API requirements.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/create_notification.md
        """
        message = None
        if not isinstance(self.title, str) or len(self.title) > 200:
            message = "Notification 'title' must be a string of at most 200 characters."
        elif self.body is not None and not isinstance(self.body, str):
            message = "Notification 'body' must be a string or None."
        elif self.visibility not in ("consumer", "internal", "all"):
            message = "Notification 'visibility' must be 'consumer', 'internal', or 'all'."
        elif not isinstance(self.urgent, bool):
            message = "Notification 'urgent' must be a boolean."
        elif self.send_email is not None and not isinstance(self.send_email, bool):
            message = "Notification 'send_email' must be a boolean or None."
        elif self.status not in ("draft", "active"):
            message = "Notification 'status' must be 'draft' or 'active'."
        if message is not None:
            LOGGER.error(message)
            raise InvalidPostBody(message)

        LOGGER.debug("Generating a manual data product notification payload.")
        payload = {
            "title": self.title,
            "body": self.body,
            "visibility": self.visibility,
            "urgent": self.urgent,
            "send_email": self.send_email,
            "status": self.status,
        }
        return {name: value for name, value in payload.items() if value is not None}


@dataclass(kw_only=True)
class DataProductNotification(BaseClass):
    """Notification entry returned for a data product.

    Attributes:
        id: Notification UUID.
        external_version_id: External product version ID when present.
        peer_id: Related peer revision UUID when present.
        entry_type: Notification event type.
        title: Notification title.
        body: Notification body when present.
        visibility: Audience for the notification.
        source: Origin of the notification.
        status: Notification lifecycle status.
        send_email: Whether email delivery was requested, when specified.
        urgent: Whether the notification is urgent.
        email_sent: Whether the notification email was sent.
        email_sent_at: Timestamp of email delivery when present.
        is_read: Read state reported by Alation.
        created_by: ID of the user who created the notification when present.
        ts_created: Notification creation timestamp.
        ts_updated: Notification update timestamp.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_notifications.md
    """

    id: str
    external_version_id: str | None
    peer_id: str | None
    entry_type: str
    title: str
    body: str | None
    visibility: str
    source: str
    status: str
    send_email: bool | None
    urgent: bool
    email_sent: bool
    email_sent_at: datetime | None
    is_read: bool
    created_by: int | None
    ts_created: datetime
    ts_updated: datetime

    def __post_init__(self) -> None:
        """Convert notification timestamps to datetime objects.

        Args:
            self: Notification to normalize.

        Returns:
            None. Updates the timestamp fields in place.

        Raises:
            ValueError: If a timestamp is invalid or a required timestamp is null.
        """
        created = _convert_data_product_timestamp(self.ts_created)
        updated = _convert_data_product_timestamp(self.ts_updated)
        email_sent = _convert_data_product_timestamp(self.email_sent_at)
        if not isinstance(created, datetime) or not isinstance(updated, datetime):
            raise ValueError("Notification 'ts_created' and 'ts_updated' must be timestamps.")
        if email_sent is not None and not isinstance(email_sent, datetime):
            raise ValueError("Notification 'email_sent_at' must be a timestamp or null.")
        self.ts_created = created
        self.ts_updated = updated
        self.email_sent_at = email_sent


@dataclass(kw_only=True)
class DataProductNotificationsResponse(BaseClass):
    """Data product notifications and counts returned by Alation.

    Attributes:
        data: Notifications in the order returned by Alation.
        total: Number of matching notifications before pagination.
        unread_count: Unread count reported by Alation, or None when unavailable.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_notifications.md
    """

    data: list[DataProductNotification]
    total: int
    unread_count: int | None

    def __post_init__(self) -> None:
        """Validate the response counts and convert nested notifications.

        Args:
            self: Notification response to normalize.

        Returns:
            None. Replaces notification dictionaries with typed models.

        Raises:
            ValueError: If data or counts are malformed.
        """
        if not isinstance(self.data, list) or any(not isinstance(notification, (dict, DataProductNotification)) for notification in self.data):
            raise ValueError("Notification response 'data' must be a list of objects.")
        if type(self.total) is not int or self.total < 0:
            raise ValueError("Notification response 'total' must be a non-negative integer.")
        if self.unread_count is not None and (type(self.unread_count) is not int or self.unread_count < 0):
            raise ValueError("Notification response 'unread_count' must be a non-negative integer or null.")
        self.data = _map_list(self.data, DataProductNotification)


@dataclass(kw_only=True)
class DataProductNotificationSettingsUpdate(BaseClass):
    """Partial update to the notification and email settings for a data product.

    Attributes:
        auto_email_enabled: Enable or disable automatic notification emails.
        email_on_drift: Enable or disable email notifications for drift events.
        email_on_version: Enable or disable email notifications for version events.
        email_on_status_change: Enable or disable email notifications for status changes.

    Each field defaults to None and is omitted from the request when unset.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_notification_settings.md
    """

    auto_email_enabled: bool | None = None
    email_on_drift: bool | None = None
    email_on_version: bool | None = None
    email_on_status_change: bool | None = None

    def generate_api_payload(self) -> dict[str, bool]:
        """Validate and serialize the settings included in the update.

        Args:
            self: Notification settings update to serialize.

        Returns:
            The supplied boolean settings, including explicit False values.

        Raises:
            InvalidPostBody: If a setting is neither a boolean nor None.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_notification_settings.md
        """
        LOGGER.debug("Generating a data product notification settings update payload.")
        payload: dict[str, bool] = {}
        for setting in fields(self):
            value = getattr(self, setting.name)
            if value is None:
                continue
            if not isinstance(value, bool):
                message = f"Notification setting '{setting.name}' must be a boolean or None."
                LOGGER.error(message)
                raise InvalidPostBody(message)
            payload[setting.name] = value
        return payload


@dataclass(kw_only=True)
class DataProductNotificationSettings(BaseClass):
    """Notification and email settings for a data product.

    Attributes:
        auto_email_enabled: Whether automatic notification emails are enabled.
        email_on_drift: Whether drift events trigger email notifications.
        email_on_version: Whether version events trigger email notifications.
        email_on_status_change: Whether status changes trigger email notifications.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_notification_settings.md
    """

    auto_email_enabled: bool
    email_on_drift: bool
    email_on_version: bool
    email_on_status_change: bool

    def __post_init__(self) -> None:
        """Validate the four notification setting values.

        Returns:
            None. Returns normally when every setting is a boolean.

        Raises:
            ValueError: If a setting is not a boolean.
        """
        for setting in fields(self):
            if not isinstance(getattr(self, setting.name), bool):
                raise ValueError(f"Notification setting '{setting.name}' must be a boolean.")


@dataclass(kw_only=True)
class DataProductReviewsParams(BaseParams):
    """Optional parameters for listing owned products with pending reviews.

    Attributes:
        limit: Number of products per page, from 1 to 200. The API defaults to 100.
        offset: Number of products to skip. The API defaults to 0.
        items_limit: Maximum review items per product, from 1 to 200. The API defaults to 100.
        include_contract_alerts: Include products' contract alert rows in items and counts. The API defaults to True.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_product_reviews.md
    """

    limit: int | None = None
    offset: int | None = None
    items_limit: int | None = None
    include_contract_alerts: bool | None = None

    @override
    def generate_params_dict(self) -> dict[str, int | bool]:
        """Validate and serialize the review query parameters.

        Args:
            self: Review query parameters to serialize.

        Returns:
            Non-null query parameters, including False and zero values.

        Raises:
            ValueError: If a parameter has an invalid type or is out of range.
        """
        for parameter_name in ("limit", "items_limit"):
            limit = getattr(self, parameter_name)
            if limit is not None and (type(limit) is not int or not 1 <= limit <= 200):
                message = f"Product reviews '{parameter_name}' must be an integer between 1 and 200."
                LOGGER.error(message)
                raise ValueError(message)

        if self.offset is not None and (type(self.offset) is not int or self.offset < 0):
            message = "Product reviews 'offset' must be a non-negative integer."
            LOGGER.error(message)
            raise ValueError(message)
        if self.include_contract_alerts is not None and not isinstance(self.include_contract_alerts, bool):
            message = "Product reviews 'include_contract_alerts' must be a boolean."
            LOGGER.error(message)
            raise ValueError(message)

        return {item.name: getattr(self, item.name) for item in fields(self) if getattr(self, item.name) is not None}


@dataclass(kw_only=True)
class _DataProductReviewItem(BaseClass):
    """Fields shared by peer and contract review items."""

    created_at: datetime
    version_id: str
    external_version_id: str

    def __post_init__(self) -> None:
        """Convert the review timestamp to a datetime.

        Args:
            self: Review item to normalize.

        Returns:
            None. Updates created_at in place.

        Raises:
            ValueError: If created_at is missing a valid timestamp.
        """
        created_at = _convert_data_product_timestamp(self.created_at)
        if not isinstance(created_at, datetime):
            raise ValueError("Product review item 'created_at' must be a timestamp.")
        self.created_at = created_at


@dataclass(kw_only=True)
class DataProductPeerReviewItem(_DataProductReviewItem):
    """Pending peer revision for a product version.

    Attributes:
        type: Kind of peer revision.
        created_at: Timestamp of the peer revision.
        target_id: Internal UUID of the peer revision.
        external_product_id: External identifier of the affected product.
        product_name: Name of the affected product, if available.
        version_id: Internal UUID of the source version.
        external_version_id: External identifier of the source version.
    """

    type: Literal["drift_heal", "chat_feedback", "suggested_improvement", "enrichment"]
    target_id: str
    external_product_id: str
    product_name: str | None


@dataclass(kw_only=True)
class DataProductContractReviewItem(_DataProductReviewItem):
    """Open contract issues rolled up for one product version.

    Attributes:
        type: Discriminator for a contract alert row.
        created_at: First detection time of the newest open issue.
        count: Number of open contract issues on the version.
        version_id: Internal UUID of the affected version.
        external_version_id: External identifier of the affected version.
    """

    type: Literal["contract_alerts"]
    count: int


@dataclass(kw_only=True)
class DataProductReviews(BaseClass):
    """Pending review items for one product.

    Attributes:
        external_product_id: External product identifier.
        name: Product name, if available.
        count: Number of review items returned in items.
        total_count: Number of matching review items before applying items_limit.
        items: Pending peer revisions and contract alert rows.
    """

    external_product_id: str
    name: str | None
    count: int
    total_count: int
    items: list[DataProductPeerReviewItem | DataProductContractReviewItem]

    def __post_init__(self) -> None:
        """Map nested review items using their type discriminator.

        Args:
            self: Product review summary to normalize.

        Returns:
            None. Updates items in place with typed review items.

        Raises:
            ValueError: If items is malformed or a review type is unsupported.
        """
        if not isinstance(self.items, list):
            raise ValueError("Product review 'items' must be a list.")
        review_items: list[DataProductPeerReviewItem | DataProductContractReviewItem] = []
        for item in self.items:
            if isinstance(item, (DataProductPeerReviewItem, DataProductContractReviewItem)):
                review_items.append(item)
                continue
            if not isinstance(item, dict):
                raise ValueError("Product review items must be objects.")
            item_type = item.get("type")
            if item_type == "contract_alerts":
                review_items.append(DataProductContractReviewItem.from_api_response(item))
            elif item_type in ("drift_heal", "chat_feedback", "suggested_improvement", "enrichment"):
                review_items.append(DataProductPeerReviewItem.from_api_response(item))
            else:
                raise ValueError(f"Unsupported product review item type: {item_type!r}.")
        self.items = review_items


@dataclass(kw_only=True)
class DataProductReviewsResponse(BaseClass):
    """Product reviews and pagination metadata.

    Attributes:
        data: Products with pending reviews.
        total: Number of matching products before product pagination.
        next: Next product page URL, or None when there are no more pages.
        previous: Previous product page URL, or None on the first page.
        total_pending_count: Review item count across all matching products before any limits.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_product_reviews.md
    """

    data: list[DataProductReviews]
    total: int
    next: str | None
    previous: str | None
    total_pending_count: int

    def __post_init__(self) -> None:
        """Validate page metadata and convert nested product reviews.

        Args:
            self: Product reviews page to normalize.

        Returns:
            None. Updates data in place with typed product reviews.

        Raises:
            ValueError: If data, totals, or page links are malformed.
        """
        if not isinstance(self.data, list) or any(not isinstance(product, (dict, DataProductReviews)) for product in self.data):
            raise ValueError("Product reviews response 'data' must be a list of objects.")
        for count in (self.total, self.total_pending_count):
            if type(count) is not int or count < 0:
                raise ValueError("Product reviews response totals must be non-negative integers.")
        for link in (self.next, self.previous):
            if link is not None and (not isinstance(link, str) or not link.strip()):
                raise ValueError("Product reviews page links must be non-empty strings or null.")
        self.data = _map_list(self.data, DataProductReviews)


@dataclass(kw_only=True)
class DataProductWorkflowActionRequest(BaseClass):
    """Optional body for approving a workflow request (WorkflowActionRequest).

    Attributes:
        comment (str | None): Comment attached to the approval. None omits the
            field; an empty string is sent unchanged.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md
    """

    comment: str | None = None

    def generate_api_payload(self) -> dict[str, Any]:
        """Validate and serialize the optional approval comment.

        Args:
            self (DataProductWorkflowActionRequest): Approval body to serialize.

        Returns:
            dict[str, Any]: Comment object, or an empty object when unset.

        Raises:
            InvalidPostBody: If comment is neither a string nor None.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/approve_workflow_request.md
        """
        if self.comment is not None and not isinstance(self.comment, str):
            message = "'comment' must be a string or None for workflow approvals."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        LOGGER.debug("Generating workflow approval action payload.")
        return {"comment": self.comment} if self.comment is not None else {}


@dataclass(kw_only=True)
class DataProductWorkflowUserInfo(BaseClass):
    """Hydrated workflow initiator or feed creator (API CreatorRef schema)."""

    id: int | None = None
    name: str | None = None
    display_name: str | None = None
    photo_url: str | None = None
    url: str | None = None


@dataclass(kw_only=True)
class DataProductRelatedFeedsParams(BaseParams):
    """Page bounds for listing feeds linked to a data product.

    Attributes:
        limit: Maximum feeds per page, from 1 to 200. The API defaults to 50.
        offset: Number of feeds to skip. The API defaults to 0.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/get_related_feeds.md
    """

    limit: int | None = None
    offset: int | None = None

    @override
    def generate_params_dict(self) -> dict[str, int]:
        """Validate and serialize the explicitly set page bounds.

        Args:
            self: Page bounds to serialize.

        Returns:
            Query parameters, including an explicitly set zero offset.

        Raises:
            ValueError: If a bound is out of range or has an invalid type.
        """
        params: dict[str, int] = {}
        if self.limit is not None:
            if type(self.limit) is not int or not 1 <= self.limit <= 200:
                message = "Related feeds 'limit' must be an integer between 1 and 200."
                LOGGER.error(message)
                raise ValueError(message)
            params["limit"] = self.limit
        if self.offset is not None:
            if type(self.offset) is not int or self.offset < 0:
                message = "Related feeds 'offset' must be a non-negative integer."
                LOGGER.error(message)
                raise ValueError(message)
            params["offset"] = self.offset
        return params


@dataclass(kw_only=True)
class DataProductFeedScheduleOwner(BaseClass):
    """User whose data-source credentials are used by a feed's live schedule."""

    id: int
    user: DataProductWorkflowUserInfo
    since: datetime | None = None

    def __post_init__(self) -> None:
        """Normalize the schedule owner's user details and start time.

        Args:
            self: Schedule owner to normalize.

        Returns:
            None. Updates the user and timestamp in place.
        """
        if isinstance(self.user, dict):
            self.user = DataProductWorkflowUserInfo.from_api_response(self.user)
        self.since = _convert_data_product_timestamp(self.since)


@dataclass(kw_only=True)
class DataProductFeedComponentCounts(BaseClass):
    """Counts of charts, individual metric cards, insights, and tables across a feed's pages."""

    charts: int = 0
    metric_cards: int = 0
    insights: int = 0
    tables: int = 0


@dataclass(kw_only=True)
class DataProductFeedPageSummary(BaseClass):
    """Feed tab label, position, latest run status, and component counts."""

    id: str
    position: int
    title: str
    latest_run_status: str | None = None
    chart_count: int = 0
    metric_cards_count: int = 0
    insights_count: int = 0
    table_count: int = 0


@dataclass(kw_only=True)
class DataProductFeedRunChart(BaseClass):
    """Latest feed run with its main component's rendering payload as API JSON."""

    id: str
    status: str
    triggered_at: datetime | None = None
    completed_at: datetime | None = None
    approved_at: datetime | None = None
    latest_main_component: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        """Convert run timestamps to datetime values.

        Args:
            self: Feed run to normalize.

        Returns:
            None. Updates the run timestamps in place.
        """
        self.triggered_at = _convert_data_product_timestamp(self.triggered_at)
        self.completed_at = _convert_data_product_timestamp(self.completed_at)
        self.approved_at = _convert_data_product_timestamp(self.approved_at)


@dataclass(kw_only=True)
class DataProductFeedLinkedObject(BaseClass):
    """Catalog object linked to a feed, with an external ID and optional link metadata."""

    object_type: str
    object_id: str
    name: str
    description: str | None = None
    link_metadata: dict[str, Any] | None = None
    type_specific_data: dict[str, Any] | None = None


@dataclass(kw_only=True)
class DataProductRelatedFeed(BaseClass):
    """Feed returned by the related feeds endpoint (API FeedListItemResponse schema)."""

    id: str
    external_feed_id: str
    privacy_mode: str = "private_restricted"
    auto_publish_enabled: bool | None = None
    schedule_enabled: bool = True
    agent_config_id: str | None = None
    schedule_cron: str | None = None
    timezone: str = "UTC"
    status: str | None = None
    created_by: int | None = None
    created_by_info: DataProductWorkflowUserInfo = field(default_factory=DataProductWorkflowUserInfo)
    schedule_owner: DataProductFeedScheduleOwner | None = None
    search_context: str | None = None
    page_count: int = 0
    first_page_title: str | None = None
    first_page_description: str | None = None
    component_counts: DataProductFeedComponentCounts = field(default_factory=DataProductFeedComponentCounts)
    pages: list[DataProductFeedPageSummary] = field(default_factory=list)
    latest_chart: DataProductFeedRunChart | None = None
    linked_objects: list[DataProductFeedLinkedObject] = field(default_factory=list)
    subscriber_count: int = 0
    bookmark_count: int = 0
    is_bookmarked: bool = False
    bookmarked_at: datetime | None = None
    is_subscribed: bool = False
    permissions: list[str] = field(default_factory=list)
    ts_created: datetime | None = None
    ts_updated: datetime | None = None

    def __post_init__(self) -> None:
        """Convert nested feed details and ISO 8601 timestamps to SDK values.

        Args:
            self: Linked feed to normalize.

        Returns:
            None. Updates nested fields and timestamps in place.
        """
        if isinstance(self.created_by_info, dict):
            self.created_by_info = DataProductWorkflowUserInfo.from_api_response(self.created_by_info)
        if isinstance(self.schedule_owner, dict):
            self.schedule_owner = DataProductFeedScheduleOwner.from_api_response(self.schedule_owner)
        if isinstance(self.component_counts, dict):
            self.component_counts = DataProductFeedComponentCounts.from_api_response(self.component_counts)
        if isinstance(self.latest_chart, dict):
            self.latest_chart = DataProductFeedRunChart.from_api_response(self.latest_chart)
        self.pages = _map_list(self.pages, DataProductFeedPageSummary)
        self.linked_objects = _map_list(self.linked_objects, DataProductFeedLinkedObject)
        self.bookmarked_at = _convert_data_product_timestamp(self.bookmarked_at)
        self.ts_created = _convert_data_product_timestamp(self.ts_created)
        self.ts_updated = _convert_data_product_timestamp(self.ts_updated)


@dataclass(kw_only=True)
class DataProductRelatedFeedsResponse(BaseClass):
    """Visible linked feeds with the total match count and page links."""

    count: int
    next: str | None
    previous: str | None
    results: list[DataProductRelatedFeed]

    def __post_init__(self) -> None:
        """Validate pagination metadata and convert feed results to SDK models.

        Args:
            self: Linked feeds response to normalize.

        Returns:
            None. Replaces result dictionaries with typed feeds.

        Raises:
            ValueError: If the count, page links, or results collection are malformed.
        """
        if type(self.count) is not int or self.count < 0:
            raise ValueError("Related feeds response 'count' must be a non-negative integer.")
        for link in (self.next, self.previous):
            if link is not None and (not isinstance(link, str) or not link.strip()):
                raise ValueError("Related feeds page links must be non-empty strings or null.")
        if not isinstance(self.results, list) or any(not isinstance(feed, (dict, DataProductRelatedFeed)) for feed in self.results):
            raise ValueError("Related feeds response 'results' must be a list of objects.")
        self.results = _map_list(self.results, DataProductRelatedFeed)


@dataclass(kw_only=True)
class DataProductWorkflowProductInfo(BaseClass):
    """Product identity and contact details attached to a workflow request."""

    external_product_id: str | None = None
    data_product_version: str | None = None
    name: str | None = None
    contact_name: str | None = None
    contact_email: str | None = None
    chat_enabled: bool = False


@dataclass(kw_only=True)
class DataProductWorkflowAgentSummary(BaseClass):
    """Agent details returned when a workflow targets an agent."""

    id: str | None = None
    name: str | None = None
    description: str | None = None
    prompt: str | None = None
    tags: list[str] = field(default_factory=list)
    owner_user_id: str | None = None
    owner_tenant_user_id: int | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    def __post_init__(self) -> None:
        """Normalize the agent's timestamps.

        Args:
            self (DataProductWorkflowAgentSummary): Agent summary to normalize.

        Returns:
            None: Updates timestamps in place.
        """
        self.created_at = _convert_data_product_timestamp(self.created_at)
        self.updated_at = _convert_data_product_timestamp(self.updated_at)


@dataclass(kw_only=True)
class DataProductWorkflowFeedSummary(BaseClass):
    """Feed identity and creator details attached to a workflow request."""

    id: str | None = None
    external_feed_id: str | None = None
    name: str | None = None
    description: str | None = None
    page_count: int = 0
    created_by: int | None = None
    created_by_info: DataProductWorkflowUserInfo | None = None
    ts_created: datetime | None = None
    ts_updated: datetime | None = None

    def __post_init__(self) -> None:
        """Normalize feed creator details and timestamps.

        Args:
            self (DataProductWorkflowFeedSummary): Feed summary to normalize.

        Returns:
            None: Updates the nested creator and timestamps in place.
        """
        if isinstance(self.created_by_info, dict):
            self.created_by_info = DataProductWorkflowUserInfo.from_api_response(self.created_by_info)
        self.ts_created = _convert_data_product_timestamp(self.ts_created)
        self.ts_updated = _convert_data_product_timestamp(self.ts_updated)


@dataclass(kw_only=True)
class DataProductWorkflowRequest(BaseClass):
    """Approval workflow request (API WorkflowRequestInstance schema).

    Product, version, marketplace, workflow, and target IDs on this response are
    internal UUIDs. The nested product and external_marketplace_id expose the
    external identifiers accepted by the list filters. action_payload remains
    the API's JSON/YAML string and standards_evaluation retains arbitrary fields.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/list_workflow_requests.md
    """

    id: str | None = None
    workflow_id: str | None = None
    data_product_id: str | None = None
    data_product_version_id: str | None = None
    product: DataProductWorkflowProductInfo | None = None
    marketplace_id: str | None = None
    external_marketplace_id: str | None = None
    target_kind: str = "data_product_version"
    target_id: str | None = None
    agent: DataProductWorkflowAgentSummary | None = None
    feed: DataProductWorkflowFeedSummary | None = None
    action_type: str | None = None
    action_payload: str | None = None
    status: str | None = None
    current_step_order: int | None = None
    required_approval_count: int = 0
    current_approval_count: int = 0
    comments: str | None = None
    initiated_by: int | None = None
    initiator_info: DataProductWorkflowUserInfo | None = None
    initiated_at: datetime | None = None
    completed_at: datetime | None = None
    standards_evaluation: list[dict[str, Any]] | None = None
    ts_created: datetime | None = None
    ts_updated: datetime | None = None

    def __post_init__(self) -> None:
        """Convert nested workflow details and timestamps into SDK values.

        Args:
            self (DataProductWorkflowRequest): Workflow request to normalize.

        Returns:
            None: Updates nested models and timestamps in place, preserving nulls.
        """
        if isinstance(self.product, dict):
            self.product = DataProductWorkflowProductInfo.from_api_response(self.product)
        if isinstance(self.initiator_info, dict):
            self.initiator_info = DataProductWorkflowUserInfo.from_api_response(self.initiator_info)
        if isinstance(self.agent, dict):
            self.agent = DataProductWorkflowAgentSummary.from_api_response(self.agent)
        if isinstance(self.feed, dict):
            self.feed = DataProductWorkflowFeedSummary.from_api_response(self.feed)
        self.initiated_at = _convert_data_product_timestamp(self.initiated_at)
        self.completed_at = _convert_data_product_timestamp(self.completed_at)
        self.ts_created = _convert_data_product_timestamp(self.ts_created)
        self.ts_updated = _convert_data_product_timestamp(self.ts_updated)


@dataclass(kw_only=True)
class DataProductWorkflowRequestParams(BaseParams):
    """Optional workflow filters; setting limit or offset selects one page.

    data_product_id and marketplace_id are external IDs; target_id is an internal
    UUID. With explicit pagination, the API defaults to limit=50 and offset=0.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/approval-workflows/list_workflow_requests.md
    """

    data_product_id: str | None = None
    marketplace_id: str | None = None
    target_id: str | None = None
    status: str | None = None
    created_by_me: bool | None = None
    limit: int | None = None
    offset: int | None = None

    @override
    def generate_params_dict(self) -> dict[str, Any]:
        """Validate and serialize filters using the endpoint's offset key.

        Args:
            self (DataProductWorkflowRequestParams): Filters to serialize.

        Returns:
            dict[str, Any]: Non-null filters, retaining False and zero values.

        Raises:
            ValueError: If status is unsupported, limit is outside 1..100, or
                offset is negative; pagination values must be integers.
        """
        message = None
        if self.status is not None and self.status not in ("pending_approval", "approved", "rejected", "cancelled"):
            message = "Workflow status must be 'pending_approval', 'approved', 'rejected', or 'cancelled'."
        elif self.limit is not None and (type(self.limit) is not int or not 1 <= self.limit <= 100):
            message = "Workflow request 'limit' must be an integer between 1 and 100."
        elif self.offset is not None and (type(self.offset) is not int or self.offset < 0):
            message = "Workflow request 'offset' must be a non-negative integer."
        if message:
            LOGGER.error(message)
            raise ValueError(message)

        return {item.name: getattr(self, item.name) for item in fields(self) if getattr(self, item.name) is not None}


@dataclass(kw_only=True)
class DataMarketplace(BaseClass):
    """Marketplace returned by the Data Products API."""

    external_marketplace_id: str | None = field(default=None)
    name: str | None = field(default=None)
    spec: DataMarketplaceSpec | None = field(default=None)
    spec_yaml: str | None = field(default=None)
    products: list[DataProduct] = field(default_factory=list)
    products_total: int | None = field(default=None)

    def __post_init__(self) -> None:
        if isinstance(self.spec, dict):
            self.spec = DataMarketplaceSpec.from_api_response(self.spec)
        self.products = _map_list(self.products, DataProduct)


@dataclass(kw_only=True)
class MarketplaceProductCounts(BaseClass):
    """Marketplace totals by listing status and privacy mode.

    ``owner_deactivated`` counts listed or warning products with a missing or
    deactivated owner. It is None when Alation cannot disclose or retrieve owner status.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
    """

    total: int
    listed: int
    warning: int
    suspended: int
    public: int
    unrestricted: int
    restricted: int
    owner_deactivated: int | None = None

    def __post_init__(self) -> None:
        """Validate the counts returned by Alation.

        Args:
            self: Marketplace product counts to validate.

        Returns:
            None. Only the owner count may be unavailable.

        Raises:
            ValueError: If a supplied count is not a non-negative integer.
        """
        for count in fields(self):
            value = getattr(self, count.name)
            if count.name == "owner_deactivated" and value is None:
                continue
            if type(value) is not int or value < 0:
                raise ValueError(f"Product count '{count.name}' must be a non-negative integer.")


@dataclass(kw_only=True)
class MarketplaceAdminStats(BaseClass):
    """Statistics for all products in a marketplace, regardless of individual product permissions.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/get_marketplace_admin_stats.md
    """

    product_counts: MarketplaceProductCounts

    def __post_init__(self) -> None:
        """Convert the nested product counts to a typed model.

        Args:
            self: Marketplace statistics returned by Alation.

        Returns:
            None. Updates product_counts in place.

        Raises:
            ValueError: If product_counts is not an object or a count is invalid.
            TypeError: If a required count is missing.
        """
        if isinstance(self.product_counts, dict):
            self.product_counts = MarketplaceProductCounts.from_api_response(self.product_counts)
        elif not isinstance(self.product_counts, MarketplaceProductCounts):
            raise ValueError("'product_counts' must be an object.")


@dataclass(kw_only=True)
class _ApprovalWorkflowRecord(BaseClass):
    """Identity and timestamps shared by workflows, steps, and approver assignments."""

    id: str
    ts_created: datetime
    ts_updated: datetime

    def __post_init__(self) -> None:
        """Check the record ID and parse the two required timestamps.

        Args:
            self: Workflow record returned by Alation.

        Returns:
            None. Preserves the timezone of each timestamp.

        Raises:
            ValueError: If the ID or either timestamp is invalid.
        """
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Workflow record 'id' must be a non-empty string.")
        for field_name in ("ts_created", "ts_updated"):
            timestamp = _convert_data_product_timestamp(getattr(self, field_name))
            if not isinstance(timestamp, datetime):
                raise ValueError(f"Workflow record '{field_name}' must be a timestamp.")
            setattr(self, field_name, timestamp)


@dataclass(kw_only=True)
class ApprovalWorkflowStepApprover(_ApprovalWorkflowRecord):
    """A step assignment whose approver_id is a user ID, group ID, or role name."""

    workflow_step_id: str
    approver_type: Literal["user", "group", "role"]
    approver_id: str

    def __post_init__(self) -> None:
        """Validate the approver assignment and parse its timestamps.

        Args:
            self: Assignment to a workflow step.

        Returns:
            None. Keeps user and group IDs as strings.

        Raises:
            ValueError: If the assignment or its timestamps are invalid.
        """
        super().__post_init__()
        if self.approver_type not in ("user", "group", "role"):
            raise ValueError("'approver_type' must be 'user', 'group', or 'role'.")
        if not isinstance(self.workflow_step_id, str) or not isinstance(self.approver_id, str):
            raise ValueError("'workflow_step_id' and 'approver_id' must be strings.")


@dataclass(kw_only=True)
class ApprovalWorkflowStep(_ApprovalWorkflowRecord):
    """One review stage, including its approval threshold and assigned approvers."""

    workflow_id: str
    step_order: int
    step_name: str | None
    description: str | None
    required_approvals_count: int
    approvers: list[ApprovalWorkflowStepApprover]

    def __post_init__(self) -> None:
        """Validate a review stage and convert its approvers and timestamps.

        Args:
            self: Step returned within an approval workflow.

        Returns:
            None. Replaces approver dictionaries with typed assignments.

        Raises:
            ValueError: If the step or its approvers are malformed.
            TypeError: If an approver lacks a required field.
        """
        super().__post_init__()
        if not isinstance(self.workflow_id, str):
            raise ValueError("'workflow_id' must be a string.")
        if any(value is not None and not isinstance(value, str) for value in (self.step_name, self.description)):
            raise ValueError("'step_name' and 'description' must be strings or null.")
        if type(self.step_order) is not int or type(self.required_approvals_count) is not int:
            raise ValueError("'step_order' and 'required_approvals_count' must be integers.")
        if not isinstance(self.approvers, list) or any(not isinstance(item, (dict, ApprovalWorkflowStepApprover)) for item in self.approvers):
            raise ValueError("'approvers' must be a list of objects.")
        self.approvers = _map_list(self.approvers, ApprovalWorkflowStepApprover)


@dataclass(kw_only=True)
class ApprovalWorkflow(_ApprovalWorkflowRecord):
    """Configured approval rules for listing, unlisting, or editing a product.

    marketplace_id is the internal UUID and external_marketplace_id is the
    caller-facing identifier. Both are None for global workflows.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_approval_workflows_for_marketplace.md
    """

    name: str | None
    description: str | None
    marketplace_id: str | None
    external_marketplace_id: str | None
    action_types: list[Literal["list", "unlist", "edit"]]
    is_active: bool
    is_default: bool | None
    can_be_deleted: bool | None
    created_by: int | None
    steps: list[ApprovalWorkflowStep]

    def __post_init__(self) -> None:
        """Validate the workflow settings and convert steps and timestamps.

        Args:
            self: Approval workflow returned by Alation.

        Returns:
            None. Replaces step dictionaries with typed steps in API order.

        Raises:
            ValueError: If the workflow or a nested record is malformed.
            TypeError: If a nested record lacks a required field.
        """
        super().__post_init__()
        for field_name in ("name", "description", "marketplace_id", "external_marketplace_id"):
            value = getattr(self, field_name)
            if value is not None and not isinstance(value, str):
                raise ValueError(f"'{field_name}' must be a string or null.")
        if not isinstance(self.action_types, list) or any(action not in ("list", "unlist", "edit") for action in self.action_types):
            raise ValueError("'action_types' must be a list of 'list', 'unlist', or 'edit' actions.")
        if not isinstance(self.is_active, bool):
            raise ValueError("'is_active' must be a boolean.")
        if any(flag is not None and not isinstance(flag, bool) for flag in (self.is_default, self.can_be_deleted)):
            raise ValueError("'is_default' and 'can_be_deleted' must be booleans or null.")
        if self.created_by is not None and type(self.created_by) is not int:
            raise ValueError("'created_by' must be an integer or null.")
        if not isinstance(self.steps, list) or any(not isinstance(item, (dict, ApprovalWorkflowStep)) for item in self.steps):
            raise ValueError("'steps' must be a list of objects.")
        self.steps = _map_list(self.steps, ApprovalWorkflowStep)


class _Omitted(Enum):
    """Distinguish an omitted update property from an explicit null."""

    VALUE = "omitted"


@dataclass(kw_only=True)
class MarketplaceAggregationRuleCreate(BaseClass):
    """Aggregation type and optional parameters for creating or updating a marketplace field.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
    """

    type: str
    params: dict[str, Any] | None = None

    def generate_api_payload(self) -> dict[str, Any]:
        """Validate the rule and omit unset parameters.

        Args:
            self: Aggregation rule to include in the field definition.

        Returns:
            The rule type and any supplied parameter object, including an empty one.

        Raises:
            InvalidPostBody: If the rule type or parameters have the wrong shape.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        if not isinstance(self.type, str):
            message = "Aggregation rule 'type' must be a string."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        if self.params is not None and not isinstance(self.params, dict):
            message = "Aggregation rule 'params' must be a dictionary or None."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        return {"type": self.type} if self.params is None else {"type": self.type, "params": self.params}


@dataclass(kw_only=True)
class MarketplaceCustomFieldCreate(BaseClass):
    """Request body for creating a marketplace custom field.

    Attributes:
        name: Display name of 1 to 255 characters.
        type: Field type of 1 to 50 characters.
        related_field_id: Optional Alation custom field ID, kept as a string.
        aggregation_rule: Optional rule model or dictionary with a type and optional params.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
    """

    name: str
    type: str
    related_field_id: str | None = None
    aggregation_rule: MarketplaceAggregationRuleCreate | dict[str, Any] | None = None

    def generate_api_payload(self) -> dict[str, Any]:
        """Validate and serialize a marketplace custom field creation request.

        Args:
            self: Field definition to send to Alation.

        Returns:
            JSON request body with unset optional fields omitted.

        Raises:
            InvalidPostBody: If a field or its aggregation rule is invalid.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_marketplace_custom_field.md
        """
        payload: dict[str, Any] = {"name": self.name, "type": self.type}
        if self.related_field_id is not None:
            payload["related_field_id"] = self.related_field_id
        if self.aggregation_rule is not None:
            payload["aggregation_rule"] = self.aggregation_rule
        return _serialize_marketplace_custom_field(payload, partial=False)


@dataclass(kw_only=True)
class MarketplaceCustomFieldUpdate(BaseClass):
    """Partial update to a marketplace custom field. Pass None to send JSON null.

    Attributes:
        name: Display name of 1 to 255 characters.
        type: Field type of 1 to 50 characters.
        related_field_id: Linked Alation custom field ID as a string.
        aggregation_rule: Rule model or dictionary with a type and optional params.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
    """

    name: str | _Omitted | None = _Omitted.VALUE
    type: str | _Omitted | None = _Omitted.VALUE
    related_field_id: str | _Omitted | None = _Omitted.VALUE
    aggregation_rule: MarketplaceAggregationRuleCreate | dict[str, Any] | _Omitted | None = _Omitted.VALUE

    def generate_api_payload(self) -> dict[str, Any]:
        """Validate the supplied changes and omit properties the caller left unset.

        Args:
            self: Changes to the marketplace field definition.

        Returns:
            JSON request body containing only supplied properties, including explicit nulls.

        Raises:
            InvalidPostBody: If a field or its aggregation rule is invalid.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
        """
        payload = {item.name: value for item in fields(self) if (value := getattr(self, item.name)) is not _Omitted.VALUE}
        return _serialize_marketplace_custom_field(payload, partial=True)


def _serialize_marketplace_custom_field(payload: dict[str, Any], *, partial: bool) -> dict[str, Any]:
    """Validate a create or update body and serialize any aggregation rule.

    Args:
        payload: Field properties selected for the request.
        partial: Whether name and type can be omitted or null for an update.

    Returns:
        The validated request body with any rule converted to a JSON object.

    Raises:
        InvalidPostBody: If a field or its aggregation rule is invalid.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_marketplace_custom_field.md
    """
    for field_name, maximum_length in (("name", 255), ("type", 50)):
        value = payload.get(field_name)
        if partial and value is None:
            continue
        if not isinstance(value, str) or not 1 <= len(value) <= maximum_length:
            message = f"'{field_name}' must be a string of 1 to {maximum_length} characters."
            LOGGER.error(message)
            raise InvalidPostBody(message)

    if payload.get("related_field_id") is not None and not isinstance(payload["related_field_id"], str):
        message = "'related_field_id' must be a string or None."
        LOGGER.error(message)
        raise InvalidPostBody(message)

    rule = payload.get("aggregation_rule")
    explicit_null_params = partial and isinstance(rule, dict) and "params" in rule and rule["params"] is None
    if isinstance(rule, dict):
        try:
            rule = MarketplaceAggregationRuleCreate(**rule)
        except TypeError as error:
            message = "'aggregation_rule' must contain 'type' and may also contain 'params'."
            LOGGER.error(message)
            raise InvalidPostBody(message) from error
    if rule is not None:
        if not isinstance(rule, MarketplaceAggregationRuleCreate):
            message = "'aggregation_rule' must be a MarketplaceAggregationRuleCreate, a dictionary or None."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        payload["aggregation_rule"] = rule.generate_api_payload()
        if explicit_null_params:
            payload["aggregation_rule"]["params"] = None
    return payload


@dataclass(kw_only=True)
class MarketplaceAggregationRule(BaseClass):
    """Aggregation type and parameters for a marketplace custom field.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
    """

    type: str
    params: dict[str, Any] | None

    def __post_init__(self) -> None:
        """Validate a rule while preserving all type-specific parameters.

        Args:
            self: Aggregation rule returned by Alation.

        Returns:
            None.

        Raises:
            ValueError: If the rule type or parameters have the wrong shape.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        if not isinstance(self.type, str):
            raise ValueError("Aggregation rule 'type' must be a string.")
        if self.params is not None and not isinstance(self.params, dict):
            raise ValueError("Aggregation rule 'params' must be an object or null.")


@dataclass(kw_only=True)
class MarketplaceCustomField(BaseClass):
    """A field definition with an optional link to an Alation custom field.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
    """

    id: str
    name: str
    type: str
    related_field_id: str | None
    aggregation_rule: MarketplaceAggregationRule | None

    def __post_init__(self) -> None:
        """Validate the field definition and convert its aggregation rule.

        Args:
            self: Marketplace custom field returned by Alation.

        Returns:
            None. Keeps both identifiers as strings when present.

        Raises:
            ValueError: If a field or aggregation rule has an invalid value.
            TypeError: If the aggregation rule lacks a required key.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_custom_fields.md
        """
        if not isinstance(self.id, str) or UUID(self.id).version != 4:
            raise ValueError("Marketplace custom field 'id' must be a UUIDv4 string.")
        if not isinstance(self.name, str) or not isinstance(self.type, str):
            raise ValueError("Marketplace custom field 'name' and 'type' must be strings.")
        if self.related_field_id is not None and not isinstance(self.related_field_id, str):
            raise ValueError("'related_field_id' must be a string or null.")
        if isinstance(self.aggregation_rule, dict):
            self.aggregation_rule = MarketplaceAggregationRule.from_api_response(self.aggregation_rule)
        elif self.aggregation_rule is not None and not isinstance(self.aggregation_rule, MarketplaceAggregationRule):
            raise ValueError("'aggregation_rule' must be an object or null.")


_DomainOrderBy = Literal["product_count", "mostProducts", "name", "alphabetical", "recentlyAdded", "mostPopular"]


@dataclass(kw_only=True)
class MarketplaceDomainParams(BaseParams):
    """Filters and page bounds for listing marketplace domains.

    Attributes:
        order_by: Domain sort order. Alation defaults to product_count.
        listing_status: Products to count. The default, listed, excludes suspended products.
        domain_id: Up to 500 catalog domain IDs. Explicit IDs take precedence over the marketplace selection.
        use_spec_selection: Use the marketplace's manual browseDomains selection in its configured order.
        limit: Maximum domains per page, from 1 to 500. Alation defaults to 100.
        offset: Number of domains to skip. Alation defaults to zero.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
    """

    order_by: _DomainOrderBy | None = None
    listing_status: _ListingStatusFilter | None = None
    domain_id: list[int] | None = None
    use_spec_selection: bool | None = None
    limit: int | None = None
    offset: int | None = None

    @override
    def generate_params_dict(self) -> dict[str, str | int | list[int]]:
        """Validate domain filters and serialize the supplied query parameters.

        Args:
            self: Marketplace domain filters and page bounds.

        Returns:
            Query parameters with one domain_id value per requested domain.

        Raises:
            ValueError: If a filter or page bound is invalid.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        message = None
        if self.order_by is not None and self.order_by not in get_args(_DomainOrderBy):
            message = f"Unsupported marketplace domain 'order_by' value {self.order_by!r}."
        elif self.listing_status is not None and self.listing_status not in get_args(_ListingStatusFilter):
            message = f"Unsupported marketplace domain 'listing_status' value {self.listing_status!r}."
        elif self.domain_id is not None and (
            not isinstance(self.domain_id, list) or len(self.domain_id) > 500 or any(type(identifier) is not int for identifier in self.domain_id)
        ):
            message = "'domain_id' must be a list of at most 500 integers."
        elif self.use_spec_selection is not None and not isinstance(self.use_spec_selection, bool):
            message = "'use_spec_selection' must be a boolean."
        elif self.limit is not None and (type(self.limit) is not int or not 1 <= self.limit <= 500):
            message = "'limit' must be an integer between 1 and 500."
        elif self.offset is not None and (type(self.offset) is not int or self.offset < 0):
            message = "'offset' must be a non-negative integer."
        if message:
            LOGGER.error(message)
            raise ValueError(message)

        params = {item.name: value for item in fields(self) if (value := getattr(self, item.name)) is not None and value != []}
        if self.use_spec_selection is not None:
            params["use_spec_selection"] = str(self.use_spec_selection).lower()
        return params


@dataclass(kw_only=True)
class DomainProductCount(BaseClass):
    """One marketplace domain and its distinct, visible product count.

    The row's domain_id belongs to domain_ids, which includes every member of
    an alias group. Rows for explicitly requested members share the group count.
    Unknown requested domains have a null name and a zero count.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
    """

    domain_id: int
    domain_ids: list[int]
    name: str | None
    ancestor_titles: list[str]
    product_count: int

    def __post_init__(self) -> None:
        """Validate a domain row without changing its alias group or ancestor order.

        Args:
            self: Domain and product count returned by Alation.

        Returns:
            None.

        Raises:
            ValueError: If an identifier, title, or product count is invalid.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        if type(self.domain_id) is not int:
            raise ValueError("'domain_id' must be an integer.")
        if (
            not isinstance(self.domain_ids, list)
            or any(type(identifier) is not int for identifier in self.domain_ids)
            or self.domain_id not in self.domain_ids
        ):
            raise ValueError("'domain_ids' must be a list of integers containing 'domain_id'.")
        if self.name is not None and not isinstance(self.name, str):
            raise ValueError("'name' must be a string or null.")
        if not isinstance(self.ancestor_titles, list) or any(not isinstance(title, str) for title in self.ancestor_titles):
            raise ValueError("'ancestor_titles' must be a list of strings.")
        if type(self.product_count) is not int or self.product_count < 0:
            raise ValueError("'product_count' must be a non-negative integer.")


@dataclass(kw_only=True)
class MarketplaceDomainsResponse(BaseClass):
    """One page of domains with the total number of matches across all pages.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
    """

    count: int
    results: list[DomainProductCount]
    next: str | None = None
    previous: str | None = None

    def __post_init__(self) -> None:
        """Validate the page metadata and convert domain rows to SDK models.

        Args:
            self: Marketplace domains page returned by Alation.

        Returns:
            None. Replaces result dictionaries with typed domains in API order.

        Raises:
            ValueError: If the page metadata or a domain row is invalid.
            TypeError: If a domain lacks a required field.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_marketplace_domains.md
        """
        if type(self.count) is not int or self.count < 0:
            raise ValueError("Marketplace domains 'count' must be a non-negative integer.")
        for link in (self.next, self.previous):
            if link is not None and (not isinstance(link, str) or not link.strip()):
                raise ValueError("Marketplace domain page links must be non-empty strings or null.")
        if not isinstance(self.results, list) or any(not isinstance(item, (dict, DomainProductCount)) for item in self.results):
            raise ValueError("Marketplace domains 'results' must be a list of objects.")
        self.results = _map_list(self.results, DomainProductCount)


UIPageTemplateType = Literal["data_product", "marketplace"]


def _validate_ui_page_template_name(name: str) -> str:
    """Check the display name for template creation or update.

    Args:
        name: Proposed display name.

    Returns:
        The unchanged display name.

    Raises:
        InvalidPostBody: If the name is not a string of 1 to 255 characters.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
    """
    if not isinstance(name, str) or not 1 <= len(name) <= 255:
        message = "UI page template 'name' must be a string of 1 to 255 characters."
        LOGGER.error(message)
        raise InvalidPostBody(message)
    return name


def _validate_ui_page_template_spec(spec: str) -> str:
    """Check the YAML syntax and page type for template creation or update.

    Args:
        spec: Complete YAML layout for a data product or marketplace page.

    Returns:
        The original YAML string, including comments and formatting.

    Raises:
        InvalidPostBody: If the YAML or its template.type is invalid.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
    """
    if not isinstance(spec, str) or not spec.strip():
        message = "UI page template 'spec' must be a non-empty YAML string."
        LOGGER.error(message)
        raise InvalidPostBody(message)

    try:
        specification = yaml.safe_load(spec)
    except (yaml.YAMLError, ValueError, OverflowError) as error:
        message = "UI page template 'spec' must contain valid YAML."
        LOGGER.error(message)
        raise InvalidPostBody(message) from error
    template = specification.get("template") if isinstance(specification, dict) else None
    if not isinstance(template, dict) or template.get("type") not in get_args(UIPageTemplateType):
        message = "UI page template 'spec.template.type' must be 'data_product' or 'marketplace'."
        LOGGER.error(message)
        raise InvalidPostBody(message)
    return spec


@dataclass(kw_only=True)
class UIPageTemplateCreate(BaseClass):
    """Define a UI page template for the current tenant.

    Attributes:
        external_id: Tenant-wide unique identifier of 1 to 300 characters.
        name: Display name of 1 to 255 characters.
        spec: YAML document containing the page type in template.type.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
    """

    external_id: str
    name: str
    spec: str

    def generate_api_payload(self) -> dict[str, str]:
        """Validate the creation fields and keep the original YAML intact.

        Args:
            self: Template definition to send to Alation.

        Returns:
            JSON body with the external ID, display name and YAML specification.

        Raises:
            InvalidPostBody: If a field, the YAML syntax or the page type is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/create_template.md
        """
        if not isinstance(self.external_id, str) or not re.fullmatch(r"[.\w:-]{1,300}", self.external_id):
            message = "UI page template 'external_id' must contain 1 to 300 letters, digits, underscores, periods, colons or hyphens."
            LOGGER.error(message)
            raise InvalidPostBody(message)
        return {
            "external_id": self.external_id,
            "name": _validate_ui_page_template_name(self.name),
            "spec": _validate_ui_page_template_spec(self.spec),
        }


@dataclass(kw_only=True)
class UIPageTemplateUpdate(BaseClass):
    """Changes to a UI page template. Pass None to send an explicit JSON null.

    Attributes:
        name: New display name of 1 to 255 characters.
        spec: Complete replacement YAML containing the page type in template.type.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
    """

    name: str | _Omitted | None = _Omitted.VALUE
    spec: str | _Omitted | None = _Omitted.VALUE

    def generate_api_payload(self) -> dict[str, str | None]:
        """Validate supplied template changes and omit fields left unset.

        Args:
            self: Changes to the template's name or YAML layout.

        Returns:
            JSON body containing only the supplied fields, preserving explicit nulls.

        Raises:
            InvalidPostBody: If a supplied name, YAML document or page type is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/update_template.md
        """
        payload: dict[str, str | None] = {}
        if self.name is not _Omitted.VALUE:
            payload["name"] = None if self.name is None else _validate_ui_page_template_name(self.name)
        if self.spec is not _Omitted.VALUE:
            payload["spec"] = None if self.spec is None else _validate_ui_page_template_spec(self.spec)
        return payload


@dataclass(kw_only=True)
class UIPageTemplateParams(BaseParams):
    """Filter UI page templates by page type. Omit type to list both kinds."""

    type: UIPageTemplateType | None = None

    @override
    def generate_params_dict(self) -> dict[str, str]:
        """Validate the page type and omit an unset filter.

        Args:
            self: Template list filters.

        Returns:
            The type query parameter or an empty dictionary.

        Raises:
            ValueError: If the page type is unsupported.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        if self.type is None:
            return {}
        if self.type not in get_args(UIPageTemplateType):
            message = "UI page template 'type' must be 'data_product' or 'marketplace'."
            LOGGER.error(message)
            raise ValueError(message)
        return {"type": self.type}


@dataclass(kw_only=True)
class UIPageTemplate(BaseClass):
    """A tenant's UI page layout with its original YAML and parsed JSON specification.

    The spec_json dictionary preserves component order, custom fields, and
    application-specific configuration.

    See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
    """

    id: str
    external_id: str
    name: str
    type: UIPageTemplateType
    spec: str
    spec_json: dict[str, Any]
    ts_created: datetime
    ts_updated: datetime

    def __post_init__(self) -> None:
        """Check the template metadata and layout and parse both timestamps.

        Args:
            self: UI page template returned by Alation.

        Returns:
            None. Updates the timestamps in place, preserving timezone offsets.

        Raises:
            ValueError: If a required field or the layout is invalid.

        See https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/marketplaces/list_templates.md
        """
        if not isinstance(self.id, str) or UUID(self.id).version != 4:
            raise ValueError("UI page template 'id' must be a UUIDv4 string.")
        for field_name in ("external_id", "name", "spec"):
            if not isinstance(getattr(self, field_name), str):
                raise ValueError(f"UI page template '{field_name}' must be a string.")
        if self.type not in get_args(UIPageTemplateType):
            raise ValueError("UI page template 'type' must be 'data_product' or 'marketplace'.")
        if not isinstance(self.spec_json, dict) or not isinstance(self.spec_json.get("template"), dict):
            raise ValueError("UI page template 'spec_json.template' must be an object.")
        template = self.spec_json["template"]
        if template.get("type") != self.type:
            raise ValueError("UI page template 'spec_json.template.type' must match 'type'.")
        panels = template.get("panels", {})
        if not isinstance(panels, dict):
            raise ValueError("UI page template 'panels' must be an object.")
        for panel, components in panels.items():
            if not isinstance(components, list) or any(
                not isinstance(component, dict) or not isinstance(component.get("type"), str) for component in components
            ):
                raise ValueError(f"UI page template panel '{panel}' must contain a list of components with a string 'type'.")
        for field_name in ("ts_created", "ts_updated"):
            timestamp = _convert_data_product_timestamp(getattr(self, field_name))
            if not isinstance(timestamp, datetime):
                raise ValueError(f"UI page template '{field_name}' must be a timestamp.")
            setattr(self, field_name, timestamp)


@dataclass(kw_only=True)
class DataProductParams(BaseParams):
    """Optional filters for listing data products."""

    limit: int | None = field(default=None)
    offset: int | None = field(default=None)
    order_by: str | None = field(default=None)
    role: str | None = field(default=None)
    action: str | None = field(default=None)
    product_ids: list[str] = field(default_factory=list)
    group_by_product: bool | None = field(default=None)

    @override
    def generate_params_dict(self) -> dict[str, Any]:
        """Generate query parameters for listing data products."""

        params:dict[str, Any] = {}
        if self.limit is not None:
            params["limit"] = self.limit
        if self.offset is not None:
            params["skip"] = self.offset
        if self.order_by is not None:
            params["order_by"] = self.order_by
        if self.role is not None:
            params["role"] = self.role
        if self.action is not None:
            params["action"] = self.action
        if self.product_ids:
            params["product_ids"] = self.product_ids
        if self.group_by_product is not None:
            params["group_by_product"] = self.group_by_product
        return params


@dataclass(kw_only=True)
class BookmarkedDataProductParams(BaseParams):
    """Optional parameters for listing the authenticated user's bookmarks.

    Attributes:
        marketplace_id: External marketplace ID used to populate marketplace context.
        limit: Products per page, from 1 to 500. The API defaults to 100.
        offset: Number of products to skip. The API defaults to 0.
        show_pending_reviews: Request pending review counts for products the user can update.
            The API defaults to False.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/list_bookmarked_data_products.md
    """

    marketplace_id: str | None = None
    limit: int | None = None
    offset: int | None = None
    show_pending_reviews: bool | None = None

    @override
    def generate_params_dict(self) -> dict[str, str | int | bool]:
        """Validate and serialize the bookmark query parameters.

        Args:
            self: Bookmark parameters to serialize.

        Returns:
            Explicit parameters, including False and zero values.

        Raises:
            ValueError: If a parameter has an invalid type or value.
        """
        if self.marketplace_id is not None and not isinstance(self.marketplace_id, str):
            message = "'marketplace_id' must be a string."
            LOGGER.error(message)
            raise ValueError(message)
        if self.limit is not None and (type(self.limit) is not int or not 1 <= self.limit <= 500):
            message = "'limit' must be an integer between 1 and 500."
            LOGGER.error(message)
            raise ValueError(message)
        if self.offset is not None and (type(self.offset) is not int or self.offset < 0):
            message = "'offset' must be a non-negative integer."
            LOGGER.error(message)
            raise ValueError(message)
        if self.show_pending_reviews is not None and not isinstance(self.show_pending_reviews, bool):
            message = "'show_pending_reviews' must be a boolean."
            LOGGER.error(message)
            raise ValueError(message)

        return {item.name: getattr(self, item.name) for item in fields(self) if getattr(self, item.name) is not None}


@dataclass(kw_only=True)
class DataMarketplaceParams(BaseParams):
    """Optional filters for marketplace list and detail calls."""

    limit: int | None = field(default=None)
    offset: int | None = field(default=None)

    @override
    def generate_params_dict(self) -> dict[str, Any]:
        """Generate query parameters for marketplace list and detail calls."""

        params = {}
        if self.limit is not None:
            params["limit"] = self.limit
        if self.offset is not None:
            params["skip"] = self.offset
        return params


@dataclass(kw_only=True)
class PublishedDataProductParams(BaseParams):
    """Optional pagination, filters, and page-visit counts for published products.

    Attributes:
        limit: Maximum number of products to return.
        offset: Number of matching products to skip.
        badge: Badge IDs to match, using any value in the list.
        owner: Owner or contact IDs to match, using any value in the list.
        custom_field: Raw fieldId:value strings. Values match exactly and are
            URL-encoded when the SDK sends the request.
        count: Request each product's page-visit count in this marketplace.
            None uses the API default of false.
    """

    limit: int | None = None
    offset: int | None = None
    badge: list[str] = field(default_factory=list)
    owner: list[str] = field(default_factory=list)
    custom_field: list[str] = field(default_factory=list)
    count: bool | None = None

    @override
    def generate_params_dict(self) -> dict[str, Any]:
        """Build query parameters for published data product lists.

        Args:
            self: Listing filters and pagination to serialize.

        Returns:
            Query parameters with list values ready for repeated-key URL encoding.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/list_published_data_products
        """
        params: dict[str, Any] = {
            name: value
            for name, value in (
                ("limit", self.limit),
                ("offset", self.offset),
                ("badge", self.badge),
                ("owner", self.owner),
                ("custom_field", self.custom_field),
            )
            if value is not None and value != []
        }
        if self.count is not None:
            params["count"] = str(self.count).lower()
        return params


@dataclass(kw_only=True)
class DataProductPublishParams(BaseParams):
    """Optional version parameter used by publish and update-published endpoints."""

    version: str | None = field(default=None)

    @override
    def generate_params_dict(self) -> dict[str, Any]:
        """Generate query parameters for publish and update-published calls."""

        params = {}
        if self.version is not None:
            params["version"] = self.version
        return params


class _SyncConfigFieldState(Enum):
    """Represent a setting omitted from the sync configuration update."""

    OMITTED = "omitted"


@dataclass(kw_only=True)
class DataProductSyncConfigUpdate(BaseClass):
    """Partial update to a data product's sync configuration.

    Attributes:
        auto_sync_on_mde: Enable or disable sync when metadata extraction runs.
        auto_export_on_publish: Enable or disable export when a listing is approved.

    Omitted settings are left out of the request. Explicit None values are
    serialized as JSON null.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_sync_config.md
    """

    auto_sync_on_mde: bool | _SyncConfigFieldState | None = _SyncConfigFieldState.OMITTED
    auto_export_on_publish: bool | _SyncConfigFieldState | None = _SyncConfigFieldState.OMITTED

    def generate_api_payload(self) -> dict[str, bool | None]:
        """Build the JSON payload from the provided sync settings.

        Returns:
            dict[str, bool | None]: Sync settings supplied by the caller.

        Raises:
            InvalidPostBody: If a provided setting is neither a boolean nor None.
        """
        payload: dict[str, bool | None] = {}
        for name, value in (
            ("auto_sync_on_mde", self.auto_sync_on_mde),
            ("auto_export_on_publish", self.auto_export_on_publish),
        ):
            if value is _SyncConfigFieldState.OMITTED:
                continue
            if value is not None and not isinstance(value, bool):
                message = f"'{name}' must be a boolean or None."
                LOGGER.error(message)
                raise InvalidPostBody(message)
            payload[name] = value
        LOGGER.debug("Generated data product sync configuration payload.")
        return payload


@dataclass(kw_only=True)
class DataProductSyncConfigResponse(BaseClass):
    """Current sync configuration returned after an update.

    Attributes:
        auto_sync_on_mde: Whether metadata extraction triggers sync from the source.
        auto_export_on_publish: Whether listing approval triggers export to the target.

    Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products/update_sync_config.md
    """

    auto_sync_on_mde: bool
    auto_export_on_publish: bool

    @classmethod
    @override
    def from_api_response(cls, body_params: dict[str, Any]) -> Self:
        """Validate the two sync settings returned by Alation before mapping them.

        Args:
            body_params (dict[str, Any]): JSON response object from Alation.

        Returns:
            DataProductSyncConfigResponse: The current sync settings.

        Raises:
            ValueError: If the response is not an object or either boolean is invalid or absent.
        """
        if not isinstance(body_params, dict):
            message = "Data product sync configuration responses must be objects."
            LOGGER.error(message)
            raise ValueError(message)
        for name in ("auto_sync_on_mde", "auto_export_on_publish"):
            if not isinstance(body_params.get(name), bool):
                message = f"Data product sync configuration responses must contain a boolean '{name}'."
                LOGGER.error(message)
                raise ValueError(message)
        return super().from_api_response(body_params)


class DataProductVersionStatus(IntEnum):
    """Numeric lifecycle status values in the Data Products API."""

    DRAFT = 0
    READY = 1
    ARCHIVED = 2
    CANCELLED = 3


@dataclass(kw_only=True)
class DataProductVersionPartialUpdate(BaseClass):
    """Fields accepted when partially updating a product's latest version.

    Unspecified fields are omitted from the payload. Pass None to send JSON null.
    """

    status: DataProductVersionStatus | Literal[0, 1, 2, 3] | _Omitted | None = _Omitted.VALUE
    chat_enabled: bool | _Omitted | None = _Omitted.VALUE
    related_assets_enabled: bool | _Omitted | None = _Omitted.VALUE
    delivery_systems_enabled: bool | _Omitted | None = _Omitted.VALUE
    release_notes: str | _Omitted | None = _Omitted.VALUE

    def generate_api_payload(self) -> dict[str, str | int | bool | None]:
        """Serialize the fields provided for the partial update.

        Returns:
            A JSON object containing only fields supplied by the caller.

        Raises:
            InvalidPostBody: If a field does not match the endpoint's schema.
        """
        payload: dict[str, str | int | bool | None] = {}
        for item in fields(self):
            value = getattr(self, item.name)
            if value is _Omitted.VALUE:
                continue
            if value is not None:
                if item.name == "status":
                    if not isinstance(value, int) or isinstance(value, bool) or value not in DataProductVersionStatus:
                        raise InvalidPostBody("'status' must be a DataProductVersionStatus value (0, 1, 2, or 3).")
                    if isinstance(value, DataProductVersionStatus):
                        value = value.value
                elif item.name == "release_notes":
                    if not isinstance(value, str):
                        raise InvalidPostBody("'release_notes' must be a string or null.")
                elif not isinstance(value, bool):
                    raise InvalidPostBody(f"'{item.name}' must be a boolean or null.")
            payload[item.name] = value
        return payload


@dataclass(kw_only=True)
class DataProductVersionStatusUpdate(BaseClass):
    """Payload used to update a data product version status."""

    status: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for version updates."""

        if self.status is None:
            raise InvalidPostBody("'status' is a required field for Data Product version update payload bodies")
        if self.status not in DATA_PRODUCT_VERSION_STATUSES:
            raise InvalidPostBody(
                f"'status' must be one of {sorted(DATA_PRODUCT_VERSION_STATUSES)} for Data Product version updates"
            )
        return {"status": self.status}


@dataclass(kw_only=True)
class PublishInfo(BaseClass):
    """Product/version identifier used in publish operations."""

    product_id: str | None = field(default=None)
    version_id: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for a publish operation entry."""

        if self.product_id is None:
            raise InvalidPostBody("'product_id' is a required field for Data Product publish payload bodies")

        payload = {"product_id": self.product_id}
        if self.version_id is not None:
            payload["version_id"] = self.version_id
        return payload


@dataclass(kw_only=True)
class DataProductCheckStandard(BaseClass):
    """Standard used when checking a product against marketplace rules.

    Attributes:
        type: Standard type understood by the API.
        check: Requirement to evaluate.
        key: Field or other value to evaluate. Use the x- identifier for a template field.
        oneOf: Allowed options for a template pick-list field.
    """

    type: str | None = field(default=None)
    check: str | None = field(default=None)
    key: str | None = field(default=None)
    oneOf: list[Any] | None = None

    def generate_api_payload(self) -> dict[str, Any]:
        """Serialize a data product check standard.

        Args:
            self: The standard to serialize.

        Returns:
            The standard payload, including oneOf when supplied.

        Raises:
            InvalidPostBody: If a required standard field is missing.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/check_data_product
        """

        if self.type is None:
            raise InvalidPostBody("'type' is a required field for Data Product check payload bodies")
        if self.check is None:
            raise InvalidPostBody("'check' is a required field for Data Product check payload bodies")
        if self.key is None:
            raise InvalidPostBody("'key' is a required field for Data Product check payload bodies")
        payload: dict[str, Any] = {
            "type": self.type,
            "check": self.check,
            "key": self.key,
        }
        if self.oneOf is not None:
            payload["oneOf"] = self.oneOf
        return payload


@dataclass(kw_only=True)
class DataProductCheck(BaseClass):
    """Payload used to validate a data product against standards.

    Attributes:
        product_spec: Product specification to evaluate.
        standards: Standards to evaluate in submission order.
        marketplace_id: External marketplace identifier for looking up stored domains or custom fields.
        product_id: External product identifier for looking up stored domains or custom fields.
    """

    product_spec: DataProductSpec | None = field(default=None)
    standards: list[DataProductCheckStandard] = field(default_factory=list)
    marketplace_id: str | None = None
    product_id: str | None = None

    def __post_init__(self) -> None:
        """Convert nested request dictionaries to SDK models.

        Args:
            self: The request to normalize.

        Returns:
            None. Updates the product spec and standards in place.
        """
        if isinstance(self.product_spec, dict):
            self.product_spec = DataProductSpec.from_api_response(self.product_spec)
        self.standards = _map_list(self.standards, DataProductCheckStandard)

    def generate_api_payload(self) -> dict[str, Any]:
        """Serialize a standards check request in submission order.

        Args:
            self: The request to serialize.

        Returns:
            The product spec, ordered standards, and any supplied lookup identifiers.

        Raises:
            InvalidPostBody: If the product spec or standards are missing or invalid.
            UnsupportedPostBody: If a standard is an unsupported object type.

        Official documentation: https://documentation.alation.com/api-reference/alation-cloud-service-latest/data-products-api/data-products-publishing/check_data_product
        """

        if self.product_spec is None:
            raise InvalidPostBody("'product_spec' is a required field for Data Product check payload bodies")
        if not self.standards:
            raise InvalidPostBody("'standards' is a required field for Data Product check payload bodies")

        validate_rest_payload(self.standards, (DataProductCheckStandard,))
        payload: dict[str, Any] = {
            "product_spec": self.product_spec.generate_api_payload(),
            "standards": [item.generate_api_payload() for item in self.standards],
        }
        if self.marketplace_id is not None:
            payload["marketplace_id"] = self.marketplace_id
        if self.product_id is not None:
            payload["product_id"] = self.product_id
        return payload


@dataclass(kw_only=True)
class DataProductCheckResultItem(BaseClass):
    """Single standards check result."""

    key: str | None = field(default=None)
    check: str | None = field(default=None)
    type: str | None = field(default=None)
    passed: bool | None = field(default=None)
    explanation: str | None = field(default=None)


@dataclass(kw_only=True)
class DataProductSearchQuery(BaseClass):
    """Natural-language marketplace search request."""

    user_query: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for an internal marketplace search request."""

        if self.user_query is None:
            raise InvalidPostBody("'user_query' is a required field for Data Product search payload bodies")
        return {"user_query": self.user_query}


@dataclass(kw_only=True)
class DataProductPermission(BaseClass):
    """Permission request and response payload."""

    subject_type: str | None = field(default=None)
    subject_id: str | None = field(default=None)
    object_type: str | None = field(default=None)
    object_id: str | None = field(default=None)
    role: str | None = field(default=None)

    def generate_api_payload(self) -> dict[str, Any]:
        """Generate the API payload for permission management endpoints."""

        required_fields = {
            "subject_type": self.subject_type,
            "subject_id": self.subject_id,
            "object_type": self.object_type,
            "object_id": self.object_id,
            "role": self.role,
        }
        missing_fields = [key for key, value in required_fields.items() if value is None]
        if missing_fields:
            raise InvalidPostBody(
                f"Missing required fields for Data Product permission payload bodies: {missing_fields}"
            )

        if self.subject_type not in PERMISSION_SUBJECT_TYPES:
            raise InvalidPostBody(
                f"'subject_type' must be one of {sorted(PERMISSION_SUBJECT_TYPES)} for Data Product permissions"
            )
        if self.object_type not in PERMISSION_OBJECT_TYPES:
            raise InvalidPostBody(
                f"'object_type' must be one of {sorted(PERMISSION_OBJECT_TYPES)} for Data Product permissions"
            )
        if self.role not in PERMISSION_ROLES:
            raise InvalidPostBody(
                f"'role' must be one of {sorted(PERMISSION_ROLES)} for Data Product permissions"
            )

        return {
            "subject_type": self.subject_type,
            "subject_id": self.subject_id,
            "object_type": self.object_type,
            "object_id": self.object_id,
            "role": self.role,
        }


@dataclass(kw_only=True)
class DataProductPermissionParams(BaseParams):
    """Optional filters for listing permissions."""

    subject_type: str | None = field(default=None)
    subject_id: str | None = field(default=None)
    object_type: str | None = field(default=None)
    object_id: str | None = field(default=None)
    role: str | None = field(default=None)

    @override
    def generate_params_dict(self) -> dict[str, Any]:
        """Generate query parameters for listing permissions."""

        params:dict[str, Any] = {}
        if (self.subject_type is None) != (self.subject_id is None):
            raise InvalidPostBody("'subject_type' and 'subject_id' must be provided together")
        if (self.object_type is None) != (self.object_id is None):
            raise InvalidPostBody("'object_type' and 'object_id' must be provided together")

        if self.subject_type is not None:
            params["subject_type"] = self.subject_type
            params["subject_id"] = self.subject_id
        if self.object_type is not None:
            params["object_type"] = self.object_type
            params["object_id"] = self.object_id
        if self.role is not None:
            params["role"] = self.role
        return params
