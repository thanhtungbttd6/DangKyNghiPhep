"""Chuẩn bị thư viện trong ``.venv`` rồi mở phần mềm. File ``chay.bat`` gọi qua đây.

    python dangkynghiphep/cong_cu/chuan_bi.py [--chi-cai-dat] [tham số của phần mềm]

Chỉ dùng thư viện chuẩn vì chạy trước khi cài gì. Thư viện chỉ tải lần đầu và khi ``requirements.txt`` thay đổi.
Máy không có Internet: chép thư mục ``thu-vien`` (xem README) vào gốc dự án, phần mềm sẽ cài từ đó.
"""

import subprocess
import sys
import venv
from pathlib import Path

GOC = Path(__file__).resolve().parents[2]
VENV = GOC / ".venv"
PYTHON = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
DANH_SACH = GOC / "requirements.txt"
THU_VIEN = GOC / "thu-vien"
DA_CAI = VENV / "da-cai.txt"


def chuan_bi() -> None:
    if not PYTHON.exists():
        print("Đang chuẩn bị lần đầu…", flush=True)
        venv.create(VENV, with_pip=True)
    can = DANH_SACH.read_bytes()
    if DA_CAI.exists() and DA_CAI.read_bytes() == can:
        return
    print("Đang cài thư viện, chỉ làm lần đầu hoặc khi có thay đổi…", flush=True)
    nguon = ["--no-index", "--find-links", THU_VIEN] if THU_VIEN.is_dir() else []
    subprocess.run([PYTHON, "-m", "pip", "install", "--disable-pip-version-check", *nguon, "-r", DANH_SACH], check=True)
    DA_CAI.write_bytes(can)


def main() -> int:
    try:
        chuan_bi()
    except subprocess.CalledProcessError:
        print("Chưa cài được thư viện. Hãy kiểm tra mạng rồi chạy lại.")
        return 1
    ts = sys.argv[1:]
    if "--chi-cai-dat" in ts:
        print("Đã sẵn sàng.")
        return 0
    return subprocess.run([PYTHON, "-m", "dangkynghiphep", *ts], cwd=GOC).returncode


if __name__ == "__main__":
    sys.exit(main())
