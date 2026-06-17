import streamlit as st
import pandas as pd
import numpy as np
import requests
import time
import os

# --- CONFIGURACIÓN DE PÁGINA FULL-WIDTH ---
st.set_page_config(page_title="Finca Avendaño - Ecosistema IoT", layout="wide", initial_sidebar_state="collapsed")

# --- URL BASE DE DATOS REALTIME (FIREBASE) ---
FIREBASE_URL = "https://coffeesmart-pro-default-rtdb.firebaseio.com/.json"

# --- DETECCIÓN DE LOGO LOCAL ---
# (Se asume que el usuario tiene el archivo "logo finca.png" en la misma carpeta)
logo_local_path = "logo finca.png"
logo_exists = os.path.exists(logo_local_path)

# --- CONTROL DE SESIÓN ---
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False
if "rol_usuario" not in st.session_state:
    st.session_state.rol_usuario = None
if "nombre_usuario" not in st.session_state:
    st.session_state.nombre_usuario = None

# =========================================================================
# --- ARQUITECTURA DE ESTILOS CSS CORREGIDA Y REFORZADA ---
# =========================================================================
st.markdown("""
<style>
/* 1. Ocultar Sidebar por defecto para ganar espacio */
[data-testid="stSidebar"], [data-testid="stSidebarCollapseButton"] { display: none !important; }

/* 2. Fondo general de la aplicación */
.stApp { background-color: #F4F6F3 !important; }

/* 3. Tipografía Corporativa Global - Color Slate Oscuro para contraste */
.stMarkdown, p, span, label, td, th, h1, h2, h3, h4, h5, h6 {
    color: #1E293B !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
}

/* 4. Estilos de las Tarjetas Blancas (SaaS UI) */
.card-saas-white {
    background-color: #FFFFFF !important;
    border-radius: 14px;
    padding: 22px;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03), 0 2px 4px -1px rgba(0, 0, 0, 0.02);
    border: 1px solid #E2E8F0;
    margin-bottom: 20px;
    position: relative; /* Para las barras superiores coloreadas */
}

/* Barras de color decorativas superiores para tarjetas específicas */
.card-saas-white.temp-bar::before { content: ""; position: absolute; top: 0; left: 0; right: 0; height: 4px; border-radius: 14px 14px 0 0; background-color: #F97316; }
.card-saas-white.hum-bar::before { content: ""; position: absolute; top: 0; left: 0; right: 0; height: 4px; border-radius: 14px 14px 0 0; background-color: #3B82F6; }

/* Títulos y valores dentro de las tarjetas */
.title-card {
    font-size: 11px !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    color: #64748B !important;
    letter-spacing: 0.05em !important;
    margin: 0 0 6px 0 !important;
}
.val-card {
    font-size: 40px !important;
    font-weight: 800 !important;
    color: #1E293B !important;
    line-height: 1 !important;
    margin: 0 !important;
}
.unit-card { font-size: 16px; color: #64748B; font-weight: 500; }

/* 5. Navbar Superior Corporativa (Símil image_88ee94.jpg) */
.navbar-finca {
    background-color: #FFFFFF !important;
    padding: 12px 24px;
    border-radius: 12px;
    margin-bottom: 20px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    border: 1px solid #E2E8F0;
}

/* Badges de estado generales */
.badge-status {
    background-color: #F1F5F9;
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 11px;
    font-weight: bold;
    color: #475569;
}

/* 6. Grillas del Lote e Información Interna (Símil image_88ee94.jpg) */
.payload-box {
    background-color: #FFFFFF !important;
    border: 1px solid #2D6A4F;
    border-radius: 10px;
    padding: 12px;
    text-align: center;
}
.payload-title { font-size: 10px; font-weight: 700; color: #64748B; text-transform: uppercase; margin: 0; }
.payload-val { font-size: 20px; font-weight: 800; color: #1E293B; margin: 4px 0 0 0; }

.grid-sondas { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 15px; }
.sonda-cell {
    background-color: #FFFFFF;
    border: 1px solid #2D6A4F;
    border-radius: 12px;
    padding: 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.sonda-label { font-size: 11px; font-weight: bold; color: #64748B; }
.sonda-val { font-size: 16px; font-weight: 800; color: #1E293B; }

/* 7. Bloques de Alerta de Confort vs Estrés */
.box-confort { background-color: #F0FDF4 !important; border-left: 4px solid #2D6A4F; padding: 16px; border-radius: 8px; margin-top: 10px; }
.box-confort h5 { color: #14532D !important; font-weight: 700 !important; margin: 0 !important; }
.box-confort p { color: #15803D !important; font-size: 13px !important; margin: 4px 0 0 0 !important; }

.box-danger { background-color: #FEF2F2 !important; border-left: 4px solid #EF4444; padding: 16px; border-radius: 8px; margin-top: 10px; }
.box-danger h5 { color: #7F1D1D !important; font-weight: 700 !important; margin: 0 !important; }
.box-danger p { color: #B91C1C !important; font-size: 13px !important; margin: 4px 0 0 0 !important; }

/* 8. Estilos para los botones de Streamlit (Corrección de visibilidad y color) */
div.stButton > button:first-child {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #D1D5DB !important;
    border-radius: 8px;
    font-weight: 600;
}
div.stButton > button:first-child:hover {
    background-color: #F3F4F6 !important;
    border-color: #2D6A4F !important;
    color: #2D6A4F !important;
}

/* =========================================================================
   🌟 CORRECCIÓN CRÍTICA DE VISIBILIDAD EN MODAL
   ========================================================================= */
div[data-testid="stDialog"] .stMarkdown,
div[data-testid="stDialog"] p,
div[data-testid="stDialog"] span,
div[data-testid="stDialog"] label,
div[data-testid="stDialog"] h1,
div[data-testid="stDialog"] h2,
div[data-testid="stDialog"] h3,
div[data-testid="stDialog"] h4,
div[data-testid="stDialog"] h5,
div[data-testid="stDialog"] h6,
div[data-testid="stDialog"] hr {
    color: #FFFFFF !important; /* Texto blanco puro */
}

/* Sub-tarjetas blancas dentro del modal para conservar contraste (como "ORIGEN", "TIPO DE SUELO") */
.modal-card-sub {
    background-color: #FFFFFF !important; /* Tarjeta blanca */
    border: 1px solid #E2E8F0;
    padding: 12px;
    border-radius: 8px;
}
.modal-card-sub p {
    color: #1E293B !important; /* Texto oscuro sobre tarjeta blanca */
}
/* Re-forzar color oscuro para el título "📍 ORIGEN" dentro de la sub-tarjeta */
.modal-card-sub .modal-card-sub-title {
    color: #64748B !important; 
}

/* Estilo para los bloques de guía de riego sugeridas (texto blanco sobre el fondo oscuro) */
.modal-guide-text {
    color: #FFFFFF !important;
    margin-top: 15px;
}
/* Estilo para las etiquetas en negrita dentro de las guías (ej: "Frecuencia:") */
.modal-guide-text b {
    color: #A3B18A !important; /* Un verde claro para destacar los títulos */
}

/* Grilla del modal */
.modal-info-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; margin: 15px 0; }

</style>
""", unsafe_allow_html=True)

