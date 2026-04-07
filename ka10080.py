'''
Method	POST
운영 도메인	https://api.kiwoom.com
모의투자 도메인	https://mockapi.kiwoom.com(KRX만 지원가능)
URL	/api/dostk/chart
Format	JSON
Content-Type	application/json;charset=UTF-8
'''

import token
import requests
from au10001 import get_token

token = get_token()

def f_ka10080(data, token=token, cont_yn='Y', next_key=''):
    host = 'https://api.kiwoom.com'  # 실전투자 URL
    endpoint = '/api/dostk/chart'
    url = host + endpoint

    headers = {
        'Content-Type': 'application/json;charset=UTF-8',
        'authorization': f'Bearer {token}',  # 인증 토큰
        'cont-yn': cont_yn,  # 연속조회 여부 (Y/N)
        'next-key': next_key,  # 연속조회 키 (해당 사항 없으면 빈 값)
        'api-id': 'ka10080',  # 요청하는 TR 이름
    }

    response = requests.post(url, headers=headers, json=data)
    
    if response.status_code == 200:
        response_header = response.headers
        response_body = response.json()
        print('Header:', response_header)  # 응답 헤더 출력
        print('Body:', response_body)  # 응답 바디 출력
        return response_body
    else:
        print('Error:', response.status_code)
        return

def get_chart(stk_cd: str, tic_scope: str='1', upd_stkpc_tp: str='1', base_dt: str=''):
    data = {
        'stk_cd': stk_cd,  # 조회할 종목코드 (키움증권)
        'tic_scope': tic_scope,  # 조회 범위 (1: 1분, 3: 3분, 5: 5분, 10: 10분, 15: 15분, 30: 30분, 45: 45분, 60: 60분)
        'upd_stkpc_tp': upd_stkpc_tp,  # 수정주가구분 (0: 수정주가 미적용, 1: 수정주가 적용)
        'base_dt': base_dt,  # 기준일자 (YYYYMMDD, 해당 사항 없으면 빈 값)
    }

    chart=[]

    # 최초 요청
    response = f_ka10080(data=data)
    chart.extend(response.get('stk_min_pole_chart_qry', []))  # 차트 데이터 추가

    # 연속조회가 필요한 경우 반복 호출
    cont_yn = response.headers.get('cont-yn')
    next_key = response.headers.get('next-key')

    while cont_yn == 'Y' and next_key:
        response = f_ka10080(data=data, cont_yn='Y', next_key=next_key)
        chart.extend(response.get('stk_min_pole_chart_qry', []))  # 차트 데이터 추가
        cont_yn = response.headers.get('cont-yn')
        next_key = response.headers.get('next-key')

    print(chart)

if __name__ == '__main__':
    get_chart(stk_cd='0005930', tic_scope='1', upd_stkpc_tp='1', base_dt='20260101')