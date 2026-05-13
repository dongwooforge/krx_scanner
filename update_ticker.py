import FinanceDataReader as fdr

def update_krx_ticker_list():
    print("--- 🇰🇷 국내 종목 리스트(이름 포함) 업데이트 시작 ---")
    
    # KRX 전체 상장 종목 불러오기
    df = fdr.StockListing('KRX')
    
    # Ticker 생성 (.KS / .KQ 접미사)
    df['Ticker'] = df.apply(lambda x: x['Code'] + ('.KS' if x['Market'] == 'KOSPI' else '.KQ'), axis=1)
    
    # Ticker와 Name 컬럼만 선택하여 저장
    # index=False로 설정하고 컬럼 두 개를 넘기면 '티커,종목명' 형태로 저장됩니다.
    df[['Ticker', 'Name']].to_csv('ticker_list_kr.txt', index=False, header=False, encoding='utf-8')
    
    print(f"✅ 완료: 총 {len(df)}개 종목이 ticker_list_kr.txt에 저장되었습니다.")

if __name__ == "__main__":
    update_krx_ticker_list()