import os
import pandas as pd
import numpy as np

def apply_kr_strategy(df):
    """
    한국 주식용 외부 로직 파일을 읽어서 실행하는 엔진
    """
    # 한국용 로직 파일명을 별도로 관리하는 것이 좋습니다.
    logic_file = "my_private_logic_kr.txt" 
    
    if not os.path.exists(logic_file):
        return df

    with open(logic_file, "r", encoding="utf-8") as f:
        logic_code = f.read()
        
    local_vars = {'df': df.copy()} # 원본 훼손 방지
    try:
        exec(logic_code, {}, local_vars)
        return local_vars['df']
    except Exception as e:
        print(f"🇰🇷 국내 전략 로직 실행 중 오류 발생: {e}")
        return df

# --- 테스트를 위한 더미 데이터 생성 (한국 시장 일봉 버전) ---
if __name__ == "__main__":
    print("--- 🛠️ Strategy_kr.py 장기 수렴(Squeeze) 테스트 모드 ---")
    
    # 1. 800거래일 데이터 생성 (한국 시장은 주말 미포함이지만 테스트를 위해 연속 생성)
    # 일봉이므로 freq='D'를 사용합니다.
    dates = pd.date_range(start="2022-01-01", periods=800, freq='D')
    
    # 한국 주식 가격대 시뮬레이션 (예: 삼성전자 70,000원 대)
    base_price = 70000
    
    # 초기 300일: 큰 변동성 (임계치를 높여두기 위함)
    prices = [base_price + (np.sin(i/10) * 2000) for i in range(300)]
    
    # 중간 400일: 극도로 정적인 수렴 구간 (횡보장)
    last_price = prices[-1]
    for _ in range(400):
        # 변동성을 매우 작게 주어 밴드를 수축시킵니다.
        last_price += np.random.normal(0, 10) 
        prices.append(last_price)
        
    # 마지막 100일: 상단 돌파 발생
    for i in range(1, 101):
        if i == 1:
            prices.append(prices[-1] * 1.05) # 5% 장대양봉 돌파 시뮬레이션
        else:
            prices.append(prices[-1] * 1.005) # 완만한 우상향

    df_test = pd.DataFrame({
        'Close': prices,
        'Volume': np.random.randint(100000, 1000000, size=len(prices))
    }, index=dates)

    # 2. 전략 적용
    # 주의: my_private_logic_kr.txt 파일이 존재해야 합니다.
    result_df = apply_kr_strategy(df_test)

    # 3. 결과 분석
    if 'Signal' in result_df.columns:
        duration_col = 'constrict_duration'
        if duration_col in result_df.columns:
            max_dur = result_df[duration_col].max()
            print(f"📊 최대 수렴 지속 시간 기록: {max_dur}일")
            
            # 수렴 여부 체크용 (디버깅)
            if 'bandwidth' in result_df.columns:
                last_bw = result_df['bandwidth'].iloc[690]
                print(f"🔍 [체크] 수렴 구간 밴드폭: {last_bw:.6f}")

        signals = result_df[result_df['Signal'] == True]
        if len(signals) > 0:
            print(f"✅ 🇰🇷 국내 시그널 발견! 최초 발생 시점: {signals.index[0].date()}")
            print(signals[['Close', 'Signal']].head(1))
        else:
            print("\n⚠️ 시그널이 없습니다.")
            print("팁: my_private_logic_kr.txt 파일이 있고, 수렴 조건이 충족되는지 확인하세요.")