<!-- translated-from: concepts/agent-computer-interfaces-for-coding.md @ aabf2a6f96bc58e21b7aa2201a60d1e11f30d86a -->
<a id="agent-computer-interfaces-for-coding"></a>

# 程式開發用的代理人－電腦介面

**課程來源：** [第 18 講：程式開發代理人與執行框架設計](../lectures/18-coding-and-software-agents.md#part-4-coding-agents-and-harness-design-pdf-pages-51-73) | [PDF 第 54–63 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=54)

<a id="the-question"></a>

## 問題

介面要如何幫助程式開發代理人（agent）找到正確的程式碼、做出修改，並在指令失敗時恢復？

<a id="design-the-action-and-its-feedback-together"></a>

## 一起設計行動與它的回饋

**代理人－電腦介面（agent-computer interface，ACI）** 定義了模型如何與電腦互動。它包括可用的指令，以及這些指令回傳的回饋格式。更廣義的[代理人執行框架](agent-harness-design.md)還負責管理執行迴圈、停止條件、權限，以及模型能看到哪些歷史紀錄。[SWE-agent 論文](https://arxiv.org/abs/2405.15793)

| 問題 | 介面上的選擇 |
| --- | --- |
| 搜尋結果有很多筆符合。 | 放得下時，把符合的檔案與行一起回傳。如果結果太廣泛，告訴模型縮小查詢範圍。 |
| 整份檔案傾印出來，淹沒了相關的程式碼。 | 顯示一個有範圍的視窗，附上檔名與行號，並讓模型可以要求相鄰的行。 |
| 一次編輯可能讓檔案處於無效狀態。 | 檢查提議的編輯是否有語法錯誤；被拒絕時保留原檔不變，並連同錯誤回傳受影響的行。 |
| 指令沒有回傳任何文字。 | 明確說明它沒有產生輸出。成功的指令也可能是沒有輸出的，因此要把執行狀態當作另一項證據，讓它保持可見。 |

SWE-agent 的例子說明了為什麼呼叫之後的輸出設計很重要。語法檢查可以避免壞掉的編輯影響下一步。但這次編輯是否解決了 issue，仍要由行為測試決定。其他工具也面臨同樣的設計問題，請見[工具的可讀性](tool-legibility.md)。[PDF 第 58–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=58)

<a id="test-the-interface-change"></a>

## 測試介面的改動

**消融實驗（ablation）** 會改變或移除一個元件，以估計它的貢獻。在課堂的 SWE-bench Lite 例子中，把摘要式的搜尋改成一次只顯示一筆結果，在報告的設定下讓解決率從 18% 降到 12%。這個結果適用於受測的模型、介面與任務。後來像 mini-SWE-agent 這樣的例子說明了，為什麼隨著模型改變，值得重新檢視同樣的取捨。[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=62) · [PDF 第 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=70)

**實務延伸。** 要測試新的搜尋介面，就要固定模型、任務、預算與評分器。除了比較任務成功率，也要比較搜尋的回合數，並檢查軌跡，看看代理人是否更早找到相關的檔案。這有助於區分「介面更好」與「只是花了更多時間搜尋的一次執行」。請見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個指令成功結束，卻沒有印出任何東西。執行框架可以立即告訴模型什麼？如果代理人需要確認這個指令做出了預期的修改，它應該檢查什麼？
