
from __future__ import annotations
import os, ssl
from typing import Callable
import paho.mqtt.client as mqtt

BROKER = os.getenv('MQTT_BROKER_HOST', 'localhost')
PORT   = int(os.getenv('MQTT_PORT', '1883'))
TOPIC  = os.getenv('MQTT_TOPIC', 'srp/frames')
USE_TLS = os.getenv('MQTT_TLS', '0') == '1'
CA_FILE = os.getenv('MQTT_CA_FILE')
CLIENT_CERT = os.getenv('MQTT_CLIENT_CERT')
CLIENT_KEY  = os.getenv('MQTT_CLIENT_KEY')


def _make_client(client_id: str) -> mqtt.Client:
    return mqtt.Client(client_id=client_id, protocol=mqtt.MQTTv311)


def _apply_tls(client: mqtt.Client):
    if not USE_TLS:
        return
    ctx = ssl.create_default_context()
    if CA_FILE:
        ctx.load_verify_locations(CA_FILE)
    if CLIENT_CERT and CLIENT_KEY:
        ctx.load_cert_chain(certfile=CLIENT_CERT, keyfile=CLIENT_KEY)
    client.tls_set_context(ctx)


def publish_packet(packet_bytes: bytes, client_id: str='srp-pub') -> None:
    client = _make_client(client_id)
    _apply_tls(client)
    client.connect(BROKER, PORT, keepalive=30)
    client.loop_start()
    res = client.publish(TOPIC, payload=packet_bytes, qos=1)
    res.wait_for_publish()
    client.loop_stop()
    client.disconnect()


def subscribe_and_handle(on_packet: Callable[[bytes], None], client_id: str='srp-sub') -> None:
    client = _make_client(client_id)
    _apply_tls(client)

    def on_connect(c, userdata, flags, rc):
        c.subscribe(TOPIC, qos=1)
    def on_message(c, userdata, msg):
        try:
            on_packet(msg.payload)
        except Exception as e:
            print(f"[ERR] Decrypt/handle failed: {e}")

    client.on_connect = on_connect
    client.on_message = on_message

    client.connect(BROKER, PORT, keepalive=30)
    try:
        client.loop_forever()
    finally:
        client.disconnect()
