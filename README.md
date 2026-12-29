# Sales ETL Pipeline

A small learning project. It reads sales orders (CSV) and products (JSON), cleans them with Python, loads them into a SQLite database and finds the top 3 products in each region with SQL.

> The data is a made-up sample dataset. The code was written with AI assistance.

## Run
```
pip install -r requirements.txt
python etl.py
python -m pytest
```

## Result
| Step | Rows |
|---|---|
| Read | 5,150 |
| Duplicates removed | 150 |
| Rejected (40 bad quantities, 30 unknown products) | 70 |
| Loaded | 4,930 |

## Files
- `etl.py`: extract, transform, load
- `schema.sql`: tables and a trigger that logs quantity changes
- `top_products.sql`: top 3 products per region, using a window function
- `test_etl.py`: automatic checks
