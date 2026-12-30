import streamlit as st
import pandas as pd
import requests
from datetime import datetime
import gspread
from google.oauth2.service_account import Credentials

st.set_page_config(page_title="Fútbol Pro OS", page_icon="⚽", layout="centered")

@st.cache_resource
def conectar_sheets():
    scopes = [
    "https:" + chr(47)*2 + "www.googleapis.com" + chr(47) + "auth" + chr(47) + "spreadsheets",
    "https:" + chr(47)*2 + "www.googleapis.com" + chr(47) + "auth" + chr(47) + "drive"
    ]
    creds = Credentials.from_service_account_info(st.secrets["gcp_service_account"], scopes=scopes)
    client = gspread.authorize(creds)
    return client.open("Bitacora_Futbol_Pro")

@st.cache_data(ttl=1800)
def obtener_clima_mexicali():
    try:
        host = "https:" + chr(47)*2 + "api.open-meteo.com" + chr(47) + "v1" + chr(47)
        url = host + "forecast?latitude=32.6245&longitude=-115.4523&current=temperature_2m,relative_humidity_2m"
        r = requests.get(url, timeout=5).json()
        temp = r["current"]["temperature_2m"]
        hum = r["current"]["relative_humidity_2m"]
        return f"{temp}°C ({hum}% hum)", temp
    except Exception:
        return "Manual", None

RUTINAS_SEMANA = {
    "Monday": {
        "titulo": "🔵 Lunes: Fuerza + Sacro & Pared",
        "manana": [
            "9:00 AM — Prevención: Dead bug (3x10), Plancha toque hombro (3x12), Caminata lateral liga corta (3x12), Step-down lento (3x8), Balance unipodal descalzo (2x30s)",
            "Fuerza (mochila cargada): RDL unilateral (3x10), Split squat (3x10), Step-up escalón (3x10), Remo (3x12), Flexiones (3x12)"
        ],
        "tarde": ["5:00 PM — Pared cemento con Tenis Sala: 25-30 min pases 1 y 2 toques + control orientado (grabar clip 1-2 min)"],
        "calzado": "Descalzo / Tenis Sala"
    },
    "Tuesday": {
        "titulo": "🟡 Martes: Tobillo & Pliometría / Amolde FxG",
        "manana": ["9:00 AM — Prevención base (15 min) + Isométricos peroneos contra pared/mueble (3x15s) + Dorsiflexión tobillo (2x10)"],
        "tarde": [
            "5:00 PM — Cancha con Adidas Deportivo II FxG: Pogos (3x15), Saltos suaves (3x8), Slalom conos y conducción (35-45 min)",
            "Post-cancha: Limpiar tenis con trapo húmedo, sacar lengüeta y guardar en bolsa de malla"
        ],
        "calzado": "Adidas Deportivo II FxG"
    },
    "Wednesday": {
        "titulo": "⚪ Miércoles: Recuperación en Bici Estática",
        "manana": [
            "9:30 AM — Bicicleta estática: 25-30 min ritmo suave-moderado (cero impacto)",
            "Movilidad cadera/tobillo (10 min) + Dead bug y Bird dog suaves"
        ],
        "tarde": ["Tarde libre de impacto (enfócate en hidratación y comidas)"],
        "calzado": "Tenis cómodos / Descalzo"
    },
    "Thursday": {
        "titulo": "🔴 Jueves: Fuerza + Pubalgia & Pared Control",
        "manana": [
            "9:00 AM — Prevención base (15 min) + Sentadilla mochila (3x12), Split squat (3x10)",
            "Pubalgia: Copenhagen plank en silla/sillón (3x15-20s) + Aductor squeeze con balón (3x15s)"
        ],
        "tarde": ["5:00 PM — Pared cemento con Tenis Sala: Control orientado tras rebote y salida a conos (25-30 min + clip)"],
        "calzado": "Descalzo / Tenis Sala"
    },
    "Friday": {
        "titulo": "🟢 Viernes: Activación & Velocidad + Tiros",
        "manana": ["9:00 AM — Prevención base (15 min) + Nordic hamstring en cojín (3x5) + Activación glúteo con liga corta"],
        "tarde": ["5:00 PM — Cancha con Adidas FxG: Sprints 10-20m (70%->100%), Frenado 3-4 pasos, Cortes 45°/90° y Tiros a gol (clip 1-3 min)"],
        "calzado": "Adidas Deportivo II FxG"
    },
    "Saturday": {
        "titulo": "⚡ Sábado: Potencia & Finalización bajo Fatiga",
        "manana": ["9:30 AM — Prevención base (15 min) + Movilidad articular"],
        "tarde": ["5:00 PM — Cancha con Adidas FxG: Skater bounds (3x8), Snap down (3x8), Circuitos de control y definición (45 min)"],
        "calzado": "Adidas Deportivo II FxG"
    },
    "Sunday": {
        "titulo": "🟣 Domingo: Descarga Total & Crecimiento",
        "manana": ["10:00 AM — Caminata ligera 20 min o Bici estática muy suave 15 min + Estiramientos completos"],
        "tarde": ["Descanso total, sueño reparador y cumplimiento calórico"],
        "calzado": "Sandalias / Descanso"
    }
}
try:
    sheet, cal_service = conectar_servicios()
    ws = sheet.sheet1
    datos_previos = pd.DataFrame(ws.get_all_records())
    eventos_hoy = obtener_eventos_hoy(cal_service)
    sheet_ok = True
