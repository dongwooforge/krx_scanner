import pandas as pd
import os
from strategy import apply_kr_strategy # KR 전용 전략 엔진 임포트

# 한국 데이터 저장 폴더
DATA_DIR_KR = "data_kr"

def get_entry_signals_kr(ticker):
    """
    국내 종목 티커를 받아 과거 데이터 전체를 훑고, 
    매수 시그널(Entry)이 발생했던 모든 날짜와 가격을 리스트로 반환합니다.
    """
    # 한국 전용 파일명 규칙 (_1d.csv)
    file_path = os.path.join(DATA_DIR_KR, f"{ticker}_1d.csv")
    
    if not os.path.exists(file_path):
        # print(f"[{ticker}] 데이터 파일이 존재하지 않습니다.")
        return []
        
    try:
        # 1. 하드디스크에서 일봉 데이터 로드
        # 인덱스는 Date (YYYY-MM-DD)
        df = pd.read_csv(file_path, index_col=0)
        
        # 2. 국내용 전략 적용
        df = apply_kr_strategy(df)
        
        # 3. 데이터프레임 유효성 검사
        if not isinstance(df, pd.DataFrame) or 'Signal' not in df.columns:
            return []
        
        # 4. 시그널(Signal == True)이 발생한 지점만 필터링
        # 과거부터 현재까지 모든 진입 타점을 잡습니다.
        entries = df[df['Signal'] == True].copy()
        
        if entries.empty:
            return []
        
        # [날짜, 진입가격] 리스트 반환
        # 결과 예시: [['2024-01-15', 72000.0], ['2024-03-20', 75500.0], ...]
        return entries[['Close']].reset_index().values.tolist()

    except Exception as e:
        print(f"[{ticker}] 백테스트 진입점 추출 중 오류: {e}")
        return []

if __name__ == "__main__":
    # 테스트 코드
    ticker_sample = "005930.KS" # 삼성전자
    signals = get_entry_signals_kr(ticker_sample)
    print(f"--- {ticker_sample} 과거 진입 시점 분석 ---")
    for s in signals:
        print(f"날짜: {s[0]} | 진입가: {int(s[1]):,}원")