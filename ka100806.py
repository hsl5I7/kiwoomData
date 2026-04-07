import requests
import json
import time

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

    print('Code:', response.status_code)
    print('Header:', json.dumps({key: response.headers.get(key) for key in ['next-key', 'cont-yn', 'api-id']}, indent=4, ensure_ascii=False))
    # print('Body:', json.dumps(response.json(), indent=4, ensure_ascii=False))

    return response

if __name__ == '__main__':
    MY_ACCESS_TOKEN = '[접근 토큰]'  # 실제 토큰으로 교체하세요

    stk_cd = '005930'  # 삼성전자 예시
    tic_scope = '1'    # 1분봉
    upd_stkpc_tp = '1' # 수정주가 반영

    # 사용자가 입력한 과거 기준일자 (YYYYMMDD)
    user_base_dt = '20290401'  # 예: 2029년 4월 1일

    # 최신 조회 시작일자 (예: 오늘 날짜, 실제 환경에 맞게 설정)
    current_base_dt = '20290602'  # 예: 2029년 6월 2일

    all_data = []  # 모든 분봉 데이터를 저장할 리스트

    cont_yn = 'N'
    next_key = ''
    base_dt = current_base_dt

    while True:
        params = {
            'stk_cd': stk_cd,
            'tic_scope': tic_scope,
            'upd_stkpc_tp': upd_stkpc_tp,
            'base_dt': base_dt,
        }

        response = fn_ka10080(token=MY_ACCESS_TOKEN, data=params, cont_yn=cont_yn, next_key=next_key)
        if response.status_code != 200:
            print("API 호출 실패, 종료")
            break

        res_json = response.json()
        data_list = res_json.get('stk_min_pole_chart_qry', [])

        # 수집한 데이터를 리스트에 추가
        all_data.extend(data_list)

        # 가장 오래된 체결시간 확인 (cntr_tm: YYYYMMDDHHMMSS)
        if data_list:
            oldest_time = data_list[-1]['cntr_tm']  # 리스트 마지막 항목이 가장 오래된 데이터
            oldest_date = oldest_time[:8]  # YYYYMMDD 추출

            # 기준일자 도달 시 종료
            if oldest_date <= user_base_dt:
                print(f"입력한 기준일자 {user_base_dt} 도달, 조회 종료")
                break
        else:
            print("더 이상 데이터 없음, 종료")
            break

        # 연속조회 여부 확인
        cont_yn = response.headers.get('cont-yn', 'N')
        next_key = response.headers.get('next-key', '')

        if cont_yn == 'Y' and next_key:
            # 연속조회 계속
            pass
        else:
            # 다음 기준일자를 가장 오래된 데이터 날짜로 변경 후 연속조회 초기화
            base_dt = oldest_date
            cont_yn = 'N'
            next_key = ''

        # API 호출 제한 방지를 위한 대기 (예: 0.5초)
        time.sleep(0.5)

    print(f"총 수집 데이터 개수: {len(all_data)}")
    # 필요시 all_data를 파일 저장 또는 후속 처리