# --- BASE DE DATOS TÉCNICA MAESTRA ---
CULTIVOS_DB = {
    "Pestaña Principal": {"icon": "📊", "categoria": "General", "cientifico": "Ecosistema Central", "brevedesc": "Módulo central de analíticas."},
    "Café Arábica": {
        "icon": "☕", "categoria": "Café", "cientifico": "Coffea arabica", "t_min": 17.0, "t_max": 23.0, "h_min": 60.0, "h_max": 80.0,
        "origen": "Etiopía (Tierras Altas)", "suelo": "Franco-arenoso, rico en materia orgánica, pH 5.0 - 6.0",
        "exposicion": "Sombra filtrada (Cultivo bajo árboles)", "cosecha": "Octubre a Marzo",
        "frecuencia": "En época seca, cada 7 a 14 días. En época de lluvias, suspender por completo.",
        "tiempo": "1.5 a 2 horas por sesión (Buscando entregar de 10 a 15 litros de agua por planta adulta a la semana).",
        "brevedesc": "Riego por goteo estructurado (10-15L). Inhibir en pre-floración; vulnerable a Roya.",
        "critico": "NUNCA riegues durante la fase de pre-floración (primeras 4 a 6 semanas de la época seca). Si activas el riego en este periodo, interrumpirás el estrés hídrico necesario y la planta dará hojas en lugar de flores, arruinando la producción. Apaga el riego si la humedad del aire supera el 85% para evitar el hongo de la Roya."
    },
    "Maíz": {
        "icon": "🌽", "categoria": "Maíz", "cientifico": "Zea mays", "t_min": 22.0, "t_max": 30.0, "h_min": 55.0, "h_max": 75.0,
        "origen": "Mesoamérica (Valles)", "suelo": "Franco, profundo, con excelente drenaje y nitrógeno",
        "exposicion": "Sol directo continuo", "cosecha": "Depende de época de siembra",
        "frecuencia": "Cada 3 a 5 días en suelos francos durante las etapas críticas.",
        "tiempo": "1 a 1.5 horas por sesión (Requiere mantener el suelo uniformemente húmedo, sin encharcar).",
        "brevedesc": "Riego frecuente en etapas críticas. Cuidado estricto en floración ('cabellitos') y llenado.",
        "critico": "NUNCA dejes que falte agua durante la aparición de los 'cabellitos' (floración) y el llenado de la mazorca. Si el sensor marca calor extremo (>38 °C) y no aplicas riego de inmediato, el polen se secará y la mazorca quedará vacía (sin granos)."
    },
    "Limón Persa": {
        "icon": "🍋", "categoria": "Limón", "cientifico": "Citrus x latifolia", "t_min": 25.0, "t_max": 31.0, "h_min": 60.0, "h_max": 70.0,
        "origen": "Sureste Asiático", "suelo": "Permeable, profundo, pH de 5.5 a 6.5 sin encharcamientos",
        "exposicion": "Sol directo (Exigencia lumínica alta)", "cosecha": "Producción continua anual",
        "frecuencia": "Cada 2 a 3 días durante los meses secos y calurosos.",
        "tiempo": "1 a 2 horas por sesión (Entregando alrededor de 20 a 30 litros semanales por árbol adulto en producción).",
        "brevedesc": "Producción continua todo el año. Sensible a Fitóftora y heladas invernales.",
        "critico": "Evita los riegos excesivos que inunden el tronco. Si el suelo no drena bien y se mantiene saturado, el árbol contraerá Fitóftora (pudrición de raíces)."
    },
    "Litchi": {
        "icon": "🍇", "categoria": "Litchi", "cientifico": "Litchi chinensis", "t_min": 20.0, "t_max": 28.0, "h_min": 65.0, "h_max": 85.0,
        "origen": "Sur de China", "suelo": "Aluvial, profundo, fértil, ligeramente ácido",
        "exposicion": "Pleno sol (Indispensable para floración)", "cosecha": "Verano (Mayo - Julio)",
        "frecuencia": "Cada 4 a 7 días desde el amarre del fruto hasta la cosecha.",
        "tiempo": "2 horas por sesión.",
        "brevedesc": "Exige riego profundo en amarre. Demanda sequía invernal para inducción floral.",
        "critico": "NO riegues en exceso durante el invierno (noviembre a enero). El litchi necesita pasar frío y sequía relativa para inducir las yemas florales."
    },
    "Naranja Valencia": {
        "icon": "🍊", "categoria": "Naranja", "cientifico": "Citrus sinensis 'Valencia'", "t_min": 23.0, "t_max": 32.0, "h_min": 60.0, "h_max": 75.0,
        "origen": "Híbrido de Cultivo", "suelo": "Arenoso-arcilloso bien drenado", "exposicion": "Sol directo pleno", "cosecha": "Marzo a Junio",
        "frecuencia": "Cada 4 a 6 días en sequía, por un periodo de 1.5 a 2 horas.", "tiempo": "1.5 a 2 horas.",
        "brevedesc": "Variedad estándar. El riego en verano debe ser estable para impedir rajaduras de corteza.",
        "critico": "Mantén el riego estable en verano. Si el suelo se seca por completo y luego aplicas un riego masivo, los frutos se romperán."
    },
    "Naranja Navel": {
        "icon": "🍊", "categoria": "Naranja", "cientifico": "Citrus sinensis 'Navel'", "t_min": 18.0, "t_max": 28.0, "h_min": 55.0, "h_max": 70.0,
        "origen": "Mutación de Bahía", "suelo": "Profundo, franco-arenoso", "exposicion": "Sol directo", "cosecha": "Invierno / Primavera",
        "frecuencia": "Cada 3 a 4 días (riegos más cortos pero más frecuentes), por 1 hora.", "tiempo": "1 hora.",
        "brevedesc": "Naranja de ombligo. Riegos cortos frecuentes. Alta propensión a abortar fruto por picos de calor.",
        "critico": "Muy sensible al calor repentino. Si el termómetro del DHT22 supera los 35 °C, el árbol entra en estrés severo y aborta los frutos pequeños."
    },
    "Naranja Criolla": {
        "icon": "🍊", "categoria": "Naranja", "cientifico": "Citrus sinensis 'Criolla'", "t_min": 22.0, "t_max": 34.0, "h_min": 60.0, "h_max": 80.0,
        "origen": "Adaptación Local", "suelo": "Rústico, tolerante a arcillas", "exposicion": "Sol directo", "cosecha": "Temporada de Zumo",
        "frecuencia": "Cada 6 a 8 días en temporada seca, por un periodo de 2 horas.", "tiempo": "2 horas.",
        "brevedesc": "Variedad rústica para zumo. Gran rusticidad frente a escasez; detener riego si hiela.",
        "critico": "Soporta mejor la escasez de agua que las otras variedades, pero si el sensor detecta heladas por debajo de -1 °C, detén el riego."
    },
    "Naranja Fremont": {
        "icon": "🍊", "categoria": "Naranja", "cientifico": "Citrus sinensis 'Fremont'", "t_min": 15.0, "t_max": 28.0, "h_min": 50.0, "h_max": 65.0,
        "origen": "Cruce Técnico Precoz", "suelo": "Fértil con excelente drenaje", "exposicion": "Sol directo", "cosecha": "Otoño / Invierno",
        "frecuencia": "Cada 3 a 5 días, por un periodo de 1 hora.", "tiempo": "1 hora.",
        "brevedesc": "Cáscara delgada. Mandatorio cortar riego 3 semanas pre-cosecha para fijar azúcares.",
        "critico": "Corta o disminuye el riego 3 semanas antes de la cosecha. Debido a su cáscara delgada, la fruta acumulará demasiada agua."
    },
    "Naranja Extranjerina (Tangerina)": {
        "icon": "🍊", "categoria": "Naranja", "cientifico": "Citrus reticulata", "t_min": 13.0, "t_max": 26.0, "h_min": 60.0, "h_max": 70.0,
        "origen": "Variedad Mandarina", "suelo": "Franco, profundo, pH balanceado", "exposicion": "Pleno sol", "cosecha": "Noviembre a Febrero",
        "frecuencia": "Cada 4 a 5 días, por un periodo de 1 a 1.5 horas.", "tiempo": "1 a 1.5 horas.",
        "brevedesc": "Tangerina. Riesgo de 'bufado' si coinciden calor y humedad extrema.",
        "critico": "Si el sensor detecta picos de calor combinados con humedad ambiental alta (>33 °C y >75% HR), suspende temporalmente los riegos."
    },
    "Naranja Tardía": {
        "icon": "🍊", "categoria": "Naranja", "cientifico": "Citrus sinensis 'Late'", "t_min": 23.0, "t_max": 32.0, "h_min": 60.0, "h_max": 75.0,
        "origen": "Maduración Extendida", "suelo": "Fértil, profundo, bien estructurado", "exposicion": "Sol Pleno Continual", "cosecha": "Verano Tardío",
        "frecuencia": "Cada 5 a 7 días durante todo su ciclo extendido, por 1.5 horas.", "tiempo": "1.5 horas.",
        "brevedesc": "Valencia Late. Fruto inverna colgado; alto peligro de congelación de zumo bajo -2°C.",
        "critico": "Como el fruto pasa el invierno colgado en el árbol para madurar tarde, el mayor peligro ocurre si el sensor registra temperaturas por debajo de los -2 °C."
    }
}

