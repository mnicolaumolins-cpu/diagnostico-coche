import streamlit as st
import pandas as pd
import os

# =========================================================
# CONFIGURACIÓN
# =========================================================

st.set_page_config(
    page_title="Diagnóstico del vehículo",
    page_icon="🚗",
    layout="wide"
)

st.title("🚗 Diagnóstico del vehículo")
st.write("Sistema de monitorización y detección de anomalías")

CARPETA_VIAJES = "viajes"
ARCHIVO_HISTORIAL = "historial.csv"

# =========================================================
# UMBRALES DE DIAGNÓSTICO
# =========================================================

TEMP_ADVERTENCIA = 95
TEMP_CRITICA = 105

VOLTAJE_ADVERTENCIA = 12.5
VOLTAJE_CRITICO = 12.0

RPM_ADVERTENCIA = 3500
RPM_CRITICAS = 4500

ACEITE_ADVERTENCIA = 2.0
ACEITE_CRITICO = 1.5

NEUMATICO_ADVERTENCIA = 1.8
NEUMATICO_CRITICO = 1.5

DESACELERACION_FUERTE = 30
DESACELERACION_CRITICA = 45

MIN_SEGUNDOS_FRENADO = 2
MIN_EVENTOS_FRENADO = 2

# =========================================================
# FUNCIONES AUXILIARES
# =========================================================

def cargar_csv(ruta):
    datos = pd.read_csv(ruta)

    columnas_numericas = [
        "Segundo",
        "RPM",
        "Velocidad",
        "Temperatura",
        "Voltaje",
        "PresionAceite",
        "PresionNeumaticos",
        "Desaceleracion"
    ]

    for columna in columnas_numericas:
        if columna in datos.columns:
            datos[columna] = pd.to_numeric(
                datos[columna],
                errors="coerce"
            )

    return datos


def asegurar_columnas_compatibilidad(datos):
    """
    Permite abrir viajes antiguos que todavía no tienen
    las nuevas columnas del simulador.
    """

    if "PresionAceite" not in datos.columns:
        datos["PresionAceite"] = pd.NA

    if "PresionNeumaticos" not in datos.columns:
        datos["PresionNeumaticos"] = pd.NA

    if "Desaceleracion" not in datos.columns:
        datos["Desaceleracion"] = pd.NA

    return datos


def numero_viaje_desde_nombre(nombre):
    try:
        return int(
            nombre.replace("viaje_", "").replace(".csv", "")
        )
    except ValueError:
        return 0


def detectar_episodios(datos, condicion):
    """
    Detecta periodos consecutivos en los que una condición
    permanece activa.
    """

    episodios = []

    inicio = None
    ultimo = None

    for _, fila in datos.iterrows():

        segundo = int(fila["Segundo"])

        try:
            activo = bool(condicion(fila))
        except (TypeError, ValueError, KeyError):
            activo = False

        if activo:

            if inicio is None:
                inicio = segundo

            ultimo = segundo

        elif inicio is not None:

            episodios.append({
                "inicio": inicio,
                "fin": ultimo,
                "duracion": ultimo - inicio + 1
            })

            inicio = None
            ultimo = None

    if inicio is not None:

        episodios.append({
            "inicio": inicio,
            "fin": ultimo,
            "duracion": ultimo - inicio + 1
        })

    return episodios


def episodios_minimo(episodios, minimo):
    return [
        episodio
        for episodio in episodios
        if episodio["duracion"] >= minimo
    ]


def segundos_en_condicion(datos, condicion):

    total = 0

    for _, fila in datos.iterrows():

        try:
            if condicion(fila):
                total += 1
        except (TypeError, ValueError, KeyError):
            pass

    return total


def mostrar_episodios(
    episodios,
    titulo,
    mensaje,
    tipo="warning"
):

    if not episodios:
        return

    segundos_totales = sum(
        episodio["duracion"]
        for episodio in episodios
    )

    texto = (
        f"{titulo}: "
        f"{segundos_totales} segundos detectados"
    )

    if tipo == "error":
        st.error(texto)

    elif tipo == "success":
        st.success(texto)

    elif tipo == "info":
        st.info(texto)

    else:
        st.warning(texto)

    st.write(mensaje)

    for numero, episodio in enumerate(
        episodios,
        start=1
    ):

        st.write(
            f"**Episodio {numero}:** "
            f"segundo {episodio['inicio']} → "
            f"segundo {episodio['fin']} "
            f"⏱️ {episodio['duracion']} segundos"
        )


def evaluar_estado(
    valor,
    advertencia,
    critico,
    invertido=False
):

    if pd.isna(valor):
        return "SIN DATOS", "⚪"

    if invertido:

        if valor < critico:
            return "CRÍTICO", "🔴"

        if valor < advertencia:
            return "ADVERTENCIA", "🟡"

        return "NORMAL", "🟢"

    if valor > critico:
        return "CRÍTICO", "🔴"

    if valor > advertencia:
        return "ADVERTENCIA", "🟡"

    return "NORMAL", "🟢"


# =========================================================
# DIAGNÓSTICO DE SISTEMAS
# =========================================================

