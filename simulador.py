import pandas as pd
import random
import math
import os


# =========================================================
# CONFIGURACIÓN
# =========================================================

DURACION_MINIMA = 180
DURACION_MAXIMA = 420

CARPETA_VIAJES = "viajes"


# =========================================================
# CREAR CARPETA
# =========================================================

if not os.path.exists(CARPETA_VIAJES):
    os.makedirs(CARPETA_VIAJES)


# =========================================================
# MENÚ
# =========================================================

print()
print("======================================")
print("🚗 SIMULADOR DE VEHÍCULO")
print("======================================")
print()

print("Elige un escenario:")
print()

print("1 - 🟢 Viaje normal")
print("2 - 🌡️ Sobrecalentamiento")
print("3 - 🔋 Problema eléctrico")
print("4 - 🔧 RPM excesivas")
print("5 - 🚨 Avería múltiple")
print("6 - 🛢️ Problema de presión de aceite")
print("7 - ⚙️ Problema de transmisión")
print("8 - 🛑 Problema de frenado")
print("9 - 🌬️ Problema de admisión / sensor")
print("10 - ⚡ Fallo eléctrico intermitente")
print("11 - 🚨 Avería grave combinada")
print("12 - 🛞 Presión de neumáticos")

print()

opcion = input(
    "Introduce un número del 1 al 12: "
)


# =========================================================
# COMPROBAR OPCIÓN
# =========================================================

if opcion not in [str(i) for i in range(1, 13)]:

    print()
    print("❌ Opción no válida.")
    print("Introduce un número del 1 al 12.")
    exit()


# =========================================================
# DURACIÓN VARIABLE
# =========================================================

DURACION = random.randint(
    DURACION_MINIMA,
    DURACION_MAXIMA
)


# =========================================================
# BUSCAR SIGUIENTE VIAJE
# =========================================================

numero_viaje = 1

while os.path.exists(
    f"{CARPETA_VIAJES}/viaje_{numero_viaje:03d}.csv"
):

    numero_viaje += 1


# =========================================================
# INICIO DE AVERÍA
# =========================================================

inicio_averia = random.randint(
    int(DURACION * 0.40),
    int(DURACION * 0.65)
)

inicio_averia_secundaria = min(
    DURACION - 20,
    inicio_averia + random.randint(25, 60)
)


# =========================================================
# DATOS
# =========================================================

datos = []

velocidad_anterior = 0


# =========================================================
# GENERAR VIAJE
# =========================================================

