import mraa
import time

TRIG = 2
ECHO = 3
trig = mraa.Gpio(TRIG)
echo = mraa.Gpio(ECHO)
trig.dir(mraa.DIR_OUT)
echo.dir(mraa.DIR_IN)

trig.write(0)
time.sleep(0.000002)
trig.write(1)
time.sleep(0.00001)
trig.write(0)

start = None
stop = None

timeout = time.time() + 0.1
while echo.read() == 0:
    start = time.time()
    if time.time() > timeout:
        break

timeout = time.time() + 0.1
while echo.read() == 1:
    stop = time.time()
    if time.time() > timeout:
        break

global istoric_nivel
try:
    istoric_nivel
except NameError:
    istoric_nivel = []

# === FIX: citire ratată -> hold last value ===
if start is None or stop is None:
    if len(istoric_nivel) > 0:
        median = istoric_nivel[-1]
        citire_bruta = median
    else:
        # doar la pornire, dacă chiar prima citire pică
        median = 0
        citire_bruta = 0
else:
    citire_bruta = round((stop - start) * 17150, 2)
    istoric_nivel.append(citire_bruta)
    if len(istoric_nivel) > 5:
        istoric_nivel = istoric_nivel[-5:]
    sortat = sorted(istoric_nivel)
    median = sortat[len(sortat) // 2]
# ================================================

try:
    adc = mraa.Aio(0)
    raw = adc.read()
    voltage_mv = (raw / 1023.0) * 5000.0
    temp_real = round(voltage_mv / 10.0, 1)
except Exception:
    temp_real = 20.0

msg['payload'] = {
    'level': median,
    'level_raw': citire_bruta,
    'temp': temp_real,
    'state': 'IDLE'
}
return msg