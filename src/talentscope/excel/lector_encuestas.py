"""
Lectura de las encuestas salariales que envían los aliados del cliente.

Estado (Sprint 0, equipo anterior):
  - Solo existe el lector de Universidad Andina y tiene un bug (BUG-02).
  - Falta el lector de Talentia (una hoja por ciudad).        -> ver HU-31
"""
import pandas as pd

from talentscope.config import DATA_PROCESSED, DATA_RAW_EXCEL

COLUMNAS_UNIANDINA = {
    "Cargo actual": "rol",
    "Años de experiencia": "anios_experiencia",
    "Salario mensual (COP)": "salario_mensual_cop",
    "Ciudad": "ciudad",
    "Tecnologías que usa": "skills",
    "Modalidad": "modalidad",
}


def leer_encuesta_uniandina(ruta) -> pd.DataFrame:
    # FIXME BUG-02: el archivo trae un título y notas arriba; los encabezados reales
    # están en la fila 4 de Excel. Así como está, las columnas salen como "Unnamed: 1"...
    df = pd.read_excel(ruta, sheet_name="Respuestas")
    df = df.rename(columns=COLUMNAS_UNIANDINA)
    df["fuente"] = "uniandina"
    return df


COLUMNAS_EGRESADOS = {
    "Programa": "programa",
    "Fecha de grado": "fecha_grado",
    "¿Empleado?": "empleado",
    "Cargo": "cargo",
    "Salario": "salario",
}
SI_NO = {"sí": True, "si": True, "no": False}


def leer_egresados(ruta=DATA_RAW_EXCEL / "egresados_empleabilidad_2025.xlsx") -> pd.DataFrame:
    df = pd.read_excel(ruta)
    df = df.drop_duplicates()
    df = df.drop(columns=["Documento"])
    df = df.rename(columns=COLUMNAS_EGRESADOS)
    df["empleado"] = df["empleado"].str.strip().str.lower().map(SI_NO)
    fechas = df["fecha_grado"]
    year_first = fechas.astype("string").str.strip().str.match(r"^\d{4}[-/]").fillna(False)
    fechas_parseadas = pd.to_datetime(fechas, format="mixed", dayfirst=True, errors="coerce")
    fechas_parseadas.loc[year_first] = pd.to_datetime(
        fechas.loc[year_first], format="mixed", dayfirst=False, errors="coerce"
    )
    df["fecha_grado"] = fechas_parseadas.dt.date
    return df.reset_index(drop=True)


def guardar_egresados(df: pd.DataFrame) -> None:
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_PROCESSED / "egresados.csv", index=False, encoding="utf-8")
