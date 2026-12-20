<!-- translated-from: concepts/tool-legibility.md @ 74be24a8e198b45f9c852ca90332cb38cb4c8cf6 -->
<a id="making-tools-legible-and-operable"></a>

# 讓工具易讀且可操作

**來源類型：** 根據外部文章所做的概念整理，不是個人的部署經驗，也不是史丹佛投影片的摘要。

**來源：** Ryan Lopopolo 的 *Harness Engineering* 儲存庫中的 [Make Capabilities Legible and Operable](https://github.com/lopopolo/harness-engineering/blob/226c8d35fb6ea3ed55467753dba6dea2b5fd5778/docs/tool-legibility/README.md)（固定在某個 commit，讓引用保持穩定）。

**課程連結：** [第 4 講：擴展到大量工具](../lectures/04-tool-use.md#part-3-scaling-to-many-tools-pdf-pages-37-45)、[標準介面](../lectures/04-tool-use.md#part-4-standard-interfaces-pdf-pages-47-56)，以及[評估工具使用](../lectures/04-tool-use.md#part-5-evaluating-tool-use-pdf-pages-58-68)。另請參考[學習與選擇工具](learning-and-selecting-tools.md)，以及[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md)。

<a id="the-question-this-essay-helps-answer"></a>

## 這篇文章幫助回答的問題

第 4 講問的是：模型如何學會呼叫工具、如何在眾多候選中找到一個 API，以及如何透過 function calling 或 MCP 這類介面連接。一旦工具可以使用了，周邊的系統還必須提供什麼，代理人（agent）才能可靠地使用它？

這篇文章把易用性描述成一個迴圈：**發現、選擇、呼叫、解讀、修復與驗證**。這是針對已部署代理人的一個設計視角，不是新的基準測試（benchmark）結果，也不是課堂所主張的機制。

| 步驟 | 給工具開發者的問題 | 與第 4 講的連結 |
| --- | --- | --- |
| 發現與選擇 | 代理人在需要時能否找到這項能力，並把它與相似的工具區分開來？ | ToolLLM 的 API 檢索；工具描述與 `tools/list`。 |
| 呼叫 | 介面是否清楚說明必要的引數與權限邊界？ | Gorilla 的 API 呼叫錯誤；schema、宿主分派與驗證。 |
| 解讀與修復 | 結果是否說明發生了什麼、什麼失敗了，以及接下來可以嘗試什麼？ | 跨多次呼叫的工具使用軌跡與失效模式（failure mode）。 |
| 驗證 | 代理人能否在呼叫之後檢查系統狀態？ | 與呼叫形狀及軌跡檢查並行的結果檢查。 |

<a id="discovery-is-more-than-a-long-tool-list"></a>

## 發現不只是一份很長的工具清單

這篇文章區分了*可發現性*與*熟悉度*。一個常見的 CLI 指令，只要模型知道它存在，可能就很容易使用。MCP 伺服器可以公告它的工具與輸入 schema，但每個不熟悉的工具仍可能需要清楚的描述、範例，以及可以解讀的結果。漸進式揭露讓最初的目錄保持精簡，並在選定之後再取回細節。

這延伸了[第 4 講的 ToolLLM 範例](../lectures/04-tool-use.md#toolllm-retrieve-candidate-apis)：縮小候選範圍有助於上下文（context）與選擇，但被選中的介面仍必須是可以理解的。CLI 與 MCP 是有不同取捨的替代介面；文章中的遷移範例並不能確立某一方永遠勝出。請選擇能讓代理人完成並驗證實際工作、同時保留必要權限檢查的那個介面。

<a id="results-and-recovery"></a>

## 結果與復原

工具的結果會成為代理人的下一個觀察（observation）。這篇文章建議：輸出要有長度上限，同時保留真實的執行狀態；失敗時要指出受影響的目標與被違反的條件；並提供取回被省略細節的方法。對於影響重大的行動，檢查模式或 dry-run 模式，再加上事後條件（postcondition）查詢，讓人能檢查這次呼叫會做什麼，以及它實際做了什麼。

設想一個只回傳最後幾行輸出的測試工具。看起來通過的結尾，可能掩蓋了較早的失敗；如果包裝層對管線（pipeline）的處理不正確，甚至可能遮蔽程序的結束狀態碼。比較好的包裝層會執行完整的測試、保留完整日誌與真實狀態、回傳簡潔的失敗摘要，並提供一個穩定的連結或指令來檢查證據。這就是文章中「像設計呼叫一樣仔細地設計*結果*」的例子。

同樣的想法也適用於寫入工具，只是多了一個限制：逾時之後，代理人應該先檢查目標狀態，再進行重試（retry）。[第 4 講的復原小節](../lectures/04-tool-use.md#practical-extension-recovery-and-runtime-evidence)討論了重複效果與冪等性。光是一則結構化的成功訊息，無法證明預期的變更真的發生了。

<a id="what-to-carry-into-an-agent-design"></a>

## 帶進代理人設計的重點

針對一個具代表性的任務，追蹤從使用者請求到觀察到的結果的完整路徑。檢查代理人能否找到工具、從可信的值填入引數、區分格式錯誤的請求與暫時性的失敗、保留證據，並觀察事後條件。接著測試一次失敗的呼叫與一次重複的執行。如果代理人因為缺少某項能力而停下來，請找出最小的缺漏操作，而不是假設模型需要新的提示詞（prompt）。

**本筆記的邊界：** 這是我們對一篇外部文章的解讀，以及它與第 4 講的連結。我們沒有量測它的建議是否能改善某個特定代理人，它的軼事也不應被解讀為 CLI、MCP 或其他工具介面之間的對照比較。授權與人工核准仍是分開的設計決定；可以被發現的工具，並不自動代表是被允許的行動。

<a id="connection-to-practice"></a>

## 與實務的連結

[從 OCR 到 ERP 的實務筆記](../field-notes/ocr-to-erp-validation-gates.md#reading-this-against-the-course)把本頁解讀為要求結果「讓真實狀態保持可見」（"keep its real status visible"），並把它應用到一份由 UiPath 機器人與人共同閱讀的活頁簿。當信用狀流程為一家未知的銀行填入備用代碼時，它會讓該列通過，並只把警告寫進日誌。匯款流程則以相反的方式處理未知銀行：用一個會擋下該列的 `null` 哨兵值。這是貢獻者在一次交付中的經驗，不是文章或課程中的範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個部署工具只回傳「done」以及日誌的最後幾行。這個結果無法支援迴圈中的哪些步驟？更好的結果應該包含什麼？代理人又要如何確認部署真的生效了？