def diagnosticar_sistemas(datos):

    diagnosticos = []

    temperatura_maxima = datos["Temperatura"].max()
    voltaje_minimo = datos["Voltaje"].min()
    rpm_maximas = datos["RPM"].max()

    aceite = datos["PresionAceite"].dropna()
    neumaticos = datos["PresionNeumaticos"].dropna()
    desaceleracion = datos["Desaceleracion"].dropna()

    # -----------------------------------------------------
    # TEMPERATURA
    # -----------------------------------------------------

    if temperatura_maxima > TEMP_CRITICA:

        diagnosticos.append({
            "titulo": "🌡️ SOBRECALENTAMIENTO",
            "detalle": (
                f"Temperatura máxima: "
                f"{temperatura_maxima:.1f} °C"
            ),
            "causas": [
                "Nivel bajo de refrigerante",
                "Ventilador defectuoso",
                "Termostato defectuoso",
                "Radiador obstruido",
                "Bomba de agua con problemas"
            ],
            "prioridad": "ALTA"
        })

    elif temperatura_maxima > TEMP_ADVERTENCIA:

        diagnosticos.append({
            "titulo": "🌡️ TEMPERATURA ELEVADA",
            "detalle": (
                f"Temperatura máxima: "
                f"{temperatura_maxima:.1f} °C"
            ),
            "causas": [
                "Carga elevada",
                "Refrigeración insuficiente",
                "Posible inicio de problema de refrigeración"
            ],
            "prioridad": "MEDIA"
        })

    # -----------------------------------------------------
    # VOLTAJE
    # -----------------------------------------------------

    if voltaje_minimo < VOLTAJE_CRITICO:

        diagnosticos.append({
            "titulo": "🔋 TENSIÓN ELÉCTRICA CRÍTICA",
            "detalle": (
                f"Voltaje mínimo: "
                f"{voltaje_minimo:.2f} V"
            ),
            "causas": [
                "Alternador defectuoso",
                "Batería deteriorada",
                "Problema en el sistema de carga",
                "Conexiones eléctricas defectuosas"
            ],
            "prioridad": "ALTA"
        })

    elif voltaje_minimo < VOLTAJE_ADVERTENCIA:

        diagnosticos.append({
            "titulo": "🔋 TENSIÓN ELÉCTRICA BAJA",
            "detalle": (
                f"Voltaje mínimo: "
                f"{voltaje_minimo:.2f} V"
            ),
            "causas": [
                "Batería con poca carga",
                "Alternador trabajando por debajo de lo esperado"
            ],
            "prioridad": "MEDIA"
        })

    # -----------------------------------------------------
    # RPM
    # -----------------------------------------------------

    if rpm_maximas > RPM_CRITICAS:

        diagnosticos.append({
            "titulo": "🔧 RPM EXCESIVAS",
            "detalle": (
                f"RPM máximas: "
                f"{rpm_maximas:.0f}"
            ),
            "causas": [
                "Régimen de giro demasiado elevado",
                "Marcha inadecuada",
                "Deslizamiento de transmisión",
                "Problema de control del motor"
            ],
            "prioridad": "ALTA"
        })

    elif rpm_maximas > RPM_ADVERTENCIA:

        diagnosticos.append({
            "titulo": "🔧 RPM ELEVADAS",
            "detalle": (
                f"RPM máximas: "
                f"{rpm_maximas:.0f}"
            ),
            "causas": [
                "Aceleración intensa",
                "Marcha demasiado corta",
                "Conducción a régimen elevado"
            ],
            "prioridad": "MEDIA"
        })

    # -----------------------------------------------------
    # ACEITE
    # -----------------------------------------------------

    if not aceite.empty:

        aceite_minimo = aceite.min()

        if aceite_minimo < ACEITE_CRITICO:

            diagnosticos.append({
                "titulo": "🛢️ PRESIÓN DE ACEITE CRÍTICA",
                "detalle": (
                    f"Presión mínima: "
                    f"{aceite_minimo:.2f} bar"
                ),
                "causas": [
                    "Nivel de aceite insuficiente",
                    "Bomba de aceite defectuosa",
                    "Fuga o pérdida de presión",
                    "Desgaste interno del motor"
                ],
                "prioridad": "ALTA"
            })

        elif aceite_minimo < ACEITE_ADVERTENCIA:

            diagnosticos.append({
                "titulo": "🛢️ PRESIÓN DE ACEITE BAJA",
                "detalle": (
                    f"Presión mínima: "
                    f"{aceite_minimo:.2f} bar"
                ),
                "causas": [
                    "Nivel de aceite bajo",
                    "Aceite degradado",
                    "Posible pérdida de presión"
                ],
                "prioridad": "MEDIA"
            })

    # -----------------------------------------------------
    # NEUMÁTICOS
    # -----------------------------------------------------

    if not neumaticos.empty:

        neumatico_minimo = neumaticos.min()

        if neumatico_minimo < NEUMATICO_CRITICO:

            diagnosticos.append({
                "titulo": "🛞 PRESIÓN DE NEUMÁTICOS CRÍTICA",
                "detalle": (
                    f"Presión mínima: "
                    f"{neumatico_minimo:.2f} bar"
                ),
                "causas": [
                    "Pinchazo o fuga",
                    "Pérdida importante de presión",
                    "Neumático deteriorado"
                ],
                "prioridad": "ALTA"
            })

        elif neumatico_minimo < NEUMATICO_ADVERTENCIA:

            diagnosticos.append({
                "titulo": "🛞 PRESIÓN DE NEUMÁTICOS BAJA",
                "detalle": (
                    f"Presión mínima: "
                    f"{neumatico_minimo:.2f} bar"
                ),
                "causas": [
                    "Presión insuficiente",
                    "Posible fuga lenta",
                    "Necesidad de revisar y ajustar presión"
                ],
                "prioridad": "MEDIA"
            })

    # -----------------------------------------------------
    # FRENADO
    # -----------------------------------------------------

    if not desaceleracion.empty:

        episodios_frenado = episodios_minimo(
            detectar_episodios(
                datos,
                lambda fila:
                    pd.notna(fila["Desaceleracion"])
                    and fila["Desaceleracion"]
                    >= DESACELERACION_FUERTE
            ),
            MIN_SEGUNDOS_FRENADO
        )

        episodios_frenado_criticos = detectar_episodios(
            datos,
            lambda fila:
                pd.notna(fila["Desaceleracion"])
                and fila["Desaceleracion"]
                >= DESACELERACION_CRITICA
        )

        if episodios_frenado:

            duracion_total = sum(
                episodio["duracion"]
                for episodio in episodios_frenado
            )

            if (
                len(episodios_frenado_criticos)
                >= MIN_EVENTOS_FRENADO
                or any(
                    episodio["duracion"] >= 2
                    for episodio
                    in episodios_frenado_criticos
                )
            ):

                diagnosticos.append({
                    "titulo": "🛑 POSIBLE PROBLEMA DE FRENADO",
                    "detalle": (
                        f"Se han detectado "
                        f"{len(episodios_frenado)} "
                        f"episodios de frenado fuerte, "
                        f"con {duracion_total} "
                        f"segundos acumulados. "
                        f"Pico máximo: "
                        f"{desaceleracion.max():.2f} "
                        f"km/h/s"
                    ),
                    "causas": [
                        "Frenadas anómalas o repetidas",
                        "Posible comportamiento irregular del sistema de frenado",
                        "Revisar discos, pastillas y sistema hidráulico"
                    ],
                    "prioridad": "ALTA"
                })

            else:

                diagnosticos.append({
                    "titulo": "🛑 FRENADA MUY FUERTE A VIGILAR",
                    "detalle": (
                        "Se ha detectado una frenada intensa. "
                        f"Pico máximo: "
                        f"{desaceleracion.max():.2f} "
                        "km/h/s. "
                        "Un episodio aislado no se considera "
                        "por sí solo una avería."
                    ),
                    "causas": [
                        "Frenada de emergencia o conducción exigente",
                        "Comprobar si el comportamiento se repite",
                        "Si se repite, revisar el sistema de frenado"
                    ],
                    "prioridad": "MEDIA"
                })

        elif desaceleracion.max() >= DESACELERACION_CRITICA:

            diagnosticos.append({
                "titulo": "🛑 FRENADA MUY FUERTE A VIGILAR",
                "detalle": (
                    f"Pico aislado de "
                    f"{desaceleracion.max():.2f} km/h/s."
                ),
                "causas": [
                    "Posible frenada de emergencia",
                    "No implica por sí sola una avería",
                    "Vigilar si vuelve a aparecer"
                ],
                "prioridad": "MEDIA"
            })

    return diagnosticos