for segundo in range(DURACION):


    # =====================================================
    # CONDUCCIÓN NORMAL
    # =====================================================

    fase = segundo % 120


    # -----------------------------------------------------
    # PARADO / ARRANQUE
    # -----------------------------------------------------

    if fase < 15:

        velocidad = random.uniform(
            0,
            5
        )

        rpm = random.uniform(
            700,
            1100
        )


    # -----------------------------------------------------
    # ACELERACIÓN
    # -----------------------------------------------------

    elif fase < 40:

        progreso = (
            (fase - 15) / 25
        )

        velocidad = (
            5
            + progreso * 60
            + random.uniform(-2, 2)
        )

        rpm = (
            1200
            + progreso * 2000
            + random.uniform(-120, 120)
        )


    # -----------------------------------------------------
    # CIRCULACIÓN
    # -----------------------------------------------------

    elif fase < 85:

        velocidad = (
            65
            + 10 * math.sin(segundo / 18)
            + random.uniform(-3, 3)
        )

        rpm = (
            2200
            + 450 * math.sin(segundo / 12)
            + random.uniform(-120, 120)
        )


    # -----------------------------------------------------
    # TRÁFICO
    # -----------------------------------------------------

    else:

        velocidad = (
            35
            + 12 * math.sin(segundo / 8)
            + random.uniform(-3, 3)
        )

        rpm = (
            1700
            + 400 * math.sin(segundo / 9)
            + random.uniform(-120, 120)
        )


    # =====================================================
    # VALORES NORMALES
    # =====================================================

    temperatura = (
        82
        + segundo * 0.025
        + random.uniform(-1, 1)
    )

    voltaje = (
        13.8
        + random.uniform(-0.15, 0.15)
    )

    presion_aceite = (
        2.8
        + (rpm / 4500) * 1.2
        + random.uniform(-0.12, 0.12)
    )

    presion_neumaticos = (
        2.4
        + random.uniform(-0.05, 0.05)
    )


    # =====================================================
    # 1 — VIAJE NORMAL
    # =====================================================

    if opcion == "1":

        pass


    # =====================================================
    # 2 — SOBRECALENTAMIENTO
    # =====================================================

    elif opcion == "2":

        if segundo >= inicio_averia:

            tiempo = segundo - inicio_averia

            temperatura += (
                tiempo * 0.10
                + (tiempo ** 1.35) * 0.025
            )

            if tiempo > 20:

                velocidad = (
                    40
                    + random.uniform(-4, 4)
                )

                rpm = (
                    2200
                    + random.uniform(-150, 200)
                )


    # =====================================================
    # 3 — PROBLEMA ELÉCTRICO
    # =====================================================

    elif opcion == "3":

        if segundo >= inicio_averia:

            tiempo = segundo - inicio_averia

            voltaje -= (
                tiempo * 0.018
            )

            voltaje += random.uniform(
                -0.15,
                0.10
            )


    # =====================================================
    # 4 — RPM EXCESIVAS
    # =====================================================

    elif opcion == "4":

        if segundo >= inicio_averia:

            rpm = random.uniform(
                4000,
                5000
            )

            velocidad = random.uniform(
                25,
                40
            )


    # =====================================================
    # 5 — AVERÍA MÚLTIPLE
    # =====================================================

    elif opcion == "5":

        if segundo >= inicio_averia:

            tiempo = segundo - inicio_averia

            temperatura += (
                tiempo * 0.09
                + (tiempo ** 1.30) * 0.023
            )

            rpm = random.uniform(
                3500,
                4500
            )

            velocidad = random.uniform(
                25,
                40
            )

        if segundo >= inicio_averia_secundaria:

            tiempo = (
                segundo
                - inicio_averia_secundaria
            )

            voltaje -= (
                tiempo * 0.022
            )


    # =====================================================
    # 6 — PRESIÓN DE ACEITE
    # =====================================================

    elif opcion == "6":

        if segundo >= inicio_averia:

            tiempo = (
                segundo
                - inicio_averia
            )

            presion_aceite -= (
                tiempo * 0.018
            )

            temperatura += (
                tiempo * 0.02
            )

        if segundo >= inicio_averia_secundaria:

            presion_aceite -= random.uniform(
                0.08,
                0.20
            )


    # =====================================================
    # 7 — TRANSMISIÓN
    # =====================================================

    elif opcion == "7":

        if segundo >= inicio_averia:

            ciclo = (
                (segundo - inicio_averia)
                % 40
            )

            # Deslizamiento de transmisión:
            # RPM muy altas con velocidad baja.

            if ciclo < 25:

                rpm = random.uniform(
                    4200,
                    5200
                )

                velocidad = random.uniform(
                    18,
                    32
                )

            else:

                rpm = random.uniform(
                    2700,
                    3300
                )

                velocidad = random.uniform(
                    35,
                    50
                )


    # =====================================================
    # 8 — PROBLEMA DE FRENADO
    # =====================================================

    elif opcion == "8":

        if segundo >= inicio_averia:

            ciclo = (
                (segundo - inicio_averia)
                % 50
            )

            # Frenada progresiva y realista.
            # No modificamos directamente la desaceleración;
            # modificamos la velocidad y la desaceleración
            # se calculará después.

            if ciclo < 8:

                velocidad -= (
                    3
                    + ciclo * 1.5
                )

            elif ciclo < 18:

                velocidad -= random.uniform(
                    8,
                    13
                )

            elif ciclo < 28:

                velocidad -= random.uniform(
                    4,
                    8
                )

            else:

                velocidad += random.uniform(
                    -2,
                    2
                )

            # Durante una frenada problemática
            # también puede aparecer una ligera
            # caída de RPM.

            if ciclo < 28:

                rpm -= random.uniform(
                    100,
                    300
                )


       # =====================================================
    # 9 — ADMISIÓN / SENSOR
    # =====================================================

    elif opcion == "9":

        if segundo >= inicio_averia:

            tiempo = segundo - inicio_averia

            # Oscilación anormal de RPM
            rpm += (
                900 * math.sin(tiempo / 2.5)
                + random.uniform(-250, 250)
            )

            # La velocidad no acompaña proporcionalmente
            velocidad += random.uniform(
                -3,
                3
            )

            # Ralentí / respuesta irregular
            if tiempo % 12 < 5:

                rpm += random.uniform(
                    500,
                    1000
                )

            else:

                rpm -= random.uniform(
                    400,
                    800
                )


        if segundo >= inicio_averia_secundaria:

            tiempo = (
                segundo
                - inicio_averia_secundaria
            )

            # Segunda fase: comportamiento
            # todavía más irregular

            rpm += (
                1200 * math.sin(tiempo / 1.8)
                + random.uniform(-300, 300)
            )

            velocidad += random.uniform(
                -4,
                4
            )


    # =====================================================
    # 10 — FALLO ELÉCTRICO INTERMITENTE
    # =====================================================

    elif opcion == "10":

        if segundo >= inicio_averia:

            if random.random() < 0.30:

                voltaje -= random.uniform(
                    0.8,
                    2.0
                )


        if segundo >= inicio_averia_secundaria:

            if random.random() < 0.20:

                voltaje -= random.uniform(
                    1.0,
                    2.0
                )


    # =====================================================
    # 11 — AVERÍA GRAVE COMBINADA
    # =====================================================

    elif opcion == "11":

        if segundo >= inicio_averia:

            tiempo = (
                segundo
                - inicio_averia
            )

            temperatura += (
                tiempo * 0.10
                + (tiempo ** 1.30) * 0.025
            )

            rpm = random.uniform(
                3800,
                4800
            )

            velocidad = random.uniform(
                25,
                40
            )


        if segundo >= inicio_averia_secundaria:

            tiempo = (
                segundo
                - inicio_averia_secundaria
            )

            voltaje -= (
                tiempo * 0.020
            )

            presion_aceite -= (
                tiempo * 0.007
            )


        if segundo > (
            inicio_averia_secundaria + 20
        ):

            temperatura += random.uniform(
                1,
                3
            )

            rpm += random.uniform(
                200,
                500
            )


    # =====================================================
    # 12 — PRESIÓN DE NEUMÁTICOS
    # =====================================================

    elif opcion == "12":

        if segundo >= inicio_averia:

            tiempo = (
                segundo
                - inicio_averia
            )

            presion_neumaticos -= (
                tiempo * 0.006
            )

            presion_neumaticos += random.uniform(
                -0.02,
                0.01
            )


        if segundo >= inicio_averia_secundaria:

            presion_neumaticos -= random.uniform(
                0.02,
                0.05
            )


    # =====================================================
    # PEQUEÑAS VARIACIONES NATURALES
    # =====================================================

    temperatura += random.uniform(
        -0.3,
        0.3
    )

    rpm += random.uniform(
        -50,
        50
    )

    velocidad += random.uniform(
        -1,
        1
    )


    # =====================================================
    # LIMITAR VALORES
    # =====================================================

    velocidad = max(
        0,
        velocidad
    )

    rpm = max(
        0,
        rpm
    )

    temperatura = max(
        0,
        temperatura
    )

    presion_aceite = max(
        0,
        presion_aceite
    )

    presion_neumaticos = max(
        0,
        presion_neumaticos
    )


    # =====================================================
    # DESACELERACIÓN REAL
    # =====================================================

    desaceleracion = (
        velocidad_anterior
        - velocidad
    )


    # Si la velocidad aumenta,
    # no existe desaceleración.

    if desaceleracion < 0:

        desaceleracion = 0


    # =====================================================
    # GUARDAR FILA
    # =====================================================

    datos.append({

        "Segundo": segundo,

        "RPM": round(
            rpm
        ),

        "Velocidad": round(
            velocidad
        ),

        "Temperatura": round(
            temperatura,
            1
        ),

        "Voltaje": round(
            voltaje,
            2
        ),

        "PresionAceite": round(
            presion_aceite,
            2
        ),

        "PresionNeumaticos": round(
            presion_neumaticos,
            2
        ),

        "Desaceleracion": round(
            desaceleracion,
            2
        )

    })


    # =====================================================
    # VELOCIDAD DEL SEGUNDO ACTUAL
    # =====================================================

    velocidad_anterior = velocidad