except Exception:
    datos_previos = pd.DataFrame()
    eventos_hoy = []
    sheet_ok = False

def selector_con_memoria(titulo, columna, opciones_base):
    opciones = list(opciones_base)
    if not datos_previos.empty and columna in datos_previos.columns:
        guardadas = [x for x in datos_previos[columna].dropna().unique() if x and x not in opciones]
        opciones.extend(guardadas)
    elegida = st.pills(titulo, opciones + ["➕ Otra..."], selection_mode="single", key=f"pill_{columna}")
    if elegida == "➕ Otra...":
        return st.text_input(f"Nueva opción para {titulo} (se guardará):", key=f"txt_{columna}")
    return elegida

st.sidebar.title("⚽ Fútbol Pro OS")
clima_str, temp_actual = obtener_clima_mexicali()
st.sidebar.caption(f"📅 {datetime.now().strftime('%d/%m/%Y')} | 🌡️ {clima_str}")

apartado = st.sidebar.radio(
    "Ir al apartado:",
    ["🏋️ 1. Entreno y Semáforo", "🍽️ 2. Comidas por Horario", "📝 3. Bitácora Diaria", "📊 4. Tendencias"]
)

hoy_en = datetime.now().strftime("%A")
rutina_hoy = RUTINAS_SEMANA.get(hoy_en, RUTINAS_SEMANA["Monday"])

if apartado == "🏋️ 1. Entreno y Semáforo":
    if eventos_hoy:
         st.caption("📅 **En tu Google Calendar hoy:** " + " | ".join(eventos_hoy))
      st.header(rutina_hoy["titulo"])
     st.info(f"👟 **Calzado de hoy:** {rutina_hoy['calzado']}")

    st.subheader("🚦 Semáforo de Seguridad")
    c1, c2 = st.columns(2)
    d_sacro = c1.slider("Dolor Sacro (0-10)", 0, 10, 0)
    d_rodilla = c1.slider("Dolor Rodilla (0-10)", 0, 10, 0)
    d_tobillo = c2.slider("Dolor Tobillo (0-10)", 0, 10, 0)
    d_pubalgia = c2.slider("Dolor Pubalgia (0-10)", 0, 10, 0)

    max_dolor = max(d_sacro, d_rodilla, d_tobillo, d_pubalgia)
    if max_dolor <= 2:
        st.success("🟢 VERDE: Dolor ≤ 2. Entrena normal al 100%.")
    elif max_dolor <= 5:
        st.warning("🟡 AMARILLO: Dolor 3–5. Reduce carga y saltos un 20–30%.")
    else:
        st.error("🔴 ROJO: Dolor > 5. Solo prevención suave y bici estática.")

    st.divider()
    st.subheader("🌅 Sesión Mañana (Casa)")
    for t in rutina_hoy["manana"]:
        st.checkbox(t, key=f"am_{t}")

    st.subheader("🌇 Sesión Tarde (Cancha / Pared)")
    for t in rutina_hoy["tarde"]:
        st.checkbox(t, key=f"pm_{t}")
