import os
import sys
from fetcher import get_krx_daily
from scanner import scan_tickers_kr, generate_report_kr
from backtester import get_entry_signals_kr
from optimizer import find_best_exit_settings_kr

def load_tickers(file_path):
    """텍스트 파일에서 국내 주식 티커 리스트를 읽어옵니다."""
    if not os.path.exists(file_path):
        print(f"오류: {file_path} 파일이 없습니다.")
        return []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        # 공백 제거 및 중복 제거
        tickers = [line.strip().upper() for line in f if line.strip()]
        return sorted(list(set(tickers)))

def main():
    # 1. 티커 로드 (한국용 리스트)
    ticker_file = 'ticker_list_kr.txt'
    tickers = load_tickers(ticker_file)
    total_tickers = len(tickers)
    
    if not tickers:
        print("수집할 종목이 없습니다. ticker_list_kr.txt를 확인하세요.")
        return

    # 2. Fetcher: 데이터 업데이트
    # 종목이 많으므로 주석을 해제하여 사용하거나, 필요할 때만 돌리세요.
    print(f"--- [1/3] 국내 데이터 업데이트 시작 (총 {total_tickers}개) ---")
    for i, ticker in enumerate(tickers):
        progress = (i + 1) / total_tickers * 100
        sys.stdout.write(f"\r진행률: {progress:5.1f}% | [{i+1}/{total_tickers}] {ticker:<10} 업데이트 중...")
        sys.stdout.flush()
        get_krx_daily(ticker)

    # 3. Scanner: 시그널 종목 선별 (KR 전략 적용)
    print("\n\n--- [2/3] 국내 시장 전략 스캔 시작 ---")
    signals = scan_tickers_kr(tickers)
    total_signals = len(signals)

    # 4. Optimizer: 시그널 종목 정밀 분석 (과거 성적 검증)
    print(f"\n--- [3/3] 종목별 최적화 분석 시작 (대상: {total_signals}개) ---")
    
    final_briefing = []
    
    for i, s in enumerate(signals):
        ticker = s['ticker']
        progress = (i + 1) / total_signals * 100
        
        sys.stdout.write(f"\r분석 중: {progress:5.1f}% | [{i+1}/{total_signals}] {ticker:<10} 통계 계산 중...")
        sys.stdout.flush()
        
        # [과거 데이터 검증] 백테스터로 과거 진입점 추출
        entries = get_entry_signals_kr(ticker) 
        
        # [최적화] 해당 종목에 가장 잘 맞았던 익절/손절값 계산
        opt_data = find_best_exit_settings_kr(ticker, entries)
        
        if opt_data and opt_data['count'] > 0:
            # 리포트 바인딩 (미국 버전과 와꾸 통일)
            s['tp'] = opt_data['best_tp']
            s['sl'] = opt_data['best_sl']
            s['score'] = opt_data['score']
            s['entry_count'] = opt_data['count']
            s['has_opt'] = True
        else:
            s['has_opt'] = False
        
        final_briefing.append(s)

    # 5. 최종 리포트 출력 (전문 브리핑 형식)
    print("\n")
    generate_report_kr(final_briefing)

if __name__ == "__main__":
    main()