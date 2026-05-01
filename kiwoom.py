import csv
import ctypes
import os
import time
from ctypes import wintypes

from PyQt5.QAxContainer import QAxWidget
from PyQt5.QtCore import QEventLoop, QTimer


def _preload_kiwoom_ocx():
    """COM 활성화 전에 OCX 와 그 의존 DLL 들을 같은 폴더에서 미리 로드한다.

    COM CoCreateInstance 가 호출하는 LoadLibrary 는 기본 보안 검색 경로만
    쓰기 때문에 C:\\OpenAPI 같은 임의 폴더의 mfc100.dll / OPCommApi.dll 을
    찾지 못한다. LOAD_WITH_ALTERED_SEARCH_PATH 플래그로 OCX 를 절대경로
    로드하면 의존 DLL 도 OCX 폴더 기준으로 해소되어 프로세스 메모리에
    올라가고, 이후 COM 활성화 시 LoadLibrary 가 이미 로드된 모듈을 재사용
    하므로 인스턴스화가 성공한다.
    """
    ocx_path = r"C:\OpenAPI\KHOpenAPI.ocx"
    if not os.path.isfile(ocx_path):
        return False

    LoadLibraryExW = ctypes.windll.kernel32.LoadLibraryExW
    LoadLibraryExW.argtypes = [wintypes.LPCWSTR, wintypes.HANDLE, wintypes.DWORD]
    LoadLibraryExW.restype = wintypes.HMODULE
    LOAD_WITH_ALTERED_SEARCH_PATH = 0x00000008
    h = LoadLibraryExW(ocx_path, None, LOAD_WITH_ALTERED_SEARCH_PATH)
    return bool(h)


_preload_kiwoom_ocx()


KR_TO_EN = {
    '현재가': 'cur_prc',
    '거래량': 'trde_qty',
    '체결시간': 'cntr_tm',
    '시가': 'open_pric',
    '고가': 'high_pric',
    '저가': 'low_pric',
}

CSV_HEADERS = ['cur_prc', 'trde_qty', 'cntr_tm', 'open_pric', 'high_pric', 'low_pric']


