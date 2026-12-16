"""Shared tri-lingual labels for the product catalog (EN / zh-TW / JA)."""


class T(dict):
    """A tri-lingual string: T(en, zh, ja)."""

    def __init__(self, en, zh, ja):
        super().__init__(en=en, zh=zh, ja=ja)


def t(x, lang):
    if isinstance(x, T):
        return x[lang]
    return x


# Column / row labels
WL = T("Wavelength", "波長", "波長")
CWL = T("Center wavelength", "中心波長", "中心波長")
POW = T("Output power", "輸出功率", "出力")
POWS = T("Available output power", "可選輸出功率", "出力ラインアップ")
MODE = T("Operating mode", "工作模式", "動作モード")
FIB = T("Fiber core", "光纖芯徑", "ファイバーコア径")
ITH = T("Threshold current", "閾值電流", "しきい値電流")
RATE = T("Data rate", "傳輸速率", "伝送速度")
SIZE = T("Dimensions", "尺寸", "寸法")
COND = T("Substrate thermal conductivity", "基板熱導率", "基板熱伝導率")
SOLDER = T("AuSn solder composition", "金錫焊料組成", "AuSn はんだ組成")
PARAM = T("Parameter", "參數", "項目")
VALUE = T("Value", "數值", "数値")
MAT = T("Material", "材質", "材質")
SQ = T("Surface quality", "表面品質", "表面品質")
OPWL = T("Operating wavelength", "工作波長", "使用波長")
IL = T("Insertion loss", "插入損耗", "挿入損失")
RL = T("Return loss", "回波損耗", "反射減衰量")
PDL = T("Polarization-dependent loss", "偏振相關損耗", "偏波依存損失")
COAT = T("Coating", "鍍膜", "コーティング")
DIA = T("Diameter", "直徑", "直径")
OPT = T("Operating temperature", "工作溫度", "動作温度")
STT = T("Storage temperature", "儲存溫度", "保存温度")
DMG = T("Laser damage threshold", "雷射損傷閾值", "レーザー損傷しきい値")
ER = T("Extinction ratio", "消光比", "消光比")
CA = T("Clear aperture", "通光孔徑", "有効径")
FLAT = T("Surface flatness", "表面平整度", "面精度")
CUSTOM = T("Customizable", "可客製", "カスタム対応")
ONREQ = T("Specifications on request", "規格洽詢", "仕様はお問い合わせください")
AVAIL = T("Available on request", "依需求提供", "ご要望に応じて対応")
OPTIONAL = T("optional", "選配", "オプション")
CHIP_TRAY = T(
    "Chips in a carrier tray (tray slot numbers are not part numbers)",
    "晶片置於承載盤中（盤上數字為格位編號）",
    "キャリアトレイ内のチップ（トレイ上の数字は位置番号）",
)

# Page UI strings
UI = {
    "home": T("Home", "首頁", "ホーム"),
    "products": T("Products", "產品", "製品情報"),
    "select": T("Select a type", "選擇型式", "タイプを選択"),
    "select_lead": T(
        "Choose the type that matches your application to see its specifications, or send us your requirements.",
        "請選擇符合應用的型式查看規格，或直接告訴我們您的需求。",
        "用途に合うタイプを選ぶと仕様を確認できます。要件をそのままお送りいただくこともできます。",
    ),
    "specs": T("Specifications", "規格", "仕様"),
    "overview": T("Overview by type", "各型式概覽", "タイプ別の概要"),
    "features": T("Features", "特點", "特長"),
    "apps": T("Typical applications", "典型應用", "代表的な用途"),
    "quote": T("Request a quote for this product", "就此產品詢價", "この製品について見積を依頼する"),
    "view": T("View details", "查看細節", "詳細を見る"),
    "back": T("Back to", "返回", "戻る："),
    "others": T("Other types in this family", "同系列其他型式", "同シリーズの他のタイプ"),
    "line": T("Product line", "產品線", "製品ライン"),
    "family_photo": T(
        "Representative photo of this product family",
        "同系列代表照片",
        "同シリーズの代表写真",
    ),
    "no_photo": T("Photo available on request", "照片可另行提供", "写真はご要望に応じてご提供します"),
    "note": T(
        "Values are for reference only. Final specifications are confirmed per order; contact us.",
        "數值僅供參考，最終規格依訂單確認，歡迎洽詢。",
        "数値は参考値です。最終仕様は案件ごとに確認しますので、お問い合わせください。",
    ),
    "note_onreq": T(
        "Specifications for this item are provided on request. Tell us your wavelength, power, package and application, and we will confirm a suitable configuration.",
        "此品項規格採洽詢方式提供。請告知波長、功率、封裝與應用，我們將協助確認合適的配置。",
        "本品の仕様はお問い合わせに応じてご案内します。波長、出力、パッケージ、用途をお知らせいただければ、適した構成を確認します。",
    ),
    "more_custom": T(
        "Other wavelengths, power levels and configurations may be available; please ask.",
        "其他波長、功率與配置亦可洽詢。",
        "その他の波長・出力・構成もお問い合わせください。",
    ),
    "types_n": T("{n} types", "{n} 種型式", "{n} タイプ"),
    "see_types": T("Types", "型式", "タイプ"),
}

LINES = {
    "chips-pumps": T("Semiconductor Laser Chips & Pump Modules", "半導體雷射晶片與泵浦模組", "半導体レーザーチップ・ポンプモジュール"),
    "laser-systems": T("Laser Systems & Light Sources", "雷射系統與光源", "レーザーシステム・光源"),
    "fiber-optics": T("Fiber Lenses & Precision Micro-Optics", "光纖透鏡與精密微光學", "ファイバーレンズ・精密マイクロ光学"),
    "packaging-test": T("Optoelectronic Packaging & Test Equipment", "光電封裝與測試設備", "光電子パッケージング・試験装置"),
    "pre-owned": T("Pre-owned Products", "二手商品", "中古品"),
}