# =========================================================
# COMPROBAR CARPETA
# =========================================================

if not os.path.exists(CARPETA_VIAJES):

    st.error(
        "❌ No existe la carpeta 'viajes'."
    )

    st.stop()


archivos_viajes = sorted(
    [
        archivo
        for archivo in os.listdir(CARPETA_VIAJES)
        if archivo.endswith(".csv")
        and archivo.startswith("viaje_")
    ],
    key=numero_viaje_desde_nombre
)


if not archivos_viajes:

    st.error(
        "❌ No hay viajes registrados."
    )

    st.stop()


# =========================================================
# SELECCIÓN DEL VIAJE
# =========================================================

viaje_seleccionado = st.selectbox(
    "🚗 Selecciona el viaje que quieres analizar:",
    archivos_viajes
)


ruta_viaje = os.path.join(
    CARPETA_VIAJES,
    viaje_seleccionado
)


datos = asegurar_columnas_compatibilidad(
    cargar_csv(ruta_viaje)
)


datos = datos.sort_values(
    "Segundo"
).reset_index(drop=True)


ultimo = datos.iloc[-1]


# =========================================================
# DATOS ACTUALES
# =========================================================

st.subheader("📊 Datos actuales")


columnas_actuales = st.columns(7)


with columnas_actuales[0]:

    st.metric(
        "🔧 RPM",
        int(ultimo["RPM"])
    )


with columnas_actuales[1]:

    st.metric(
        "🚗 Velocidad",
        f'{int(ultimo["Velocidad"])} km/h'
    )


with columnas_actuales[2]:

    st.metric(
        "🌡️ Temperatura",
        f'{ultimo["Temperatura"]:.1f} °C'
    )


with columnas_actuales[3]:

    st.metric(
        "🔋 Voltaje",
        f'{ultimo["Voltaje"]:.2f} V'
    )


with columnas_actuales[4]:

    valor = ultimo["PresionAceite"]

    st.metric(
        "🛢️ Aceite",
        "Sin datos"
        if pd.isna(valor)
        else f"{valor:.2f} bar"
    )


with columnas_actuales[5]:

    valor = ultimo["PresionNeumaticos"]

    st.metric(
        "🛞 Neumáticos",
        "Sin datos"
        if pd.isna(valor)
        else f"{valor:.2f} bar"
    )


with columnas_actuales[6]:

    valor = ultimo["Desaceleracion"]

    st.metric(
        "🛑 Desaceleración",
        "Sin datos"
        if pd.isna(valor)
        else f"{valor:.2f}"
    )


# =========================================================
# ESTADO DE LOS SISTEMAS
# =========================================================

st.subheader("🚦 Estado de los sistemas")


temp_estado, temp_icono = evaluar_estado(
    datos["Temperatura"].max(),
    TEMP_ADVERTENCIA,
    TEMP_CRITICA
)


volt_estado, volt_icono = evaluar_estado(
    datos["Voltaje"].min(),
    VOLTAJE_ADVERTENCIA,
    VOLTAJE_CRITICO,
    invertido=True
)


rpm_estado, rpm_icono = evaluar_estado(
    datos["RPM"].max(),
    RPM_ADVERTENCIA,
    RPM_CRITICAS
)


col1, col2, col3, col4, col5 = st.columns(5)


with col1:

    st.write(
        f"{temp_icono} "
        f"**Temperatura:** {temp_estado}"
    )


with col2:

    st.write(
        f"{volt_icono} "
        f"**Voltaje:** {volt_estado}"
    )


with col3:

    st.write(
        f"{rpm_icono} "
        f"**RPM:** {rpm_estado}"
    )


with col4:

    aceite = datos["PresionAceite"].dropna()

    if aceite.empty:

        st.write(
            "⚪ **Aceite:** SIN DATOS"
        )

    else:

        estado, icono = evaluar_estado(
            aceite.min(),
            ACEITE_ADVERTENCIA,
            ACEITE_CRITICO,
            invertido=True
        )

        st.write(
            f"{icono} **Aceite:** {estado}"
        )


with col5:

    neumaticos = datos["PresionNeumaticos"].dropna()

    if neumaticos.empty:

        st.write(
            "⚪ **Neumáticos:** SIN DATOS"
        )

    else:

        estado, icono = evaluar_estado(
            neumaticos.min(),
            NEUMATICO_ADVERTENCIA,
            NEUMATICO_CRITICO,
            invertido=True
        )

        st.write(
            f"{icono} **Neumáticos:** {estado}"
        )


# =========================================================
# GRÁFICAS
# =========================================================

st.subheader(
    "📈 Evolución durante el viaje"
)


graficos = [
    ("Temperatura", "🌡️ Temperatura"),
    ("RPM", "🔧 RPM"),
    ("Voltaje", "🔋 Voltaje"),
    ("Velocidad", "🚗 Velocidad")
]


for columna, titulo in graficos:

    st.write(
        f"### {titulo}"
    )

    st.line_chart(
        datos.set_index("Segundo")[columna]
    )


if datos["PresionAceite"].notna().any():

    st.write(
        "### 🛢️ Presión de aceite"
    )

    st.line_chart(
        datos.set_index("Segundo")[
            "PresionAceite"
        ]
    )


if datos["PresionNeumaticos"].notna().any():

    st.write(
        "### 🛞 Presión de neumáticos"
    )

    st.line_chart(
        datos.set_index("Segundo")[
            "PresionNeumaticos"
        ]
    )


if datos["Desaceleracion"].notna().any():

    st.write(
        "### 🛑 Desaceleración"
    )

    st.line_chart(
        datos.set_index("Segundo")[
            "Desaceleracion"
        ]
    )


# =========================================================
# VALORES EXTREMOS
# =========================================================

temperatura_maxima = datos["Temperatura"].max()
rpm_maximas = datos["RPM"].max()
voltaje_minimo = datos["Voltaje"].min()
velocidad_maxima = datos["Velocidad"].max()


aceite = datos["PresionAceite"].dropna()
neumaticos = datos["PresionNeumaticos"].dropna()
desaceleracion = datos["Desaceleracion"].dropna()


aceite_minimo = (
    aceite.min()
    if not aceite.empty
    else None
)


