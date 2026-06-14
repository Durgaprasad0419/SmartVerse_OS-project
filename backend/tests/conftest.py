import os

os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://smartverse:smartverse@localhost:5432/smartverse_os_test")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("MQTT_BROKER_HOST", "localhost")
os.environ.setdefault("MQTT_BROKER_PORT", "1883")
os.environ.setdefault("MQTT_TLS_ENABLED", "false")