# =========================================================
# DATAFRAME
# =========================================================

df = pd.DataFrame(
    datos
)


# =========================================================
# GUARDAR VIAJE
# =========================================================

nombre_archivo = (
    f"{CARPETA_VIAJES}/"
    f"viaje_{numero_viaje:03d}.csv"
)

df.to_csv(
    nombre_archivo,
    index=False
)


# =========================================================
# CSV PRINCIPAL
# =========================================================

df.to_csv(
    "datos_coche.csv",
    index=False
)


# =========================================================
# ESTADÍSTICAS
# =========================================================

temperatura_maxima = df[
    "Temperatura"
].max()

voltaje_minimo = df[
    "Voltaje"
].min()

rpm_maximas = df[
    "RPM"
].max()

velocidad_maxima = df[
    "Velocidad"
].max()

presion_aceite_minima = df[
    "PresionAceite"
].min()

presion_neumaticos_minima = df[
    "PresionNeumaticos"
].min()

desaceleracion_maxima = df[
    "Desaceleracion"
].max()


# =========================================================
# DISTANCIA
# =========================================================

distancia_aproximada = (
    df["Velocidad"].mean()
    * DURACION
    / 3600
)


# =========================================================
# NOMBRES DE ESCENARIOS
# =========================================================

nombres_escenarios = {

    "1": "🟢 VIAJE NORMAL",

    "2": "🌡️ SOBRECALENTAMIENTO",

    "3": "🔋 PROBLEMA ELÉCTRICO",

    "4": "🔧 RPM EXCESIVAS",

    "5": "🚨 AVERÍA MÚLTIPLE",

    "6": "🛢️ PROBLEMA DE PRESIÓN DE ACEITE",

    "7": "⚙️ PROBLEMA DE TRANSMISIÓN",

    "8": "🛑 PROBLEMA DE FRENADO",

    "9": "🌬️ PROBLEMA DE ADMISIÓN / SENSOR",

    "10": "⚡ FALLO ELÉCTRICO INTERMITENTE",

    "11": "🚨 AVERÍA GRAVE COMBINADA",

    "12": "🛞 PRESIÓN DE NEUMÁTICOS"

}


