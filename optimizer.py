import pandas as pd
import os
import numpy as np

# 경로 설정 (한국 데이터 폴더)
DATA_DIR_KR = "data_kr"

def find_best_exit_settings_kr(ticker, entry_signals):
    """
    한국 주식 진입 시점들을 바탕으로 통계적으로 가장 유리한 익절/손절 비율을 찾습니다.
    """
    if not entry_signals:
        return None, 0

    # 한국 전용 파일명 규칙 적용 (_1d.csv)
    file_path = os.path.join(DATA_DIR_KR, f"{ticker}_1d.csv")
    if not os.path.exists(file_path):
        return None, 0
        
    # 인덱스는 Date (일봉)
    df = pd.read_csv(file_path, index_col=0)
    
    # [한국 시장 최적화] 익절/손절 후보 설정 
    # 한국 주식은 상한가(30%)를 고려하여 범위를 조정합니다.
    tp_range = [0.03, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50]
    sl_range = [0.03, 0.05, 0.07, 0.10] # 국내 주식은 변동성이 커서 2% 손절은 털리기 쉽습니다.
    
    best_total_return = -999.0
    best_settings = (0.10, 0.05) # 기본값 (10% 익절, 5% 손절)

    # 1. 각 진입 시점별 수익률 배열 전처리
    entry_results = []
    for entry in entry_signals:
        entry_time, entry_price = entry[0], entry[1]
        try:
            # 진입일 이후의 데이터 슬라이싱
            post_prices = df.loc[entry_time:].iloc[1:]['Close'].values
            if len(post_prices) > 0:
                returns = (post_prices - entry_price) / entry_price
                entry_results.append(returns)
        except KeyError:
            continue

    # 2. 벡터화 연산을 통한 파라미터 최적화
    for tp in tp_range:
        for sl in sl_range:
            current_combination_return = 0.0
            entry_count = len(entry_results)
            
            for returns in entry_results:
                # 익절(tp) 혹은 손절(-sl)에 도달하는 시점 찾기
                hits = np.where((returns >= tp) | (returns <= -sl))[0]
                
                if len(hits) > 0:
                    current_combination_return += returns[hits[0]]
                else:
                    # 도달하지 못한 경우 현재까지의 마지막 수익률 합산
                    current_combination_return += returns[-1]
            
            # 3. 최고 성적 업데이트
            if current_combination_return > best_total_return:
                best_total_return = current_combination_return
                best_settings = (tp, sl)
                
    return {
        'best_tp': best_settings[0] * 100,  # % 단위로 변환
        'best_sl': best_settings[1] * 100,
        'score': best_total_return * 100,    # 누적 수익률 %
        'count': len(entry_results)         # 분석된 진입 횟수
    }