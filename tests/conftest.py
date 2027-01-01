import os
from datetime import date

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ["NGHIPHEP_TAT_AM_THANH"] = "1"


@pytest.fixture(autouse=True)
def thu_muc(tmp_path, monkeypatch):
    """Mỗi bài thử một thư mục dữ liệu riêng, không đụng dữ liệu đang dùng."""
    monkeypatch.setenv("NGHIPHEP_THU_MUC_DU_LIEU", str(tmp_path))
    return tmp_path


@pytest.fixture
def kho(thu_muc):
    """Sổ trống có một đại đội, một tiểu đoàn bộ và ba đồng chí tên giả."""
    from dangkynghiphep.du_lieu.kho import Kho
    k = Kho(thu_muc / "thu.db")
    c1, tdb = k.luu_don_vi("Đại đội 1", "c1", True), k.luu_don_vi("Tiểu đoàn bộ", "dbộ", False)
    nam = date.today().year
    for ten, dv, cv in (("nguyễn văn thử", c1, "Đại đội trưởng"), ("Trần Văn Mẫu", c1, "Chính trị viên đại đội"),
                        ("Lê Văn Giả", tdb, "Nhân viên quân y")):
        k.luu_quan_nhan({"ho_ten": ten, "don_vi_id": dv, "chuc_vu": cv, "cap_bac": "Đại uý", "nam_sinh": 1990,
                         "nhap_ngu": f"{nam - 10}-09", "que_quan": "Hà Nam", "so_dien_thoai": "0900 000 001"})
    yield k
    k.dong()


@pytest.fixture
def mau():
    from dangkynghiphep.du_lieu.so_mau import mo_so
    k = mo_so("mau")
    yield k
    k.dong()


@pytest.fixture(scope="session")
def app():
    from dangkynghiphep.ung_dung import tao_app
    return tao_app()
