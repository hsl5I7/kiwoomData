import csv
from pathlib import Path

element_to_kr={
    'stk_cd': '종목코드',
    'tic_scope': '틱범위',
    'upd_stkpc_tp': '수정주가구분',
    'base_dt': '기준일자',
    'stk_min_pole_chart_qry': '주식분봉차트조회',
    'cur_prc': '종목코드',
    'trde_qty': '종목코드',
    'cntr_tm': '종목코드',
    'open_pric': '주식분봉차트조회',
    'high_pric': '종목코드',
    'low_pric': '종목코드',
    'pred_pre': '종목코드',
    'pred_pre_sig': '전일대비 기호',
    'acc_trde_qty': '누적거래량'
}

def save_to_csv(data, filename='output.csv'):
    if not data:
        return
    
    headers = list(data[0].keys())
    #kr_headers = [element_to_kr.get(h, h) for h in headers]
    
    with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.writer(f)
        writer.writerow(headers)  # 헤더 작성
        for row in data:
            writer.writerow([row[h] for h in headers])
    
    return str(Path(filename).resolve())


# # 사용 예시
# if __name__ == '__main__':
#     headers = ['cur_prc', 'trde_qty', 'cntr_tm', 'open_pric', 'high_pric', 'low_pric', 'acc_trde_qty', 'pred_pre', 'pred_pre_sig']
#     data = [...]  # 당신의 데이터

#     file_path = save_to_csv(headers, data, '거래데이터.csv')
#     print(f"저장됨: {file_path}")