neumaticos_minimo = (
    neumaticos.min()
    if not neumaticos.empty
    else None
)


desaceleracion_maxima = (
    desaceleracion.max()
    if not desaceleracion.empty
    else None
)


duracion = int(
    datos["Segundo"].max()
) + 1


# =========================================================
# ANÁLISIS DEL VIAJE
# =========================================================

st.subheader(
    "🔎 Análisis del viaje"
)


temperatura_altas = segundos_en_condicion(
    datos,
    lambda fila:
        fila["Temperatura"]
        > TEMP_ADVERTENCIA
)


rpm_excesivas = segundos_en_condicion(
    datos,
    lambda fila:
        fila["RPM"]
        > RPM_ADVERTENCIA
)


voltaje_bajo = segundos_en_condicion(
    datos,
    lambda fila:
        fila["Voltaje"]
        < VOLTAJE_ADVERTENCIA
)


aceite_bajo = segundos_en_condicion(
    datos,
    lambda fila:
        pd.notna(fila["PresionAceite"])
        and fila["PresionAceite"]
        < ACEITE_ADVERTENCIA
)


neumaticos_bajos = segundos_en_condicion(
    datos,
    lambda fila:
        pd.notna(fila["PresionNeumaticos"])
        and fila["PresionNeumaticos"]
        < NEUMATICO_ADVERTENCIA
)


# =========================================================
# PATRONES DE AVERÍA
# =========================================================

st.subheader(
    "🧠 Patrones detectados"
)


# ---------------------------------------------------------
# Temperatura + RPM bajas
# ---------------------------------------------------------

episodios_temp_rpm_bajas = detectar_episodios(
    datos,
    lambda fila:
        fila["Temperatura"] > TEMP_CRITICA
        and fila["RPM"] < 2500
)


# ---------------------------------------------------------
# Temperatura + RPM altas
# ---------------------------------------------------------

episodios_temp_rpm_altas = detectar_episodios(
    datos,
    lambda fila:
        fila["Temperatura"] > TEMP_CRITICA
        and fila["RPM"] > 3500
)


# ---------------------------------------------------------
# Temperatura + voltaje bajo
# ---------------------------------------------------------

episodios_temp_voltaje = detectar_episodios(
    datos,
    lambda fila:
        fila["Temperatura"] > TEMP_CRITICA
        and fila["Voltaje"] < VOLTAJE_CRITICO
)


# ---------------------------------------------------------
# TRANSMISIÓN
# ---------------------------------------------------------

episodios_transmision = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            fila["RPM"] > 4000
            and fila["Velocidad"] < 30
    ),
    3
)


# ---------------------------------------------------------
# RPM bajas + velocidad alta
# ---------------------------------------------------------

episodios_rpm_bajas = detectar_episodios(
    datos,
    lambda fila:
        fila["RPM"] < 1500
        and fila["Velocidad"] > 80
)


# ---------------------------------------------------------
# Presión de aceite baja
# ---------------------------------------------------------

episodios_aceite = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            pd.notna(fila["PresionAceite"])
            and fila["PresionAceite"]
            < ACEITE_ADVERTENCIA
    ),
    3
)


# ---------------------------------------------------------
# Presión de aceite crítica
# ---------------------------------------------------------

episodios_aceite_critico = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            pd.notna(fila["PresionAceite"])
            and fila["PresionAceite"]
            < ACEITE_CRITICO
    ),
    2
)


# ---------------------------------------------------------
# Neumáticos bajos
# ---------------------------------------------------------

episodios_neumaticos = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            pd.notna(fila["PresionNeumaticos"])
            and fila["PresionNeumaticos"]
            < NEUMATICO_ADVERTENCIA
    ),
    3
)


# ---------------------------------------------------------
# Neumáticos críticos
# ---------------------------------------------------------

episodios_neumaticos_criticos = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            pd.notna(fila["PresionNeumaticos"])
            and fila["PresionNeumaticos"]
            < NEUMATICO_CRITICO
    ),
    2
)


# ---------------------------------------------------------
# FRENADO
# ---------------------------------------------------------

episodios_frenado = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            pd.notna(fila["Desaceleracion"])
            and fila["Desaceleracion"]
            >= DESACELERACION_FUERTE
    ),
    MIN_SEGUNDOS_FRENADO
)


episodios_frenado_critico = detectar_episodios(
    datos,
    lambda fila:
        pd.notna(fila["Desaceleracion"])
        and fila["Desaceleracion"]
        >= DESACELERACION_CRITICA
)


# ---------------------------------------------------------
# FALLÓ ELÉCTRICO INTERMITENTE
# ---------------------------------------------------------

episodios_electrico = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            fila["Voltaje"]
            < VOLTAJE_CRITICO
    ),
    2
)


# ---------------------------------------------------------
# ADMISIÓN / SENSOR
#
# CORRECCIÓN:
# Antes exigíamos:
# RPM > 4000
# Y velocidad > 70 km/h
#
# Eso hacía que el escenario 9 no se detectara
# correctamente aunque tuviera RPM elevadas.
#
# Ahora buscamos RPM > 4000 sostenidas durante
# al menos 3 segundos.
# ---------------------------------------------------------

episodios_admision = episodios_minimo(
    detectar_episodios(
        datos,
        lambda fila:
            fila["RPM"] > 4000
    ),
    3
)


# =========================================================
# MOSTRAR PATRONES
# =========================================================

mostrar_episodios(
    episodios_temp_rpm_bajas,
    "🌡️🔧 Temperatura alta + RPM bajas",
    "Posible problema de refrigeración. "
    "La temperatura aumenta sin un régimen elevado.",
    "warning"
)


mostrar_episodios(
    episodios_temp_rpm_altas,
    "🌡️🔧 Temperatura alta + RPM altas",
    "El motor trabaja a un régimen elevado "
    "mientras presenta una temperatura excesiva.",
    "warning"
)


mostrar_episodios(
    episodios_temp_voltaje,
    "🚨🌡️🔋 Temperatura alta + voltaje bajo",
    "Se han detectado dos parámetros críticos "
    "simultáneamente.",
    "error"
)


mostrar_episodios(
    episodios_transmision,
    "⚙️🚗 Posible problema de transmisión",
    "RPM muy elevadas con velocidad baja durante "
    "varios segundos. Puede indicar deslizamiento "
    "o un problema de transmisión.",
    "warning"
)


mostrar_episodios(
    episodios_rpm_bajas,
    "🔧🚗 RPM bajas + velocidad alta",
    "Situación que merece revisión si se repite.",
    "info"
)


