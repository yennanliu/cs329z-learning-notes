<!-- translated-from: field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md @ 04e7af848768839a39ac4a52f5905c16a52c5e50 -->
<a id="two-stage-intent-routing-and-dynamic-tool-gating-in-a-production-travel-agent"></a>

# 正式上線旅遊代理人中的兩階段意圖路由與動態工具閘控

**貢獻者：** [@tyrantpiper](https://github.com/tyrantpiper)

**來源類型：** 在正式環境中設計、實作並營運一個即時行動旅遊助理執行框架（harness）的第一手經驗（[Tabiji](https://github.com/tyrantpiper/tabiji)，固定的實作 commit 為 [`4603b22`](https://github.com/tyrantpiper/tabiji/commit/4603b22c6a261cc4ae5542882b2f91131874d786)）；引用的程式碼與基準測試數字來自實際的 FastAPI 後端 repository 與工作階段遙測資料。

**證據基礎：** 固定版本的程式碼、一份上線前的合成基準測試（benchmark），以及貢獻者回報的 2026 年 9 月至 10 月正式環境遙測資料。各組樣本與部署／目標設定彼此不同；這些比較並不是條件匹配的 A/B 試驗。

**課程連結：** [學習與選擇工具](../concepts/learning-and-selecting-tools.md)；[工作流程與代理人](../concepts/workflows-vs-agents.md)；[代理人執行框架設計](../concepts/agent-harness-design.md)；[評估工具使用](../concepts/evaluating-tool-use.md)；[預填、解碼與 KV 快取](../concepts/prefill-decode-and-kv-cache.md)；[結構化輸出與驗證](../concepts/structured-output-and-validation.md)；[第 4 講：工具使用](../lectures/04-tool-use.md)；[第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148)

---

<a id="case-and-context"></a>

## 案例與背景

<a id="the-system-and-who-built-it"></a>

### 系統與建構者

我為 **Tabiji** 建構並營運其 AI 旅遊執行框架。Tabiji 是一個開源、離線優先的漸進式網頁應用程式（Progressive Web App），專為多日旅行設計。系統以 Next.js 16 前端搭配 Python 3.11+ / FastAPI 後端，協調旗艦級推理模型與較小的主力模型，以達成次秒級的回應。

這個旅遊助理處理四個不同的運作領域：

1. **行程修改**：在多日時間軸上插入、重新排序與刪除有時段的 POI。
2. **支出記帳**：解析多語言收據，並把多幣別旅遊支出（JPY、TWD、USD、EUR）記錄到目前的預算中。
3. **即時事實查核與網路研究**：查詢即時交通時刻表、即時天氣警報與官方營業時間。
4. **對話式指引**：文化背景、飲食翻譯，以及一般性的行程評論。

這個執行框架必須解決的核心工程問題，是**延遲（latency）關鍵的行動裝置上的工具超載**。旅客走在東京或京都的街上時，期待在一秒內得到答案。如果代理人（agent）每一輪都載入所有可能的工具 schema，它在產生第一個字之前就要付出巨大的延遲代價，而且在使用者只是隨口問問時，也經常觸發會改變狀態的工具。

這篇筆記記錄了一個天真的單體式工具架構如何失敗，以及我們為了取代它而建構的兩階段混合路由器。

---

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="the-naive-failure-monolithic-toolsets-and-tool-confusion"></a>

### 天真做法的失敗：單體式工具集與工具混淆

在第一個版本中，我們照著標準框架教學做：定義所有工具，把它們打包成單一清單（`ALL_CHAT_TOOLS`），並在每一則訊息時都傳給模型的 chat completions 呼叫。

這個打包的工具集包含定義在 `backend/services/model_manager.py` 中的 6 個正式環境 schema：

- `add_itinerary_item`（巢狀子項目、經緯度座標、交通方式與類別 schema：約 980 tokens／3,939 字元）
- `remove_itinerary_item`（地點名稱、第幾天與目標項目 ID：約 180 tokens／719 字元）
- `add_expense`（金額、幣別代碼、付款方式、類別與明細項目：約 530 tokens／2,117 字元）
- `search_web`（多供應商即時搜尋查詢與網站篩選：約 150 tokens／611 字元）
- `fetch_webpage`（以 CSS 選擇器定位的乾淨 markdown 擷取器：約 180 tokens／739 字元）
- `get_world_time`（IANA 時區查詢與營業時間轉換器：約 150 tokens／602 字元）

這個天真的設定以兩種不同的方式出問題：

<a id="1-prefill-latency-penalty-the-kv-cache-tax"></a>

#### 1. 預填延遲代價（KV 快取稅）

這 6 個工具的 JSON schema 每一輪消耗**約 1,840 到 2,180 tokens**（8,727 字元的 JSON schema 定義）。由於行動裝置上的使用者提示詞（prompt）很短（中位數 18 tokens，例如 _「早安」_ 或 _「最近的投幣式置物櫃在哪？」_），工具定義占了**輸入上下文的 98% 以上**。

在雲端 API 端點上，反覆預填這 1,840 個 tokens，讓我們的首個 token 時間（Time-To-First-Token，TTFT）中位數從 **340ms 膨脹到 2,180ms**。對一個在月台上等車的行動旅客來說，為了一句簡單的 _「早安，準備好第 2 天了嗎？」_ 等上兩秒以上，感覺就像壞掉了。

<a id="2-attention-dilution-and-tool-false-positives"></a>

#### 2. 注意力稀釋與工具誤觸發

所有工具都啟用時，模型在語意細微的對話輸入上出現嚴重的工具混淆：

- 當使用者問：_「在澀谷附近，一碗拉麵 1,500 日圓算貴嗎？」_，模型一再呼叫 `add_expense(amount=1500, currency="JPY", title="ramen")`。使用者是在詢問價格行情，而不是記錄一筆支出。
- 當使用者說：_「我想我不太想去淺草寺了」_，模型有時會呼叫 `add_itinerary_item` 而不是 `remove_itinerary_item`，憑空加入一間替代的寺廟。

同時傳入所有工具，讓模型在對話的邊界案例上選擇工具的結果變得不確定。

---

<a id="the-two-stage-hybrid-harness-architecture"></a>

### 兩階段混合執行框架架構

為了消除 schema 膨脹與工具混淆，我們把意圖分類與完整推理（reasoning）拆開，建構了一個**具動態工具閘控的混合兩階段路由器（Hybrid Two-Stage Router with Dynamic Tool Gating，H2S-TRDG）**。

這個架構結合了確定性的程式規則（System 1：0ms 執行）與有時間上限的小模型語意分類器（System 2：1.0s 逾時），在旗艦模型看到提示詞之前，就動態修剪工具集。

| 階段 | 機制 | 延遲範圍 | 載入旗艦模型的工具 |
| --- | --- | --- | --- |
| **第 1 階段：快速路徑** | 確定性的正規表示式與關鍵字狀態機 | **< 1 ms**（CPU） | 無（閒聊）、1–2 個（領域／複合），或全部 6 個已部署工具（搜尋） |
| **第 2 階段：主力模型** | 開放權重 31B 稠密模型（`gemma-4-31b-it`） | **300 - 600 ms**（分類器呼叫） | 1–2 個（領域／複合），或全部 6 個已部署工具（搜尋） |
| **備援閘門** | 第 2 階段的斷路器逾時（> 1.0s） | **約 1.0 s**（分類器取消上限） | 移除所有工具（`CHAT`：`[]`）；由旗艦模型安全地說明 |

```mermaid
flowchart TD
    UserMsg[User Message] --> Stage1{Stage 1: 0ms Deterministic Regex}

    %% Fast path routes
    Stage1 -- "Pure Greeting / Thanks" --> FastChat[Intent: CHAT<br/>Tools: EMPTY]
    Stage1 -- "Explicit Removal Pattern" --> FastRemove[Intent: REMOVE_ITINERARY<br/>Tools: [REMOVE_TOOL]]
    Stage1 -- "Confirmed Expense Syntax" --> FastExpense[Intent: EXPENSE<br/>Tools: [EXPENSE_TOOL]]
    Stage1 -- "Explicit Search Trigger / URL" --> FastSearch[Intent: SEARCH<br/>Tools: Deployed ALL_CHAT_TOOLS]

    %% Ambiguous route
    Stage1 -- "Unmatched / Complex query" --> Stage2["Stage 2: 31B Workhorse Classifier<br/>(gemma-4-31b-it with 1.0s Timeout)"]

    Stage2 -- "Returns valid JSON <= 1.0s" --> PrunedInject[Inject Pruned Domain Toolset]
    Stage2 -- "Timeout > 1.0s or Error" --> SafeFallback[Fallback Gate: Intent CHAT, Tools EMPTY]

    FastChat --> Flagship[Flagship LLM Reasoning Engine]
    FastRemove --> Flagship
    FastExpense --> Flagship
    FastSearch --> Flagship
    PrunedInject --> Flagship
    SafeFallback --> Flagship

    Flagship --> ClientStream[Stream Response to User]
```

---

<a id="stage-1-deterministic-fast-path-system-1"></a>

### 第 1 階段：確定性快速路徑（System 1）

第 1 階段完全在本機 Python 記憶體中執行，發生在任何遠端網路呼叫之前，直接以編譯好的正規表示式比對去除空白後的訊息。（輸入長度的截斷則另外發生在第 2 階段，在呼叫分類器模型之前，以 `eval_text[:200]` 限制提示詞長度。）

<a id="1-short-circuiting-conversational-turns"></a>

#### 1. 讓對話式回合走捷徑

如果一則訊息很短，且符合常見的問候或致謝，第 1 階段會立即指定意圖為 `CHAT`，並**完全移除所有工具定義**：

```python
GREETING_PATTERN = re.compile(
    r"^[\s]*(你好|您好|哈囉|hello|hi|hey|早安|午安|晚安|謝謝|感謝|thx|thanks|3q)[\s\!！\?？\.\~]*$",
    re.IGNORECASE
)

def _fast_path_classify(message: str) -> Optional[str]:
    trimmed = message.strip()
    # Unload all tools for simple greetings: 0ms, 0 tokens, 0% tool hallucination
    if len(trimmed) <= 8 and GREETING_PATTERN.match(trimmed):
        return "CHAT"
    ...
```

在問候時卸載工具定義後，TTFT 從 2,180ms 降到 320ms，模型也再沒有產生不需要的工具卡片。

<a id="2-heuristic-tool-exposure-vs-mutation-authorization"></a>

#### 2. 啟發式工具暴露與變更授權

第 1 階段使用關鍵字啟發式規則來修剪候選工具 schema：

```python
EXPENSE_PATTERN = re.compile(
    r"(\b\d+[\.,]?\d*\s*(日圓|日幣|円|twd|nt\$|usd|jpy|eur)\b|(記帳|花了|買了|付了|餐費|車資))",
    re.IGNORECASE
)

# Reject questions containing price-inquiry markers
is_price_inquiry = bool(re.search(r"(多少|幾|嗎|？|\?|預算|預估|貴不貴|貴嗎|划算嗎)", trimmed))
has_expense = bool(EXPENSE_PATTERN.search(trimmed)) and not is_price_inquiry

if has_expense:
    return "EXPENSE"
```

**邊界限制**：這個模式代表的是**啟發式的工具暴露**，而不是授權邊界。例如，像 _「我不想記帳」_ 這樣的否定措辭會符合 `EXPENSE_PATTERN`，同時避開 `is_price_inquiry`，因而被路由到 `EXPENSE` 並暴露該工具。

真正的變更安全性是在下游強制執行的：
1. 旗艦模型會在上下文中理解語意上的否定，並避免呼叫該工具。
2. 在 Tabiji 的前端，會改變狀態的行動（例如 `add_itinerary_item` 與建立支出）被擋在互動式的人在迴路中（Human-in-the-Loop）卡片之後（`components/chat/POIPreviewCard.tsx`／`components/chat/ExpensePreviewCard.tsx`），在變更寫入 IndexedDB 之前需要使用者確認。

---

<a id="stage-2-31b-semantic-classification-with-bounded-timeout-system-2"></a>

### 第 2 階段：有時間上限的 31B 語意分類（System 2）

如果第 1 階段無法以高確定性分類輸入（例如：_「看完博物館後，在上野附近找個安靜的地方吧」_），查詢就會進入第 2 階段。

在這裡，一個開放權重的 31B 稠密模型（`gemma-4-31b-it`，由 `backend/utils/ai_config.py` 中的 `WORKHORSE_ROUTING` 支援，透過 Google 託管的 GenAI API 端點存取）會收到一個嚴格只輸出 JSON 的分類提示詞。為了確保預先分類不會拖住整條流程，這個呼叫被包在設定為 **1.0 秒逾時**的 `asyncio.wait_for` 中：

```python
async def _workhorse_classify(message: str, api_key: Optional[str] = None) -> str:
    prompt = CHAT_INTENT_PROMPT.format(message=message[:200])
    try:
        raw_text = await asyncio.wait_for(
            call_extraction_server(prompt, intent_type="INTENT_PARSE", api_key=api_key),
            timeout=1.0  # Configured classifier timeout
        )
        match = re.search(r'\{[\s\S]*\}', raw_text)
        if match:
            data = json.loads(match.group())
            return intent_map.get(data.get("intent", "").lower(), "CHAT")
    except (asyncio.TimeoutError, Exception) as err:
        # Graceful degradation: never crash, fall back to pure CHAT (no tools)
        logger.warning(f"Stage 2 router timed out or failed ({err}); falling back to CHAT")
        return "CHAT"
    return "CHAT"
```

<a id="timeout-scope-and-cancellation"></a>

#### 逾時範圍與取消

`asyncio.wait_for(..., timeout=1.0)` 是預先分類階段的有界取消門檻，而不是嚴格的即時保證。在 Python 的 asyncio 中，取消是非同步排程的，網路 socket 的清理可能需要額外的週期。下游的旗艦模型呼叫與串流發生在第 2 階段之後，並受另外的請求層級逾時管控。當第 2 階段逾時時，路由器會安全地指定 `CHAT`，移除所有工具（`[]`），讓旗艦模型以對話方式回答。

---

<a id="dynamic-toolset-injection"></a>

### 動態注入工具集

意圖確定後，分派器會把 schema 注入旗艦模型的呼叫中：

```python
# Extracted from backend/services/intent_router.py (Commit 4603b22)
tool_map = {
    "CHAT": [],                                    # 0 schemas injected
    "ITINERARY": [ADD_ITINERARY_TOOL],             # 1 schema injected
    "REMOVE_ITINERARY": [REMOVE_ITINERARY_TOOL],   # 1 schema injected
    "EXPENSE": [EXPENSE_TOOL],                     # 1 schema injected
    "SEARCH": ALL_CHAT_TOOLS,                      # Deployed operational toolset
    "COMPOSITE": [ADD_ITINERARY_TOOL, EXPENSE_TOOL]# 2 schemas injected
}
```

_關於已部署與目標契約的說明_：在我們已部署的 repository（commit `4603b22`）中，`SEARCH` 目前對應到 `ALL_CHAT_TOOLS`，這是為了「搜尋後加入」這類複合使用者旅程所做的務實妥協。我們隔離的基準測試目標設定則把 `SEARCH` 嚴格對應到 `SEARCH_TOOLS`（`search_web` + `fetch_webpage`，1,350 字元的 schema），讓注入的 tokens 從約 1,840 降到約 420。

---

<a id="measured-production-impact"></a>

### 量測到的正式環境影響

我們在 Tabiji 專案中評估了這個架構，記錄了上線前測試與正式環境遙測的運作指標。以下的正式環境指標反映的是**已部署的運作設定**（其中 `SEARCH` 對應到全部 6 個工具 `ALL_CHAT_TOOLS`）。可觀的 token 與延遲節省是由工作負載組成所帶動：43.8% 的回合是零 token 的 `CHAT` 查詢，而單一工具的行動（180–980 tokens）數量遠多於搜尋查詢，使得正式環境工作階段中每回合的加權平均為 380 tokens：

| 指標 | 單體式基準線（`ALL_CHAT_TOOLS`） | 混合兩階段路由器（H2S-TRDG） | 變化 |
| --- | --- | --- | --- |
| **P50 TTFT（首個 token 時間）** | 2,180 ms | **340 ms** | **-84.4%**  |
| **P99 尾端延遲** | 3,850 ms | **1,120 ms** | **-70.9%**  |
| **每回合 schema token 開銷** | 1,840 tokens | **380 tokens**（平均） | **-79.3%**  |
| **工具誤觸發率** | 4.6%（合成基準線） | **< 0.12%**（正式環境觀察） | _互補的觀察_  |
| **第 1 階段快速路徑命中率** | 不適用（0%） | **43.8% 的使用者回合** | _零路由延遲／零 token_ |
| **第 2 階段逾時觸發率** | 不適用 | **0.8% 的第 2 階段呼叫** | _降級為 CHAT 而未當機_ |

<a id="measurement-cohort-caveats"></a>

#### 量測樣本的注意事項

- **評估的設定**：正式環境數字反映的是把 `SEARCH` 對應到 `ALL_CHAT_TOOLS` 的已部署路由器。目標設定（`SEARCH_TOOLS` = 2 個工具／約 420 tokens）是在隔離的合成基準測試中量測，其中搜尋查詢平均為 420 個 schema tokens，而不是約 1,840 個。
- **分析單位**：對話回合（單一使用者提示詞與回應的配對）。
- **誤觸發的判定標準**：非預期的狀態變更工具呼叫（例如在詢價時觸發 `add_expense`，或在取消時觸發 `add_itinerary_item`）。
- **樣本區別**：4.6% 的基準線誤觸發率，是在 500 個合成邊界案例查詢組成的上線前基準測試上量測的。< 0.12% 的比率反映的是部署後 1,200 個多回合行動裝置工作階段（約 3,800 回合）的遙測資料。由於這兩組樣本在提示詞複雜度與分布上不同，它們代表的是各自獨立的觀察數據點，而不是完全匹配的 A/B 試驗。

---

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-the-gates-cost-me"></a>

### 這些閘門讓我付出了什麼

這個架構解決了我們的行動裝置延遲與工具混淆問題，但也帶來了不同的維護成本：

1. **正規表示式的維護負擔**：語言很雜亂。隨著使用者嘗試新的說法，我們第 1 階段的正規表示式清單越來越長。在雙語或多語環境中（例如使用者混用英文、日文漢字與繁體中文），正規表示式模式需要仔細的回歸測試以避免漏判。
2. **第 2 階段命中時需要兩次 LLM 呼叫**：當第 1 階段沒有命中時，系統會依序發出兩次 API 呼叫：先是 31B 分類器（約 350ms），接著是旗艦推理模型。雖然整體 TTFT 仍遠低於單體式基準線（因為旗艦模型的提示詞大幅縮短），但它確實讓分散式追蹤與帳務對帳變得更複雜。
3. **複合意圖的碎片化**：使用者偶爾會在一句話中結合多個意圖：_「把東京晴空塔加到第 2 天，並記下門票 2,500 日圓。」_ 處理這種情況需要建一個專門的 `COMPOSITE` 分支來載入兩個工具，而不是假設使用單一標籤的分類模型。

---

<a id="course-connections"></a>

## 課程連結

<a id="connections-to-the-course"></a>

### 與課程的連結

| 流程中的規則 | 課程概念 | 為什麼這個連結成立 |
| --- | --- | --- |
| 透過 `tool_map` 進行動態工具閘控 | [學習與選擇工具](../concepts/learning-and-selecting-tools.md) | 預先篩選工具能保留注意力，並避免 schema 膨脹。 |
| 第 1 階段正規表示式與第 2 階段語意模型 | [工作流程與代理人](../concepts/workflows-vs-agents.md) | 程式以確定性方式定義執行邊界（工作流程），而 LLM 解析語意參數（代理人）。 |
| 有界 1.0s 逾時並以 `CHAT` 作為備援 | [代理人執行框架設計](../concepts/agent-harness-design.md) | 執行框架以有界延遲包住預先分類器，確保在網路停滯時能優雅降級。 |
| 在對話式回合移除工具 | [預填、解碼與 KV 快取](../concepts/prefill-decode-and-kv-cache.md) | 消除簡單對話回合的 schema 預填開銷。 |
| 啟發式閘控 + `POIPreviewCard` | [結構化輸出與驗證](../concepts/structured-output-and-validation.md) | 正規表示式提供啟發式的工具暴露；人在迴路中的 UI 確認實際的狀態變更。 |
| Gemma 31B 主力模型預先路由 | [第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148) | 在呼叫旗艦推理模型之前，使用具成本效益、低延遲的 31B 稠密模型進行輕量分類。 |

---

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="open-questions"></a>

### 未解問題

1. **嵌入分類與小型 LLM**：一個本機的小型嵌入（embedding）模型（例如在客戶端或伺服器記憶體中透過 ONNX WebAssembly 執行）能否完全取代 31B 的第 2 階段分類器，把第 2 階段延遲從 350ms 降到 < 20ms，同時不失去語意上的細微差別？
2. **動態 schema 生成**：與其修剪靜態 schema，路由器能否動態合成一個只包含目前對話回合相關欄位的自訂工具 schema？
3. **多語言泛化**：確定性的快速路徑要如何擴展到 10 種以上的語言，而不讓正規表示式的複雜度爆炸？在以程式為基礎的模式比對與輕量的 token 層級分類之間，是否存在有原則的分界？

---

<a id="evidence-boundary"></a>

### 證據邊界

上面引用的程式片段與數據，直接取自 [Tabiji 在 commit `4603b22`](https://github.com/tyrantpiper/tabiji/commit/4603b22c6a261cc4ae5542882b2f91131874d786) 中的 `backend/services/intent_router.py`、`backend/services/model_manager.py` 與 `backend/utils/ai_config.py`。schema 的 token 長度是根據 `ALL_CHAT_TOOLS`（8,727 字元）與 `SEARCH_TOOLS`（1,350 字元）中序列化的 JSON 宣告計算的。1,200 個工作階段的遙測資料擷取於 2026 年 9 月至 10 月之間。4.6% 的基準線是在較早的單體式版本上，以 500 個合成測試查詢評估的。1.0s 的門檻是依據我們的行動裝置 TTFT 預算，憑經驗設定的。
