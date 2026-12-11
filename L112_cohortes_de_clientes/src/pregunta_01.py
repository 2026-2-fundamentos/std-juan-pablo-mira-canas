import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """

    import os

    import matplotlib

    matplotlib.use("Agg")  # Dibuja sin abrir ventanas.
    import matplotlib.pyplot as plt
    import seaborn as sns

    df = pd.read_csv("data/sales.csv.gz", parse_dates=["OrderDate"])

    # Mes de cada compra y mes de la primera compra del cliente.
    mes = df["OrderDate"].dt.to_period("M")
    primer_mes = mes.groupby(df["CustomerID"]).transform("min")
    df["cohort_month"] = primer_mes.astype(str)
    df["period_index"] = (mes.dt.year - primer_mes.dt.year) * 12 + (
        mes.dt.month - primer_mes.dt.month
    )

    cohorts = df.groupby(["cohort_month", "period_index"], as_index=False).agg(
        active_customers=("CustomerID", "nunique")
    )
    tamano = cohorts[cohorts["period_index"] == 0].set_index("cohort_month")
    cohorts["cohort_size"] = cohorts["cohort_month"].map(tamano["active_customers"])
    cohorts["retention_rate"] = cohorts["active_customers"] / cohorts["cohort_size"]

    os.makedirs("submission", exist_ok=True)
    cohorts.to_csv("submission/cohort_retention.csv", index=False)

    # Los períodos no observados quedan como NaN y el mapa los deja vacíos.
    mapa = cohorts.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )
    fig, ax = plt.subplots(figsize=(10, 6))
    # El período 0 siempre es 100 %; vmax=0.5 permite distinguir los demás.
    sns.heatmap(
        mapa,
        annot=True,
        fmt=".0%",
        cmap="Blues",
        vmin=0,
        vmax=0.5,
        linewidths=0.5,
        cbar_kws={"format": "%.1f", "label": "Retención", "extend": "max"},
        ax=ax,
    )
    ax.set_title("Retención de clientes por cohorte")
    ax.set_xlabel("Meses desde la primera compra")
    ax.set_ylabel("Mes de la primera compra")
    ax.tick_params(axis="y", rotation=0)
    fig.tight_layout()
    fig.savefig("submission/cohort_retention_heatmap.png", dpi=150)
    plt.close(fig)

    return cohorts
