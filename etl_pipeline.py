import pandas as pd
from sqlalchemy import create_engine

# Rutas
ruta = r"G:\ERICK\00.ADMINISTRATIVO_PERSONAL\UNSA\2do_semestre\practica 6\data"

# Lectura
df_catalog = pd.read_csv(ruta + "\\Catalog_Orders.txt")
df_web = pd.read_csv(ruta + "\\Web_orders.txt")
df_products = pd.read_csv(ruta + "\\products.txt")

# Limpieza básica
df_catalog.columns = df_catalog.columns.str.strip()
df_web.columns = df_web.columns.str.strip()

df_catalog['DATE'] = pd.to_datetime(df_catalog['DATE'], dayfirst=True, errors='coerce')
df_web['DATE'] = pd.to_datetime(df_web['DATE'], dayfirst=True, errors='coerce')

df_catalog['QTY'] = pd.to_numeric(df_catalog['QTY'], errors='coerce')
df_web['QTY'] = pd.to_numeric(df_web['QTY'], errors='coerce')

# Filtrado
df_catalog = df_catalog[df_catalog['QTY'] > 0]
df_web = df_web[df_web['QTY'] > 0]

# Unión
df_sales = pd.concat([df_catalog, df_web], ignore_index=True)

# Merge con productos
df_sales = df_sales.merge(df_products, on='PCODE', how='left')

# Variables tiempo
df_sales['YEAR'] = df_sales['DATE'].dt.year
df_sales['MONTH'] = df_sales['DATE'].dt.month
df_sales['DAY'] = df_sales['DATE'].dt.day

# Dimensiones
dim_product = df_products.drop_duplicates()
dim_customer = df_sales[['custnum']].drop_duplicates()
dim_date = df_sales[['DATE', 'YEAR', 'MONTH', 'DAY']].drop_duplicates()
dim_channel = df_sales[['CATALOG']].drop_duplicates()

fact_sales = df_sales[['INV', 'PCODE', 'custnum', 'DATE', 'CATALOG', 'QTY']]

# Conexión
engine = create_engine('postgresql://postgres:021926@localhost:5432/etl_dw')

# Carga
dim_product.to_sql('dim_product', engine, if_exists='replace', index=False)
dim_customer.to_sql('dim_customer', engine, if_exists='replace', index=False)
dim_date.to_sql('dim_date', engine, if_exists='replace', index=False)
dim_channel.to_sql('dim_channel', engine, if_exists='replace', index=False)
fact_sales.to_sql('fact_sales', engine, if_exists='replace', index=False)

print("ETL ejecutado correctamente")