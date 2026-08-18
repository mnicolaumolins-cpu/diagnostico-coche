import csv
import matplotlib.pyplot as plt

segundos = []
temperaturas = []
anomalias = []

with open("datos_coche.csv", "r") as archivo:
    lector = csv.DictReader(archivo)

    for fila in lector:
        segundo = int(fila["Segundo"])
        temperatura = float(fila["Temperatura"])

        segundos.append(segundo)
        temperaturas.append(temperatura)

        if temperatura > 100:
            anomalias.append(temperatura)
        else:
            anomalias.append(None)

plt.plot(segundos, temperaturas, label="Temperatura")

plt.plot(
    segundos,
    anomalias,
    "ro",
    label="⚠️ Temperatura alta"
)

plt.xlabel("Tiempo (segundos)")
plt.ylabel("Temperatura (°C)")
plt.title("Diagnóstico de temperatura del vehículo")

plt.legend()
plt.grid()

plt.show()