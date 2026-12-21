"""Constantes de l'intégration DeliveryQR."""

DOMAIN = "deliveryqr"

CONF_API_KEY = "api_key"
CONF_BASE_URL = "base_url"

DEFAULT_BASE_URL = "https://test.delivery-qr.com"
SCAN_INTERVAL_SECONDS = 30

HEADER_EVENT = "X-DeliveryQR-Event"
HEADER_SIGNATURE = "X-DeliveryQR-Signature"
LEGACY_HEADER_EVENT = "X-DQR-Event"
LEGACY_HEADER_SIGNATURE = "X-DQR-Signature"

WEBHOOK_EVENTS = (
    "qr.scan_succeeded",
    "delivery.completed",
    "delivery.message_sent",
    "signature.requested",
    "signature.validated",
)

WEBHOOK_MAX_SKEW_SECONDS = 300
HA_BUS_EVENT = "deliveryqr_event"
