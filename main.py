'''
데이터 저장
api 호출해서 데이터 불러오기

'''
from au10001 import get_token
from ka10080 import request_chart

token='CnTse3EGwA3ZOqoEmzwL9kzy-6Fp3pVBr8jjkD7e9-ApCfpGpPHokL2rz6qSh9FCfwzZrE8HOkB3eCe_Dqy0Gw'

# chart1min={
#     "039490": {
#         'stk_cd': '039490', # 종목코드
#         'stk_min_pole_chart_qry': [], # 주식분봉차트조회
#         'cur_prc': str, # 현재가
#         'trde_qty': str, # 거래량
#         'cntr_tm': str, # 체결시간
#         'open_pric': str, # 시가
#         'high_pric': str, # 고가
#         'low_pric': str, # 저가
#         'pred_pre': str, # 전일대비 (현재가-전일종가)
#         'pred_pre_sig': str, # 전일대비 기호 (1: 상한가, 2: 상승, 3: 보합, 4: 하한가, 5: 하락)

# }