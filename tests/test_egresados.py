from datetime import date

import pandas as pd

from talentscope.excel import lector_encuestas


def test_egresados_sin_duplicados_ni_documento():
    df = lector_encuestas.leer_egresados()

    assert len(df) == 120
    assert "Documento" not in df.columns
    assert list(df.columns) == ["programa", "fecha_grado", "empleado", "cargo", "salario"]
    assert not df.duplicated().any()
    assert df["fecha_grado"].notna().all()


def test_normaliza_empleado_y_las_cinco_formas_de_fecha(monkeypatch):
    entrada = pd.DataFrame({
        "Documento": range(8),
        "Programa": ["Programa"] * 8,
        "Fecha de grado": [
            "2025-06-15",
            "03/04/2025",
            "July 2025",
            "27-01-25",
            "2025-08-11 00:00:00",
            "2025-06-15",
            "2025-06-15",
            "2025-06-15",
        ],
        "¿Empleado?": ["Sí", " si ", "SI", "No", "no", None, "N/A", "  si  "],
        "Cargo": ["Analista"] * 8,
        "Salario": [3000000] * 8,
    })
    entrada = pd.concat([entrada, entrada.iloc[[0]]], ignore_index=True)
    monkeypatch.setattr(lector_encuestas.pd, "read_excel", lambda ruta: entrada.copy())

    df = lector_encuestas.leer_egresados("archivo-de-prueba.xlsx")

    assert len(df) == 8
    assert df["empleado"].iloc[:5].tolist() == [True, True, True, False, False]
    assert df["empleado"].iloc[5:7].isna().all()
    assert df["empleado"].iloc[7]
    assert df["fecha_grado"].tolist()[:5] == [
        date(2025, 6, 15),
        date(2025, 4, 3),
        date(2025, 7, 1),
        date(2025, 1, 27),
        date(2025, 8, 11),
    ]


def test_guardar_egresados_escribe_csv_en_la_ruta_configurada(tmp_path, monkeypatch):
    df = lector_encuestas.leer_egresados()
    monkeypatch.setattr(lector_encuestas, "DATA_PROCESSED", tmp_path)

    resultado = lector_encuestas.guardar_egresados(df)

    salida = pd.read_csv(tmp_path / "egresados.csv")
    assert resultado is None
    assert len(salida) == 120
    assert list(salida.columns) == ["programa", "fecha_grado", "empleado", "cargo", "salario"]