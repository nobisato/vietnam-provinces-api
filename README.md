# API đơn vị hành chính Việt Nam (34 tỉnh, thành)

Bộ dữ liệu JSON miễn phí về đơn vị hành chính Việt Nam **sau sáp nhập**, dùng cho form chọn địa chỉ, chuẩn hóa địa chỉ, thống kê theo địa bàn...

- **34** tỉnh, thành phố (25 tỉnh, 9 thành phố)
- **3321** đơn vị cấp xã (2599 xã, 709 phường, 13 đặc khu)
- **2 cấp**: Tỉnh/Thành phố → Phường/Xã/Đặc khu (không còn cấp Quận/Huyện)
- Dữ liệu lấy ngày **09/12/2026**
- File JSON tĩnh: không cần server, không cần database, không cần API key, gọi được trực tiếp từ trình duyệt (có CORS)

## Mục lục

- [Dùng nhanh](#dùng-nhanh)
- [Danh sách API](#danh-sách-api)
- [Định dạng dữ liệu](#định-dạng-dữ-liệu)
- [Tích hợp vào dự án](#tích-hợp-vào-dự-án)
- [Tự host dữ liệu](#tự-host-dữ-liệu)
- [Cố định phiên bản](#cố-định-phiên-bản)
- [Cập nhật dữ liệu](#cập-nhật-dữ-liệu)
- [Khác gì so với dữ liệu cũ (63 tỉnh, 3 cấp)](#khác-gì-so-với-dữ-liệu-cũ-63-tỉnh-3-cấp)
- [Nguồn dữ liệu](#nguồn-dữ-liệu)
- [Miễn trừ trách nhiệm](#miễn-trừ-trách-nhiệm)
- [Tác giả](#tác-giả)

## Dùng nhanh

Mở thử trên trình duyệt hoặc gọi bằng `curl`:

```bash
# Danh sách 34 tỉnh, thành phố
curl https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api/provinces.json

# Danh sách phường, xã của Quảng Ninh (mã 22)
curl https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api/province/22.json
```

## Danh sách API

Địa chỉ gốc (BASE):

```
https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api
```

| Đường dẫn | Chức năng |
| --- | --- |
| `/provinces.json` | Danh sách 34 Tỉnh / Thành phố |
| `/province/{code}.json` | Danh sách Phường / Xã / Đặc khu của một tỉnh, `{code}` là mã tỉnh (ví dụ `01`, `22`, `79`) |
| `/full.json` | Toàn bộ dữ liệu trong một file (khoảng 1 MB): mỗi tỉnh kèm mảng `wards` |

Có thể dùng một trong hai địa chỉ gốc, nội dung giống hệt nhau:

| Nguồn | BASE |
| --- | --- |
| jsDelivr CDN (khuyên dùng) | `https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api` |
| GitHub raw | `https://raw.githubusercontent.com/nobisato/vietnam-provinces-api/main/api` |

Lưu ý:

- Tất cả là file tĩnh nên chỉ hỗ trợ `GET`, và đường dẫn **phải có đuôi `.json`**.
- Mã tỉnh giữ nguyên số `0` ở đầu: dùng `01.json`, không phải `1.json`.
- Gọi mã không tồn tại sẽ nhận HTTP `404` (không có JSON báo lỗi).
- Không có tìm kiếm phía server. Cần tìm theo tên thì tải `full.json` rồi lọc phía client (xem ví dụ Node.js bên dưới).

## Định dạng dữ liệu

Mọi file đều có dạng chung: `error_code` bằng `0` nghĩa là thành công, `data` chứa kết quả, `message` là thông báo đi kèm.

### `provinces.json`

```json
{
  "error_code": 0,
  "data": [
    {
      "name": "Hà Nội",
      "slug": "ha-noi",
      "type": "thanh-pho",
      "name_with_type": "Thành phố Hà Nội",
      "code": "01"
    },
    {
      "name": "Cao Bằng",
      "slug": "cao-bang",
      "type": "tinh",
      "name_with_type": "Tỉnh Cao Bằng",
      "code": "04"
    }
  ],
  "message": "Lấy danh sách Tỉnh, Thành Phố thành công"
}
```

### `province/{code}.json`

Thông tin của tỉnh nằm trong trường `province`.

```json
{
  "error_code": 0,
  "data": [
    {
      "name": "Hà Tu",
      "type": "phuong",
      "slug": "ha-tu",
      "name_with_type": "Phường Hà Tu",
      "path": "Hà Tu, Quảng Ninh",
      "path_with_type": "Phường Hà Tu, Thành phố Quảng Ninh",
      "code": "06652",
      "parent_code": "22"
    }
  ],
  "province": {
    "name": "Quảng Ninh",
    "slug": "quang-ninh",
    "type": "thanh-pho",
    "name_with_type": "Thành phố Quảng Ninh",
    "code": "22"
  },
  "message": "Lấy danh sách Phường, Xã thành công #22"
}
```

### `full.json`

Mỗi tỉnh có thêm mảng `wards`, mỗi phần tử có cấu trúc giống `data` của `province/{code}.json`. `updated_at` là ngày lấy dữ liệu.

```json
{
  "error_code": 0,
  "data": [
    {
      "name": "Quảng Ninh",
      "slug": "quang-ninh",
      "type": "thanh-pho",
      "name_with_type": "Thành phố Quảng Ninh",
      "code": "22",
      "wards": [
        {
          "name": "Hà Tu",
          "type": "phuong",
          "slug": "ha-tu",
          "name_with_type": "Phường Hà Tu",
          "path": "Hà Tu, Quảng Ninh",
          "path_with_type": "Phường Hà Tu, Thành phố Quảng Ninh",
          "code": "06652",
          "parent_code": "22"
        }
      ]
    }
  ],
  "updated_at": "2026-12-09",
  "message": "Lấy toàn bộ Tỉnh, Thành Phố kèm Phường, Xã thành công"
}
```

### Ý nghĩa các trường

| Trường | Có ở | Ý nghĩa |
| --- | --- | --- |
| `code` | Tỉnh, Phường/Xã | Mã chính thức của Cục Thống kê. Tỉnh 2 chữ số, phường/xã 5 chữ số. Luôn là **chuỗi** để giữ số `0` ở đầu |
| `name` | Tỉnh, Phường/Xã | Tên không kèm loại hình: `Quảng Ninh`, `Hà Tu` |
| `name_with_type` | Tỉnh, Phường/Xã | Tên đầy đủ: `Thành phố Quảng Ninh`, `Phường Hà Tu` |
| `type` | Tỉnh, Phường/Xã | Loại hình, xem bảng dưới |
| `slug` | Tỉnh, Phường/Xã | Tên không dấu, nối bằng gạch ngang: `quang-ninh`. Slug phường/xã **có thể trùng nhau** giữa các tỉnh, hãy dùng `code` làm khóa |
| `parent_code` | Phường/Xã | Mã tỉnh chứa phường/xã đó |
| `path` | Phường/Xã | `Hà Tu, Quảng Ninh` |
| `path_with_type` | Phường/Xã | `Phường Hà Tu, Thành phố Quảng Ninh` (dùng để hiển thị địa chỉ đầy đủ) |
| `wards` | Tỉnh (chỉ trong `full.json`) | Mảng phường/xã của tỉnh |

Giá trị của `type`:

| Cấp | Giá trị | Nghĩa |
| --- | --- | --- |
| Tỉnh | `tinh` | Tỉnh |
| Tỉnh | `thanh-pho` | Thành phố trực thuộc Trung ương |
| Xã | `phuong` | Phường |
| Xã | `xa` | Xã |
| Xã | `dac-khu` | Đặc khu |

## Tích hợp vào dự án

Luồng thường dùng cho form địa chỉ:

1. Tải `provinces.json` một lần để đổ vào ô chọn Tỉnh/Thành phố.
2. Khi người dùng chọn tỉnh, tải `province/{code}.json` để đổ vào ô chọn Phường/Xã.
3. Lưu `code` của tỉnh và phường/xã vào database (không nên chỉ lưu tên, vì tên có thể đổi).

### HTML + JavaScript thuần

Lưu thành file `.html` và mở bằng trình duyệt là chạy:

```html
<select id="province"><option value="">-- Chọn Tỉnh / Thành phố --</option></select>
<select id="ward" disabled><option value="">-- Chọn Phường / Xã --</option></select>

<script>
  const BASE = 'https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api';
  const provinceEl = document.getElementById('province');
  const wardEl = document.getElementById('ward');

  async function getData(path) {
    const res = await fetch(`${BASE}/${path}`);
    if (!res.ok) throw new Error(`Không tải được ${path}`);
    return (await res.json()).data;
  }

  function fill(select, items, placeholder) {
    select.innerHTML = `<option value="">${placeholder}</option>`;
    for (const item of items) {
      select.add(new Option(item.name_with_type, item.code));
    }
  }

  getData('provinces.json').then((provinces) => {
    fill(provinceEl, provinces, '-- Chọn Tỉnh / Thành phố --');
  });

  provinceEl.addEventListener('change', async () => {
    wardEl.disabled = true;
    fill(wardEl, [], '-- Chọn Phường / Xã --');
    if (!provinceEl.value) return;
    fill(wardEl, await getData(`province/${provinceEl.value}.json`), '-- Chọn Phường / Xã --');
    wardEl.disabled = false;
  });
</script>
```

### React

```jsx
import { useEffect, useState } from 'react';

const BASE = 'https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api';
const getData = (path) => fetch(`${BASE}/${path}`).then((r) => r.json()).then((j) => j.data);

export default function AddressSelect({ onChange }) {
  const [provinces, setProvinces] = useState([]);
  const [wards, setWards] = useState([]);
  const [provinceCode, setProvinceCode] = useState('');
  const [wardCode, setWardCode] = useState('');

  useEffect(() => {
    getData('provinces.json').then(setProvinces);
  }, []);

  useEffect(() => {
    setWards([]);
    setWardCode('');
    if (!provinceCode) return;
    let ignore = false;
    getData(`province/${provinceCode}.json`).then((data) => {
      if (!ignore) setWards(data);
    });
    return () => { ignore = true; };
  }, [provinceCode]);

  useEffect(() => {
    onChange?.({ provinceCode, wardCode });
  }, [provinceCode, wardCode]);

  return (
    <>
      <select value={provinceCode} onChange={(e) => setProvinceCode(e.target.value)}>
        <option value="">-- Chọn Tỉnh / Thành phố --</option>
        {provinces.map((p) => (
          <option key={p.code} value={p.code}>{p.name_with_type}</option>
        ))}
      </select>

      <select value={wardCode} onChange={(e) => setWardCode(e.target.value)} disabled={!wards.length}>
        <option value="">-- Chọn Phường / Xã --</option>
        {wards.map((w) => (
          <option key={w.code} value={w.code}>{w.name_with_type}</option>
        ))}
      </select>
    </>
  );
}
```

### Vue 3

```vue
<script setup>
import { ref, watch, onMounted } from 'vue';

const BASE = 'https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api';
const getData = (path) => fetch(`${BASE}/${path}`).then((r) => r.json()).then((j) => j.data);

const provinces = ref([]);
const wards = ref([]);
const provinceCode = ref('');
const wardCode = ref('');

onMounted(async () => {
  provinces.value = await getData('provinces.json');
});

watch(provinceCode, async (code) => {
  wards.value = [];
  wardCode.value = '';
  if (code) wards.value = await getData(`province/${code}.json`);
});
</script>

<template>
  <select v-model="provinceCode">
    <option value="">-- Chọn Tỉnh / Thành phố --</option>
    <option v-for="p in provinces" :key="p.code" :value="p.code">{{ p.name_with_type }}</option>
  </select>

  <select v-model="wardCode" :disabled="!wards.length">
    <option value="">-- Chọn Phường / Xã --</option>
    <option v-for="w in wards" :key="w.code" :value="w.code">{{ w.name_with_type }}</option>
  </select>
</template>
```

### Node.js

Node 18 trở lên có sẵn `fetch`. Lưu thành file `.mjs` để chạy:

```js
const BASE = 'https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api';

const { data: provinces } = await (await fetch(`${BASE}/full.json`)).json();

// Tra cứu theo mã
const byCode = new Map();
for (const p of provinces) {
  byCode.set(p.code, p);
  for (const w of p.wards) byCode.set(w.code, w);
}
console.log(byCode.get('06652').path_with_type); // Phường Hà Tu, Thành phố Quảng Ninh

// Tìm kiếm theo tên, không phân biệt dấu (dựa vào slug)
const toSlug = (s) =>
  s.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/gi, 'd')
    .toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

const keyword = toSlug('hà tu');
const found = provinces.flatMap((p) => p.wards).filter((w) => w.slug.includes(keyword));
console.log(found.map((w) => w.path_with_type));
```

### PHP / Laravel

PHP thuần:

```php
<?php
$base = 'https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api';

$provinces = json_decode(file_get_contents("$base/provinces.json"), true)['data'];
$wards = json_decode(file_get_contents("$base/province/22.json"), true)['data'];

foreach ($provinces as $p) {
    echo $p['code'] . ' - ' . $p['name_with_type'] . PHP_EOL;
}
```

Laravel, có cache để không gọi lại mỗi request:

```php
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;

function vnProvinces(): array
{
    return Cache::remember('vn.provinces', now()->addDay(), function () {
        return Http::get('https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api/provinces.json')
            ->throw()
            ->json('data');
    });
}

function vnWards(string $provinceCode): array
{
    return Cache::remember("vn.wards.$provinceCode", now()->addDay(), function () use ($provinceCode) {
        return Http::get("https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api/province/$provinceCode.json")
            ->throw()
            ->json('data');
    });
}
```

Nếu muốn đưa vào database, tải `full.json` một lần rồi insert vào 2 bảng `provinces` (khóa chính `code`) và `wards` (khóa chính `code`, khóa ngoại `parent_code`). Nhớ để cột `code` kiểu chuỗi (`CHAR(2)`, `CHAR(5)`), **không dùng kiểu số** vì sẽ mất số `0` ở đầu.

### Python

```python
import json
from urllib.request import urlopen

BASE = "https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@main/api"

def get_data(path):
    with urlopen(f"{BASE}/{path}") as res:
        return json.load(res)["data"]

provinces = get_data("provinces.json")
wards = get_data("province/22.json")

print(len(provinces), "tỉnh thành")
print(wards[0]["path_with_type"])
```

## Tự host dữ liệu

Với hệ thống chạy thật, nên tự giữ một bản dữ liệu thay vì phụ thuộc vào CDN bên ngoài.

**Cách 1 — chép thư mục `api/` vào dự án:**

```bash
git clone https://github.com/nobisato/vietnam-provinces-api.git
cp -r vietnam-provinces-api/api /duong-dan/du-an-cua-ban/public/
```

Sau đó gọi `/api/provinces.json` trên chính domain của bạn.

**Cách 2 — fork repo và bật GitHub Pages:**

1. Bấm **Fork** trên GitHub.
2. Vào **Settings → Pages**, chọn nguồn là nhánh `main`, thư mục `/ (root)`.
3. Gọi `https://<tên-bạn>.github.io/vietnam-provinces-api/api/provinces.json`.

**Cách 3 — Nginx:**

```nginx
location /api/ {
    alias /var/www/vietnam-provinces-api/api/;
    add_header Access-Control-Allow-Origin *;
    charset utf-8;
}
```

## Cố định phiên bản

Link dùng `@main` luôn trỏ tới dữ liệu mới nhất. Khi đơn vị hành chính thay đổi, dữ liệu trong link cũng đổi theo. Nếu hệ thống của bạn cần dữ liệu **không tự thay đổi**, hãy thay `@main` bằng mã commit:

```
https://cdn.jsdelivr.net/gh/nobisato/vietnam-provinces-api@<mã-commit>/api/provinces.json
```

jsDelivr cache link theo nhánh tối đa khoảng 12 giờ, nên sau khi repo cập nhật, link `@main` có thể chậm vài giờ mới có dữ liệu mới.

## Cập nhật dữ liệu

Cần Python 3, không cần cài thêm thư viện:

```bash
python3 build.py
```

Script sẽ:

1. Gọi web service của Cục Thống kê (`DMDVHC.asmx`) để lấy danh mục có hiệu lực **đến ngày chạy script**.
2. Chuẩn hóa tên (viết hoa tiền tố, bỏ khoảng trắng thừa), sinh `slug`, `path`.
3. Ghi đè toàn bộ thư mục `api/`.

Sau đó commit và push là dữ liệu trên link được cập nhật.

## Khác gì so với dữ liệu cũ (63 tỉnh, 3 cấp)

- Từ 63 xuống còn **34** tỉnh, thành phố.
- **Không còn cấp Quận/Huyện**: không có API `district`, và `province/{code}.json` trả về thẳng danh sách Phường/Xã.
- `parent_code` của Phường/Xã là **mã tỉnh** (trước đây là mã quận/huyện).
- `path` và `path_with_type` chỉ còn 2 phần: `Phường/Xã, Tỉnh`.
- Có thêm loại `dac-khu` (Đặc khu); không còn các loại `thi-tran`, `quan`, `huyen`, `thi-xa`.
- Địa chỉ lưu theo đơn vị cũ **không tự khớp sang đơn vị mới**: nhiều phường/xã đã sáp nhập hoặc đổi tên. Để chuyển đổi, tham khảo bảng chuyển đổi ĐVHC mới-cũ của Cục Thống kê tại trang nguồn bên dưới.

## Nguồn dữ liệu

Toàn bộ dữ liệu được lấy tự động từ **Danh mục đơn vị hành chính Việt Nam** của **Cục Thống kê**:

- Trang tra cứu: https://danhmuchanhchinh.nso.gov.vn
- Web service: https://danhmuchanhchinh.nso.gov.vn/DMDVHC.asmx

Mã (`code`), tên đơn vị và loại hình lấy theo nguồn; tên chỉ được chuẩn hóa cách viết hoa tiền tố và khoảng trắng. Các trường `name`, `slug`, `type`, `path`, `path_with_type` do script `build.py` sinh ra từ dữ liệu gốc.

Ngày lấy dữ liệu của bản hiện tại: **09/12/2026** (xem trường `updated_at` trong `full.json`).

## Miễn trừ trách nhiệm

- Đây là dự án **cá nhân, phi chính thức**, không thuộc và không được bảo trợ bởi Cục Thống kê hay bất kỳ cơ quan nhà nước nào.
- Dữ liệu được cung cấp **"nguyên trạng"**, không có bất kỳ bảo đảm nào về tính chính xác, đầy đủ hay cập nhật. Dữ liệu có thể sai lệch do lỗi ở nguồn, lỗi trong quá trình xử lý, hoặc do đơn vị hành chính thay đổi sau ngày lấy dữ liệu.
- Dữ liệu **không có giá trị pháp lý**. Với các nghiệp vụ cần độ chính xác tuyệt đối (hồ sơ pháp lý, thuế, hộ tịch, đất đai...), hãy đối chiếu với nguồn chính thức của cơ quan nhà nước.
- Tác giả **không chịu trách nhiệm** về bất kỳ thiệt hại nào phát sinh từ việc sử dụng dữ liệu hoặc mã nguồn trong repo này.
- Link CDN (jsDelivr, GitHub) là dịch vụ của bên thứ ba, **không có cam kết về thời gian hoạt động**. Hệ thống quan trọng nên [tự host dữ liệu](#tự-host-dữ-liệu).
- Dữ liệu gốc thuộc về Cục Thống kê.

Phát hiện dữ liệu sai? Vui lòng tạo [issue](https://github.com/nobisato/vietnam-provinces-api/issues).

## Tác giả

**nobisato** — https://github.com/nobisato
