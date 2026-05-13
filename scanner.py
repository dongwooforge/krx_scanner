import pandas as pd
import os
from strategy import apply_kr_strategy # KR용 전략 엔진
# 만약 optimizer_kr를 구현하셨다면 여기서 임포트
# from optimizer_kr import find_best_params 

DATA_DIR_KR = "data_kr"

def scan_tickers_kr(ticker_list):
    """
    국내 주식 CSV 파일을 하나씩 읽어 전략을 적용하고 시그널을 추출합니다.
    """
    signals = []
    
    print("\n--- 🔍 [KOREA] 하드디스크 데이터 기반 스캔 시작 ---")
    
    for ticker in ticker_list:
        # 파일명 규칙: 005930.KS_1d.csv
        file_path = os.path.join(DATA_DIR_KR, f"{ticker}_1d.csv")
        
        if not os.path.exists(file_path):
            continue
            
        try:
            # 1. 데이터 로드 (인덱스는 날짜)
            df = pd.read_csv(file_path, index_col=0)
            
            # 2. 전략 적용 (KR 전용 엔진)
            analyzed_df = apply_kr_strategy(df)
            
            # 3. 시그널 확인
            if 'Signal' in analyzed_df.columns and not analyzed_df.empty:
                if analyzed_df['Signal'].iloc[-1] == True:
                    # [핵심] 여기에 Optimizer 연결 로직이 들어갑니다.
                    # 일단 더미 데이터를 넣어 미국 버전과 구조를 맞춥니다.
                    res = {
                        'ticker': ticker,
                        'price': analyzed_df['Close'].iloc[-1],
                        'time': analyzed_df.index[-1],
                        'has_opt': False # Optimizer 구현 전까지는 False
                    }
                    
                    # 만약 Optimizer를 연동한다면 아래와 같이 확장 가능
                    # opt_data = find_best_params(ticker, analyzed_df)
                    # if opt_data:
                    #     res.update({
                    #         'has_opt': True,
                    #         'tp': opt_data['best_tp'],
                    #         'sl': opt_data['best_sl'],
                    #         'score': opt_data['score'],
                    #         'entry_count': opt_data['count']
                    #     })
                    
                    signals.append(res)
                    
        except Exception as e:
            print(f"[{ticker}] 분석 중 오류 발생: {e}")
                
    return signals

def generate_report_kr(signals):
    print("\n" + "Selection Report: KR Quantitative Strategy Analysis".center(70, "="))
    
    for s in signals:
        ticker = s['ticker']
        name = s.get('name', '알 수 없음') # 바인딩된 이름 사용
        price = s['price']
        
        # 출력 양식에 종목명 추가
        print(f"▶ [{name} ({ticker})] 현 시점 기준 매수 시그널이 식별되었습니다.")
        print(f"   - 현재가: {int(price):,}원")
        # ... (이하 동일)
        
        
        if s.get('has_opt'):
            tp = s['tp']
            sl = s['sl']
            score = s['score']
            count = s['entry_count']
            
            print(f"   - 과거 {count}회의 동일 패턴을 분석한 결과,")
            print(f"   - 최적의 대응 가이드는 [익절 {tp:.1f}% / 손절 {sl:.1f}%] 입니다.")
            print(f"   - 해당 원칙 준수 시 기대 누적 수익률은 약 {score:.1f}%로 시뮬레이션되었습니다.")
        else:
            print("   - [주의] 과거 데이터 분석(Optimization) 결과가 아직 포함되지 않았습니다.")
        
        print("-" * 70)
    
    if not signals:
        print("현재 포착된 유효 시그널 종목이 없습니다.".center(70))
        
    print("=" * 70 + "\n")

if __name__ == "__main__":
    # 테스트 실행 로직
    from update_ticker import load_ticker_list # 티커 리스트 불러오기 함수가 있다면
    ticker_list = load_ticker_list()
    signals = scan_tickers_kr(ticker_list)
    generate_report_kr(signals)
    pass