mostrar_episodios(
    episodios_aceite_critico,
    "🚨🛢️ Presión de aceite crítica",
    "La presión ha permanecido en una zona "
    "potencialmente peligrosa.",
    "error"
)


if not episodios_aceite_critico:

    mostrar_episodios(
        episodios_aceite,
        "🛢️ Presión de aceite baja",
        "La presión de aceite ha permanecido baja "
        "durante varios segundos.",
        "warning"
    )


mostrar_episodios(
    episodios_neumaticos_criticos,
    "🚨🛞 Presión de neumáticos crítica",
    "Se ha detectado una presión muy baja "
    "durante varios segundos.",
    "error"
)


if not episodios_neumaticos_criticos:

    mostrar_episodios(
        episodios_neumaticos,
        "🛞 Presión de neumáticos baja",
        "La presión ha permanecido por debajo "
        "del nivel recomendado.",
        "warning"
    )


# ---------------------------------------------------------
# FRENADO
# ---------------------------------------------------------

if len(episodios_frenado_critico) >= MIN_EVENTOS_FRENADO:

    mostrar_episodios(
        episodios_frenado_critico,
        "🚨🛑 Posible problema de frenado",
        "Se han producido varias desaceleraciones "
        "muy fuertes durante el viaje. "
        "Revisar el sistema de frenado.",
        "error"
    )

elif episodios_frenado_critico:

    mostrar_episodios(
        episodios_frenado_critico,
        "🟡🛑 Frenada muy fuerte detectada",
        "Se ha detectado un pico de frenada muy fuerte. "
        "Un episodio aislado no confirma una avería.",
        "warning"
    )

elif episodios_frenado:

    mostrar_episodios(
        episodios_frenado,
        "🛑 Frenadas fuertes detectadas",
        "Se han detectado frenadas intensas sostenidas. "
        "Conviene vigilar si el patrón se repite.",
        "warning"
    )


# ---------------------------------------------------------
# ELÉCTRICO
# ---------------------------------------------------------

mostrar_episodios(
    episodios_electrico,
    "⚡🔋 Fallo eléctrico intermitente",
    "Se han detectado episodios repetidos "
    "de voltaje por debajo de 12 V.",
    "warning"
)


# ---------------------------------------------------------
# ADMISIÓN / SENSOR
# ---------------------------------------------------------

mostrar_episodios(
    episodios_admision,
    "🌬️🔧 Posible problema de admisión / sensor",
    "Se han detectado RPM elevadas de forma sostenida. "
    "Puede indicar una lectura irregular de admisión, "
    "sensor o gestión del motor.",
    "warning"
)


# =========================================================
# RESULTADO DE PATRONES
# =========================================================

todos_los_episodios = (
    episodios_temp_rpm_bajas
    + episodios_temp_rpm_altas
    + episodios_temp_voltaje
    + episodios_transmision
    + episodios_rpm_bajas
    + episodios_aceite
    + episodios_aceite_critico
    + episodios_neumaticos
    + episodios_neumaticos_criticos
    + episodios_frenado
    + episodios_frenado_critico
    + episodios_electrico
    + episodios_admision
)


if not todos_los_episodios:

    st.success(
        "🟢 No se han detectado patrones anómalos "
        "sostenidos durante el viaje."
    )

else:

    st.info(
        f"🔎 Se han detectado "
        f"{len(todos_los_episodios)} episodios "
        f"que cumplen los criterios de análisis."
    )


# =========================================================
# DIAGNÓSTICO INTELIGENTE
# =========================================================

st.subheader(
    "🧠 Diagnóstico inteligente"
)


diagnosticos = diagnosticar_sistemas(
    datos
)


if not diagnosticos:

    st.success(
        "🟢 No se han detectado problemas relevantes "
        "en los parámetros analizados."
    )

else:

    for diagnostico in diagnosticos:

        if diagnostico["prioridad"] == "ALTA":

            st.error(
                f"🔴 {diagnostico['titulo']} — "
                f"PRIORIDAD ALTA"
            )

        else:

            st.warning(
                f"🟡 {diagnostico['titulo']} — "
                f"PRIORIDAD MEDIA"
            )

        st.write(
            diagnostico["detalle"]
        )

        st.write(
            "**Posibles causas:**"
        )

        for causa in diagnostico["causas"]:

            st.write(
                f"• {causa}"
            )


# =========================================================
# ESTADO GENERAL
# =========================================================

hay_critico = any(
    diagnostico["prioridad"] == "ALTA"
    for diagnostico in diagnosticos
)


cantidad_anomalias = (
    temperatura_altas
    + rpm_excesivas
    + voltaje_bajo
    + aceite_bajo
    + neumaticos_bajos
    + len(episodios_transmision)
    + len(episodios_frenado)
    + len(episodios_electrico)
    + len(episodios_admision)
)


st.subheader(
    "🚦 Estado general del viaje"
)


if hay_critico:

    st.error(
        f"🔴 ESTADO: CRÍTICO — "
        f"{cantidad_anomalias} eventos/anomalías"
    )

elif cantidad_anomalias > 0:

    st.warning(
        f"🟡 ESTADO: ATENCIÓN — "
        f"{cantidad_anomalias} eventos/anomalías"
    )

else:

    st.success(
        "🟢 ESTADO: NORMAL"
    )


# =========================================================
# INFORME DEL VIAJE
# =========================================================

st.subheader(
    "📋 Informe del viaje"
)


st.write(
    f"🚗 **Viaje analizado:** "
    f"{viaje_seleccionado}"
)


st.write(
    f"⏱️ **Duración:** "
    f"{duracion} segundos"
)


distancia_aproximada = (
    datos["Velocidad"].mean()
    * duracion
    / 3600
)


st.write(
    f"📏 **Distancia aproximada:** "
    f"{distancia_aproximada:.1f} km"
)


col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "🌡️ Temperatura máxima",
        f"{temperatura_maxima:.1f} °C"
    )


with col2:

    st.metric(
        "🔋 Voltaje mínimo",
        f"{voltaje_minimo:.2f} V"
    )


with col3:

    st.metric(
        "🔧 RPM máximas",
        f"{rpm_maximas:.0f}"
    )


with col4:

    st.metric(
        "🚗 Velocidad máxima",
        f"{velocidad_maxima:.0f} km/h"
    )


col1, col2, col3 = st.columns(3)


with col1:

    st.metric(
        "🛢️ Presión aceite mínima",
        "Sin datos"
        if aceite_minimo is None
        else f"{aceite_minimo:.2f} bar"
    )


with col2:

    st.metric(
        "🛞 Presión neumáticos mínima",
        "Sin datos"
        if neumaticos_minimo is None
        else f"{neumaticos_minimo:.2f} bar"
    )


