"""手刻語意層(人類知識那半邊)。

跟 schema.py 分工:
  schema.py        動態查 information_schema → 機器事實(欄位名/型別,跟 DB 同步)
  semantic_layer.py 手寫維護 → 人類知識(欄位意思/單位/enum/表關係/坑/範例)

這份 dict 之後會跟 schema.py 的輸出一起組進 prompt 給 LLM,
讓它有足夠上下文把中文問題翻成正確的 SQL。

⚠ 維護提醒:這是「手寫的真相」。改 schema(加表/改欄位意義)時要回來同步這份。
"""

SEMANTIC_LAYER = {
    # ───────────────────────────────────────────────────────────
    # 全域知識:跨表都要知道的事(單位、時間、join)
    # ───────────────────────────────────────────────────────────
    "global_notes": {
        "資料來源": "台灣電力公司即時資料。每次抓取產生一組三表快照。",
        "單位混用(最重要)": (
            "本資料庫單位不統一,跨表計算前必須換算:\n"
            "  - curr_load 及 power_snapshots 內各種 *_capacity / *_load 欄位:單位是「萬瓩」(萬瓩 = 10 MW)\n"
            "  - power_source_snapshots / power_unit_snapshots 的 capacity_mw / output_mw:單位是 MW\n"
            "  - 因此計算「某能源出力佔系統負載比例」時,須先把萬瓩 ×10 換成 MW 再比較。"
        ),
        "百分比欄位": "所有 *_rate 欄位是 0-100 的百分數(例:81 代表 81%),不是 0-1 小數。",
        "跨表關聯(join 鍵)": (
            "三表用 fetched_at 相等來 join(同一次抓取的三表 fetched_at 完全相同)。\n"
            "⚠ 不要用 snapshot_id(未建外鍵約束、可靠性未驗證)。\n"
            "⚠ 不要用 publish_time 對齊(主表來自 loadpara 端點、子表來自 genary 端點,"
            "兩者發布時間不同步,可能差約 10 分鐘)。"
        ),
        "時間欄位的坑(重要)": (
            "  - fetched_at:程式抓取時間,UTC,時區標記正確 → join 與時間排序用這個。\n"
            "  - publish_time:台電發布時間。⚠ 已知問題:數值其實是台灣時間(UTC+8),"
            "但目前被誤標為 UTC。做時間範圍查詢若用 publish_time,需注意差 8 小時。"
            "建議時間查詢一律用 fetched_at。"
        ),
        "預估值(fore_*)的時間範圍(重要)": (
            "fore_* 系列(fore_peak_dema_load / fore_maxi_sply_capacity / "
            "fore_peak_resv_* 等)是台電對「當天」最高用電時段的預估"
            "(今日尖峰通常落在午後到傍晚)。\n"
            "⚠ 只代表「今天」,不代表明天或未來任何一天。\n"
            "⚠ 若使用者問「明天/未來會不會缺電、明天尖峰多少」等未來問題,"
            "本資料庫沒有未來資料,應判定為答不了(失敗D),老實說查不到,"
            "不可拿 fore_*(今日預估)冒充未來答案。"
        ),
    },
    # ───────────────────────────────────────────────────────────
    # 各表語意
    # ───────────────────────────────────────────────────────────
    "tables": {
        "power_snapshots": {
            "說明": "系統總覽。每次抓取 1 筆,代表全台電力系統當下的整體狀態。是三表的主表。",
            "粒度": "一次抓取一筆",
            "columns": {
                "id": "主鍵(bigserial)。",
                "fetched_at": "抓取時間(UTC,正確時區)。join 與排序用此欄。",
                "publish_time": "台電發布時間。⚠ 數值為台灣時間但誤標 UTC(見 global_notes)。",
                "curr_load": "當前系統總用電量(負載)。單位「萬瓩」(×10 = MW)。",
                "curr_util_rate": "當前使用率 =(目前用電量 ÷ 供電能力)×100,0-100 百分數。",
                "fore_maxi_sply_capacity": "今日預估最大供電能力。單位萬瓩。",
                "fore_peak_dema_load": "今日預估尖峰負載。單位萬瓩。",
                "fore_peak_resv_capacity": "今日預估尖峰備轉容量。單位萬瓩。",
                "fore_peak_resv_rate": "今日預估尖峰備轉容量率,0-100 百分數。",
                "fore_peak_resv_indicator": (
                    "備轉容量燈號,依台電官方備轉容量率門檻劃分(數值來源:台電官方):\n"
                    "  G 綠燈:備轉容量率 ≥ 10%(供電充裕)\n"
                    "  Y 黃燈:7% ~ 10%(供電吃緊)\n"
                    "  O 橘燈:6% ~ 7%(供電警戒)\n"
                    "  R 紅燈:< 6%(限電警戒)\n"
                    "⚠ 描述燈號含義時只能用上述官方門檻,不可自行推算或合併區間。"
                ),
                "fore_peak_hour_range": "預估尖峰時段(文字,如 '13:00-16:00')。",
                "yday_date": "昨日日期。⚠ yday_* 這組欄位只存「昨天」一天的預算值;若使用者問「更早的某一天/某段期間」,yday_* 無能為力,應改去查時序資料(用 fetched_at 篩時間範圍),不要硬用 yday_*。",
                "yday_maxi_sply_capacity": "昨日最大供電能力。單位萬瓩。",
                "yday_peak_dema_load": "昨日尖峰負載。單位萬瓩。",
                "yday_peak_resv_capacity": "昨日尖峰備轉容量。單位萬瓩。",
                "yday_peak_resv_rate": "昨日尖峰備轉容量率,0-100 百分數。",
                "yday_peak_resv_indicator": "昨日備轉容量燈號(G/Y/O/R)。",
                "real_hr_maxi_sply_capacity": "即時尖峰最大供電能力。單位萬瓩。",
                "real_hr_peak_time": "即時尖峰發生時間。",
                "raw_json": "台電原始 JSON(防禦性儲存,一般查詢不用)。",
            },
        },
        "power_source_snapshots": {
            "說明": "能源別彙總(DWH 加工層)。每次抓取約 12 筆,一筆一種能源別,由機組明細加總而來。",
            "粒度": "一次抓取每種能源別一筆",
            "columns": {
                "id": "主鍵。",
                "snapshot_id": "⚠ 對應主表的概念欄位,但未建外鍵、可靠性未驗證,不要用來 join(用 fetched_at)。",
                "fetched_at": "抓取時間(UTC)。join 用此欄。",
                "publish_time": "台電發布時間(⚠ 時區問題同上;且與主表不同步)。",
                "source_type": (
                    "能源別。格式為「中文(英文)」完整字串。\n"
                    "       這張表每次抓取穩定產生以下 12 種能源別(各為一筆彙總):\n"
                    "         燃氣(LNG)、燃煤(Coal)、燃料油(Fuel Oil)、水力(Hydro)、太陽能(Solar)、\n"
                    "         風力(Wind)、汽電共生(Co-Gen)、儲能(Energy Storage System)、\n"
                    "         儲能負載(Energy Storage System Load)、其它再生能源(Other Renewable Energy)、\n"
                    "         民營電廠-燃煤(IPP-Coal)、民營電廠-燃氣(IPP-LNG)。\n"
                    "       ⚠ 已知髒資料:本表混有極少數「機組名」列(如 台中Gas3&amp;4、麥寮#3),\n"
                    "         這些是雜訊、非能源別。做能源別彙總(尤其加總算佔比)時,\n"
                    "         務必用 IN (上述12種) 圈定範圍,避免把機組雜訊算進分母。\n"
                    "       查單一能源別可用 source_type = '太陽能(Solar)' 或 LIKE '%太陽能%'。"
                ),
                "capacity_mw": "該能源別裝置容量,單位 MW。⚠ 可能為 NULL(如儲能負載)。",
                "output_mw": "該能源別實際出力,單位 MW。⚠ 可能為負(如儲能負載 = 抽電耗能)。",
            },
        },
        "power_unit_snapshots": {
            "說明": "機組明細(ODS 原始層)。每次抓取 150+ 筆,一筆一個發電機組。",
            "粒度": "一次抓取每個機組一筆",
            "columns": {
                "id": "主鍵。",
                "snapshot_id": "⚠ 同上,不要用來 join(用 fetched_at)。",
                "fetched_at": "抓取時間(UTC)。join 用此欄。",
                "publish_time": "台電發布時間(⚠ 時區問題同上;且與主表不同步)。",
                "source_type": "能源別(格式同 source_snapshots 的「中文(英文)」)。",
                "sub_type": "能源子類別。",
                "unit_name": "機組名稱(如 '麥寮#3')。⚠ 部分名稱含 HTML 實體 '&amp;'(代表 '&',如 '台中Gas3&amp;4')。",
                "capacity_mw": "該機組裝置容量,單位 MW。",
                "output_mw": "該機組實際出力,單位 MW。⚠ 可能為 NULL(機組未運轉/未回報);做 MAX/MIN/排序取極值時,需排除 NULL(WHERE output_mw IS NOT NULL)或用 ORDER BY ... DESC NULLS LAST,否則 NULL 會被當成最大擠到最前。",
                "output_ratio": "出力率(output ÷ capacity),0-100 百分數。",
                "note": "備註(文字)。",
            },
        },
    },
    # ───────────────────────────────────────────────────────────
    # 範例問句 → SQL(few-shot 教 LLM 對齊上面的規則)
    # ───────────────────────────────────────────────────────────
    "examples": [
        {
            "question": "現在太陽能的發電量是多少?",
            "sql": (
                "SELECT source_type, output_mw\n"
                "FROM power_source_snapshots\n"
                "WHERE source_type LIKE '%太陽能%'\n"
                "ORDER BY fetched_at DESC\n"
                "LIMIT 1;"
            ),
            "重點": "單表簡單查。source_type 用 LIKE 比對中文關鍵字;取最新一筆用 fetched_at DESC + LIMIT。",
        },
        {
            "question": "最新一次抓取,系統總負載和各能源別出力分別是多少?",
            "sql": (
                "SELECT s.curr_load AS load_萬瓩, src.source_type, src.output_mw\n"
                "FROM power_snapshots s\n"
                "JOIN power_source_snapshots src ON s.fetched_at = src.fetched_at\n"
                "WHERE s.fetched_at = (SELECT MAX(fetched_at) FROM power_snapshots)\n"
                "ORDER BY src.output_mw DESC;"
            ),
            "重點": (
                "跨表 join 用 fetched_at(不是 snapshot_id)。"
                "注意 curr_load 是萬瓩、output_mw 是 MW,若要算佔比須先把 curr_load ×10。"
            ),
        },
        {
            "question": "最新一次抓取,太陽能出力佔系統總負載的百分比是多少?",
            "sql": (
                "SELECT\n"
                "  src.output_mw AS solar_mw,\n"
                "  s.curr_load * 10 AS load_mw,            -- ⚠ curr_load 是萬瓩,×10 換成 MW 才能跟 output_mw 同單位\n"
                "  ROUND(src.output_mw / (s.curr_load * 10) * 100, 2) AS solar_pct\n"
                "FROM power_snapshots s\n"
                "JOIN power_source_snapshots src ON s.fetched_at = src.fetched_at\n"
                "WHERE s.fetched_at = (SELECT MAX(fetched_at) FROM power_snapshots)\n"
                "  AND src.source_type = '太陽能(Solar)';"
            ),
            "重點": (
                "單位換算是最易錯的點:curr_load(萬瓩)必須 ×10 變 MW,才能和 output_mw(MW)相除。\n"
                "        若是算「各能源別佔比」需加總,記得用 src.source_type IN (12種能源別) 圈定,避開機組雜訊。"
            ),
        },
        {
            "question": "目前出力最大的發電機組是哪一台?",
            "sql": (
                "SELECT unit_name, source_type, output_mw\n"
                "FROM power_unit_snapshots\n"
                "WHERE fetched_at = (SELECT MAX(fetched_at) FROM power_unit_snapshots)\n"
                "  AND output_mw IS NOT NULL\n"
                "ORDER BY output_mw DESC\n"
                "LIMIT 1;"
            ),
            "重點": "排序取極值務必排除 NULL:output_mw 可能為 NULL,不過濾的話 DESC 會把 NULL 排到最前、抓到空值。用 WHERE output_mw IS NOT NULL(或 NULLS LAST)。",
        },
    ],
}


def get_report_notes() -> str:  # ← 新增的,放在 dict 後面
    g = SEMANTIC_LAYER["global_notes"]
    return f"{g['單位混用(最重要)']}\n\n{g['百分比欄位']}"
