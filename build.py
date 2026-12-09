#!/usr/bin/env python3
"""Tải danh mục đơn vị hành chính từ Cục Thống kê và sinh các file JSON trong api/.

Chạy: python3 build.py
"""
import json
import re
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

SERVICE = "https://danhmuchanhchinh.nso.gov.vn/DMDVHC.asmx"
OUT = Path(__file__).parent / "api"
TODAY = date.today().strftime("%d/%m/%Y")

# Tiền tố loại hình -> type (giữ kiểu slug như API cũ)
PREFIXES = {
    "Thành phố": "thanh-pho",
    "Tỉnh": "tinh",
    "Phường": "phuong",
    "Xã": "xa",
    "Đặc khu": "dac-khu",
}


def soap(method, **params):
    """Gọi web service, trả về list dict (mỗi dict là một dòng dữ liệu)."""
    args = "".join(f"<{k}>{v}</{k}>" for k, v in params.items())
    body = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/"><soap:Body>'
        f'<{method} xmlns="http://tempuri.org/">{args}</{method}>'
        "</soap:Body></soap:Envelope>"
    )
    req = urllib.request.Request(
        SERVICE,
        data=body.encode("utf-8"),
        headers={
            "Content-Type": "text/xml; charset=utf-8",
            "SOAPAction": f'"http://tempuri.org/{method}"',
            "User-Agent": "Mozilla/5.0",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as res:
        root = ET.fromstring(res.read())
    return [{c.tag: (c.text or "").strip() for c in row} for row in root.iter("TABLE")]


def slugify(text):
    text = text.replace("đ", "d").replace("Đ", "D")
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def split_name(name_with_type):
    """'Tỉnh Quảng Ninh' -> ('Quảng Ninh', 'tinh', 'Tỉnh Quảng Ninh')

    Nguồn có chỗ viết thường tiền tố hoặc thừa khoảng trắng nên chuẩn hóa lại.
    """
    text = " ".join(unicodedata.normalize("NFC", name_with_type).split())
    for prefix, kind in PREFIXES.items():
        if text.lower().startswith(prefix.lower() + " "):
            name = text[len(prefix) + 1:]
            return name, kind, f"{prefix} {name}"
    raise ValueError(f"Không nhận ra loại hình: {name_with_type!r}")


def write(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    provinces = []
    for row in soap("DanhMucTinh", DenNgay=TODAY):
        name, kind, full = split_name(row["TenTinh"])
        provinces.append({
            "name": name,
            "slug": slugify(name),
            "type": kind,
            "name_with_type": full,
            "code": row["MaTinh"],
        })
    provinces.sort(key=lambda p: p["code"])

    full_tree = []
    total = 0
    for p in provinces:
        rows = soap("DanhMucPhuongXa", DenNgay=TODAY, Tinh=p["code"],
                    TenTinh="", QuanHuyen="", TenQuanHuyen="")
        wards = []
        for row in rows:
            name, kind, full = split_name(row["TenPhuongXa"])
            wards.append({
                "name": name,
                "type": kind,
                "slug": slugify(name),
                "name_with_type": full,
                "path": f"{name}, {p['name']}",
                "path_with_type": f"{full}, {p['name_with_type']}",
                "code": row["MaPhuongXa"],
                "parent_code": p["code"],
            })
        wards.sort(key=lambda w: w["code"])
        if not wards:
            raise RuntimeError(f"Không có phường/xã nào cho {p['name_with_type']}")
        total += len(wards)
        print(f"{p['code']} {p['name_with_type']}: {len(wards)}")

        write(OUT / "province" / f"{p['code']}.json", {
            "error_code": 0,
            "data": wards,
            "province": p,
            "message": f"Lấy danh sách Phường, Xã thành công #{p['code']}",
        })
        full_tree.append({**p, "wards": wards})

    write(OUT / "provinces.json", {
        "error_code": 0,
        "data": provinces,
        "message": "Lấy danh sách Tỉnh, Thành Phố thành công",
    })
    write(OUT / "full.json", {
        "error_code": 0,
        "data": full_tree,
        "updated_at": date.today().isoformat(),
        "message": "Lấy toàn bộ Tỉnh, Thành Phố kèm Phường, Xã thành công",
    })
    print(f"Xong: {len(provinces)} tỉnh/thành, {total} phường/xã/đặc khu")


if __name__ == "__main__":
    main()