with col3:

    st.metric(
        "🛑 Desaceleración máxima",
        "Sin datos"
        if desaceleracion_maxima is None
        else f"{desaceleracion_maxima:.2f} km/h/s"
    )


# =========================================================
# TIEMPO EN ALERTA
# =========================================================

st.subheader(
    "⚠️ Tiempo en zona de alerta"
)


st.write(
    f"🌡️ Temperatura elevada: "
    f"**{temperatura_altas} segundos**"
)


st.write(
    f"🔋 Voltaje bajo: "
    f"**{voltaje_bajo} segundos**"
)


st.write(
    f"🔧 RPM elevadas: "
    f"**{rpm_excesivas} segundos**"
)


if aceite_minimo is not None:

    st.write(
        f"🛢️ Presión de aceite baja: "
        f"**{aceite_bajo} segundos**"
    )


if neumaticos_minimo is not None:

    st.write(
        f"🛞 Presión de neumáticos baja: "
        f"**{neumaticos_bajos} segundos**"
    )


# =========================================================
# RESUMEN AUTOMÁTICO
# =========================================================

st.subheader(
    "🧠 Resumen automático"
)


problemas_informe = []


if temperatura_maxima > TEMP_CRITICA:

    problemas_informe.append(
        "🌡️ Sobrecalentamiento"
    )

elif temperatura_maxima > TEMP_ADVERTENCIA:

    problemas_informe.append(
        "🟡 Temperatura elevada"
    )


if voltaje_minimo < VOLTAJE_CRITICO:

    problemas_informe.append(
        "🔋 Tensión eléctrica crítica"
    )

elif voltaje_minimo < VOLTAJE_ADVERTENCIA:

    problemas_informe.append(
        "🟡 Tensión eléctrica baja"
    )


if rpm_maximas > RPM_CRITICAS:

    problemas_informe.append(
        "🔧 RPM excesivas"
    )

elif rpm_maximas > RPM_ADVERTENCIA:

    problemas_informe.append(
        "🟡 RPM elevadas"
    )


if aceite_minimo is not None:

    if aceite_minimo < ACEITE_CRITICO:

        problemas_informe.append(
            "🛢️ Presión de aceite crítica"
        )

    elif aceite_minimo < ACEITE_ADVERTENCIA:

        problemas_informe.append(
            "🟡 Presión de aceite baja"
        )


if neumaticos_minimo is not None:

    if neumaticos_minimo < NEUMATICO_CRITICO:

        problemas_informe.append(
            "🛞 Presión de neumáticos crítica"
        )

    elif neumaticos_minimo < NEUMATICO_ADVERTENCIA:

        problemas_informe.append(
            "🟡 Presión de neumáticos baja"
        )


if episodios_frenado_critico:

    problemas_informe.append(
        "🛑 Posible problema de frenado"
    )

elif episodios_frenado:

    problemas_informe.append(
        "🟡 Frenadas fuertes detectadas"
    )


if episodios_transmision:

    problemas_informe.append(
        "⚙️ Posible problema de transmisión"
    )


if episodios_electrico:

    problemas_informe.append(
        "⚡ Posible fallo eléctrico intermitente"
    )


if episodios_admision:

    problemas_informe.append(
        "🌬️ Posible problema de admisión/sensor"
    )


if not problemas_informe:

    st.success(
        "🟢 El viaje no presenta anomalías importantes."
    )

else:

    for problema in problemas_informe:

        st.warning(
            problema
        )


# =========================================================
# COMPARACIÓN CON OTRO VIAJE
# =========================================================

st.subheader(
    "📊 Comparación con otro viaje"
)


if len(archivos_viajes) < 2:

    st.info(
        "ℹ️ Necesitas al menos 2 viajes para compararlos."
    )

else:

    viajes_comparables = [
        viaje
        for viaje in archivos_viajes
        if viaje != viaje_seleccionado
    ]


    viaje_comparado = st.selectbox(
        "Selecciona el viaje con el que quieres comparar:",
        viajes_comparables
    )


    ruta_comparado = os.path.join(
        CARPETA_VIAJES,
        viaje_comparado
    )


    datos_comparado = asegurar_columnas_compatibilidad(
        cargar_csv(ruta_comparado)
    )


    temp_comparado = (
        datos_comparado["Temperatura"].max()
    )

    volt_comparado = (
        datos_comparado["Voltaje"].min()
    )

    rpm_comparado = (
        datos_comparado["RPM"].max()
    )


    diferencia_temp = (
        temperatura_maxima
        - temp_comparado
    )


    diferencia_volt = (
        voltaje_minimo
        - volt_comparado
    )


    diferencia_rpm = (
        rpm_maximas
        - rpm_comparado
    )


    st.write(
        f"**{viaje_seleccionado}** vs "
        f"**{viaje_comparado}**"
    )


    col1, col2, col3 = st.columns(3)


    with col1:

        st.metric(
            "🌡️ Temperatura máxima",
            f"{temperatura_maxima:.1f} °C",
            f"{diferencia_temp:+.1f} °C"
        )


    with col2:

        st.metric(
            "🔋 Voltaje mínimo",
            f"{voltaje_minimo:.2f} V",
            f"{diferencia_volt:+.2f} V"
        )


    with col3:

        st.metric(
            "🔧 RPM máximas",
            f"{rpm_maximas:.0f}",
            f"{diferencia_rpm:+.0f}"
        )


    st.write(
        "### 🧠 Evolución"
    )


    empeoramientos = []
    mejoras = []


    if diferencia_temp > 5:

        empeoramientos.append(
            f"🌡️ La temperatura máxima ha aumentado "
            f"{diferencia_temp:.1f} °C."
        )

    elif diferencia_temp < -5:

        mejoras.append(
            f"🌡️ La temperatura máxima ha disminuido "
            f"{abs(diferencia_temp):.1f} °C."
        )


    if diferencia_volt < -0.3:

        empeoramientos.append(
            f"🔋 El voltaje mínimo ha disminuido "
            f"{abs(diferencia_volt):.2f} V."
        )

    elif diferencia_volt > 0.3:

        mejoras.append(
            f"🔋 El voltaje mínimo ha aumentado "
            f"{diferencia_volt:.2f} V."
        )


    if diferencia_rpm > 500:

        empeoramientos.append(
            f"🔧 Las RPM máximas han aumentado "
            f"{diferencia_rpm:.0f} RPM."
        )

    elif diferencia_rpm < -500:

        mejoras.append(
            f"🔧 Las RPM máximas han disminuido "
            f"{abs(diferencia_rpm):.0f} RPM."
        )


    if empeoramientos:

        st.error(
            "🔴 Posibles signos de empeoramiento:"
        )

        for problema in empeoramientos:

            st.write(
                f"• {problema}"
            )


    if mejoras:

        st.success(
            "🟢 Se han detectado mejoras:"
        )

        for mejora in mejoras:

            st.write(
                f"• {mejora}"
            )


    if not empeoramientos and not mejoras:

        st.info(
            "🟢 No se observan cambios importantes "
            "entre los dos viajes."
        )


