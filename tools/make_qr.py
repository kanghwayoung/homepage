#!/usr/bin/env python3
"""TEAM 페이지 '네이버폼' QR 이미지 생성(assets/img/form-qr.png).

data/site.json 의 links.naver_form 주소를 그대로 담는다. 폼 주소가 바뀌면 다시 실행.
"""
import json
import os
import qrcode
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = json.load(open(os.path.join(ROOT, "data", "site.json"), encoding="utf-8"))

url = SITE["links"]["naver_form"]
qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=12, border=2)
qr.add_data(url)
qr.make(fit=True)
img = qr.make_image(fill_color="#101828", back_color="white").convert("RGB")
img = img.resize((440, 440), Image.NEAREST)
dst = os.path.join(ROOT, "assets", "img", "form-qr.png")
img.save(dst)
print(url, img.size, os.path.getsize(dst), "bytes")
