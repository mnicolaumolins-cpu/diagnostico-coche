import random
import time
import csv

print("=== SIMULADOR DE VEHÍCULO ===")

archivo = open("datos_coche.csv", "w", newline="")
escritor = csv.writer(archivo)

escritor.writerow([
    "Segundo",
    "RPM",
    "Velocidad",
    "Temperatura",
    "Voltaje"
])

for segundo in range(20):

    rpm = random.randint(800, 4000)
    velocidad = random.randint(0, 120)
    temperatura = random.randint(85, 105)
    voltaje = round(random.uniform(12, 14.5), 1)

    escritor.writerow([
        segundo + 1,
        rpm,
        velocidad,
        temperatura,
        voltaje
    ])

    print(f"\nSegundo: {segundo + 1}")
    print(f"RPM: {rpm}")
    print(f"Velocidad: {velocidad} km/h")
    print(f"Temperatura: {temperatura} °C")
    print(f"Voltaje: {voltaje} V")

    if temperatura > 100:
        print("⚠️ ALERTA: temperatura demasiado alta")

    if voltaje < 12:
        print("⚠️ ALERTA: voltaje bajo")

    if rpm > 3500:
        print("⚠️ ALERTA: RPM elevadas")

    time.sleep(1)

archivo.close()

print("\n=== SIMULACIÓN TERMINADA ===")