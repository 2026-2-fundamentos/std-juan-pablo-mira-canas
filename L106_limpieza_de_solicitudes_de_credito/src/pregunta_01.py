def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    import os

    import pandas as pd

    df = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=";", index_col=0)

    # Textos en minúsculas y con las palabras separadas por espacios.
    for columna in [
        "sexo",
        "tipo_de_emprendimiento",
        "idea_negocio",
        "barrio",
        "línea_credito",
    ]:
        df[columna] = df[columna].str.lower()
        df[columna] = df[columna].str.replace("-", " ").str.replace("_", " ")
        df[columna] = df[columna].str.strip()

    df["estrato"] = df["estrato"].astype(int)
    df["comuna_ciudadano"] = df["comuna_ciudadano"].astype("Int64")

    # Monto: "$ 1,200,000.00" -> 1200000
    monto = df["monto_del_credito"].str.replace("$", "", regex=False)
    monto = monto.str.replace(",", "", regex=False)
    df["monto_del_credito"] = monto.astype(float).astype(int)

    # Fechas: unas vienen como día/mes/año y otras como año/mes/día.
    fecha = df["fecha_de_beneficio"]
    fecha_1 = pd.to_datetime(fecha, format="%d/%m/%Y", errors="coerce")
    fecha_2 = pd.to_datetime(fecha, format="%Y/%m/%d", errors="coerce")
    df["fecha_de_beneficio"] = fecha_1.fillna(fecha_2).dt.strftime("%Y-%m-%d")

    # Se eliminan los incompletos (sin mirar la comuna) y los duplicados.
    df = df.dropna(subset=[c for c in df.columns if c != "comuna_ciudadano"])
    df = df.drop_duplicates()

    os.makedirs("submission", exist_ok=True)
    df.to_csv("submission/solicitudes_de_credito.csv", sep=";", index=False)
