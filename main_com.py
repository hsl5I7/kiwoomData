import atexit
import os
import sys
import traceback

# 키움 OCX(C:\OpenAPI\KHOpenAPI.ocx)는 COM 인스턴스화 시 같은 폴더의 의존 DLL들을
# 찾아야 하는데, COM은 PATH가 아닌 cwd 기준으로도 DLL을 찾는다. 그래서 OCX 로드
# 전에 cwd 를 C:\OpenAPI 로 옮기고, CSV 출력 경로는 절대 경로로 미리 잡아둔다.
_ORIG_CWD = os.getcwd()
_KIWOOM_DIR = r"C:\OpenAPI"
if os.path.isdir(_KIWOOM_DIR):
    os.environ["PATH"] = _KIWOOM_DIR + os.pathsep + os.environ.get("PATH", "")
    if hasattr(os, "add_dll_directory"):
        try:
            os.add_dll_directory(_KIWOOM_DIR)
        except OSError:
            pass
    os.chdir(_KIWOOM_DIR)

from PyQt5.QtWidgets import QApplication

from kiwoom import KiwoomCOM
from to_csv import save_to_csv


if __name__ == "__main__":
    stk_cd = '005930'
    end_date = '20160430'

    final_csv = os.path.join(_ORIG_CWD, f'{stk_cd}_1min.csv')
    partial_csv = os.path.join(_ORIG_CWD, f'{stk_cd}_1min.partial.csv')

    print(f"[설정] 종목 {stk_cd}, 종료일 {end_date}", flush=True)
    print(f"[설정] 부분 저장 → {partial_csv}", flush=True)
    print(f"[설정] 최종 출력 → {final_csv}", flush=True)

    app = QApplication(sys.argv)
    kiwoom = KiwoomCOM()

    # 비정상 종료(예외/Ctrl+C/Qt 종료) 시에도 부분 데이터 저장 시도
    def _emergency_flush():
        try:
            kiwoom.flush_partial(partial_csv)
        except Exception:
            pass
    atexit.register(_emergency_flush)
    app.aboutToQuit.connect(_emergency_flush)

    kiwoom.login()

    try:
        bars = kiwoom.get_1min_bars(
            stk_cd,
            end_date=end_date,
            partial_csv_path=partial_csv,
            save_every=5,
            tr_timeout_ms=90000,
        )
    except KeyboardInterrupt:
        print("\n[중단] Ctrl+C — 부분 저장만 하고 종료", flush=True)
        kiwoom.flush_partial(partial_csv)
        sys.exit(130)
    except Exception:
        print("\n[예외 발생]", flush=True)
        traceback.print_exc()
        kiwoom.flush_partial(partial_csv)
        raise

    saved_path = save_to_csv(bars, filename=final_csv)
    print(f"\n총 {len(bars)}행 저장됨 → {saved_path}", flush=True)
