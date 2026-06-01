import ssl
import paho.mqtt.client as mqtt

MQTT_BROKER = "rms.iotscada-pmsg.com"
MQTT_PORT = 8883
MQTT_USER = "test"
MQTT_PASS = "test"

MQTT_TOPIC1 = "iiot-2/ongridrooftop/866082075799828/+/+"
MQTT_TOPIC2 = "iiot-2/ongridrooftop/866082075799826/+/+"
MQTT_TOPIC3 = "iiot-2/ongridrooftop/869742085815791/+/+"
MQTT_TOPIC4 = "iiot-2/ongridrooftop/869742085815790/+/+"
MQTT_TOPIC5 = "iiot-2/ongridrooftop/869742085795505/+/+"
MQTT_TOPIC6 = "iiot-2/ongridrooftop/869742085795506/+/+"


def on_connect(client, userdata, flags, rc):
    print("Connected with result code:", rc)
    client.subscribe(MQTT_TOPIC1)
    client.subscribe(MQTT_TOPIC2)
    client.subscribe(MQTT_TOPIC3)
    client.subscribe(MQTT_TOPIC4)
    client.subscribe(MQTT_TOPIC5)
    client.subscribe(MQTT_TOPIC6)


    print("Topics subscribed")

def on_message(client, userdata, msg):
    data = msg.payload.decode()
    print(data)
    with open("mqtt_log.txt", "a") as f:
        f.write(data + "\n")

client = mqtt.Client(client_id="python_client", protocol=mqtt.MQTTv311)

client.username_pw_set(MQTT_USER, MQTT_PASS)

# TLS configuration
client.tls_set(cert_reqs=ssl.CERT_NONE)
client.tls_insecure_set(True)

client.on_connect = on_connect
client.on_message = on_message

print("Connecting...")
client.connect(MQTT_BROKER, MQTT_PORT, 60)

client.loop_forever()