def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    import csv
    import gzip

    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as file:
        rows = list(csv.reader(file, delimiter="\t"))

    values = {}
    for row in rows:
        for pair in row[4].split(","):
            key, value = pair.split(":")
            values.setdefault(key, []).append(int(value))

    return [(key, min(v), max(v)) for key, v in sorted(values.items())]
