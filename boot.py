import network
import time
import machine

WIFI_SSID = "Redmi Note 10S"
WIFI_PASS = "Comandante09"

def conectar_red():
    # Usar el pin del LED azul nativo (Pin 2) para darte retroalimentación física
    led_azul = machine.Pin(2, machine.Pin.OUT)
    
    wlan = network.WLAN(network.STA_IF)
    wlan.active(False)  # 🔥 PASO CLAVE: Forzamos el apagado de la antena para limpiar el búfer
    time.sleep(1.0)
    wlan.active(True)   # Volvemos a encenderla limpiecita
    
    if not wlan.isconnected():
        print("Conectando de raíz a la red: ", WIFI_SSID)
        wlan.connect(WIFI_SSID, WIFI_PASS)
        
        intentos = 0
        # Espera máxima de 15 segundos (30 ciclos de 0.5s)
        while not wlan.isconnected() and intentos < 30:
            led_azul.value(not led_azul.value()) # Parpadeo físico real mientras conecta
            time.sleep(0.5)
            intentos += 1
            
    if wlan.isconnected():
        led_azul.value(1) # LED azul fijo = Conexión exitosa y estable
        print("\n[OK] ¡Conectado exitosamente!")
        print("Dirección IP:", wlan.ifconfig()[0])
    else:
        led_azul.value(0) # Apagado = Falló el intento
        print("\n[ERROR] Tiempo de espera agotado. Reiniciando placa...")
        machine.reset() # Autorreiniciar la ESP32 de forma autónoma si se traba

conectar_red()