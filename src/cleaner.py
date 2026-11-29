"""Validated cleaning of scraped product CSV."""
import argparse
import logging
from pathlib import Path
import pandas as pd

LOG=logging.getLogger(__name__)
REQUIRED=['sku','name','price']
OUTPUT=['sku','name','brand','category','price','original_price','rating','availability','source_url','scraped_at']

def clean_dataframe(raw):
    df=raw.copy()
    missing=set(REQUIRED)-set(df.columns)
    if missing: raise ValueError(f'Missing required columns: {sorted(missing)}')
    for col in OUTPUT:
        if col not in df.columns: df[col]=pd.NA
    for col in ['sku','name','brand','category','availability','source_url','scraped_at']:
        df[col]=df[col].astype('string').str.strip().str.replace(r'\s+',' ',regex=True)
    df['sku']=df['sku'].str.upper()
    df['availability']=df['availability'].str.lower().str.replace(' ','_',regex=False)
    df['availability']=df['availability'].where(df['availability'].isin(['in_stock','out_of_stock']),'unknown')
    for col in ['price','original_price','rating']:
        df[col]=pd.to_numeric(df[col].astype('string').str.replace(r'[$,]','',regex=True),errors='coerce')
    df=df.dropna(subset=['sku','name','price'])
    df=df[df['sku'].str.fullmatch(r'SKU-[A-Z]+-\d+',na=False)]
    df=df[df['name'].str.len().ge(2)]
    df=df[df['price'].gt(0)]
    df['rating']=df['rating'].where(df['rating'].between(0,5))
    df['original_price']=df['original_price'].where(df['original_price'].gt(0))
    df['brand']=df['brand'].fillna('Unknown')
    df['category']=df['category'].fillna('Unknown')
    df=df.drop_duplicates(subset=['sku'],keep='last').sort_values('sku').reset_index(drop=True)
    return df[OUTPUT]

def clean_products(input_path='data/raw.csv',output_path='data/cleaned.csv',min_records=200):
    source=Path(input_path)
    if not source.is_file(): raise FileNotFoundError(source)
    raw=pd.read_csv(source,dtype={'sku':'string'})
    cleaned=clean_dataframe(raw)
    LOG.info('Cleaning: %d raw -> %d clean; removed=%d',len(raw),len(cleaned),len(raw)-len(cleaned))
    if len(cleaned)<min_records: raise RuntimeError(f'Only {len(cleaned)} valid rows; minimum {min_records}')
    output=Path(output_path);output.parent.mkdir(parents=True,exist_ok=True)
    cleaned.to_csv(output,index=False,encoding='utf-8-sig')
    return len(cleaned)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--input',default='data/raw.csv');ap.add_argument('--output',default='data/cleaned.csv');ap.add_argument('--min-records',type=int,default=200)
    a=ap.parse_args();logging.basicConfig(level=logging.INFO);clean_products(a.input,a.output,a.min_records)