elif apartado == "🍽️ 2. Comidas por Horario":
    st.header("🍽️ Plan de Comidas Espaciadas")
    st.caption("Meta: 2,300–2,500 kcal | 90–105 g Proteína | Caldo de pollo base + comidas ligeras")

    horario = st.selectbox(
        "Selecciona el horario de comida:",
        [
            "8:00 AM — Desayuno Ligero (1h antes de entrenar en casa)",
            "10:30 AM — Post-Entreno Mañana (Licuado Proteína Chocolate)",
            "1:30 PM — Comida Fuerte: Caldo de Pollo / Colado o Chicken Bake",
            "4:15 PM — Snack Rápido Pre-Cancha (45 min antes)",
            "7:30 PM — Cena Recuperadora"
        ]
    )

    st.divider()
    if "8:00 AM" in horario:
        st.subheader("🍳 8:00 AM — Desayuno Ligero Pre-Casa")
        st.markdown("- **Opción A:** 2 huevos revueltos + 2 tortillas de maíz + 1/2 aguacate.\n- **Opción B:** 1 taza de avena cocida con leche y 1 plátano en rodajas.")
        st.checkbox("✅ Desayuno completado", key="meal_1")

    elif "10:30 AM" in horario:
        st.subheader("🍫 10:30 AM — Licuado Post-Entreno Mañana")
        st.markdown("- **Ingredientes:** 1 *scoop* de proteína de chocolate + 250 ml de leche + 1 plátano (o 1/2 taza de avena).\n- **Preparación:** Licúa 30 segundos con hielo al terminar tu sesión de casa.")
        st.checkbox("✅ Licuado tomado", key="meal_2")

    elif "1:30 PM" in horario:
        st.subheader("🍲 1:30 PM — Comida Fuerte (3.5h antes de cancha)")
        st.write("**¿Por qué el caldo aquí?** El caldo colado / caldo de pollo aporta colágeno (excelente para tendones, sacro y rodilla), electrolitos y proteína de digestión muy ligera.")
        st.markdown("- **Base Fija (Caldo):** 1 plato grande de **caldo colado / caldo de pollo** con 120–150 g de pollo deshebrado o pieza + 1 taza de arroz (dentro del caldo o aparte) + 2–3 tortillas de maíz.\n- **Opción Alterna:** 1 **Chicken Bake** entero (ideal a esta hora o en día de descanso).")
        st.checkbox("✅ Comida fuerte completada", key="meal_3")

    elif "4:15 PM" in horario:
        st.subheader("⚡ 4:15 PM — Snack Rápido Pre-Cancha")
        st.markdown("- **Qué comer:** 1 rebanada de pan tostado con crema de cacahuate y un toque de miel, o 1 plátano solo.")
        st.checkbox("✅ Snack pre-cancha completado", key="meal_4")

    elif "7:30 PM" in horario:
        st.subheader("🌮 7:30 PM — Cena Recuperadora")
        st.markdown("- **Opción A:** 2–3 quesadillas con queso Oaxaca/panela y pollo deshebrado o huevo + 1/2 taza de frijoles.\n- **Opción B:** Taza de **caldo colado caliente** + 2 quesadillas de pollo.")
        st.checkbox("✅ Cena completada", key="meal_5")