def _write_partial_csv(rows, path):
    """cntr_tm 내림차순 정렬해서 utf-8-sig CSV 로 저장."""
    sorted_rows = sorted(rows, key=lambda r: r['cntr_tm'], reverse=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(CSV_HEADERS)
        for r in sorted_rows:
            w.writerow([r.get(h, '') for h in CSV_HEADERS])
    os.replace(tmp, path)


def _read_partial_csv(path):
    """기존 부분 CSV 읽어서 row 리스트 반환."""
    rows = []
    with open(path, 'r', encoding='utf-8-sig') as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append(row)
    return rows


class KiwoomCOM(QAxWidget):
    def __init__(self):
        super().__init__()
        self.setControl("KHOPENAPI.KHOpenAPICtrl.1")
        if not hasattr(self, 'OnEventConnect'):
            raise RuntimeError(
                "KHOPENAPI.KHOpenAPICtrl.1 OCX 로드 실패. "
                "키움 OpenAPI+ 모듈이 설치되어 있는지 확인하세요 "
                "(C:\\OpenAPI\\KHOpenAPI.ocx 가 존재해야 함)."
            )

        self._login_loop = None
        self._tr_loop = None
        self._login_err = None
        self._tr_buffer = []
        self._tr_prev_next = ''
        self._tr_event_received = False

        self.OnEventConnect.connect(self._on_event_connect)
        self.OnReceiveTrData.connect(self._on_receive_tr_data)
        self.OnReceiveMsg.connect(self._on_receive_msg)

    def login(self):
        ret = self.dynamicCall("CommConnect()")
        if ret != 0:
            raise RuntimeError(f"CommConnect 실패: {ret}")
        self._login_loop = QEventLoop()
        self._login_loop.exec_()
        if self._login_err == 0:
            print("로그인 성공", flush=True)
        else:
            raise RuntimeError(f"로그인 실패: err_code={self._login_err}")

    def _on_event_connect(self, err_code):
        self._login_err = err_code
        if self._login_loop is not None:
            self._login_loop.exit()

    def _on_receive_msg(self, screen_no, rqname, trcode, msg):
        # 서버 메시지 (rate limit, error 등) — 디버깅에 도움
        print(f"[OnReceiveMsg] scr={screen_no} rq={rqname} tr={trcode} msg={msg}", flush=True)

    def _on_receive_tr_data(self, screen_no, rqname, trcode, record_name, prev_next, *args):
        cnt = self.dynamicCall("GetRepeatCnt(QString, QString)", trcode, rqname)
        rows = []
        for i in range(cnt):
            row = {}
            for kr, en in KR_TO_EN.items():
                val = self.dynamicCall(
                    "GetCommData(QString, QString, int, QString)",
                    trcode, rqname, i, kr,
                )
                row[en] = val.strip() if isinstance(val, str) else val
            rows.append(row)

        self._tr_buffer = rows
        self._tr_prev_next = str(prev_next).strip()
        self._tr_event_received = True
        if self._tr_loop is not None:
            self._tr_loop.exit()

    def flush_partial(self, partial_csv_path):
        """비정상 종료 시 호출. 현재 누적 데이터를 부분 CSV 로 즉시 저장."""
        rows = getattr(self, '_current_all_rows', None)
        if not partial_csv_path or not rows:
            return
        try:
            _write_partial_csv(rows, partial_csv_path)
            print(f"[flush] {len(rows)}행 → {partial_csv_path}", flush=True)
        except Exception as e:
            print(f"[flush] 실패: {e}", flush=True)

    def get_1min_bars(self, stk_cd, end_date, tick='1', adj='1', sleep_sec=3.6,
                      partial_csv_path=None, save_every=5, tr_timeout_ms=90000):
        """
        partial_csv_path: 부분 진행 CSV 경로 (절대경로 권장).
                          존재하면 그걸 읽어 resume.
        save_every: N 호출마다 부분 CSV 저장 (기본 5).
        tr_timeout_ms: TR 응답 대기 timeout. 초과 시 같은 prev_next 로 재시도.

        참고: 같은 화면번호로 TR 을 반복 호출하면 OCX 내부 상태가 누적되어
        수십~수백 회 후 프로세스가 silently 죽을 수 있어, 호출마다 화면번호를
        1000~1199 사이에서 회전시킨다.
        """
        seen = set()
        all_rows = []
        self._current_all_rows = all_rows  # flush_partial 에서 참조

        # Resume — 기존 부분 CSV 로드
        if partial_csv_path and os.path.isfile(partial_csv_path):
            try:
                existing = _read_partial_csv(partial_csv_path)
                for r in existing:
                    key = r.get('cntr_tm', '')
                    if key and key not in seen:
                        seen.add(key)
                        all_rows.append(r)
                if all_rows:
                    oldest = min(r['cntr_tm'] for r in all_rows)
                    newest = max(r['cntr_tm'] for r in all_rows)
                    print(
                        f"[Resume] 기존 {len(all_rows)}행 로드 "
                        f"(가장 오래된 {oldest}, 가장 최신 {newest})",
                        flush=True,
                    )
                    print(
                        "  opt10080 은 항상 현재 기준으로 역순 조회하므로, "
                        "이미 가진 구간을 재요청해 가며 진행합니다 (중복은 자동 dedup).",
                        flush=True,
                    )
            except Exception as e:
                print(f"[Resume] 부분 CSV 읽기 실패 ({e}), 처음부터 시작", flush=True)
                seen.clear()
                all_rows.clear()

        prev_next = 0
        call_no = 0
        consecutive_timeouts = 0

        while True:
            self.dynamicCall("SetInputValue(QString, QString)", "종목코드", stk_cd)
            self.dynamicCall("SetInputValue(QString, QString)", "틱범위", tick)
            self.dynamicCall("SetInputValue(QString, QString)", "수정주가구분", adj)

            screen_no = f"{1000 + (call_no % 200):04d}"  # 1000~1199 회전
            ret = self.dynamicCall(
                "CommRqData(QString, QString, int, QString)",
                "opt10080_req", "opt10080", prev_next, screen_no,
            )
            if ret != 0:
                wait = sleep_sec * 2
                print(f"[경고] CommRqData 반환 {ret}, {wait}초 대기 후 재시도", flush=True)
                time.sleep(wait)
                continue

            self._tr_buffer = []
            self._tr_prev_next = ''
            self._tr_event_received = False
            self._tr_loop = QEventLoop()
            QTimer.singleShot(tr_timeout_ms, self._tr_loop.quit)
            self._tr_loop.exec_()
            self._tr_loop = None

            if not self._tr_event_received:
                consecutive_timeouts += 1
                wait = sleep_sec * 4
                print(
                    f"[경고] TR 이벤트 timeout ({tr_timeout_ms/1000:.0f}초, "
                    f"연속 {consecutive_timeouts}회). {wait}초 대기 후 같은 요청 재시도.",
                    flush=True,
                )
                if partial_csv_path and all_rows:
                    _write_partial_csv(all_rows, partial_csv_path)
                    print(f"  부분 저장 → {partial_csv_path} ({len(all_rows)}행)", flush=True)
                if consecutive_timeouts >= 5:
                    print("[중단] 연속 5회 timeout. 부분 데이터 보존하고 종료.", flush=True)
                    break
                time.sleep(wait)
                continue
            consecutive_timeouts = 0

            rows = self._tr_buffer
            call_no += 1

            if not rows:
                print(f"[호출 {call_no}] 0행 — 빈 응답, 종료", flush=True)
                break

            new_rows = [r for r in rows if r.get('cntr_tm') and r['cntr_tm'] not in seen]
            for r in new_rows:
                seen.add(r['cntr_tm'])
                all_rows.append(r)

            oldest = rows[-1]['cntr_tm']
            print(
                f"[호출 {call_no}] 받음 {len(rows)}행 (신규 {len(new_rows)}) / "
                f"누적 {len(all_rows)}행 / 가장 오래된 {oldest}",
                flush=True,
            )

            # 주기적 저장
            if partial_csv_path and call_no % save_every == 0:
                try:
                    _write_partial_csv(all_rows, partial_csv_path)
                    print(f"  → 부분 저장 ({len(all_rows)}행)", flush=True)
                except Exception as e:
                    print(f"  부분 저장 실패: {e}", flush=True)

            if oldest[:8] <= end_date:
                print(f"가장 오래된 날짜 {oldest[:8]} <= {end_date}, 종료", flush=True)
                break

            if self._tr_prev_next != '2':
                print(f"prev_next={self._tr_prev_next!r} (≠ '2'), 연속조회 종료", flush=True)
                break

            prev_next = 2
            time.sleep(sleep_sec)

        # 최종 부분 저장
        if partial_csv_path and all_rows:
            try:
                _write_partial_csv(all_rows, partial_csv_path)
            except Exception as e:
                print(f"최종 부분 저장 실패: {e}", flush=True)

        filtered = [r for r in all_rows if r['cntr_tm'][:8] >= end_date]
        filtered.sort(key=lambda r: r['cntr_tm'], reverse=True)
        return filtered
