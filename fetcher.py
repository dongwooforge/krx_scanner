import yfinance as yf
import pandas as pd
import os
from datetime import datetime, timedelta

# 1. 출력 및 경로 설정
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)
pd.set_option('display.float_format', '{:.0f}'.format) # 한국 주식은 원단위라 소수점 제거가 보기 편합니다.

DATA_DIR_KR = "data_kr"
if not os.path.exists(DATA_DIR_KR):
    os.makedirs(DATA_DIR_KR)

def get_krx_daily(ticker_symbol):
    """
    국내 주식(KOSPI/KOSDAQ) 일봉 데이터를 가져와 저장합니다.
    파일명 예: 005930.KS_1d.csv
    """
    file_path = os.path.join(DATA_DIR_KR, f"{ticker_symbol}_1d.csv")
    
    # [STEP 1] 날짜 설정 (최근 1년치 데이터 수집)
    end_dt = datetime.now()
    start_dt = end_dt - timedelta(days=365)
    
    start_str = start_dt.strftime('%Y-%m-%d')
    end_str = end_dt.strftime('%Y-%m-%d')
    
    # [STEP 2] 데이터 가져오기
    # 한국 주식은 yfinance에서 '1d' 인터벌이 가장 안정적입니다.
    ticker = yf.Ticker(ticker_symbol)
    new_df = ticker.history(interval="1d", start=start_str, end=end_str)
    
    if new_df.empty:
        print(f"[{ticker_symbol}] 데이터를 불러오지 못했습니다. (심볼 오타 또는 상장폐지 확인)")
        return None
        
    # 데이터 정리: 필요한 컬럼만 추출하고 인덱스 포맷 변경
    new_df = new_df[['Open', 'High', 'Low', 'Close', 'Volume']]
    new_df.index = new_df.index.strftime('%Y-%m-%d')
    new_df.index.name = 'Date'

    # [STEP 3] 기존 파일 로드 및 병합
    if os.path.exists(file_path):
        # index_col=0 으로 날짜를 인덱스로 불러옴
        old_df = pd.read_csv(file_path, index_col=0)
        
        # 합치기 (기존 데이터 + 새로운 데이터)
        combined_df = pd.concat([old_df, new_df])
        
        # 중복 제거 (날짜 기준, 최신 데이터 유지)
        combined_df = combined_df[~combined_df.index.duplicated(keep='last')]
        combined_df = combined_df.sort_index()
    else:
        combined_df = new_df

    # [STEP 4] 하드디스크 저장
    combined_df.to_csv(file_path)
    
    return combined_df

if __name__ == "__main__":
    # 테스트용: 삼성전자 (005930.KS)
    ticker = "005930.KS"
    result = get_krx_daily(ticker)
    
    if result is not None:
        print(f"\n--- 🇰🇷 {ticker} 일봉 데이터 수집 및 저장 완료 ---")
        print(f"전체 거래일수: {len(result)}")
        print(result.tail(5)) # 최근 5일치 출력