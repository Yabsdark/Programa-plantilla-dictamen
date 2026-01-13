import pandas as pd

def obtener_datos_excel(ruta_archivo: str, nombre_hoja: str) -> pd.DataFrame:
    """
    Lee un archivo de Excel y devuelve los datos de una hoja específica como un DataFrame de pandas.

    :param ruta_archivo: Ruta al archivo de Excel.
    :param nombre_hoja: Nombre de la hoja de la cual se desean obtener los datos.
    :return: DataFrame con los datos de la hoja especificada.
    """
    try:
        datos = pd.read_excel(ruta_archivo, sheet_name=nombre_hoja)
        return datos
    except Exception as e:
        print(f"Error al leer el archivo de Excel: {e}")
        return pd.DataFrame()
