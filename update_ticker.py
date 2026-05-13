import FinanceDataReader as fdr
df = fdr.StockListing('KRX')
df['Ticker'] = df.apply(lambda x: x['Code'] + ('.KS' if x['Market'] == 'KOSPI' else '.KQ'), axis=1)
df['Ticker'].to_csv('ticker_list_kr.txt', index=False, header=False)