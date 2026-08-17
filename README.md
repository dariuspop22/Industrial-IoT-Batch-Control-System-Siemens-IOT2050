# Sistem IoT de Monitorizare și Control al unui Proces Batch Industrial  
### cu Interfață HMI și Achiziție de Date în Timp Real

**Student:** Pop Darius Sorin  
**Coordonator:** Conf. dr. ing. Adrian Korodi  
**Instituție:** Universitatea Politehnica Timișoara — Facultatea de Automatică și Calculatoare  
**Specializare:** Automatică și Informatică Aplicată  
**Sesiune:** Iunie 2026  

---

## 1. Descrierea proiectului

Lucrarea documentează proiectarea și implementarea unui sistem IoT complet funcțional 
pentru controlul unui proces batch pe un rezervor de apă, realizat pe un stand fizic de 
laborator. Sistemul implementează o mașină de stări finite (FSM) cu cinci stări 
(IDLE → FILL → HEAT → HOLD → DRAIN), integrând senzori, actuatori, interfață HMI 
industrială și achiziție de date în timp real prin Modbus TCP.

**Noutatea tehnică principală:** integrarea Siemens IOT2050 cu HMI-ul Schneider Electric 
HMISTO735 prin Modbus TCP — combinație fără documentație publică anterioară la momentul 
realizării proiectului.

---

## 2. Arhitectura sistemului

