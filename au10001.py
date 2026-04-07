import requests
import json

APP_KEY='RPtMyS9jVlwwOftzM9dUrEooOPirUDIreXf2lt1Ue2g'
SECRET_KEY='KNnIP1b9J09e5m_483t42qgts4P1BavhcQAAkjDUYKM'
token=''

# 접근토큰 발급
def f_au10001(data):
    # 1. 요청할 API URL
    #host = 'https://mockapi.kiwoom.com' # 모의투자
    host = 'https://api.kiwoom.com' # 실전투자
    endpoint = '/oauth2/token'
    url =  host + endpoint

    # 2. header 데이터
    headers = {
        'Content-Type': 'application/json;charset=UTF-8', # 컨텐츠타입
    }

    # 3. http POST 요청
    response = requests.post(url, headers=headers, json=data)

    # 4. 응답 상태 코드와 데이터 출력
    # print('Code:', response.status_code)
    # print('Header:', json.dumps({key: response.headers.get(key) for key in ['next-key', 'cont-yn', 'api-id']}, indent=4, ensure_ascii=False))
    # print('Body:', json.dumps(response.json(), indent=4, ensure_ascii=False))

    return response.json().get('token')  # JSON 응답을 파싱하여 출력

def get_token():
	# 1. 요청 데이터
    params = {
        'grant_type': 'client_credentials',  # grant_type
        'appkey': APP_KEY,  # 앱키
        'secretkey': SECRET_KEY,  # 시크릿키
    }

    # 2. API 실행
    token = f_au10001(data=params)
    if token:
        return token
    else:
        print('Failed to obtain access token')
        return None
    
# 실행 구간
if __name__ == '__main__':
     token=get_token()
     print('Access Token:', token)