# =========================================================
# EVOLUCIÓN DE TODOS LOS VIAJES
# =========================================================

st.subheader(
    "📈 Evolución de los viajes"
)


numeros_viajes = []
temperaturas_maximas = []
voltajes_minimos = []
rpms_maximas = []
aceites_minimos = []
neumaticos_minimos = []
desaceleraciones_maximas = []


for archivo in archivos_viajes:

    ruta = os.path.join(
        CARPETA_VIAJES,
        archivo
    )


    viaje = asegurar_columnas_compatibilidad(
        cargar_csv(ruta)
    )


    numeros_viajes.append(
        numero_viaje_desde_nombre(archivo)
    )


    temperaturas_maximas.append(
        viaje["Temperatura"].max()
    )


    voltajes_minimos.append(
        viaje["Voltaje"].min()
    )


    rpms_maximas.append(
        viaje["RPM"].max()
    )


    aceite = viaje["PresionAceite"].dropna()
    neumaticos = viaje["PresionNeumaticos"].dropna()
    desac = viaje["Desaceleracion"].dropna()


    aceites_minimos.append(
        aceite.min()
        if not aceite.empty
        else None
    )


    neumaticos_minimos.append(
        neumaticos.min()
        if not neumaticos.empty
        else None
    )


    desaceleraciones_maximas.append(
        desac.max()
        if not desac.empty
        else None
    )


evolucion = pd.DataFrame({

    "Viaje": numeros_viajes,

    "Temperatura máxima":
        temperaturas_maximas,

    "Voltaje mínimo":
        voltajes_minimos,

    "RPM máximas":
        rpms_maximas,

    "Presión aceite mínima":
        aceites_minimos,

    "Presión neumáticos mínima":
        neumaticos_minimos,

    "Desaceleración máxima":
        desaceleraciones_maximas

})


evolucion = evolucion.sort_values(
    "Viaje"
)


st.write(
    "### 📋 Historial de evolución"
)


st.dataframe(
    evolucion,
    use_container_width=True
)


st.write(
    "### 🌡️ Evolución de la temperatura"
)


st.line_chart(
    evolucion.set_index("Viaje")[
        "Temperatura máxima"
    ]
)


st.write(
    "### 🔋 Evolución del voltaje"
)


st.line_chart(
    evolucion.set_index("Viaje")[
        "Voltaje mínimo"
    ]
)


st.write(
    "### 🔧 Evolución de las RPM"
)


st.line_chart(
    evolucion.set_index("Viaje")[
        "RPM máximas"
    ]
)


if evolucion[
    "Presión aceite mínima"
].notna().any():

    st.write(
        "### 🛢️ Evolución de presión de aceite"
    )

    st.line_chart(
        evolucion.set_index("Viaje")[
            "Presión aceite mínima"
        ]
    )


if evolucion[
    "Presión neumáticos mínima"
].notna().any():

    st.write(
        "### 🛞 Evolución de presión de neumáticos"
    )

    st.line_chart(
        evolucion.set_index("Viaje")[
            "Presión neumáticos mínima"
        ]
    )


if evolucion[
    "Desaceleración máxima"
].notna().any():

    st.write(
        "### 🛑 Evolución de desaceleración"
    )

    st.line_chart(
        evolucion.set_index("Viaje")[
            "Desaceleración máxima"
        ]
    )


# =========================================================
# ANÁLISIS DE TENDENCIA
# =========================================================

st.write(
    "### 🧠 Análisis de tendencia"
)


if len(evolucion) >= 2:

    primer_viaje = evolucion.iloc[0]
    ultimo_viaje = evolucion.iloc[-1]


    diferencia_temperatura = (
        ultimo_viaje["Temperatura máxima"]
        - primer_viaje["Temperatura máxima"]
    )


    diferencia_voltaje = (
        ultimo_viaje["Voltaje mínimo"]
        - primer_viaje["Voltaje mínimo"]
    )


    diferencia_rpm = (
        ultimo_viaje["RPM máximas"]
        - primer_viaje["RPM máximas"]
    )


    if diferencia_temperatura > 5:

        st.warning(
            f"🌡️ La temperatura máxima ha aumentado "
            f"{diferencia_temperatura:.1f} °C desde "
            f"el primer viaje."
        )

    elif diferencia_temperatura < -5:

        st.success(
            f"🌡️ La temperatura máxima ha disminuido "
            f"{abs(diferencia_temperatura):.1f} °C."
        )

    else:

        st.info(
            "🌡️ La temperatura máxima se mantiene "
            "relativamente estable."
        )


    if diferencia_voltaje < -0.3:

        st.warning(
            f"🔋 El voltaje mínimo ha disminuido "
            f"{abs(diferencia_voltaje):.2f} V."
        )

    elif diferencia_voltaje > 0.3:

        st.success(
            f"🔋 El voltaje mínimo ha aumentado "
            f"{diferencia_voltaje:.2f} V."
        )

    else:

        st.info(
            "🔋 El voltaje mínimo se mantiene "
            "relativamente estable."
        )


    if diferencia_rpm > 500:

        st.warning(
            f"🔧 Las RPM máximas han aumentado "
            f"{diferencia_rpm:.0f} RPM."
        )

    elif diferencia_rpm < -500:

        st.success(
            f"🔧 Las RPM máximas han disminuido "
            f"{abs(diferencia_rpm):.0f} RPM."
        )

    else:

        st.info(
            "🔧 Las RPM máximas se mantienen "
            "relativamente estables."
        )

else:

    st.info(
        "ℹ️ Necesitas al menos dos viajes "
        "para analizar tendencias."
    )


# =========================================================
# PRUEBA AUTOMÁTICA DEL SISTEMA
# =========================================================

st.subheader(
    "🧪 Prueba del sistema"
)


st.write(
    "Comprueba automáticamente que los principales "
    "componentes del sistema funcionan."
)


