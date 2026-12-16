# 崇商科技官網（靜態網站）— 產品線改版預覽

- 語言：English（/）、繁體中文（/zh-tw/）、日本語（/ja/）。舊 /en/ 網址以 _redirects 301 轉到根目錄對應頁。
- 頁面清單（三語各一份）：首頁（index）、產品（products）、流程（process）、關於（about）、詢價（contact）、隱私權政策（privacy）、404。EN 在根目錄，繁中在 /zh-tw/，日文在 /ja/。另有 precision-ceramic-components（EN／ja）。
- 繁中 about / process / contact / privacy / 404（/zh-tw/）：翻譯 Claude，待母語者校對。
- 日文版（/ja/）：翻譯 Claude，尚待 ChatGPT 或母語者校對。
- 隱私權政策以英文版為準；日文頁註明：本ポリシーの解釈に相違がある場合は、英語版が優先されます；繁中頁註明：如內容有出入，以英文版為準。
- 預覽版標記：TBC 小標已自產品頁移除（光纖透鏡研磨與耦合設備改為中性的 Available on request）；隱私權政策的生效日期仍為佔位符，上線當日填入。
- 產品圖均為無品牌示意圖（assets/img/products/），頁面皆標示 Illustrative image。

## 第八輪：產品明細頁（drill-down）

- 產品頁（三語）每個子項目都可點進獨立產品頁；有型式的再往下一層到型式頁。網址：`/products/<品項>`、`/products/<品項>/<型式>`（繁中加 `/zh-tw`、日文加 `/ja`）。每語 36 個品項頁、98 個型式頁，共 402 個檔案。
- 每頁都有：麵包屑、照片（型式沒有自己的照片時沿用品項照，並標示「同系列產品照」）、特長、型式選單、規格表、典型用途、「就此產品詢價」mailto（主旨帶品項／型式名稱）、返回產品線連結、同系列其他型式。
- 規格數字只取自供應商網站與來源摘錄；沒有數字的品項標示「規格洽詢」或「依需求提供」，仍有獨立頁與說明。
- 不出現供應商名稱、logo、料號、系列代號；未列任何認證、產能、交期或客戶名稱。
- 二手 980 nm 資料只在二手商品頁；新品單模光纖耦合模組頁使用新品資料（974／976 nm 等）。
- 新照片在 `assets/img/products/detail/`（1200×900 與 640×480 webp，已去除供應商 logo、料號、QR code、產地字樣，無 EXIF）。第七輪已採用的產品圖未變動。
- 手機版：寬度 ≤820px 時多欄規格表改為卡片排列；≤3 欄的規格表（`.spec.narrow`）維持表格。各頁在 390px 寬度下沒有水平捲動。
- 產生方式：`python3 tools/build_product_pages.py`（見 `tools/README.md`）。會重建全部明細頁，並更新三語 products.html 的連結與 sitemap.xml。
- Vercel 預覽：`vercel.json` 讓 Vercel 支援不加 .html 的網址，並套用與 `_redirects`／`_headers` 相同的轉址與安全標頭；所有頁面另加 `X-Robots-Tag: noindex`，避免預覽網址被搜尋引擎收錄。Vercel 專案的 Root Directory 需設為 `site_preview`。正式站（Cloudflare Pages）仍依 `_redirects`／`_headers`，不讀 `vercel.json`。
