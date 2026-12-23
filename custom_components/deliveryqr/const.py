"""Constantes de l'intégration DeliveryQR."""

DOMAIN = "deliveryqr"

CONF_API_KEY = "api_key"
CONF_BASE_URL = "base_url"
CONF_WEBHOOK_ID = "webhook_id"
CONF_WEBHOOK_SECRET = "webhook_secret"

DEFAULT_BASE_URL = "https://test.delivery-qr.com"
PROD_BASE_URLS = (
    "https://app.delivery-qr.com",
    "https://delivery-qr.com",
)
TEST_KEY_PREFIX = "dqr_test_"

SCAN_INTERVAL_SECONDS = 15
MAX_CONSIGNE_LENGTH = 200

HEADER_EVENT = "X-DeliveryQR-Event"
HEADER_SIGNATURE = "X-DeliveryQR-Signature"
LEGACY_HEADER_EVENT = "X-DQR-Event"
LEGACY_HEADER_SIGNATURE = "X-DQR-Signature"

# Périmètre strict : Scan (QR scanné) et Colis OK (dépôt confirmé) uniquement.
WEBHOOK_EVENTS = (
    "qr.scan_succeeded",
    "delivery.completed",
)

WEBHOOK_MAX_SKEW_SECONDS = 300
HA_BUS_EVENT = "deliveryqr_event"
