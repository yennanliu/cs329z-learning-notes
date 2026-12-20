<!-- translated-from: field-notes/qmd-local-hybrid-search-for-agents.md @ 117b8b9403d146f7ba9fae09eb0b7f53d00346ff -->
<a id="qmd-tracing-a-local-hybrid-search-pipeline-up-to-the-agent-handoff"></a>

# qmd：追蹤一條本機混合搜尋管線，直到交給代理人為止

**貢獻者：** [@wiasliaw](https://github.com/wiasliaw)

**來源類型：** 開源實作研究。

**證據基礎：** 閱讀 qmd 在某個固定 commit 上的 [README][readme]、[`docs/SYNTAX.md`][syntax]，以及原始碼檔案 `src/store.ts`、`src/llm.ts`、`src/ast.ts`、`src/cli/qmd.ts`、`src/mcp/server.ts` 與 `src/index.ts`。沒有執行任何評估來測試 qmd 管線的各個階段。從程式碼推論出的行為列在「限制與開放問題」之下。

**上游快照：** [qmd commit `86d2365`](https://github.com/tobi/qmd/tree/86d2365d17fc682e491c2c53d1e4a884aee8682a)（2026 年 10 月 14 日；`package.json` 標示版本為 2.8.3）。README 與 SYNTAX 於 2026 年 11 月 2 日存取，原始碼於 2026 年 11 月 9 日存取。下方的程式碼連結都使用這個 commit，讓所描述的路徑保持固定。

**課程連結：** [第 3 講：四階段觀點](../lectures/03-rag-and-agents.md#an-operational-four-stage-view)、[分塊](../lectures/03-rag-and-agents.md#chunking-changes-what-can-be-found)、[上下文化檢索](../lectures/03-rag-and-agents.md#give-isolated-chunks-enough-context)、[混合搜尋與重新排序](../lectures/03-rag-and-agents.md#hybrid-search-and-reranking)、[由誰決定何時搜尋](../lectures/03-rag-and-agents.md#who-decides-when-to-search)，以及 [RAG 在哪裡失敗](../lectures/03-rag-and-agents.md#part-5-where-rag-fails-pdf-page-63)；[第 4 講：MCP](../lectures/04-tool-use.md#mcp-host-client-server)。另請參閱[詞彙、稠密與混合檢索](../concepts/lexical-dense-and-hybrid-retrieval.md)與[代理式檢索與停止](../concepts/agentic-retrieval-and-stopping.md)。

<a id="case-and-context"></a>

## 案例與背景

<a id="the-question-this-implementation-helps-answer"></a>

### 這個實作有助於回答的問題

qmd 是一個在使用者自己電腦上執行的 Markdown 檔案搜尋引擎。它的 [README][readme] 稱它「ideal for your agentic flows」（非常適合你的代理式流程），並說它的 `--json` 與 `--files` 輸出格式是[「designed for agentic workflows」][readme-agents]（為代理式工作流程而設計）。給定一個問題，qmd 會以代理人可以讀取的格式，回傳最相關的文件與段落。

第 3 講的[實務四階段觀點](../lectures/03-rag-and-agents.md#an-operational-four-stage-view)把 RAG 系統分成攝入、檢索（retrieval）、增強與生成。這篇筆記要問的是：qmd 實作了四個階段中的哪些、如何實作；qmd 在哪裡把結果交給代理人（agent），代理人還得做什麼；以及哪些設定會改變管線的行為。

這個階段框架來自第 3 講的筆記。qmd 的文件並沒有使用它。

<a id="where-qmds-boundary-falls"></a>

### qmd 的邊界落在哪裡

| 階段 | 由誰完成 | 發生什麼 |
| --- | --- | --- |
| 攝入 | qmd（`qmd update`、`qmd embed`） | 把每個檔案存進 SQLite、建立關鍵字索引、把檔案切成區塊，並為每個區塊產生嵌入。 |
| 檢索 | qmd（`qmd query`） | 改寫問題、執行關鍵字與向量搜尋、合併排序後的清單，並對排名最前的候選進行重新排序。 |
| 增強 | 分工 | qmd 選擇要回傳哪些結果、以什麼形式回傳：完整文件或片段、Markdown 或 JSON，並附上使用者的路徑描述。代理人把它們放進提示詞。 |
| 生成 | 代理人 | qmd 不寫答案。它的生成模型只為查詢擴展撰寫子查詢。README 的管線圖[止於「Final Results」][readme-fusion-diagram]。 |

```mermaid
flowchart LR
  subgraph IDX["Ingestion: qmd update / qmd embed"]
    F["Markdown files<br/>collection + glob"] --> I["1. Store<br/>title, hash, docid"]
    I --> FTS[("documents_fts<br/>FTS5")]
    I --> C["2. Chunk<br/>≤900 tokens, 15% overlap<br/>break-point score x distance decay"]
    C --> E["3. Embed<br/>title prefix + chunk text"]
    E --> V[("sqlite-vec<br/>chunk vectors")]
  end

  subgraph QRY["Retrieval: qmd query"]
    Q["Question"] --> X["4. Transform<br/>expansion to lex / vec / hyde<br/>or a handwritten query document"]
    X -- "lex + original question" --> B["5. BM25 search<br/>metadata filter applied"]
    X -- "vec / hyde + original question" --> S["5. Vector search<br/>metadata filter applied"]
    FTS -.-> B
    V -.-> S
    B --> R["6. RRF fusion<br/>k=60, weights, top-rank bonus"]
    S --> R
    R --> RR["7. Rerank<br/>cross-encoder + position-aware blend"]
  end

  RR --> O["8. Handoff<br/>--json / --files / --md --full<br/>get / multi-get, context, MCP"]

  subgraph AG["Outside qmd: the agent"]
    O --> P["Augmentation: build the prompt"] --> G["Generation: write the answer"]
  end
```

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="what-was-read"></a>

### 讀了哪些東西

當文件與程式碼不一致時，這篇筆記以程式碼為準，並在該主張旁註明。下文使用的術語：

| 術語 | 意義 |
| --- | --- |
| 區塊（chunk） | 切分後產生的一段文件。向量搜尋比較的是區塊。 |
| 斷點 | 區塊可能結束的位置，例如標題或空行。每一種都有一個基礎分數。 |
| 查詢文件 | 多行的查詢，每一行都以一個類型（`lex`、`vec` 或 `hyde`）開頭。 |
| HyDE（Hypothetical Document Embeddings） | 用一個假設性答案的嵌入（embedding）來搜尋，而不是用問題本身。 |
| 意圖（intent） | 用來消除問題歧義的背景文字。它本身不會進行搜尋。 |
| 位置感知混合 | qmd 對它如何混合融合後排名與重新排序器分數的稱呼。 |

<a id="1-ingestion-one-sqlite-file"></a>

### 1. 攝入：一個 SQLite 檔案

`qmd update` 讀取每個集合（一個目錄加上一個 glob 模式），解析每個檔案的標題、雜湊其內容，並儲存文件。它寫入[四種紀錄][tables]：

- `documents`：每個檔案一列，包含其集合、路徑、標題與內容雜湊。
- `content`：全文，以雜湊作為鍵。
- `document_metadata`：選用的具型別後設資料。
- `documents_fts`：關鍵字索引（index），是一個 SQLite FTS5 資料表，含有 [`filepath`、`title` 與 `body` 欄位][fts-ddl]。BM25 搜尋讀取這個索引。

短文件 ID（docid）是[雜湊的前六個字元][docid]，並不另外儲存。分塊與嵌入是另外的步驟，由 `qmd embed` 完成。

FTS5 的 `unicode61` 分詞器不會把中文、日文或韓文（CJK）文字切成詞。因此 qmd 在建立索引之前，[在每個 CJK 字元之間插入一個空格][cjk]，讓每個字元都成為一個 token。

文件可以在 `qmd.metadata` frontmatter 區塊中宣告具型別的後設資料。[後設資料無效][readme-metadata]的文件仍會被索引，但帶有後設資料篩選條件的搜尋會把它排除，直到它被修正為止。BM25 查詢透過一個 [`extraction_error IS NULL` 條件][search-fts]做到這一點。

所有東西都存在一個 SQLite 檔案中：預設是 `~/.cache/qmd/index.sqlite`，或在執行 `qmd init` 之後位於專案內的 `.qmd/`。除了上述資料表之外，`content_vectors` 記錄每個區塊的位置（雜湊、序號、起始位置）、嵌入模型，以及一個嵌入指紋。這個指紋是[模型名稱、提示詞格式、區塊大小與重疊量的雜湊][fingerprint]。向量本身存放在一個 sqlite-vec 資料表中。`llm_cache` 快取查詢擴展與重新排序的模型輸出。

設定檔 `index.yml` 列出要索引的目錄與要使用的模型。根據 [README][readme-config]，編輯它並不會重建索引。改變了要索引的內容之後，要執行 `qmd update`。改變了嵌入模型之後，要執行 `qmd embed`。

<a id="2-chunking-scored-break-points"></a>

### 2. 分塊：為斷點評分

`qmd embed` 把每份文件切成[最多 900 個 token、重疊量設為 15%（135 個 token）的區塊][chunk-constants]。每個區塊記錄其內容雜湊、在文件中的序號（從 0 開始），以及起始字元位置。

qmd 為 Markdown 的斷點評分，並在接近目標長度處選擇最好的一個切開，讓一個章節、段落或程式碼區塊傾向於留在同一個區塊中。[基礎分數][break-patterns]隨結構層級升高：

| 斷點 | 基礎分數 |
| --- | --- |
| `#` 標題 | 100 |
| `##` 標題 | 90 |
| `###` 標題、程式碼圍欄邊界 | 80 |
| `####` 標題 | 70 |
| `#####` 標題、水平線 | 60 |
| `######` 標題 | 50 |
| 空行（段落邊界） | 20 |
| 清單項目 | 5 |
| 換行 | 1 |

[嵌入路徑][token-chunking]分兩個階段運作。第一階段依字元位置選擇邊界。它以每個 token 約 3 個字元的估計，把 token 設定轉換成字元，得到 2,700 字元的上限、405 字元的重疊量，以及 600 字元的視窗：

1. 掃描文件，記錄每個斷點及其基礎分數。
2. 當目前的區塊接近 2,700 個字元時，在目標位置之前的 600 個字元（視窗）內尋找斷點。
3. 依每個斷點與目標的距離打折：`finalScore = baseScore × (1 - (distance / window)² × 0.7)`，其中距離與視窗以字元計。
4. [在最終分數最高的斷點處切開][best-cutoff]。

距離取平方，使得附近的斷點只被稍微打折。在視窗最遠的邊緣，乘數是 0.3。一個往回 600 個字元的 `#` 標題（約 30 分）仍然勝過目標位置上的換行（1 分），而較近的標題也勝過較遠的標題。

程式碼圍欄內的斷點會被略過，所以程式碼通常不會被切開。如果視窗中沒有可用的斷點，qmd 會[在目標位置切開][chunk-loop]。README 說過大的程式碼區塊會[「kept whole when possible」][readme-chunking]（盡可能保持完整）。在程式碼中，如果視窗內的每個斷點都位於圍欄內，切點會落在目標位置，也就是程式碼區塊內部。

第二階段用嵌入模型的分詞器檢查每個區塊。最多 900 個 token 的區塊會被保留。較長的區塊會再次切分，上限依它自己的每 token 字元比例而定，且只使用正規表達式斷點，直到每一塊都符合為止。仍然無法切分的區塊會被對半切開，最後手段則是截斷到 900 個 token。因此 900 個 token 是一個上限，而重疊量與視窗並不總是剛好等於 135 與 200 個 token。程式碼的註解估計散文每個 token 約 4 個字元，程式碼約 2 個：一個 2,700 字元的散文區塊大約是 675 個 token，而同樣長度的程式碼區塊則會超過上限並被再次切分。

```mermaid
flowchart LR
  A["Scan the document<br/>record break points and base scores"] --> B["Count characters from the last cut<br/>about 3 per token"]
  B --> C{"Near 2,700 characters?"}
  C -->|"No"| B
  C -->|"Yes"| D["Take the 600-character window before the target<br/>skip break points inside code fences"]
  D --> E["Score each break point<br/>baseScore × (1 − (d/600)² × 0.7)"]
  E --> F["Cut at the highest final score"]
  F --> G{"Text remaining?"}
  G -->|"Yes"| B
  G -->|"No"| T["Tokenize each chunk"]
  T --> K{"Over 900 tokens?"}
  K -->|"Yes"| RS["Re-split with the chunk's own<br/>characters-per-token ratio"]
  RS --> T
  K -->|"No"| H["Store hash / seq / pos for each chunk"]
```

對程式碼檔案，`--chunk-strategy auto` 會加入由程式碼剖析器 tree-sitter 找到的語法邊界，例如類別、函式與匯入，並[將它們與正規表達式的分數合併][ast-scores]。README 列出 `.ts`、`.tsx`、`.js`、`.jsx`、`.py`、`.go` 與 `.rs`；[副檔名對照表][ast-extensions]也接受 `.mts`、`.cts`、`.mjs` 與 `.cjs`。Markdown 一律使用預設的 `regex` 策略。

<a id="3-embedding-a-title-prefix-on-every-chunk"></a>

### 3. 嵌入：每個區塊都加上標題前綴

`qmd embed` 把每個區塊轉成一個向量，也就是一串數字，意義相近的文字會落在彼此附近。因此，向量搜尋可以找到用不同字詞表達相同意義的段落。

在一個區塊被嵌入之前，qmd 會以 `title: {title} | text: {content}` 的形式[在前面加上文件標題][embed-format]，讓每個區塊的向量都帶有其文件的標題。查詢時，問題會用同一個模型、以 `task: search result | query: {query}` 的形式嵌入。這些是預設模型 EmbeddingGemma 的格式。當設定的是 Qwen3-Embedding 模型時，qmd 會自動切換：文件變成 `{title}\n{content}`，而查詢會加上一個指示前綴。

[預設的嵌入模型][default-models]是 `embeddinggemma-300M-Q8_0`，根據 [README 的模型表][readme-models]約 300MB。它在第一次使用時從 HuggingFace 下載，並在本機執行。README 建議多語言的集合（包括 CJK 文字）使用 Qwen3-Embedding-0.6B。更換嵌入模型需要重新嵌入每一份文件，因為不同模型產生的向量無法互相比較。

<a id="4-query-transformation-typed-sub-queries"></a>

### 4. 查詢轉換：具型別的子查詢

`qmd query` 在搜尋之前，先把問題轉成具型別的子查詢。每個類型都被導向一種搜尋：

| 類型 | 搜尋 | 用途 |
| --- | --- | --- |
| `lex` | 關鍵字搜尋（BM25） | 比對確切的字詞。 |
| `vec` | 向量搜尋 | 找出意義相近的段落。 |
| `hyde` | 向量搜尋 | 把文件與一個假設性答案相比較。 |

子查詢來自 qmd 的擴展模型或來自使用者，而一個查詢不能混用兩者。沒有類型前綴、或帶有 `expand:` 前綴的單行查詢，會被送到擴展模型，由它撰寫 `lex`、`vec` 與 `hyde` 子查詢。

擴展模型是 `qmd-query-expansion-1.7B-q4_k_m`，約 1.1GB，為這項任務微調而成。當原始問題的 BM25 結果已經具有決定性時，qmd 會[跳過擴展][strong-signal-check]：最高分至少為 0.85、領先第二名至少 0.15，且沒有提供意圖。只有位於查詢的集合與後設資料篩選範圍內的文件，才會計入這項檢查。如果模型的輸出沒有可用的行，或模型呼叫失敗，qmd 會[退回][expansion-fallback]使用由原始問題本身建立的子查詢。

使用者也可以撰寫查詢文件來略過擴展模型，每行一個具型別的子查詢：

```
lex: rate limiter algorithm
vec: how does rate limiting work in the API
hyde: The API implements rate limiting using a token bucket algorithm...
```

[SYNTAX.md][syntax] 說明了 `lex` 中前綴、精確片語與排除的寫法，並要求 `hyde` 行寫成 50–100 個字、像預期答案那樣的文字。

查詢文件可以包含一行 `intent:`，說明問題是關於什麼，並與至少一行具型別的子查詢並列。CLI 的 `--intent` 旗標與 MCP 的 `intent` 參數有相同作用。在 [SYNTAX 的例子][syntax-intent]中，「performance」搭配意圖「web page load times」，應該讓網頁效能相關內容排在最前面。意圖會影響重新排序、區塊選擇與片段擷取。它[不會被送到擴展模型][expand-query]；[SDK 中的一則棄用說明][expand-intent-deprecated]指出，意圖文字曾被逐字複製成子查詢。SYNTAX.md 仍然說意圖「steers query expansion」（引導查詢擴展）。在程式碼中，意圖只間接影響擴展：帶有意圖的查詢永遠不會走強訊號捷徑，所以擴展一定會執行。

在自動擴展下，每個 `lex` 子查詢產生一份 BM25 清單，每個 `vec` 或 `hyde` 子查詢產生一份向量清單。原始問題會以兩種方式搜尋，而[它的兩份清單在融合時都獲得雙倍權重][hybrid-weights]。擴展產生的清單維持權重 1。

查詢文件的加權方式不同。qmd 先執行每一行 `lex`，再執行 `vec` 與 `hyde` 行，並捨棄沒有結果的清單。[第一份剩下的清單獲得雙倍權重][structured-weights]，通常就是第一行 `lex` 的清單。

透過 MCP，[`query` 工具][mcp-query-schema]接受一個由伺服器擴展的純文字 `query`，或一個包含 1–10 個具型別子查詢的 `searches` 陣列。HTTP `/query` 端點[要求提供 `searches`][mcp-http-query]。兩條 `searches` 路徑都依循查詢文件的路線及其加權方式。工具描述與 [README 的 MCP 表格][readme-mcp-params]說「First gets 2x weight」（第一個獲得 2 倍權重）。在程式碼中，雙倍權重給的是依 `lex` 先、`vec`／`hyde` 後的順序中，第一個搜尋有回傳結果的子查詢。列在最前面的 `vec` 項目，在沒有任何 `lex` 項目回傳結果時會保有雙倍權重；當後面的某個 `lex` 項目有回傳結果時，就會失去它。

<a id="5-retrieval-bm25-and-vector-search"></a>

### 5. 檢索：BM25 與向量搜尋

每個子查詢從一種搜尋產生一份排序清單。在自動擴展下，原始問題會產生兩份。`qmd query` 中的每次搜尋都請求 [20 筆結果][hybrid-query]。qmd 也提供單一搜尋的指令：`qmd search` 只執行 BM25，而 `qmd vsearch` 只執行向量搜尋，仍然會進行查詢擴展，但只保留 `vec` 與 `hyde` 子查詢。

兩種搜尋都可以套用以 frontmatter 為基礎的後設資料篩選。每一筆結果都符合篩選條件，且篩選發生在融合與重新排序之前。嚴格的篩選條件可能回傳少於請求數量的結果。

BM25 搜尋讀取 `documents_fts`。一個詞在某份文件中出現得越頻繁、在整個集合中出現得越少，分數就越高，並依文件長度調整。qmd [為三個欄位設定權重][search-fts]：標題 4、路徑 1.5、本文 1，因此標題中的比對最重要。FTS5 回傳的是負的 BM25 值。qmd 取其絕對值 `|x|`，並映射為 `|x| / (1 + |x|)`，得到一個從 0 到 1（不含 1）的分數，越高越好。`lex` 語法中的前綴、片語與排除只在這裡有效。查詢中的 CJK 詞會變成對索引時所建立的字元 token 的精確片語。帶有篩選條件時，篩選會先作用在完整的比對集合上，再取出排名最前的結果。

向量搜尋以[精確的 top-k 餘弦掃描][knn-filter]，把查詢向量與每個區塊向量相比較。後設資料篩選在掃描內套用，所以選擇性高的篩選條件仍能從符合條件的列中取得完整的 top-k。[結果會被收合][search-vec]成每份文件一筆，取其最接近的區塊，並以 `1 - distance`（即餘弦相似度）計分。`hyde` 子查詢以同樣方式嵌入與比較。

<a id="6-fusion-rrf-list-weights-and-a-top-rank-bonus"></a>

### 6. 融合：RRF、清單權重與最高名次加分

qmd 使用[倒數排名融合（reciprocal rank fusion，RRF）][rrf]合併排序清單，它只使用每份文件在每份清單中的名次：

1. 在某份清單中位於某個名次的文件，得分為 `weight / (60 + rank)`：第一名 1/61、第二名 1/62，依此類推。在自動擴展下，原始問題的兩份清單權重為 2，其他為 1。
2. 把文件在所有清單中的分數相加。不包含該文件的清單貢獻 0。
3. 接著，每份文件依它在任何清單中的最佳名次獲得最高名次加分：第一名 +0.05，第二或第三名 +0.02。

一個在自動擴展下、包含三份文件的假設例子：

| 文件 | 出現在 | 總和 | 最佳名次 | 加分 | 總分 |
| --- | --- | --- | --- | --- | --- |
| A | 原始問題的 BM25 清單第 1 名（權重 2） | 2/61 ≈ 0.0328 | 1 | +0.05 | 0.0828 |
| B | 原始問題的向量清單第 2 名（權重 2）、某份 `lex` 清單第 4 名（權重 1） | 2/62 + 1/64 ≈ 0.0479 | 2 | +0.02 | 0.0679 |
| C | 四份清單中的第 5 名（兩份權重 2、兩份權重 1） | 2/65 × 2 + 1/65 × 2 ≈ 0.0923 | 5 | 0 | 0.0923 |

加分讓 A 超越了 B，但出現在許多清單中的 C 仍然排第一。

[README 解釋了][readme-fusion]雙倍權重與加分：「Pure RRF can dilute exact matches when expanded queries don't match. The top-rank bonus preserves documents that score #1 for the original query.」（當擴展查詢不相符時，純 RRF 可能稀釋精確比對。最高名次加分會保住在原始查詢中排名第 1 的文件。）在權重 1 時，只在一份清單中排第一的文件得分 1/61 ≈ 0.016，而在兩份清單中都排第五的文件得分 2/65 ≈ 0.031。

融合後的清單經過排序，前 40 名進入重新排序。[`RERANK_CANDIDATE_LIMIT`][strong-signal] 設定這個預設值，`--candidate-limit` 可以覆寫它。README 的[融合步驟][readme-fusion]與這個 commit 的程式碼有三處不同：它們描述的是對原始問題做一個 LLM 變體、每個查詢都在兩個索引中搜尋，以及送 30 個候選進入重新排序。

`qmd query --explain` 會印出每筆結果的計分：後端分數、RRF 名次、權重、加分，以及每份清單的貢獻。在 [README 的例子][readme-explain]中，原始問題的 BM25 清單以權重 2 把一份文件排在第一，貢獻 2/61 ≈ 0.0328。該文件的 RRF 基礎分數是 0.123，加上 0.05 後為 0.173。

<a id="7-reranking-and-score-blending"></a>

### 7. 重新排序與分數混合

重新排序器 `qwen3-reranker-0.6b-q8_0`（約 640MB）是一個交叉編碼器（cross-encoder）。它把問題與一個候選放在一起讀，並輸出一個相關性分數。它不讀整份文件。對 40 個候選中的每一個，qmd 會[在查詢時重新分塊文件並挑選一個區塊][chunk-select]：包含最多問題詞的那個區塊。問題詞是以空白切開問題、並保留長度超過兩個字元的字詞。意圖詞以[一半權重][intent-weights]計算。如果沒有任何區塊包含這些詞，就使用第一個區塊。只有那個區塊會被送到重新排序器，而若有提供意圖，會被加在問題前面。

重新排序器的分數會[快取在 `llm_cache` 中][rerank-cache]，以重新排序查詢（意圖加上問題）、模型名稱與區塊文字作為鍵。如果 qmd 無法建立重新排序的上下文，每個候選都會[得到 0.5][rerank-fallback]，並在內部標記為 `fallback` 結果。快取程式碼不會檢查這個標記，所以 0.5 會以與真實分數相同的鍵被寫入快取。從程式碼來看，一旦重新排序器恢復運作，使用相同重新排序查詢、模型與區塊的重複查詢，會讀到快取中的 0.5，而不是呼叫模型。這一點沒有被重現驗證。

最終分數[混合了兩個分數][blend]。位置分數是在融合清單中的 `1 / rank`：第一名為 1，第二名為 0.5，第十名為 0.1。另一個是重新排序器的分數。混合比例取決於融合後的名次：

| 融合後名次 | 位置分數權重 | 重新排序器權重 |
| --- | --- | --- |
| 1–3 | 75% | 25% |
| 4–10 | 60% | 40% |
| 11 及以後 | 40% | 60% |

README 說位置感知混合[「prevents the reranker from destroying high-confidence retrieval results」][readme-fusion]（防止重新排序器破壞高信心的檢索結果）。在它的 `--explain` 例子中，融合後的第一名最終得到 0.89 = 0.75 × 1 + 0.25 × 重新排序器分數，所以重新排序器給的分數約為 0.56。

當重新排序器分數介於 0 與 1 之間時，融合後的第一名至少一定得到 0.75 × 1 = 0.75。其他每個位置最多約得 0.636，發生在第 11 名（0.4 × 1/11 + 0.6 × 1）。重新排序會重新安排第 2 名及之後的位置，但永遠不會移動第一名。README 的[分數表][readme-scores]把 0.8–1.0 解讀為「highly relevant」（高度相關），然而即使重新排序器給 0 分，融合後的第一名也能達到 0.75。

`--no-rerank` 會略過重新排序器，並以 `1 / rank` 為每個候選計分，在 CPU 上比較快。MCP 的 `query` 工具有一個 `rerank` 參數，預設為 true。

```mermaid
flowchart LR
  L1["BM25 list for the original question"] --> RRF
  L2["Vector list for the original question"] --> RRF
  L3["Lists for expansion sub-queries"] --> RRF
  RRF["RRF fusion<br/>weight / (60 + rank)<br/>original question's lists ×2"] --> BON["Top-rank bonus<br/>best rank 1: +0.05<br/>best rank 2–3: +0.02"]
  BON --> TOP["Top 40<br/>--candidate-limit"]
  TOP --> CH["One chunk per candidate<br/>most question terms"]
  CH --> RER["Cross-encoder rerank<br/>Qwen3-Reranker-0.6B"]
  RER --> BL{"Blend by fused rank"}
  BL -->|"1–3"| M1["75% position + 25% reranker"]
  BL -->|"4–10"| M2["60% position + 40% reranker"]
  BL -->|"11+"| M3["40% position + 60% reranker"]
  M1 --> OUT["Final order"]
  M2 --> OUT
  M3 --> OUT
  TOP -.->|"--no-rerank"| OUT
```

<a id="8-the-handoff-to-the-agent"></a>

### 8. 交給代理人

qmd 決定要回傳什麼、以什麼形式回傳。代理人建構提示詞並撰寫答案。

[README][readme-agents] 把 `--json`（結構化結果）與 `--files`（相關檔案清單）呈現為面向代理人的格式。`--full` 回傳整份文件而非片段。一筆 JSON 結果帶有路徑、docid、標題、上下文、分數，以及完整本文或比對處周圍的片段。

上下文是使用者用 `qmd context add` 附加到某個路徑上的描述，例如 `qmd context add qmd://notes "Personal notes and ideas"`。README 稱上下文為[「the key feature of QMD」][readme-context]（QMD 的關鍵功能），因為它幫助 LLM 判斷一份文件的用途。[把上下文附加到搜尋結果的程式碼][context-for-file]會把全域上下文與每個相符的路徑前綴串接起來，由一般到具體。上下文只在組裝結果時加入。擴展、搜尋與重新排序都不使用它。

要讀取全文時，代理人可以呼叫 `qmd get`，依路徑或 docid 讀取一份文件，並可選擇指定行範圍；或呼叫 `qmd multi-get`，讀取一個 glob 或以逗號分隔的清單。`multi-get` [會略過超過 64KB 的檔案][multi-get]，除非用 `--max-bytes` 提高上限。MCP 伺服器以工具形式提供相同的操作：`query`、`get`、`multi_get`、`status` 與 `metadata`。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="fusion-weights-the-bonus-and-the-blend"></a>

### 融合權重、加分與混合

RRF 避開了把 BM25 分數與餘弦相似度互相比較的問題。不過，純 RRF 偏好出現在許多清單中的文件，而查詢擴展會產生許多清單。qmd 以原始問題清單的雙倍權重與最高名次加分來抵銷這一點。融合例子中的文件 C 顯示了這種保護能做到什麼程度。兩個常數都是相對於 `k = 60` 起作用，所以改變 `k` 或擴展清單的數量，會改變它們提供多少保護。

接著，混合機制完全保護了融合後的第一名，如第 7 節所推算。一個依 `minScore` 停止、或把 0.8 解讀為「highly relevant」的代理人，可能會為一個集合無法回答的問題接受排名第一的結果。

<a id="what-the-reranker-sees"></a>

### 重新排序器看到什麼

qmd 透過 40 個候選、每個只取一個區塊、且以字面詞彙重疊而非模型來挑選區塊，壓低交叉編碼器的成本。[區塊選擇程式碼][chunk-select]中的註解把對完整本文做重新排序稱為「the critical perf lesson that motivated this refactor」（促成這次重構的關鍵效能教訓）。重新排序器只評斷它收到的那個區塊。如果答案位於同一份文件的另一個區塊中，重新排序器評分的就是錯誤的文字。

<a id="cached-fallback-scores"></a>

### 被快取的退回分數

0.5 的退回分數看起來就像真實分數，並被寫入同一個快取。因此，一次暫時性的重新排序器失敗，可能會在沒有任何錯誤訊息的情況下，持續影響之後的結果。

<a id="course-connections"></a>

## 課程連結

這些連結是貢獻者的解讀，並非課程或 qmd 提出的主張。

<a id="lecture-3-indexing-and-ranking"></a>

### 第 3 講：索引與排序

qmd 的分塊器使用了[課堂分塊表格](../lectures/03-rag-and-agents.md#chunking-changes-what-can-be-found)中的兩種策略：依結構切分，以及讓相鄰區塊重疊。它的 900 token 上限大於投影片的範例範圍 100–500 個 token（課堂將其作為例子給出）。它的重疊量設為 15%，落在投影片的 10–20% 之內，不過 qmd 是以字元來估計。標題前綴類似[上下文化檢索](../lectures/03-rag-and-agents.md#give-isolated-chunks-enough-context)，在嵌入之前加上可識別的文字，但沒有 LLM 撰寫描述：qmd 只加上標題，而 BM25 已經把標題當作獨立的加權欄位來索引。單靠標題能否取得投影片所量測增益的一部分，尚未經過測試。

在排序上，qmd 實作了[混合搜尋投影片](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=49)的 RRF 公式 `1 / (60 + rank)`，並加上投影片沒有呈現的清單權重與最高名次加分。它的重新排序器依循[交叉編碼器的取捨](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=50)：把問題與一個段落放在一起讀，而且只針對一份短清單。位置感知混合是 qmd 自己的設計。

<a id="lecture-3-what-qmd-leaves-to-the-agent"></a>

### 第 3 講：qmd 留給代理人的部分

[四階段觀點](../lectures/03-rag-and-agents.md#an-operational-four-stage-view)指出增強「is easy to overlook: finding the right passage does not help if it is omitted from the generator's context or stripped of its source.」（很容易被忽略：如果正確的段落被排除在生成器的上下文之外，或被剝除了來源，找到它也沒有幫助。）qmd 完成了一半的增強工作。它挑選片段或完整文件，並附上路徑、docid 與上下文。代理人決定什麼進入提示詞。

[代理式 RAG](../lectures/03-rag-and-agents.md#who-decides-when-to-search) 列出三個決策：是否檢索、發出什麼查詢，以及結果是否夠好。qmd 把第一個留給代理人。第二個在使用純文字 `query` 時屬於 qmd 的擴展模型，在使用 `searches` 時屬於代理人。至於第三個，0.75 的下限意味著 qmd 的分數無法替它做出判斷。[第 5 部分的知識缺口案例](../lectures/03-rag-and-agents.md#what-the-categories-change-in-an-investigation)也說了同樣的話：「A high rank only means 'best among these candidates.'」（高名次只代表「在這些候選中最好」。）[代理式檢索與停止這個概念](../concepts/agentic-retrieval-and-stopping.md)涵蓋了這個停止決策。第 5 部分的過時索引失敗也適用：編輯 `index.yml` 在執行 `qmd update` 或 `qmd embed` 之前不會改變任何東西。

<a id="lecture-4-mcp-tool-descriptions"></a>

### 第 4 講：MCP 工具描述

MCP 用戶端透過 [`tools/list`](../lectures/04-tool-use.md#mcp-host-client-server) 讀取每個工具的描述。qmd 的 `query` 描述說「First gets 2x weight」，但 `lex` 項目會先執行。一個把最重要的 `vec` 子查詢放在最前面、後面接著一個有回傳結果的 `lex` 子查詢的代理人，反而會把雙倍權重給了那份 `lex` 清單。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="boundaries"></a>

### 範圍界線

這是對單一上游 commit 的閱讀。沒有評估逐一測試 qmd 的各個階段，因此在任何階段都沒有量測召回率、延遲或答案品質。模型大小與分數表來自 README。有三項行為是從程式碼推論而來、沒有被重現驗證：被快取的退回分數、在過大程式碼區塊內部切開，以及對沒有空格的問題的區塊選擇。片段擷取、後設資料篩選語法、qmd 對嵌入指紋改變的反應，以及各集合的更新指令，都沒有被追蹤。

<a id="open-questions"></a>

### 未解問題

- BM25 把 CJK 詞變成精確的字元片語，而區塊選擇以空白切開問題，所以一個沒有空格的中文問題在兩處都是一個長詞。BM25 會因此漏掉換句話說的中文問題嗎？重新排序器是否通常拿到第一個區塊？Qwen3-Embedding 會讓這種情況改變多少？
- 對於標題沒有資訊量的文件，標題前綴是有幫助，還是增加了雜訊？
- 依 `minScore` 停止的代理人，是否因為 0.75 的下限而接受了無法回答的結果？
- 在真實的重新排序器失敗之後，被快取的 0.5 是否會出現？之後的 qmd 版本是否會標記或略過它？

[readme]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md
[readme-context]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L45
[readme-agents]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L74-L87
[readme-mcp-params]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L186-L195
[readme-fusion]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L543-L558
[readme-scores]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L560-L567
[readme-models]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L580-L590
[readme-config]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L778-L794
[readme-metadata]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L940-L960
[readme-explain]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L1261-L1291
[readme-chunking]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L1471-L1513
[readme-fusion-diagram]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/README.md#L1514-L1551
[syntax]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/docs/SYNTAX.md
[syntax-intent]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/docs/SYNTAX.md#L105-L119
[chunk-constants]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L164-L173
[fingerprint]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L175-L184
[break-patterns]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L216-L235
[best-cutoff]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L300-L349
[token-chunking]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L3833-L3936
[chunk-loop]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L418-L470
[strong-signal]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L476-L482
[cjk]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L922-L950
[fts-ddl]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L1076-L1081
[tables]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L1255-L1310
[docid]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L2724-L2729
[context-for-file]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4142-L4222
[search-fts]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4710-L4800
[knn-filter]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4842-L4873
[search-vec]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L4976-L5040
[expand-query]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L5264-L5270
[rerank-cache]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L5319-L5364
[rrf]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L5371-L5413
[intent-weights]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6024-L6028
[hybrid-weights]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6247-L6249
[hybrid-query]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6251-L6403
[strong-signal-check]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6283-L6306
[chunk-select]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6406-L6431
[blend]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6496-L6512
[structured-weights]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/store.ts#L6726-L6789
[ast-extensions]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/ast.ts#L36-L48
[ast-scores]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/ast.ts#L153-L172
[embed-format]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L86-L121
[default-models]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L280-L285
[expansion-fallback]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L1706-L1721
[rerank-fallback]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/llm.ts#L1733-L1748
[expand-intent-deprecated]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/index.ts#L267-L277
[mcp-query-schema]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/mcp/server.ts#L396-L430
[mcp-http-query]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/mcp/server.ts#L1191-L1215
[multi-get]: https://github.com/tobi/qmd/blob/86d2365d17fc682e491c2c53d1e4a884aee8682a/src/cli/qmd.ts#L1389-L1485
