from flask import Flask, render_template
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

app = Flask(__name__)

# aqui pongo mis rutas de los archivos
BASE = Path(__file__).parent
CSV = BASE / "datos_estadistica.csv"
IMG = BASE / "static"

# aqui leo el csv, asi no pongo los datos a mano
datos = pd.read_csv(CSV)

def limpiar_lista(columna):
    """esto quita los NA para que no salga error"""
    lista = []
    for valor in datos[columna]:
        if str(valor) != "nan" and str(valor).upper() != "NA":
            lista.append(valor)
    return lista

def sacar_calculos(columna):
    # aqui saco las frecuencias de la columna
    lista = limpiar_lista(columna)
    serie = pd.Series(lista)

    frecuencia = serie.value_counts().sort_index()
    acumulada = frecuencia.cumsum()

    # media y mediana solo sirven bien con numeros
    media = "No aplica"
    mediana = "No aplica"
    try:
        numeros = pd.to_numeric(serie)
        media = round(numeros.mean(), 2)
        mediana = round(numeros.median(), 2)
    except:
        pass

    # si salen varias modas agarro la primera para no complicarlo
    moda = serie.mode()
    if len(moda) > 0:
        moda = moda.iloc[0]
    else:
        moda = "No hay"

    tabla = []
    for dato in frecuencia.index:
        tabla.append({
            "dato": dato,
            "frecuencia": int(frecuencia[dato]),
            "acumulada": int(acumulada[dato])
        })

    return tabla, media, mediana, moda

def hacer_graficas(columna):
    # se crean cuando entro a cada apartado
    tabla, media, mediana, moda = sacar_calculos(columna)

    valores = [x["dato"] for x in tabla]
    frec = [x["frecuencia"] for x in tabla]
    acum = [x["acumulada"] for x in tabla]

    # frecuencia absoluta
    plt.figure(figsize=(9, 5))
    plt.bar([str(x) for x in valores], frec, color="#4d3670")
    plt.title("Frecuencia absoluta de " + columna)
    plt.xlabel(columna)
    plt.ylabel("Frecuencia")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(IMG / f"{columna}_barras.png")
    plt.close()

    # pastel con los 2 colores que eleji
    colores = []
    for i in range(len(valores)):
        if i % 2 == 0:
            colores.append("#4d3670")
        else:
            colores.append("#587036")

    plt.figure(figsize=(7, 7))
    plt.pie(
        frec,
        labels=[str(x) for x in valores],
        autopct="%1.1f%%",
        colors=colores,
        startangle=90
    )
    plt.title("Frecuencia relativa de " + columna)
    plt.tight_layout()
    plt.savefig(IMG / f"{columna}_pastel.png")
    plt.close()

    # frecuencia acumulada
    plt.figure(figsize=(9, 5))
    plt.plot([str(x) for x in valores], acum, marker="o", color="#587036")
    plt.title("Frecuencia acumulada")
    plt.xlabel(columna)
    plt.ylabel("Frecuencia acumulada")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(IMG / f"{columna}_acumulada.png")
    plt.close()

    # poligono de frecuencias
    plt.figure(figsize=(9, 5))
    plt.plot([str(x) for x in valores], frec, marker="o", color="#4d3670")
    plt.title("Poligono de frecuencias de " + columna)
    plt.xlabel(columna)
    plt.ylabel("Frecuencia")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(IMG / f"{columna}_poligono.png")
    plt.close()

    return media, mediana, moda

@app.route("/")
def inicio():
    return render_template("inicio.html")

@app.route("/<variable>")
def apartado(variable):
    if variable not in ["peso", "altura", "velocidad", "color"]:
        return "No existe ese apartado"

    media, mediana, moda = hacer_graficas(variable)

    return render_template(
        "apartado.html",
        variable=variable,
        media=media,
        mediana=mediana,
        moda=moda
    )

if __name__ == "__main__":
    # debug me ayuda a ver errores rapido
    app.run(debug=True)
