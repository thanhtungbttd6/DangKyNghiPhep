"""Chụp mọi màn hình với dữ liệu mẫu: ``python -m dangkynghiphep.cong_cu.chup_giao_dien [thư mục] [rộng] [cao]``."""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path


def main() -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ["NGHIPHEP_TAT_AM_THANH"] = "1"
    os.environ["NGHIPHEP_THU_MUC_DU_LIEU"] = tempfile.mkdtemp()
    from dangkynghiphep.bao_cao import giay_in, ma_qr
    from dangkynghiphep.du_lieu.so_mau import mo_so
    from dangkynghiphep.giao_dien import don_nghi
    from dangkynghiphep.giao_dien.cua_so_chinh import PHAN_HE, CuaSoChinh
    from dangkynghiphep.ung_dung import tao_app

    dich = Path(sys.argv[1] if len(sys.argv) > 1 else "anh-giao-dien")
    dich.mkdir(parents=True, exist_ok=True)
    app = tao_app()
    kho = mo_so("mau", True)
    cs = CuaSoChinh(kho)
    cs.resize(int(sys.argv[2]) if len(sys.argv) > 2 else 1440, int(sys.argv[3]) if len(sys.argv) > 3 else 900)
    cs.show()

    def chup(ten: str, w=None) -> None:
        for _ in range(6):
            app.processEvents()
        (w or cs).grab().save(str(dich / f"{ten}.png"))

    for i, (ma, *_) in enumerate(PHAN_HE, 1):
        cs.mo(ma, False)
        if ma == "dang_ky":
            chup("02a-dang-ky-trong")
            cs.man_hinh[ma].chon(kho.cac_quan_nhan()[9]["id"])
        if ma == "quet_ma":
            cs.man_hinh[ma].xem_ma(kho.cac_don(("dang_nghi",))[0]["ma"])
            cs.man_hinh[ma]._ve_tram("http://192.168.1.20:8765/Ab3dE_9k")
        chup(f"{i:02d}-{ma.replace('_', '-')}")
        if ma == "so_theo_doi":
            cs.man_hinh[ma]._doi_kieu("lich")
            chup("04b-lich-thang")
    for ten, tt in (("09-chi-tiet-cho-duyet", ("cho_chi_huy",)), ("10-chi-tiet-dang-nghi", ("dang_nghi",))):
        hop = don_nghi.ChiTietDon(cs, kho, kho.cac_don(tt)[0]["id"])
        hop.show()
        hop.setWindowOpacity(1)
        chup(ten, hop)
        hop.close()
    d = kho.cac_don(("da_duyet",))
    chup("11-giay-nghi-phep", don_nghi._XemGiay(next(x for x in d if x["loai"] == "phep"), kho))
    chup("12-giay-tranh-thu", don_nghi._XemGiay(next(x for x in d if x["loai"] == "tranh_thu"), kho))
    giay_in.xuat_the(dich / "the-qr.pdf", kho.cac_quan_nhan()[:12], kho.cai_dat)
    giay_in.xuat_giay_nghi(dich / "giay-nghi.pdf", d[0], kho.cai_dat)
    ma_qr.anh("QN0001").save(str(dich / "ma-qr.png"))
    cs.close()
    kho.dong()
    print(f"Đã chụp vào {dich}/")


if __name__ == "__main__":
    main()
