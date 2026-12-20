<!-- translated-from: concepts/feedback-grounded-revision.md @ fd64c612e4f9070355ae5281e4313590370181b5 -->
<a id="feedback-grounded-revision"></a>

# 以回饋為依據的修正

**課程來源：** [第 6 講：Reflexion 與 CRITIC](../lectures/06-agent-design-patterns-and-scaffolds.md#reflexion-use-feedback-on-the-next-attempt) | [PDF 第 37–42 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=37)

**其他課程來源：** [第 9 講：上下文最佳化](../lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69)與[用代理人進行最佳化](../lectures/09-optimization.md#part-4-optimization-with-agents-pdf-pages-105-116)

<a id="the-question"></a>

## 問題

什麼時候再嘗試一次能改善代理人（agent）的答案或行動（action）？又是什麼讓它的回饋值得信任？

<a id="a-revision-needs-a-signal"></a>

## 修正需要一個訊號

在 **Reflexion** 中，一個執行者嘗試完成任務，一個評估者提供回饋，接著反思（reflection）步驟為下一次嘗試記下一則簡短的教訓（[PDF 第 37–40 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=37)）。這則教訓會進入代理人的上下文（context）；模型的權重不會在每次嘗試後更新。當評估者能辨識出一個下一次嘗試可以處理的真實失敗時，這個迴圈才有用。

在沒有新證據的情況下，要求模型重新考慮自己的答案，效果較弱。課堂上關於自我修正的提醒顯示，在所引用的研究中，這種「第二意見」可能讓結果變得更糟（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=41)）。**CRITIC** 在修正之前，會使用外部檢查（例如搜尋或計算機）作為批評的依據（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=42)）。經過檢查的結果可以指出某個具體錯誤；光是一段流暢的批評，無法確立錯誤真的存在。

在加入修正迴圈之前，先明確定義它的**訊號**（什麼證據顯示有問題）、**範圍**（可以改變什麼），以及**停止條件**（何時接受、升級處理或結束）。一個在沒有獨立訊號的情況下反覆評判自己輸出的迴圈，可能會強化錯誤，並在沒有改善任務的情況下花掉更多 token。[LM 程式與以指標驅動的最佳化](lm-programs-and-optimization.md)中關於指標的提醒也適用：回饋只能在它實際檢查到的部分引導改進。

<a id="a-lesson-can-become-a-reusable-memory"></a>

## 一則教訓可以變成可重複使用的記憶

第 7 講以[反思式記憶整合](../lectures/07-agent-memory-architectures.md#pattern-3-reflective-memory-consolidation-pdf-pages-50-56)的角度重新討論 Reflexion：一次嘗試的回饋會產生反思文字，讓之後的嘗試可以使用（[PDF 第 51–52 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=51)）。Generative Agents 也會把較高層次的反思，與觀察（observation）和計畫一起儲存（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=54)）。

重複使用一則教訓，會讓它的影響延伸到單次修正之外，所以要把教訓與它的證據區分開來。對一次失敗嘗試看似合理的解釋，可能是錯的。[觀察與推論出的記憶](observations-and-inferred-memories.md)說明了這個區別，以及保留一個沒有根據的結論的風險。

<a id="revise-an-attempt-or-optimize-a-reusable-system"></a>

## 修正一次嘗試，還是最佳化一個可重複使用的系統？

回饋可以在不同範圍影響不同的產出物：

| 範圍 | 修正的是什麼？ | 需要什麼證據？ |
| --- | --- | --- |
| **目前的任務嘗試** | 這個任務的答案、計畫或下一次嘗試。 | 揭露出下一次嘗試可以處理之問題的回饋，如 Reflexion 或 CRITIC。 |
| **可重複使用的提示詞設定** | 跨任務使用的指示或示範。 | 在任務範例上對候選版本所做的評估；請參考[反思式提示詞最佳化](reflective-prompt-optimization.md)。 |
| **可重複使用的實作** | 執行框架（harness）程式碼或其他實驗目標。 | 實際執行過的實驗、保留下來的版本，以及有意義的結果檢查；請參考[由代理人驅動的最佳化迴圈](agent-driven-optimization-loops.md)。 |

這些範圍可能重疊：從一次失敗得到的教訓，可能暗示一個可重複使用的變更。**實務延伸：** 修好那個案例，是關於那個案例的證據，不足以確立一個被廣泛套用的變更對其他任務也有幫助。保留原始證據、測試相關的回歸，並把挑選候選版本用的案例與最終評估分開。這些修正範圍本身都不必然需要更新代理人所用 LLM 的權重。

<a id="connection-to-practice"></a>

## 與實務的連結

[警報調查實務筆記](../field-notes/alert-investigation.md)描述了一個計畫：把人工回饋轉成案例，用來檢查必要的證據、參數與最終分析。這會比籠統地要求「再試一次」提供更具體的訊號。這個評估迴圈是提議中的工作，不是量測過的結果，也不是宣稱該系統實作了 Reflexion。

[Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#practical-extension-what-would-make-this-loop-trustworthy)檢視了一個已發表的迴圈：它把從業人員的更正與正式環境的追蹤紀錄，轉成經過審查的發現、針對性的評估、回歸檢查與候選程式碼變更，因此回饋修正的是一個可重複使用的實作，而不是單一次任務嘗試。作者主張，在系統依據回饋進行最佳化之前，應該先裁定回饋本身，因為「判定原本的輸出是錯的，需要上下文與適當的審查者」（"deciding that the original output was wrong requires context and an appropriate reviewer"）。作者也建議保留另外的評估案例，在反覆最佳化之後用來判斷推廣能力，這正是本頁實務延伸所做的區分。該筆記根據的是一篇已發表的文章，而不是對實作的稽核，它提出的檢查是作者的問題，而不是在實作中驗證過的控制措施。

還有一些實務筆記在問：什麼證據支持一項更正？

- 在[推論歸屬實務筆記](../field-notes/inferred-attribution-in-durable-memory.md#approach-and-evidence)中，代理人的批次更正重新閱讀了一份會議逐字稿，並把一個推論出的行為者從一個組織改到另一個組織。代理人「有時間戳記，也有一個說得過去的文法解讀」（"had a timestamp and a defensible grammatical reading"），但作者的第一手知識補上了新解讀所遺漏的指涉對象：一個聯合團隊。
- 在[遮蔽實務筆記](../field-notes/redaction-rules-and-downstream-extraction.md#approach-and-evidence)中，一位工程師回報，一次修正讓作者的小型樣本集中部分必要的機構地址變得可讀，但結構相似的頁面仍有一部分被遮住。作者把仍然失敗的那一頁視為「比一句『提示詞已經更新』的保證更有用的回饋」（"more useful feedback than an assurance that the prompt was updated"），並會把改善了的頁面與失敗的頁面一起保留為回歸案例。

這些是貢獻者的經驗，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人在呼叫了規定的工具之後，給出一個充滿自信的建議。第二次模型呼叫說這個建議看起來不錯，但有人發現證據支持的是另一個結論。什麼樣的回饋會讓重試更有用？
