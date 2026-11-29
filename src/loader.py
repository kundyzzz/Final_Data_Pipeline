"""SQLite loader: transactional upsert by SKU."""
import argparse
import logging
import sqlite3
from pathlib import Path
import pandas as pd
LOG=logging.getLogger(__name__)
COLUMNS=['sku','name','brand','category','price','original_price','rating','availability','source_url','scraped_at']
SQL_PATH=Path(__file__).resolve().parents[1]/'sql'/'create_tables.sql'

def load_products(input_path='data/cleaned.csv',db_path='data/output.db',min_records=200):
    frame=pd.read_csv(input_path)
    if not set(COLUMNS).issubset(frame.columns):raise ValueError('Clean CSV is missing columns')
    if len(frame)<min_records:raise RuntimeError(f'Only {len(frame)} rows; minimum {min_records}')
    target=Path(db_path);target.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(target) as con:
        con.executescript(SQL_PATH.read_text(encoding='utf-8'))
        values=[]
        for row in frame[COLUMNS].itertuples(index=False,name=None):
            values.append(tuple(None if pd.isna(v) else v for v in row))
        columns=','.join(COLUMNS);placeholders=','.join(['?']*len(COLUMNS))
        updates=','.join(f'{c}=excluded.{c}' for c in COLUMNS if c!='sku')
        with con:
            con.executemany(f'INSERT INTO products ({columns}) VALUES ({placeholders}) ON CONFLICT(sku) DO UPDATE SET {updates}',values)
        count=con.execute('SELECT COUNT(*) FROM products').fetchone()[0]
        LOG.info('Loaded %d CSV records; SQLite now contains %d unique SKUs',len(values),count)
        if count<min_records:raise RuntimeError('Database has fewer than required records')
    return count

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--input',default='data/cleaned.csv');ap.add_argument('--db',default='data/output.db');ap.add_argument('--min-records',type=int,default=200)
    a=ap.parse_args();logging.basicConfig(level=logging.INFO);load_products(a.input,a.db,a.min_records)
