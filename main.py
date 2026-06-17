import time
import machine
import dht
import urequests

# 1. Configuración de la Base de Datos Firebase
FIREBASE_URL = "https://coffeesmart-pro-default-rtdb.firebaseio.com/.json"

# 2. Configuración de Pines del Hardware
PIN_DHT22        = 15
PIN_LED_VERDE    = 12  # Estado Normal
PIN_LED_AMARILLO = 2   # Estado Preventivo
PIN_LED_ROJO     = 13  # Estado Crítico
PIN_BUZZER       = 14  # Sistema de Riego

# 3. Inicialización de Componentes
sensor = dht.DHT22(machine.Pin(PIN_DHT22))
led_verde = machine.Pin(PIN_LED_VERDE, machine.Pin.OUT)
led_amarillo = machine.Pin(PIN_LED_AMARILLO, machine.Pin.OUT)
led_rojo = machine.Pin(PIN_LED_ROJO, machine.Pin.OUT)
buzzer = machine.Pin(PIN_BUZZER, machine.Pin.OUT)

print("--- [CEREBRO ESP32: COFFEESMART PRO INICIADO] ---")

while True:
    try:
        # --- LECTURA DEL SENSOR ---
        sensor.measure()
        t = sensor.temperature()
        h = sensor.humidity()
        print("Muestreo Físico -> Temp: {}°C | Hum: {}%".format(t, h))
        
        # --- LÓGICA DE ALERTAS Y SEMAFORIZACIÓN ---
        alerta_msg = "Condiciones Normales"
        if t > 32.0 or h < 35.0:
            # ESTADO CRÍTICO: Riesgo Alto (Tierra seca o Calor extremo)
            led_verde.value(0)
            led_amarillo.value(0)
            led_rojo.value(1)
            alerta_msg = "ALERTA CRÍTICA: Parámetros Excedidos"
        elif 26.0 <= t <= 32.0 or 35.0 <= h < 55.0:
            # ESTADO PREVENTIVO: Riesgo Moderado
            led_verde.value(0)
            led_amarillo.value(1)
            led_rojo.value(0)
            alerta_msg = "ALERTA PREVENTIVA: Monitorear Lote"
        else:
            # ESTADO NORMAL: Todo en orden
            led_verde.value(1)
            led_amarillo.value(0)
            led_rojo.value(0)
            alerta_msg = "Normal"

        # --- ENVÍO DE DATOS A FIREBASE ---
        # Enviamos lecturas y el estado de alerta actual para el banner del Dashboard
        payload = {
            "temperatura": t, 
            "humedad": h,
            "alerta_sistema": alerta_msg
        }
        res_envio = urequests.patch(FIREBASE_URL, json=payload)
        res_envio.close()
        
        # --- CONTROL BIDIRECCIONAL (LEER ORDEN DE RIEGO) ---
        res_lectura = urequests.get(FIREBASE_URL)
        if res_lectura.status_code == 200:
            datos_nube = res_lectura.json()
            if datos_nube is not None:
                # El buzzer responde si el usuario activa el switch en Python
                riego_solicitado = datos_nube.get("control_motor", False)
                
                if riego_solicitado or alerta_msg == "ALERTA CRÍTICA: Parámetros Excedidos":
                    buzzer.value(1)  # Enciende el riego (Buzzer)
                    print("Sistema de Riego (Buzzer): [⚙️ EN FUNCIÓN]")
                else:
                    buzzer.value(0)  # Apaga el riego
                    print("Sistema de Riego (Buzzer): [🛑 DETENIDO]")
                    
        res_lectura.close()
        
    except Exception as error:
        print("Error en el bucle de control:", error)
        led_rojo.value(1)
        time.sleep(0.5)
        led_rojo.value(0)
        
    time.sleep(3)