elif apartado == "📝 3. Bitácora Diaria":
    st.header("📝 Registro Rápido del Día")
    bloque = st.radio("¿Qué momento vas a registrar?", ["🌅 Mañana (Sueño y Ánimo)", "⚽ Entreno / Cancha", "🌙 Noche (Comida y Pantalla)"], horizontal=True)
    st.divider()

    if "Mañana" in bloque:
        horas_sueno = st.number_input("Horas de sueño (corrige si la app se equivocó):", 0.0, 14.0, 7.5, 0.25)
        volvio_dormir = st.radio("¿Te volviste a dormir?", ["No, a la primera", "Sí, 10-20 min", "Sí, más de 30 min"])
        habitos_am = st.multiselect("Hábitos al despertar:", ["Tomé vaso de agua", "Me lavé la cara", "Desayuné 8:00 AM"])
        animo_am = selector_con_memoria("¿Cómo te sientes anímicamente?", "animo_am", ["Con energía", "Tranquilo", "Cansado", "Con desconfianza", "Estresado"])
        if st.button("💾 Guardar Mañana", type="primary"):
            st.session_state["reg_am"] = {
                "sueno": horas_sueno, "dormir": volvio_dormir,
                "habitos": ", ".join(habitos_am), "animo": animo_am or ""
            }
            st.success("Guardado temporalmente. En la noche presiona 'Enviar Registro Completo'.")

    elif "Entreno" in bloque:
        animo_cancha = selector_con_memoria("Mentalidad antes de entrar:", "animo_cancha", ["Al 100% confiado", "Un poco cansado", "Con desconfianza", "Enfocado"])
        comida_pre = selector_con_memoria("¿Qué comiste antes?", "comida_pre", ["Desayuno 8am + Snack 4:15pm", "Pan crema cacahuate + plátano", "En ayunas"])
        rpe = st.slider("🔵 RPE (Fatiga 1-10)", 1, 10, 6)
        dolor_max = st.slider("🚦 Dolor máximo hoy (0-10)", 0, 10, 0)
        c_v1, c_v2 = st.columns(2)
        tiros_tot = c_v1.number_input("Tiros/Pases intentados (video):", 0, 500, 0)
        tiros_ok = c_v2.number_input("Tiros/Pases acertados:", 0, 500, 0)
        banda = selector_con_memoria("Banda / Posición:", "banda", ["Solo entreno", "Extremo Izquierdo", "Extremo Derecho", "Lateral"])
        notas = st.text_area("Comentarios / Pensamientos en el carro:")
        if st.button("💾 Guardar Entreno", type="primary"):
            st.session_state["reg_ent"] = {
                "cancha": animo_cancha or "", "pre": comida_pre or "",
                "rpe": rpe, "dolor": dolor_max, "tot": tiros_tot, "ok": tiros_ok,
                "banda": banda or "", "notas": notas
            }
            st.success("Entreno listo para sincronizar.")

    elif "Noche" in bloque:
        horas_cel = st.number_input("Horas de uso del celular hoy:", 0.0, 16.0, 3.0, 0.5)
        apps_top = st.multiselect("Apps más usadas:", ["YouTube", "TikTok", "Instagram", "WhatsApp", "Juegos", "Estudio/IA"])
        prot_ok = st.checkbox("🍫 Tomé mi scoop de proteína de chocolate (10:30 AM)")
        agua_ok = st.checkbox("💧 Cumplí 2.5 - 3 L de agua")
        comida_fuerte = selector_con_memoria("Comida fuerte (1:30 PM):", "comida_fuerte", ["Caldo colado / Caldo de pollo + arroz", "Chicken Bake", "Pollo/Carne con arroz", "Quesadillas + Caldo"])
        social = st.text_input("Interacción social / Sentimientos del día:")

        if st.button("🚀 Enviar Registro Completo del Día a Google Sheets", type="primary"):
            am = st.session_state.get("reg_am", {"sueno": 7.5, "dormir": "No registrado", "habitos": "", "animo": ""})
            ent = st.session_state.get("reg_ent", {"cancha": "", "pre": "", "rpe": 5, "dolor": 0, "tot": 0, "ok": 0, "banda": "Solo entreno", "notas": ""})
            eficiencia = round((ent.get("ok", 0) / ent.get("tot", 1) * 100), 1) if ent.get("tot", 0) > 0 else 0
            fila = [
                datetime.now().strftime("%Y-%m-%d %H:%M"), hoy_en, temp_actual or "",
                am.get("sueno", 7.5), am.get("dormir", ""), am.get("habitos", ""), am.get("animo", ""),
                ent.get("cancha", ""), ent.get("pre", ""), ent.get("rpe", 5), ent.get("dolor", 0),
                ent.get("tot", 0), ent.get("ok", 0), eficiencia, ent.get("banda", ""), ent.get("notas", ""),
                horas_cel, ", ".join(apps_top), "Sí" if prot_ok else "No", "Sí" if agua_ok else "No",
                comida_fuerte or "", social
            ]
            if sheet_ok:
                ws.append_row(fila)
                st.success("✅ ¡Todo el día guardado en Google Sheets!")
            else:
                st.warning("⚠️ Conecta primero tus credenciales de Google Sheets.")

elif apartado == "📊 4. Tendencias":
    st.header("📊 Análisis de Tendencias")
    if sheet_ok and not datos_previos.empty and len(datos_previos) >= 3:
        st.dataframe(datos_previos.tail(7), use_container_width=True)
        if "rpe" in datos_previos.columns and "dia" in datos_previos.columns:
            st.subheader("Fatiga promedio (RPE) por día")
            st.bar_chart(datos_previos.groupby("dia")["rpe"].mean())
        if "horas_sueno" in datos_previos.columns and "eficiencia" in datos_previos.columns:
            st.subheader("Sueño vs. Efectividad Técnica (%)")
            st.scatter_chart(datos_previos, x="horas_sueno", y="eficiencia")
    else:
        st.info("Guarda al menos 3 días de registros para activar tus gráficas de correlación.")

