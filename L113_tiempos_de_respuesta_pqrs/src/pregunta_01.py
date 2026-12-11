import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """

    import os

    import numpy as np

    # Se leen los dos canales, quitando las filas idénticas dentro de cada uno.
    canales = []
    for channel in ["letter", "web"]:
        canal = pd.read_csv(
            f"data/historical_requests_{channel}.csv.gz",
            parse_dates=["in_date", "out_date"],
        ).drop_duplicates()
        canal["channel"] = channel
        canales.append(canal)
    df = pd.concat(canales, ignore_index=True)

    df["year"] = df["in_date"].dt.year
    df["is_pending"] = df["out_date"].isna()
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days

    # busday_count incluye el inicio y excluye el final; sumar un día a ambos
    # cuenta desde el día siguiente a la entrada hasta la respuesta incluida.
    respondidas = df[~df["is_pending"]]
    un_dia = np.timedelta64(1, "D")
    inicio = respondidas["in_date"].values.astype("datetime64[D]") + un_dia
    fin = respondidas["out_date"].values.astype("datetime64[D]") + un_dia
    df.loc[~df["is_pending"], "business_days"] = np.busday_count(inicio, fin)

    # Las pendientes tienen NaN, y NaN <= 15 es falso: no cumplen el plazo.
    df["on_time"] = df["business_days"] <= 15

    channels = df.groupby("channel", as_index=False).agg(
        requests=("in_date", "size"),
        answered=("out_date", "count"),
        pending=("is_pending", "sum"),
        median_business_days=("business_days", "median"),
        on_time_rate=("on_time", "mean"),
    )

    yearly = df.groupby(["year", "channel"], as_index=False).agg(
        requests=("in_date", "size"),
        pending=("is_pending", "sum"),
        on_time_rate=("on_time", "mean"),
    )

    dias = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    days = df.groupby("day_name").agg(
        requests=("in_date", "size"),
        median_calendar_days=("calendar_days", "median"),
        median_business_days=("business_days", "median"),
    )
    days = days.reindex(dias).reset_index()

    os.makedirs("submission", exist_ok=True)
    channels.to_csv("submission/channel_summary.csv", index=False)
    yearly.to_csv("submission/yearly_summary.csv", index=False)
    days.to_csv("submission/entry_day_summary.csv", index=False)

    return channels, yearly, days
