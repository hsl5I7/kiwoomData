import requests
import json
import time
from au10001 import get_token
import matplotlib.pyplot as plt
from collections import Counter

""" response 예시:
{
    "stk_cd": "005930",
    "stk_min_pole_chart_qry": [
        {
            "cur_prc": "-78800",
            "trde_qty": "7913",
            "cntr_tm": "20250917132000",
            "open_pric": "-78850",
            "high_pric": "-78900",
            "low_pric": "-78800",
            "acc_trde_qty": "14947571",
            "pred_pre": "-600",
            "pred_pre_sig": "5"
        },
        {
            "cur_prc": "-78900",
            "trde_qty": "16084",
            "cntr_tm": "20250917131900",
            "open_pric": "-78900",
            "high_pric": "-78900",
            "low_pric": "-78800",
            "acc_trde_qty": "14939658",
            "pred_pre": "-500",
            "pred_pre_sig": "5"
        },
    ],
    "return_code": 0,
    "return_msg": "정상적으로 처리되었습니다"
}
"""

def fn_ka10080(token, data, cont_yn='N', next_key=''):
    host = 'https://api.kiwoom.com'  # 실전투자 URL
    endpoint = '/api/dostk/chart'
    url = host + endpoint

    headers = {
        'Content-Type': 'application/json;charset=UTF-8',
        'authorization': f'Bearer {token}',
        'cont-yn': cont_yn,
        'next-key': next_key,
        'api-id': 'ka10080',
    }

    response = requests.post(url, headers=headers, json=data)
    return response

def get_1min_bars(token, stk_cd, start_date, end_date):
    """
    기준일자(start_date)부터 설정일자(end_date)까지 1분봉 데이터를 역순으로 누적 조회하는 함수
    :param token: 접근 토큰 (string)
    :param stk_cd: 종목코드 (string, KRX 기준 예: '005930')
    :param start_date: 조회 시작일자 (string, YYYYMMDD, 최근 날짜)
    :param end_date: 조회 종료일자 (string, YYYYMMDD, 과거 날짜)
    :return: 1분봉 데이터 리스트 (역순)
    """
    tic_scope = '1'  # 1분봉
    upd_stkpc_tp = '1'  # 수정주가구분 1
    base_dt = start_date

    all_data = []
    cont_yn = 'N'
    next_key = ''

    while True:
        params = {
            'stk_cd': stk_cd,
            'tic_scope': tic_scope,
            'upd_stkpc_tp': upd_stkpc_tp,
            'base_dt': base_dt,
        }

        response = fn_ka10080(token, params, cont_yn=cont_yn, next_key=next_key)
        if response.status_code != 200:
            print(f"Error: HTTP {response.status_code}")
            break

        res_json = response.json()
        data_list = res_json.get('stk_min_pole_chart_qry', [])

        # 누적 데이터에 추가
        all_data.extend(data_list)

        # 연속조회 여부 확인
        cont_yn = response.headers.get('cont-yn', 'N')
        next_key = response.headers.get('next-key', '')

        # 기준일자 업데이트: 가장 오래된 데이터의 체결시간 날짜로 변경
        if data_list:
            oldest_cntr_tm = data_list[-1]['cntr_tm']  # 마지막 데이터 체결시간
            base_dt = oldest_cntr_tm[:8]  # YYYYMMDD

            # 종료 조건: base_dt가 end_date보다 작거나 같으면 종료
            if base_dt <= end_date:
                break
        else:
            break

        # 연속조회가 없으면 종료
        if cont_yn != 'Y':
            break

        # 호출 제한 고려 대기 (예: 0.3초)
        time.sleep(0.3)

    # 역순으로 정렬 (기준일자부터 과거 방향)
    all_data_sorted = sorted(all_data, key=lambda x: x['cntr_tm'], reverse=True)
    
    return all_data_sorted

# 사용 예시 (주석 처리)
if __name__ == '__main__':
    MY_ACCESS_TOKEN = get_token()
    data = get_1min_bars(MY_ACCESS_TOKEN, '005930', '20260202', '20260125')