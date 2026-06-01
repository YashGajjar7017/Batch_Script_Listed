import ssl 
import paho.mqtt.client as mqtt 
 
MQTT_BROKER = "rms.iotscada-pmsg.com"
MQTT_PORT = 8883 
MQTT_USER = "test"
MQTT_PASS = "test" 
MQTT_TOPIC = "rtsg-1/ongridrooftop/866082075799826/+/+" 
MQTT_TOPIC1 = "rtsg-1/ongridrooftop/866082075799825/+/+" 
 
def on_connect(client, userdata, flags, rc): 
    print("Connected with result code:", rc) 
    client.subscribe(MQTT_TOPIC) 
    client.subscribe(MQTT_TOPIC1) 
    print("Topic sub") 
 
def on_message(client, userdata, msg): 
    data = msg.payload.decode() 
    print(data) 
    with open("mqtt_log.txt", "a") as f: 
        f.write(data + "\n") 
client = mqtt.Client(client_id="python_client", protocol=mqtt.MQTTv311) 
 
client.username_pw_set(MQTT_USER, MQTT_PASS) 
 
# TLS REQUIRED (VERY IMPORTANT) 
# client.tls_set(cert_reqs=ssl.CERT_REQUIRED) 
# client.tls_insecure_set(False) 
client.tls_set(cert_reqs=ssl.CERT_NONE) 
client.tls_insecure_set(True) 
client.on_connect = on_connect 
client.on_message = on_message 
 
print("Connecting...") 
client.connect(MQTT_BROKER, MQTT_PORT, 60) 
 
client.loop_forever()