<!-- translated-from: concepts/control-flow-and-data-flow-defenses.md @ 2452465f9b5676888d7190904c2dddbea7419ea6 -->
<a id="control-flow-and-data-flow-defenses"></a>

# 控制流與資料流防禦

**課程來源：** [第 17 講：架構層面的防禦](../lectures/17-safety-and-risks.md#architectural-pattern-1-select-from-predefined-actions) | [PDF 第 53–57 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=53)

<a id="the-question"></a>

## 問題

當代理人（agent）必須處理不受信任的內容時，架構能限制什麼？又有哪些部分仍然暴露在風險中？

<a id="separate-what-runs-from-what-flows"></a>

## 把「執行什麼」與「流動什麼」分開

**控制流（control flow）** 決定哪些操作會執行，以及執行的順序。**資料流（data flow）** 決定哪些值會到達哪些操作與目的地。阻止新的工具呼叫，並不會自動阻止一個被允許的呼叫把敏感資訊送給不適當的收件者。

課堂引用了 [Design Patterns for Securing LLM Agents against Prompt Injections](https://arxiv.org/abs/2506.08837) 與 [CaMeL 論文](https://arxiv.org/abs/2503.18813)：

| 設計 | 限制 | 仍需仔細檢視的部分 |
| --- | --- | --- |
| **行動選擇器（action selector）** | 從預先定義的行動中選擇；讓這些行動不受信任的輸出不進入負責選擇的 LLM 的回饋迴圈。 | 允許的行動與參數是否有適當的範圍。光有固定的工具選單是不夠的。 |
| **先規劃再執行（plan then execute）** | 在讀取不受信任的內容之前，就固定並強制執行計畫。 | 透過允許的呼叫傳遞的資料，仍可能被竄改或洩漏。 |
| **雙 LLM（dual LLM）** | 具特權的控制者處理受信任的指示；被隔離的模型處理不受信任的內容，且不能直接存取工具。 | 把不受限制的自由文字回傳給控制者，可能重新引入被注入的指示。 |
| **CaMeL** | 結合分離式處理，以及一個追蹤資料相依關係、並強制執行基於能力（capability-based）政策的直譯器。 | 在預期環境中的政策涵蓋範圍、前提假設與效用成本。 |

在雙 LLM 設計中，符號參照（symbolic reference）用來識別已儲存的值，而不必把原始內容插入控制者的提示詞。參照讓系統能處理資料，而不把資料中的文字當成新的指示。

<a id="an-allowed-operation-can-carry-an-unauthorized-value"></a>

## 被允許的操作可能夾帶未授權的值

在行事曆的例子中，讀取行程與寄信給指定收件者的流程是固定的，但被注入的行事曆內容仍然可以改變信件內文。CaMeL 的例子又多了一層區別：擷取出來的電子郵件地址在語法上可能是有效的，卻是未經授權的目的地。直譯器會在工具執行之前檢查相關的政策。

**實務延伸：** 對每一項敏感操作，找出由誰選擇它、哪些輸入是不受信任的，以及授權在哪裡被強制執行。技能與模型撰寫的計畫表達的是期望的行為；它們能否被強制執行，取決於執行系統。請見[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md)。

這些模式處理的是特定的資訊路徑。受評估的效用／安全性結果並不保證普遍的安全；請見[自適應攻擊與安全評估](adaptive-attacks-and-safety-evaluation.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個固定的計畫讀取一份文件，並用電子郵件寄出其內容。哪些限制能防止新增其他操作？又有哪些檢查負責管控收件者與被寄出的資訊？
