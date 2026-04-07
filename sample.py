import requests

url = 'https://api.kiwoom.com/api/dostk/ordr'
data = {
    '종목코드': '039490',
    '주문수량': 1,
    '매매구분': '시장가'
}
response = requests.post(url, json=data)

headers = {
    'Content-Type': 'application/json;charset=UTF-8',  # 요청 데이터의 형식
    'authorization': f'Bearer {token}',  # 인증 토큰
    'cont-yn': cont_yn,  # 연속조회 여부
    'next-key': next_key,  # 연속조회 키
    'api-id': 'kt10000',  # 요청하는 TR 이름
}

data = {
    'dmst_stex_tp': 'KRX',  # 거래소 구분 (예: KRX)
    'stk_cd': '039490',  # 주문할 종목코드 (키움증권)
    'ord_qty': '1',  # 주문 수량
    'ord_uv': '',  # 주문 단가 (시장가 주문은 빈 값)
    'trde_tp': '3',  # 매매 구분 (3: 시장가 주문)
    'cond_uv': '',  # 조건 단가 (해당 사항 없으면 빈 값)
}

response = requests.post(url, headers=headers, json=data)


print('Code:', response.status_code)  # HTTP 상태 코드 출력
print('Header:', json.dumps(response.headers, indent=4, ensure_ascii=False))  # 응답 헤더 출력
print('Body:', json.dumps(response.json(), indent=4, ensure_ascii=False))  # 응답 바디 출력