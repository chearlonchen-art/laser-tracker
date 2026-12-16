# 產品明細頁產生器

```
python3 tools/build_product_pages.py
```

- `catalog.py`：品項與型式資料（三語名稱、說明、特長、規格、照片鍵、狀態 sourced／onreq／avail）。
- `catalog_labels.py`：三語欄位名稱與介面文字。
- `source_rows.json`：自供應商網站整理的規格列（已移除型號欄）。由 `catalog.py` 以 `SRC(key, …)` 引用。
- `build_product_pages.py`：產生 `site_preview/products/**`、`site_preview/zh-tw/products/**`、`site_preview/ja/products/**`；在三語 `products.html` 加上子項目連結（可重複執行）；更新 `sitemap.xml`。

修改規則：
- 只能填來源上看得到的數字；沒有就把狀態設為 `onreq`。
- 不可加入供應商名稱、logo、料號、系列代號、認證、產能、交期、客戶名稱。
- 二手 980 nm 數據不可用在新品頁。
- 照片放在 `site_preview/assets/img/products/detail/<key>.webp` 與 `<key>-640.webp`，替代文字寫在 `catalog.py` 的 `ALTS`。
