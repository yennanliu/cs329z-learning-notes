<!-- translated-from: field-notes/shared-compiled-wiki-citation-recheck.md @ 560b2bcba75f3811a4123cc4f4744453e196781c -->
<a id="one-compiled-wiki-shared-by-several-agents-what-happens-to-a-page-when-its-sources-change"></a>

# 多個代理人共用一個編譯式 wiki：當頁面的來源改變時，頁面會怎樣

**貢獻者：** [@7xuanlu](https://github.com/7xuanlu)

**來源類型：** 個人經驗與開源實作研究。

**證據基礎：** 我和幾個程式開發代理人一起建構並使用這個 wiki。以下的機制是透過 commit [`a3e101f`][commit] 的公開程式碼追蹤而來，不是新的執行期實驗。我沒有量測引用檢查的準確度、重新整理的延遲，或對代理人任務成功率的影響。

**課程連結：** [第 7 講：代理人記憶架構](../lectures/07-agent-memory-architectures.md)；[檢索評估與答案依據](../concepts/retrieval-evaluation-and-grounding.md)；[共享狀態與任務所有權](../concepts/shared-state-and-task-ownership.md)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-system"></a>

### 這個系統

[Wenlan](https://github.com/wenlan-app/wenlan) 是一個在我自己電腦上執行的開源 wiki。它把文件、筆記和 AI 對話編譯成頁面。編號的引用標記把主張連結到來源資料；不是每個句子都有標記。我可以開啟、閱讀和編輯這些頁面。

我每天都從 Claude Code、Codex 和 Cursor 使用它。三者都透過一個 MCP 伺服器存取相同的頁面。這個專案還在早期階段，這篇筆記描述的是我自己的工作流程，而不是一群使用者的情況。

[個人代理人作業系統筆記](personal-agent-os-memory.md)和[從觀察到規則筆記](observation-to-rule-promotion.md)描述了記憶如何被整合與提升。這篇筆記從那之後開始。一個頁面已經存在，而它所依據編譯的其中一個來源改變了。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="one-store-several-agents"></a>

### 一個儲存區，多個代理人

MCP 伺服器是一個精簡的用戶端。它的預設端點是 `http://127.0.0.1:7878`，可以用 CLI URL 覆寫（[`client.rs` 第 6–24 行][mcp-client]）。指向同一個 daemon 的代理人共用它的 SQLite 資料庫（[`main.rs` 第 458 行][server-main]）。這就是我的工作流程中各用戶端共用頁面的方式；單單啟動一個 MCP 用戶端，並不保證共用儲存。

代理人之間是以每次請求附帶的 *space* 標籤來區隔，而不是以分開的儲存。有些工具讀取頁面，例如 `read_page`、`list_pages` 和 `get_page_sources`。其他工具寫入記憶，例如 `capture`，或寫入頁面，例如 `write_page`。接受或駁回一個建議的修訂是一種寫入，只能透過本機傳輸使用，遠端 HTTP 不行（[`tools.rs` 中的測試][mcp-http-tests]）。

如果一項更正改變了某個頁面所依賴的來源，新編譯的文字要等重新整理完成後才能取得。已經讀過舊頁面的代理人，不會自動收到新版本。我沒有量測這段延遲。

<a id="when-a-source-changes"></a>

### 當來源改變時

在這裡追蹤的更新與替換路徑中，依賴的頁面會在來源寫入時被標記為 `stale_reason = 'source_updated'`，它們的來源修訂計數器會被遞增，儲存的引用紀錄會被清除（[`db.rs` 第 32370–32379 行][mark-stale]）。舊的文字和任何行內的 `[N]` 標記都會保留。比較每個來源的最後修改時間與頁面最後編譯時間的時間戳，是一個備援機制（[`enqueue_changed_pages`][enqueue-changes]）。

重新編譯和標記是分開的。背景處理和手動重新編譯使用同一個重新整理函式。掃描會選出 `source_updated` 的頁面；如果沒有可用的語言模型，就會略過它們（[`refinery/mod.rs` 第 1436–1466 行][redistill]）。刪除則標記另一種狀態 `source_removed`（[`db.rs` 第 32099 行][source-removed]）；我不把它當成同一條掃描路徑。

用課程的術語來說（[PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=24)），偵測變更是事件驅動的，而重新編譯是一個背景 worker，並有按需執行的備援。

<a id="an-illustrative-trace"></a>

### 一個示意性的追蹤

這是一個虛構的部署政策例子，不是錄下來的執行。假設這是一個一般的編譯頁面、沒有並行寫入，而且更新後的來源已經存進 Wenlan。圖中顯示的是程式碼路徑；我沒有量測這段措辭會產生哪一種引用檢查結果。

```text
Source v1: Every deployment needs approval.
    |
    v
Page P: "Deployment needs approval. [1]"

Source updated: staging may deploy automatically;
                production still needs approval.
    |
    v
P keeps its old prose; marked source_updated;
stored citation records cleared.
    |
    +-- read_page now --> old prose + stale metadata
    |
    +-- refresh --> candidate based on current sources
                       |
                       +-- passes --> eligible to replace P
                       |
                       +-- discarded --> old P remains;
                                         blocked reason recorded
```

在重新整理完成之前，或在候選版本被捨棄之後，讀取都可能回傳舊的政策。代理人是否會注意到這些中繼資料並去檢查目前的來源，尚未量測。取得頁面本身並不能證明代理人正確地使用了它。

<a id="checking-citations-on-the-recompiled-page"></a>

### 檢查重新編譯後頁面的引用

「重新檢查引用」是對實際發生之事的鬆散描述。程式碼更具體，而這個差別很重要。

**舊的引用紀錄會失效。** 標記過時的寫入會把 `citations` 設為 null。這不會把標記從已儲存的文字中移除，也不能確定舊的主張是否仍然成立。

**新的引用會在頁面重新編譯時接受檢查。** 模型撰寫帶有編號標記的新版本。接著，每個有標記的句子都會根據它所引用之來源的聯集來評分（[`citations.rs` 第 192–318 行][citations]）。如果句子的分數低於 0.5，就改試它所在的段落。每個引用都會被儲存為 `verified` 或 `unverified`。

**這項檢查是詞彙層面的。** 支持度取兩個重疊比例中較大的那個：句子的實詞出現在來源中的比例，以及來源的實詞出現在句子中的比例（[`citations.rs` 第 126–145 行][bidirectional]）。這一步沒有模型判斷蘊含關係。程式碼註解記錄了為什麼要用雙向的比例。在 2026-07-03 的一次手動測試中，明顯有支持的主張得分在 0.11 到 0.44 之間，而在下一次執行中得分在 0.65 到 0.71 之間。唯一的差別在於輸出有多冗長。

**沒通過檢查的重新編譯會被捨棄。** 如果沒有任何引用被驗證，或未驗證的多於已驗證的，新版本就會被丟掉，頁面保持不變（[`distill.rs` 第 1450 行][discard-gate]）。頁面接著會記錄一個重新整理被阻擋的原因。自動掃描會略過它；真正的來源變更或明確的重新提煉（re-distill）可以解除阻擋（[`refinery/mod.rs` 第 1468–1484 行][blocked-retry]）。

這個關卡容許一些未驗證的引用：如果至少有一個被驗證，平手也算通過。沒有標記的句子不在這些引用計數之內。因此，通過檢查並不能證明每一項主張都有支持。

<a id="pages-i-edited-by-hand"></a>

### 我手動編輯過的頁面

當 `user_edited` 被設定，或頁面的建立類型是 `authored` 時，頁面就屬於人類所有（[`page_update.rs` 第 114–115 行][human-owned]）。對這類頁面的自動重新編譯，會暫存一張修訂卡片，而不是覆寫文字（[`page_update.rs` 第 331 行][staged-card]）。我可以接受或駁回這張卡片。

這是針對自動重新編譯的規則，不是禁止所有代理人寫入。帶有相符 `expected_version` 的代理人寫入，可以直接更新人類所有的頁面。明確強制的重建可以替換使用者編輯過的編譯頁面，但 authored 頁面仍然會收到卡片。審查鎖會把關每一個機器寫入者（[所有權關卡][ownership-gate]）。

測試涵蓋了使用者編輯的路徑（[`re_distill_stale_pages_user_edited_stages_revision_card_not_source_conflict`][test-card]）與捨棄的路徑（[`refresh_page_discards_unfaithful_synthesis_leaving_page_unchanged`][test-discard]）。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

重新整理關卡限制了哪些替換能夠生效，但留下了第二個問題：舊的文字在它的證據改變之後仍然存在。清除引用紀錄並把頁面標記為過時，是有用的訊號，但不等於讓它退役。`read_page` 會序列化包括 `stale_reason`、`pending_rebuild` 和 `refresh_blocked_reason` 在內的頁面欄位（[處理函式][read-page]、[回應型別][page-response]、[頁面欄位][page-state]）。我沒有量測代理人是否會注意到它們或據此行動。

**通過檢查並不能證明什麼。** 它顯示的是句子或段落範圍的詞彙重疊，不是蘊含關係。一個否定的主張可能和它所矛盾的來源共用大部分的詞；我沒有在這裡測試這種情況。通過檢查也不能證明代理人取得了該頁面、正確地使用了它，或完成了它的任務。

共用一個儲存區也不會同步各代理人的工作上下文。即使兩個代理人的下一次讀取使用同一個資料庫，它們仍可能根據不同版本的頁面行動。

<a id="course-connections"></a>

## 課程連結

<a id="reading-this-against-lecture-7"></a>

### 對照第 7 講來閱讀

**記憶的角色。** 對話追蹤保存了情節（episodes）。編譯出來的頁面可以作為衍生的語意知識；來源文件本身可能也已經包含語意知識。當被檢索進模型呼叫時，兩者也都可能成為工作記憶。這些是角色，不是分開的儲存需求（[第 7 講，記憶類型](../lectures/07-agent-memory-architectures.md#part-2-types-of-agent-memory-pdf-pages-14-22)）。來源連結能幫助讀者檢視一項衍生主張的依據，正如[觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)所建議的。

**先維護，再檢查支持度。** [PDF 第 61–64 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=61)上的 A-Mem 與 Mem0 圖示，描述了不斷演進的筆記，以及決定 ADD、UPDATE、DELETE 或 NOOP。這些圖示沒有呈現一個獨立的、更新後的來源支持度檢查。這個案例檢視的是編譯時的詞彙檢查；並不是在主張這兩個系統缺乏其他驗證。

**把評估的各階段分開。** 課程警告，抽象化可能引入沒有依據的結論（[PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=66)）。在這裡，引用關卡針對的是這項風險的一部分。[檢索評估與答案依據](../concepts/retrieval-evaluation-and-grounding.md)和課程的[診斷順序](../lectures/07-agent-memory-architectures.md#practical-extension-diagnose-where-a-memory-failure-occurred)解釋了為什麼來源檢查、檢索、正確使用和任務成功需要各自的證據。

**對照 #76。** [從觀察到規則筆記](observation-to-rule-promotion.md#what-the-system-cannot-do-retire-a-rule)把來源的重新驗證當作公理，並把退役列為尚未設計。在 wiki 這一端，從來源變更觸發到依賴頁面的機制是在程式碼中實作的，而不是交給一條指示。退役在這裡同樣還沒有。如果替換版本沒通過引用關卡，舊頁面仍然可以取得，並帶有過時與重新整理被阻擋的中繼資料。這個失敗並不能確定舊的文字是否仍然有依據。

[較近的儲存區實務筆記][nearer-store]量測了當兩個儲存區包含同一事實的不同版本時，經確認的頁面讀取情況。這個案例追蹤的是一個共用儲存區在來源更新後提供了什麼；代理人的讀取選擇和之後的使用，在這裡仍未量測。

**使用者控制。** [第 7 講第 5 部分](../lectures/07-agent-memory-architectures.md#privacy-and-user-control-knowing-is-different-from-disclosing)說明了檢視與更正的動機。在上述所有權規則的範圍內，修訂卡片讓我能控制手動編輯過的頁面的自動重新編譯。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="what-i-would-change"></a>

### 我會改變什麼

- **在更信任這項檢查之前，先量測它。** 從我自己的頁面建立一個小型的標註集，包含有支持、無支持和否定的句子，並收集成功與被捨棄的重新編譯中已驗證和未驗證的數量。
- **測試代理人是否會尊重過時狀態的欄位。** `read_page` 會揭露它們。我會檢查代理人是否注意到它們、是否要求最新的證據，還是照樣重複使用舊的文字。
- **決定一個反覆失敗的頁面應該變成什麼。** 無限期保留舊文字是一個退役問題，和 #76 留下的問題相同。

<a id="open-questions"></a>

### 待解問題

- 如果兩個代理人讀取同一個頁面，其中一個引發了重新編譯，另一個代理人是根據哪個版本行動的？[共享狀態與任務所有權](../concepts/shared-state-and-task-ownership.md)針對任務帳本提出了同樣的問題。
- 以模型為基礎的蘊含檢查，對邊界情況的句子會有幫助嗎？它又會帶來哪些額外成本和失效模式？

<a id="evidence-boundary"></a>

### 證據的邊界

- 設計細節是從 commit [`a3e101f`][commit] 的程式碼讀出來的。行號連結指向該 commit。
- 0.11–0.44 和 0.65–0.71 的分數來自一段記錄一次手動執行的程式碼註解。它們不是經過量測的分布。
- 使用情況的陳述描述的是我自己在 Claude Code、Codex 和 Cursor 上的日常工作流程。這個專案還在早期階段，這篇筆記不對其他使用者做任何主張。
- 我沒有量測檢查的精確率或召回率、重新編譯的成本、重新編譯的延遲，或手動編輯過的頁面多常收到修訂卡片。

[commit]: https://github.com/wenlan-app/wenlan/tree/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8
[mcp-client]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-mcp/src/client.rs#L6-L24
[server-main]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-server/src/main.rs#L458
[mcp-http-tests]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-mcp/src/tools.rs#L5666-L5777
[mark-stale]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/db.rs#L32370-L32379
[source-removed]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/db.rs#L32099
[redistill]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L1436-L1466
[blocked-retry]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L1468-L1484
[citations]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/citations.rs#L192-L318
[bidirectional]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/citations.rs#L126-L145
[discard-gate]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/synthesis/distill.rs#L1450-L1460
[human-owned]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/post_write/page_update.rs#L114-L115
[staged-card]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/post_write/page_update.rs#L331
[test-card]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L4791
[test-discard]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/synthesis/distill.rs#L2995
[enqueue-changes]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/refinery/mod.rs#L1415-L1429
[ownership-gate]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-core/src/post_write/page_update.rs#L118-L150
[read-page]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-mcp/src/tools.rs#L2540-L2571
[page-response]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-types/src/responses.rs#L508-L512
[page-state]: https://github.com/wenlan-app/wenlan/blob/a3e101fb66ec0b06ccddc5d09ccbe120481f56f8/crates/wenlan-types/src/pages.rs#L25-L44

[nearer-store]: https://github.com/bohr109/cs329z-learning-notes/blob/eeb5a7e580290a9517614348e2969a161571683c/field-notes/nearer-store-wins.md
