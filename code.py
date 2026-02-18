import adafruit_connection_manager
import wifi
import adafruit_requests
import socketpool
import adafruit_ntp
import adafruit_jwt
import os
import adafruit_bme680
import busio
import board
import rtc
import time
from private_key import private_key

#host = "https://d10w76r7d2poxq.cloudfront.net/api/weather"
host = "https://dhirayn9a2l0h.cloudfront.net/api/weather"
#host = "http://192.168.1.250:3000/api/weather"

i2c = busio.I2C(board.GP1, board.GP0)
sensor = adafruit_bme680.Adafruit_BME680_I2C(i2c)

pool = adafruit_connection_manager.get_radio_socketpool(wifi.radio)
ssl_context = adafruit_connection_manager.get_radio_ssl_context(wifi.radio)
requests = adafruit_requests.Session(pool, ssl_context)

if not wifi.radio.connected:
    wifi.radio.connect(os.getenv("WIFI_SSID"), os.getenv("WIFI_PASS"))
ntp = adafruit_ntp.NTP(socketpool.SocketPool(wifi.radio), tz_offset=0, cache_seconds=1)
rtc.RTC().datetime = ntp.datetime

while True:
    if not wifi.radio.connected:
        wifi.radio.connect(os.getenv("WIFI_SSID"), os.getenv("WIFI_PASS"))

    # Fetch current time from NTP
    current_time = time.time()
    claims = {
        "iat": current_time,
        "exp": current_time + 60,
    }

    # TODO: include payload in claim
    token = adafruit_jwt.JWT.generate(claims, private_key, algo="RS256")
    #print(f"token: {token}")

    headers = { "Authorization": f"Bearer {token}" }
    payload = {
        "temperature": sensor.temperature,
        "humidity": sensor.humidity,
        "pressure": sensor.pressure,
        "gas": sensor.gas
    }
    with requests.post(host, headers=headers, json=payload) as response:
        print(f"response: {response.text}")
    
    time.sleep(60)