# =========================================================
# RESULTADO FINAL
# =========================================================

print()
print("======================================")
print("✅ SIMULACIÓN TERMINADA")
print("======================================")
print()

print(
    f"🚗 Viaje número: {numero_viaje}"
)

print(
    f"⏱️ Duración: {DURACION} segundos"
)

print(
    f"📏 Distancia aproximada: "
    f"{distancia_aproximada:.1f} km"
)

print(
    f"📁 Guardado en: "
    f"{nombre_archivo}"
)

print()

print(
    nombres_escenarios[opcion]
)

print()

print("📊 RESUMEN DEL VIAJE")
print()

print(
    f"🌡️ Temperatura máxima: "
    f"{temperatura_maxima:.1f} °C"
)

print(
    f"🔋 Voltaje mínimo: "
    f"{voltaje_minimo:.2f} V"
)

print(
    f"🔧 RPM máximas: "
    f"{int(rpm_maximas)} RPM"
)

print(
    f"🚗 Velocidad máxima: "
    f"{int(velocidad_maxima)} km/h"
)

print(
    f"🛢️ Presión aceite mínima: "
    f"{presion_aceite_minima:.2f} bar"
)

print(
    f"🛞 Presión neumáticos mínima: "
    f"{presion_neumaticos_minima:.2f} bar"
)

print(
    f"🛑 Desaceleración máxima: "
    f"{desaceleracion_maxima:.2f} km/h/s"
)

print()

print("======================================")
print(
    "🚗 El viaje ha sido guardado "
    "correctamente."
)
print("======================================")
print()