# --- MODAL EMERGENTE CORREGIDO ---
@st.dialog("Ficha Informativa de Divulgación")
def abrir_modal_divulgacion(nombre_cultivo):
    crop_info = CULTIVOS_DB[nombre_cultivo]
    
    # Título (Forzado a blanco por CSS)
    st.markdown(f"### {crop_info['icon']} {nombre_cultivo}")
    # Nombre científico (Forzado a blanco por CSS)
    st.markdown(f"**Nombre Científico:** *{crop_info['cientifico']}*")
    
    # Línea divisoria blanca (Forzado a blanco por CSS)
    st.markdown("<hr style='margin:10px 0;'>", unsafe_allow_html=True)
    
    # Grilla de 4 sub-tarjetas blancas para contraste
    st.markdown(f"""
    <div class="modal-info-grid">
        <div class="modal-card-sub"><p class="modal-card-sub-title">📍 ORIGEN</p><p style="font-size:12.5px; font-weight:700; margin:4px 0 0 0;">{crop_info['origen']}</p></div>
        <div class="modal-card-sub"> <p class="modal-card-sub-title">🪵 TIPO DE SUELO</p><p style="font-size:12px; font-weight:600; margin:4px 0 0 0; line-height:1.2;">{crop_info['suelo']}</p></div>
        <div class="modal-card-sub"><p class="modal-card-sub-title">☀️ EXPOSICIÓN</p><p style="font-size:12.5px; font-weight:700; margin:4px 0 0 0;">{crop_info['exposicion']}</p></div>
        <div class="modal-card-sub"><p class="modal-card-sub-title">📅 COSECHA</p><p style="font-size:12.5px; font-weight:700; color:#2D6A4F !important; margin:4px 0 0 0;">{crop_info['cosecha']}</p></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Bloque de guías de riego (Texto forzado a blanco por CSS)
    st.markdown(f"""
    <div class="modal-guide-text">
        <p style="font-size: 14px; font-weight:700; margin-bottom: 10px; color:#A3B18A !important;">Guías de Operación de Riego Sugeridas:</p>
        <ul>
            <li><b style="color:#A3B18A !important;">Frecuencia:</b> {crop_info['frecuencia']}</li>
            <li><b style="color:#A3B18A !important;">Riego Óptimo:</b> {crop_info['tiempo']}</li>
            <li><b style="color:#A3B18A !important;">Clima Ideal:</b> {crop_info['t_min']}°C - {crop_info['t_max']}°C con {crop_info['h_min']}% - {crop_info['h_max']}% HR.</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Línea divisoria blanca final (Forzado a blanco por CSS)
    st.markdown("<hr style='margin:10px 0;'>", unsafe_allow_html=True)

# --- CONTROL DE ACCESO (Pantalla de Login) ---
if not st.session_state.autenticado:
    col_l1, col_l2, col_l3 = st.columns([1, 1.8, 1])
    with col_l2:
        st.markdown('<div class="card-saas-white" style="margin-top: 50px; text-align: center;">', unsafe_allow_html=True)
        st.markdown("<h2 style='font-weight:900; margin:0;'>Finca Avendaño</h2>", unsafe_allow_html=True)
        st.markdown("<p style='color:#64748B; font-size:13px; font-style:italic;'>\"Donde la tecnología de precisión cultiva los sabores del mañana.\"</p>", unsafe_allow_html=True)
        st.markdown("<hr style='border-color:#E2E8F0;'>", unsafe_allow_html=True)
        
        rol_sel = st.radio("Perfil de Acceso Hardware:", ["Administrador (Dueño)", "Encargado de Campo"])
        usuario = st.text_input("Usuario:")
        clave = st.text_input("Contraseña:", type="password")
        
        if st.button("CONECTAR AL SERVIDOR", use_container_width=True):
            if usuario.strip() != "" and clave == "1234":
                st.session_state.autenticado = True
                st.session_state.rol_usuario = "Administrador" if "Administrador" in rol_sel else "Encargado"
                st.session_state.nombre_usuario = usuario
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

else:
    # --- CONEXIÓN DE TELEMETRÍA DESDE FIREBASE ---
    def descargar_nodo():
        try:
            res = requests.get(FIREBASE_URL, timeout=2)
            if res.status_code == 200: return res.json()
        except: pass
        return {"temperatura": 25.1, "humedad": 70.0, "control_motor": False, "solicitud_empleado": ""}

    fb_data = descargar_nodo()
    t_real = float(fb_data.get("temperatura", 25.1))
    h_real = float(fb_data.get("humedad", 70.0))
    bomba_estado = fb_data.get("control_motor", False)
    solicitud_actual = fb_data.get("solicitud_empleado", "")

    # Procesar estados por cultivo
    estados_por_cultivo = {}
    alertas_globales = []
    for crop, info in CULTIVOS_DB.items():
        if crop == "Pestaña Principal": continue
        fuera_de_rango = (t_real < info["t_min"] or t_real > info["t_max"] or h_real < info["h_min"])
        estados_por_cultivo[crop] = "STANDBY / CRÍTICO" if fuera_de_rango else "STANDBY / ÓPTIMO"
        if fuera_de_rango:
            alertas_globales.append(f"⚠️ {crop} fuera de rango óptimo.")

    # NAVBAR SUPERIOR REAL 
    st.markdown(f"""
    <div class="navbar-finca">
        <div style="display:flex; align-items:center; gap:12px;">
            <div style="font-size:28px;">🌳</div>
            <div>
                <h4 style="margin:0; font-weight:800; line-height:1.1;">Finca Avendaño</h4>
                <p style="margin:0; font-size:10px; color:#64748B; font-weight:bold; letter-spacing:0.05em;">MONITOREO Y RIEGO DE PRECISION</p>
            </div>
        </div>
        <div style="display:flex; align-items:center; gap:16px;">
            <span class="badge-status" style="background-color:#E6F4EA; color:#137333;">🟢 Estación Central Online</span>
            <span class="badge-status">📱 Celular Activo</span>
            <span class="badge-status" style="background-color:#FEE2E2; color:#991B1B;">🔔 Alertas: {len(alertas_globales)}</span>
            <span class="badge-status" style="background-color:#0F172A; color:white;">👤 {st.session_state.rol_usuario}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Menú selector superior de lote administrativo
    col_menu, col_out = st.columns([4, 1])
    with col_menu:
        modulo = st.selectbox("📌 Seleccione la Variedad o Sector de Administración Activa:", list(CULTIVOS_DB.keys()))
    with col_out:
        if st.button("🔒 Cerrar Sesión", use_container_width=True):
            st.session_state.autenticado = False
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    if modulo == "Pestaña Principal":
        
        # 1. Tarjetas de Telemetría Globales
        st.markdown("### 📊 Monitoreo Climático Global del Ecosistema")
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown(f"""
            <div class="card-saas-white temp-bar">
                <p class="title-card">Temperatura Promedio</p>
                <p class="val-card">{t_real:.1f} <span class="unit-card">°C</span></p>
                <p style="margin:0; font-size:12px; color:#64748B;">Sensor DHT22 Estación Central</p>
            </div>
            """, unsafe_allow_html=True)
        with col_g2:
            st.markdown(f"""
            <div class="card-saas-white hum-bar">
                <p class="title-card">Humedad Ambiente Promedio</p>
                <p class="val-card">{h_real:.1f} <span class="unit-card">% HR</span></p>
                <p style="margin:0; font-size:12px; color:#64748B;">Sensor DHT22 Estación Central</p>
            </div>
            """, unsafe_allow_html=True)

        # 2. Barra de Control Interactiva (Buscador + Filtros rápidos)
        st.markdown("<br>", unsafe_allow_html=True)
        col_src, col_flt = st.columns([1.5, 2])
        with col_src:
            st.markdown('<p class="title-card">Buscador técnico</p>', unsafe_allow_html=True)
            busqueda = st.text_input("🔍 Buscar por nombre o variedad:", placeholder="Ej: Café, Fremont, Limón...", label_visibility="collapsed")
        with col_flt:
            st.markdown('<p class="title-card">Filtros de categoría</p>', unsafe_allow_html=True)
            filtro_cat = st.radio("Filtrar Categoría:", ["Todos los cultivos", "Café", "Maíz", "Limón", "Litchi", "Naranja"], horizontal=True, label_visibility="collapsed")
            
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Buzón técnico del encargado
        if st.session_state.rol_usuario == "Administrador" and solicitud_actual:
            st.warning(f"📩 **Notificación de campo:** '{solicitud_actual}'")
            if st.button("🗑️ Archivar Notificación Mecánica"):
                try: requests.patch(FIREBASE_URL, json={"solicitud_empleado": ""}, timeout=2); st.rerun()
                except: pass

        # 3. Listado dinámico de cultivos con filtros activos
        st.subheader("📋 Catálogo Técnico Sincronizado")
        # Encabezados de tabla falsos para mejor visualización
        t_colH1, t_colH2, t_colH3, t_colH4 = st.columns([1.8, 1.5, 2, 1])
        with t_colH1: st.markdown('<p class="payload-title">VARIEDAD / SECTOR</p>', unsafe_allow_html=True)
        with t_colH2: st.markdown('<p class="payload-title">NOMBRE CIENTÍFICO</p>', unsafe_allow_html=True)
        with t_colH3: st.markdown('<p class="payload-title">ESTATUS & CLIMA</p>', unsafe_allow_html=True)
        with t_colH4: st.markdown('<p class="payload-title">FICHA TÉCNICA</p>', unsafe_allow_html=True)
        st.markdown("<hr style='border-color:#E2E8F0; margin: 4px 0 10px 0;'>", unsafe_allow_html=True)

        for c, info in CULTIVOS_DB.items():
            if c == "Pestaña Principal": continue
            
            # Aplicar filtros lógicos de la barra de búsqueda
            match_busqueda = busqueda.lower() in c.lower() or busqueda.lower() in info["cientifico"].lower()
            match_filtro = filtro_cat == "Todos los cultivos" or filtro_cat == info["categoria"]
            
            if match_busqueda and match_filtro:
                # Fila de datos
                t_col1, t_col2, t_col3, t_col4 = st.columns([1.8, 1.5, 2, 1])
                with t_col1:
                    st.markdown(f"**{info['icon']} {c}**")
                    st.caption(f"Clave: {c.lower().replace(' ', '_')}")
                with t_col2:
                    st.markdown(f"*{info['cientifico']}*")
                with t_col3:
                    # Mostrar clima real y estado
                    estado = estados_por_cultivo[c]
                    color_estado = "#137333" if "ÓPTIMO" in estado else "#991B1B"
                    st.markdown(f"""
                    <div style="font-size:12.5px;">
                        <span style="color:#F97316;">🌡️ {t_real}°C</span> | <span style="color:#3B82F6;">💧 {h_real}% HR</span>
                        <br>
                        <span class="badge-status" style="background-color: {color_estado}15; color: {color_estado};">{estado}</span>
                    </div>
                    """, unsafe_allow_html=True)
                with t_col4:
                    # Botón que abre el modal
                    if st.button(f"📄 Ver Ficha", key=f"tbl_btn_{c}", use_container_width=True):
                        abrir_modal_divulgacion(c)
                # Línea divisoria suave
                st.markdown("<hr style='border-color:#F1F5F9; margin: 6px 0;'>", unsafe_allow_html=True)

    # ========================================================
    # SECCIONES PARTICULARES POR SUBMÓDULO
    # ========================================================
    else:
        info = CULTIVOS_DB[modulo]
        est_actual = estados_por_cultivo[modulo]

        # Conexión técnica Firebase
        st.markdown(f"""
        <div class="card-saas-white" style="border-left: 4px solid #2D6A4F;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
                <div>
                    <span style="color:#2D6A4F; font-weight:bold; font-size:14px;">● Conexión Firebase Realtime Database Activa</span>
                    <p style="margin:4px 0 0 0; font-size:12px; color:#64748B;">Enlace direct: <code>{FIREBASE_URL.replace('.json','')}</code></p>
                </div>
                <div class="badge-status">Última lectura: {time.strftime('%H:%M:%S')}</div>
            </div>
            <div style="display:grid; grid-template-columns: repeat(4, 1fr); gap:12px; margin-top:15px;">
                <div class="payload-box"><p class="payload-title">PAYLOAD TELEMETRÍA</p><p class="payload-val">"{t_real:.1f} °C"</p></div>
                <div class="payload-box"><p class="payload-title">PAYLOAD TELEMETRÍA</p><p class="payload-val">"{h_real:.1f} %"</p></div>
                <div class="payload-box"><p class="payload-title">CANAL ACTUACIÓN</p><p class="payload-val" style="font-size:14px; font-weight:700; color:#2D6A4F;">"control_motor": {str(bomba_estado).upper()}</p></div>
                <div class="payload-box"><p class="payload-title">SEMAFORIZACIÓN</p><p class="payload-val" style="font-size:15px; color:#137333;">"Normal"</p></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        col_b1, col_b2 = st.columns([3, 2])

        with col_b1:
            st.markdown('<div class="card-saas-white">', unsafe_allow_html=True)
            st.markdown(f"### Ficha Operativa de Cuidado: {modulo}", unsafe_allow_html=True)
            
            # Bloques de Alerta de Confort vs Estrés
            if "ÓPTIMO" in est_actual:
                st.markdown(f"""
                <div class="box-confort">
                    <h5>✔️ Zona de Confort Ecofisiológico</h5>
                    <p>La variedad responde perfectamente a los umbrales de control climáticos y de humedad registrados por los sensores.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="box-danger">
                    <h5>⚠️ Sector bajo Estrés Climático Detonado</h5>
                    <p>El sensor DHT22 reporta anomalía atmosférica o falta de humedad. Se requiere evaluar la inyección de riego de inmediato.</p>
                </div>
                """, unsafe_allow_html=True)
            
            # Datos técnicos de riego
            st.markdown(f"<br><p style='margin:4px 0;'><b>Frecuencia de Riego:</b> {info['frecuencia']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='margin:4px 0;'><b>Tiempo de Riego Óptimo:</b> {info['tiempo']}</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='margin:4px 0;'><b>Umbral Óptimo Clima:</b> {info['t_min']}°C - {info['t_max']}°C, {info['h_min']}% - {info['h_max']}% HR.</p>", unsafe_allow_html=True)
            # Línea de Cuidado Crítico (Roja para destacar)
            st.markdown(f"<p style='color:#EF4444; font-weight:700; margin-top:12px;'>⚠️ Cuidado Crítico / Lo que NO debes hacer: <span style='font-weight:400; color:#1E293B;'>{info['critico']}</span></p>", unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col_b2:
            st.markdown('<div class="card-saas-white">', unsafe_allow_html=True)
            st.markdown("### 🎛️ Estatus de Actuación de la Bomba", unsafe_allow_html=True)
            
            # Interfaz de control según rol
            if st.session_state.rol_usuario == "Administrador":
                # 🌟 CONTROL MANUAL OPTIMIZADO CON SINCRONIZACIÓN INMEDIATA
                switch = st.toggle("Activar Sistema de Riego Manual", value=bomba_estado)
                if switch != bomba_estado:
                    try: 
                        requests.patch(FIREBASE_URL, json={"control_motor": switch}, timeout=2)
                        time.sleep(0.1) # Breve pausa de estabilidad para Firebase
                        st.rerun()      # Forzar recarga inmediata en pantalla
                    except Exception as e:
                        st.error(f"Error de comunicación con Firebase: {e}")
            else:
                # Solo visual para encargado
                st.info("🔒 Los interruptores mecánicos están bloqueados para tu nivel de Encargado. Usa el buzón de reportes.")
                st.write(f"Estatus actual bomba: {'ENCENDIDA' if bomba_estado else 'APAGADA'}")
                motivo = st.text_input("Describa el síntoma visual de campo:")
                if st.button("⚠️ ENVIAR REPORTE CRÍTICO AL DUEÑO"):
                    if motivo:
                        try: requests.patch(FIREBASE_URL, json={"solicitud_empleado": f"Alerta en {modulo}: {motivo}"}, timeout=2); st.success("Reporte enviado.")
                        except: pass
            st.markdown('</div>', unsafe_allow_html=True)

        # Matriz LoRa 4x4 - Mapa de Calor Hidrométrico
        st.markdown('<div class="card-saas-white">', unsafe_allow_html=True)
        st.markdown("#### 🗺️ Mapa de Calor Hidrométrico (Humedad de Suelo por Sectores)")
        # Valores simulados de humedad de suelo
        sondas_valores = [57, 64, 71, 63, 78, 62, 69, 61, 68, 60, 67, 59, 66, 58, 65, 57]
        
        # Generar HTML para la grilla
        grid_html = ""
        idx = 0
        for r in range(4):
            for c in range(4):
                val = sondas_valores[idx]
                border_color = "#3B82F6" if val > 65 else "#F97316" # Azul húmedo, Naranja seco
                grid_html += f'<div class="sonda-cell" style="border-color: {border_color};"><span class="sonda-label">S-{r+1}{c+1}</span><span class="sonda-val" style="color: {border_color};">{val}%</span></div>'
                idx += 1
        st.markdown(f'<div class="grid-sondas">{grid_html}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Botón de refresco global
    st.markdown("---")
    col_ref, col_foot = st.columns([1, 4])
    with col_ref:
        if st.button("🔄 Refrescar Estatus del Servidor", use_container_width=True):
            st.rerun()
    with col_foot:
        st.caption("Finca Avendaño v1.0 | Ecosistema IoT | Firebase Realtime Database Connect")