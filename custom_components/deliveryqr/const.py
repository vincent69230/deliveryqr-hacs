"""Constantes de l'intégration DeliveryQR."""

DOMAIN = "deliveryqr"

CONF_API_KEY = "api_key"
CONF_BASE_URL = "base_url"
CONF_WEBHOOK_ID = "webhook_id"
CONF_WEBHOOK_SECRET = "webhook_secret"

DEFAULT_BASE_URL = "https://test.delivery-qr.com"
SCAN_INTERVAL_SECONDS = 30

MAX_DAILY_STATUS_LENGTH = 120
MAX_CUSTOM_LABEL_LENGTH = 60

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