| Componentă | Detalii |
|---|---|
| **Platformă edge** | Siemens IOT2050 (ARM Cortex-A53, Debian Linux) |
| **Motor de execuție** | Node-RED v4.1.0 |
| **HMI** | Schneider Electric HMISTO735 (4.3", Modbus TCP) |
| **Senzor nivel** | HC-SR04 ultrasonic (GPIO2/3) |
| **Senzor temperatură** | LM35DZ (ADC0, 10 mV/°C) |
| **Actuatori** | 2× pompă DC R385 prin driver L298N (GPIO4/5) |
| **Protocol** | Modbus TCP, port 502, Unit ID 255 |
| **Persistență date** | SQLite — `/home/batch_process.db` |
| **Interfață web** | Node-RED Dashboard (3 tab-uri) |
| **Rețea** | eno1: 192.168.137.33 (ICS/laptop), eno2: 192.168.2.1 (HMI static) |

---

## 3. Structură repository

```
flows/flows.json          # Flow complet Node-RED
scriptshcsr04_lm35    # Achiziție senzori
db/schema.sql             # Schema SQLite
hmi/HMI_Design                      # Proiect EcoStruxure
```
> **Notă:** Fișierele binare compilate, baza de date SQLite cu date de test și 
> credențialele SSH nu sunt incluse în repository.

---

## 4. Cerințe preliminare

### Hardware necesar
- Siemens IOT2050 cu Example Image (Debian Linux)
- Schneider Electric HMISTO735 conectat pe eno2 (192.168.2.50)
- Senzor HC-SR04 conectat pe GPIO2 (TRIG) și GPIO3 (ECHO)
- LM35DZ conectat pe ADC0
- Driver L298N: IN1/IN2 pe GPIO4 (P1 — Golire), IN3/IN4 pe GPIO5 (P2 — Umplere)

### Software necesar pe IOT2050
- Node-RED v4.0+ (inclus în Example Image)
- Node.js v20+
- Python 3.10+
- SQLite3

### Software necesar pe PC (pentru HMI)
- EcoStruxure Operator Terminal Expert v3.4 sau v3.5

---

## 5. Pași de instalare

### 5.1 Configurare rețea IOT2050

Editează `/etc/network/interfaces` pentru IP static pe eno2:

```bash
sudo nano /etc/network/interfaces
```

Adaugă:
auto eno2
iface eno2 inet static
address 192.168.2.1
netmask 255.255.255.0

Repornește interfața:

```bash
sudo ifdown eno2 && sudo ifup eno2
```

### 5.2 Instalare pachete Node-RED

Conectează-te SSH la IOT2050, apoi:

```bash
cd ~/.node-red
npm install node-red-contrib-modbus
npm install node-red-dashboard
npm install node-red-contrib-python3-function
```

Repornește Node-RED:

```bash
sudo systemctl restart nodered
```

### 5.3 Import flow Node-RED

1. Accesează editorul Node-RED: `http://192.168.137.33:1880`
2. Meniu (≡) → **Import** → **select a file to import**
3. Selectează `flows/flows.json`
4. Click **Import**, apoi **Deploy**

### 5.4 Creare bază de date SQLite

```bash
sqlite3 /home/batch_process.db < db/schema.sql
```

Verificare:

```bash
sqlite3 /home/batch_process.db ".tables"
# Rezultat așteptat: cicluri  masuratori
```

### 5.5 Transfer proiect HMI (EcoStruxure OTE)

1. Deschide `hmi/HMISTO735_project.ste` în EcoStruxure Operator Terminal Expert
2. Verifică adresa Modbus TCP Server: `192.168.2.1`, port `502`, Unit ID `255`
3. **Build → Transfer to Target** → IP țintă: `192.168.2.50`
4. Consultă `hmi/README_HMI.md` pentru detalii suplimentare

---

## 6. Lansarea aplicației

Node-RED pornește automat la boot prin systemd. Verificare stare:

```bash
systemctl status nodered
```

Interfețe disponibile după pornire:

| Interfață | Adresă |
|---|---|
| Editor Node-RED | `http://192.168.137.33:1880` |
| Dashboard web | `http://192.168.137.33:1880/ui` |
| Modbus TCP Server | `192.168.137.33:502` (și `192.168.2.1:502`) |
| HMI fizic | display HMISTO735 la `192.168.2.50` |

---

## 7. Parametri de configurare (valori implicite)

| Parametru | Valoare | Semnificație |
|---|---|---|
| `NIVEL_PLIN` | 10 cm | Nivel țintă umplere (distanță senzor→apă) |
| `NIVEL_GOL` | 15.7 cm | Nivel golire completă |
| `TEMP_TARGET` | 60 °C | Temperatură țintă faza HEAT |
| `HOLD_TIMP` | 40 s | Durata fazei HOLD |
| `TIMEOUT_FILL` | 30 s | Timeout alarmă faza FILL |
| `TIMEOUT_HEAT` | 60 s | Timeout alarmă faza HEAT |
| `TIMEOUT_DRAIN` | 30 s | Timeout alarmă faza DRAIN |

---

## 8. Sistem de alarme (ANSI/ISA-18.2)

Sistemul implementează 7 alarme informative (fără shutoff automat al actuatorilor):

| Alarmă | Condiție de declanșare | Coil Modbus |
|---|---|---|
| `highLevel` | nivel ≤ 5 cm (risc overflow) | 000011 |
| `highTemp` | temp ≥ 85 °C | 000012 |
| `timeoutFill` | FILL > 30 s fără progres ≥ 0.5 cm | 000013 |
| `timeoutHeat` | HEAT > 60 s fără progres ≥ 2 °C | 000014 |
| `timeoutDrain` | DRAIN > 30 s fără progres ≥ 0.5 cm | 000015 |
| `senzorNivelDefect` | 15 citiri identice consecutive | 000016 |
| `senzorTempDefect` | prima citire LM35 în afara 0–50 °C | 000017 |

---

## 9. Depanare frecventă

**Node-RED nu pornește:**
```bash
sudo journalctl -u nodered -n 50
```

**HMI nu se conectează la server Modbus:**
- Verifică că eno2 are IP 192.168.2.1: `ip a show eno2`
- Verifică că serverul Modbus ascultă: `ss -tlnp | grep 502`
- Verifică Unit ID — trebuie să fie **255** (nu 1)

**Baza de date blocată ("database is locked"):**
- Nu executa `DELETE` direct din SSH dacă Node-RED rulează
- Folosește nodul Inject→Function→SQLite din interiorul Node-RED

**Nivel HC-SR04 înghețat (același număr la infinit):**
- Race condition pe ECHO pin — fix inclus în `hcsr04_lm35.py` (hold-last-value)

---

## 10. Adresa repository

*https://gitlab.upt.ro/sorin.pop/batch_process_iot2050*

---

## 11. Licență

Proiect realizat în scop educațional în cadrul Universității Politehnica Timișoara.  
Codul sursă este disponibil pentru referință academică.