if st.button(
    "🧪 Ejecutar prueba del sistema"
):

    resultados = []


    # -----------------------------------------------------
    # Lectura
    # -----------------------------------------------------

    if datos is not None and len(datos) > 0:

        resultados.append(
            ("🟢", "Lectura de datos", "OK")
        )

    else:

        resultados.append(
            ("🔴", "Lectura de datos", "SIN DATOS")
        )


    # -----------------------------------------------------
    # Columnas básicas
    # -----------------------------------------------------

    columnas_obligatorias = [
        "Segundo",
        "RPM",
        "Velocidad",
        "Temperatura",
        "Voltaje"
    ]


    faltantes = [
        columna
        for columna in columnas_obligatorias
        if columna not in datos.columns
    ]


    if not faltantes:

        resultados.append(
            ("🟢", "Columnas básicas", "OK")
        )

    else:

        resultados.append(
            (
                "🔴",
                "Columnas básicas",
                "Faltan: "
                + ", ".join(faltantes)
            )
        )


    # -----------------------------------------------------
    # Nuevas columnas
    # -----------------------------------------------------

    nuevas_columnas = [
        "PresionAceite",
        "PresionNeumaticos",
        "Desaceleracion"
    ]


    nuevas_faltantes = [
        columna
        for columna in nuevas_columnas
        if columna not in datos.columns
    ]


    if not nuevas_faltantes:

        resultados.append(
            ("🟢", "Nuevas variables", "OK")
        )

    else:

        resultados.append(
            (
                "🟡",
                "Nuevas variables",
                "Viaje antiguo: faltan "
                + ", ".join(nuevas_faltantes)
            )
        )


    # -----------------------------------------------------
    # Valores
    # -----------------------------------------------------

    comprobaciones = [
        (
            "🌡️",
            "Temperatura",
            datos["Temperatura"]
        ),
        (
            "🔋",
            "Voltaje",
            datos["Voltaje"]
        ),
        (
            "🔧",
            "RPM",
            datos["RPM"]
        ),
        (
            "🚗",
            "Velocidad",
            datos["Velocidad"]
        )
    ]


    for icono, nombre, serie in comprobaciones:

        if serie.notna().any():

            resultados.append(
                ("🟢", nombre, "OK")
            )

        else:

            resultados.append(
                ("🔴", nombre, "SIN DATOS")
            )


    # -----------------------------------------------------
    # Patrones
    # -----------------------------------------------------

    try:

        _ = detectar_episodios(
            datos,
            lambda fila:
                fila["Temperatura"]
                > TEMP_CRITICA
        )


        _ = detectar_episodios(
            datos,
            lambda fila:
                fila["RPM"]
                > RPM_CRITICAS
        )


        _ = detectar_episodios(
            datos,
            lambda fila:
                fila["RPM"]
                > 4000
        )


        resultados.append(
            (
                "🟢",
                "Detección de episodios",
                "OK"
            )
        )


    except Exception as error:

        resultados.append(
            (
                "🔴",
                "Detección de episodios",
                f"ERROR: {error}"
            )
        )


    # -----------------------------------------------------
    # Mostrar resultados
    # -----------------------------------------------------

    st.write(
        "### 📋 Resultado de las pruebas"
    )


    superadas = 0


    for icono, nombre, resultado in resultados:

        if icono == "🟢":
            superadas += 1

        st.write(
            f"{icono} "
            f"**{nombre}:** "
            f"{resultado}"
        )


    total = len(resultados)


    st.write("---")


    if superadas == total:

        st.success(
            f"✅ SISTEMA OPERATIVO — "
            f"{superadas}/{total} pruebas superadas"
        )

    elif superadas >= total - 1:

        st.warning(
            f"🟡 SISTEMA FUNCIONAL — "
            f"{superadas}/{total} pruebas superadas"
        )

    else:

        st.error(
            f"🚨 SISTEMA REQUIERE REVISIÓN — "
            f"{superadas}/{total} pruebas superadas"
        )


# =========================================================
# HISTORIAL DE VIAJES
# =========================================================

st.subheader(
    "📚 Historial de viajes"
)


historial_registros = []


for archivo in archivos_viajes:

    ruta = os.path.join(
        CARPETA_VIAJES,
        archivo
    )


    viaje = asegurar_columnas_compatibilidad(
        cargar_csv(ruta)
    )


    temp = viaje["Temperatura"].max()
    volt = viaje["Voltaje"].min()
    rpm = viaje["RPM"].max()


    aceite = viaje[
        "PresionAceite"
    ].dropna()


    neumaticos = viaje[
        "PresionNeumaticos"
    ].dropna()


    total_eventos = (

        segundos_en_condicion(
            viaje,
            lambda fila:
                fila["Temperatura"]
                > TEMP_ADVERTENCIA
        )

        +

        segundos_en_condicion(
            viaje,
            lambda fila:
                fila["Voltaje"]
                < VOLTAJE_ADVERTENCIA
        )

        +

        segundos_en_condicion(
            viaje,
            lambda fila:
                fila["RPM"]
                > RPM_ADVERTENCIA
        )

    )


    if not aceite.empty:

        total_eventos += segundos_en_condicion(
            viaje,
            lambda fila:
                pd.notna(
                    fila["PresionAceite"]
                )
                and fila["PresionAceite"]
                < ACEITE_ADVERTENCIA
        )


    if not neumaticos.empty:

        total_eventos += segundos_en_condicion(
            viaje,
            lambda fila:
                pd.notna(
                    fila["PresionNeumaticos"]
                )
                and fila["PresionNeumaticos"]
                < NEUMATICO_ADVERTENCIA
        )


    # -----------------------------------------------------
    # Determinar estado
    # -----------------------------------------------------

    estado = "NORMAL"


    if (

        temp > TEMP_CRITICA

        or volt < VOLTAJE_CRITICO

        or rpm > RPM_CRITICAS

        or (
            not aceite.empty
            and aceite.min()
            < ACEITE_CRITICO
        )

        or (
            not neumaticos.empty
            and neumaticos.min()
            < NEUMATICO_CRITICO
        )

    ):

        estado = "CRÍTICO"


    elif total_eventos > 0:

        estado = "ATENCIÓN"


    historial_registros.append({

        "Viaje":
            archivo,

        "Temperatura máxima":
            round(temp, 1),

        "Voltaje mínimo":
            round(volt, 2),

        "RPM máximas":
            int(rpm),

        "Presión aceite mínima":
            (
                round(aceite.min(), 2)
                if not aceite.empty
                else None
            ),

        "Presión neumáticos mínima":
            (
                round(neumaticos.min(), 2)
                if not neumaticos.empty
                else None
            ),

        "Anomalías":
            total_eventos,

        "Estado":
            estado
    })


historial = pd.DataFrame(
    historial_registros
)


st.dataframe(
    historial,
    use_container_width=True
)


# =========================================================
# FIN
# =========================================================

st.caption(
    "🚗 Sistema de diagnóstico y simulación del vehículo"
)
