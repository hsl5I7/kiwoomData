'''
데이터 저장
api 호출해서 데이터 불러오기

'''
from au10001 import get_token
from ka10080 import get_1min_bars
from to_csv import save_to_csv

token='CnTse3EGwA3ZOqoEmzwL9kzy-6Fp3pVBr8jjkD7e9-ApCfpGpPHokL2rz6qSh9FCfwzZrE8HOkB3eCe_Dqy0Gw'

if __name__ == "__main__":
    stk_cd = '005930'  # 종목코드
    start_date = '20260407'  # 조회 시작일자 (YYYYMMDD)
    end_date = '20250407'  # 조회 종료일자 (YYYYMMDD)

    chart_data = get_1min_bars(token, stk_cd, start_date, end_date)
    save_to_csv(chart_data, filename=f'{stk_cd}.csv')

