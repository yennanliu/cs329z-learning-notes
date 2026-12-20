<!-- translated-from: concepts/agent-trajectories-and-loss-masking.md @ 69ff0cb56cb45de7e0e25b92670bb859468fbd90 -->
<a id="agent-trajectories-and-loss-masking"></a>

# 代理人軌跡與損失遮罩

**課程來源：** [第 11 講：代理人資料的類型](../lectures/11-what-data-do-agents-need.md#part-2-types-of-agent-data-pdf-pages-12-18) | [PDF 第 13-17 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=13)

**延伸課程來源：** [第 12 講：SWE-Prime](../lectures/12-data-selection-and-quality.md#swe-prime-select-trajectories-then-select-segments) 與 [AgentRefine](../lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery) | [PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)與[第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63)

<a id="the-question"></a>

## 問題

一份代理人軌跡紀錄包含什麼？在監督式微調（supervised fine-tuning）時，哪些部分會成為預測目標？

<a id="a-trajectory-records-an-attempt"></a>

## 一條軌跡記錄一次嘗試

**推演（rollout）** 是讓代理人在一個任務上執行所做的一次嘗試。它的**軌跡（trajectory）**，或稱 trace，記錄了代理人的輸出、行動，以及環境回傳的觀察。同一個任務跑兩次，可能產生不同的軌跡。任務／環境支援嘗試；一條軌跡記錄一次嘗試。

[第 10 講的共同詞彙](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)定義了同一種紀錄：**試驗（trial）** 是對一個任務的一次嘗試，而軌跡（也稱為 trace 或 transcript）是「一次試驗的完整紀錄」（"complete record of a trial"）（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)）。課堂的[結果投影片](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#results-with-receipts)要求排行榜上的每一列都要有收據（receipts）佐證，而它展示的某次 Terminal-Bench 試驗的收據，除了該次試驗的紀錄、產出物與獎勵之外，還包含一條 112 步的軌跡（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)）。

在第 11 講的[程式開發軌跡圖例](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=14)中，各則訊息在訓練中扮演不同角色：

| 內容 | 在圖例中 SFT 設定裡的角色 |
| --- | --- |
| 系統指令與使用者任務 | 代理人決策的上下文。 |
| 代理人輸出，包括行動，以及有記錄時的推理內容 | 預測目標。較早的輸出也會成為後續步驟的上下文。 |
| 工具結果 | 作為下一個代理人輸出之條件的觀察。 |

外圍的執行框架（harness）決定行動要表示成指令、函式呼叫還是程式碼。請見[代理人執行框架設計](agent-harness-design.md)。

<a id="a-loss-mask-selects-targets-not-readable-context"></a>

## 損失遮罩選擇的是目標，而不是可讀取的上下文

**損失遮罩（loss mask）** 選擇哪些 token 位置會計入訓練目標。在這個例子中，代理人輸出的 token 會計入預測損失；系統、使用者與工具的 token 則不直接作為目標。

模型仍然會讀取工具結果。例如，一個失敗的測試為它提供了預測示範中修復行動的上下文。遮蔽測試輸出，代表我們不會直接訓練模型把那段輸出當作自己的回應重現出來。它不會把輸出從輸入中移除，也不會阻止輸出影響模型學到的回應。

在目標位置上，SFT 會降低示範 token 的負對數機率。損失較低代表模型給示範輸出較高的機率；這本身並不能證明示範是正確的。其他訓練配方可能選擇不同的遮罩。

<a id="one-trace-can-support-different-uses"></a>

## 同一條軌跡可以有不同用途

[從環境到推演的圖](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=17)分支成兩條：給 SFT 用的精選示範，以及給 RL 用的已評分嘗試。SFT 提供要模仿的輸出；RL 提供引導策略更新的獎勵。保留下來的軌跡也可以作為提示詞上下文提供，而不訓練權重。請見[訓練階段](training-stages.md)與[少樣本示範](few-shot-demonstrations-and-bootstrapping.md)。

<a id="select-among-agent-outputs-too"></a>

## 也在代理人輸出之間做選擇

損失遮罩不一定要停在訊息角色的邊界上。第 12 講舉了兩個更細粒度的例子：

- **SWE-Prime：** 保留完整序列作為上下文，但只在被判定值得學習的選定片段上計算損失。一次成功的執行可能包含無效或有風險、不應成為模仿目標的步驟（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)）。請見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)。
- **AgentRefine：** 把錯誤的行動從損失中遮蔽掉，同時保留正確的行動與修正作為目標。錯誤與環境回饋仍作為恢復過程的上下文（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63)）。請見[從失敗的軌跡中學習](learning-from-failed-trajectories.md)。

這些遮罩選擇的是直接的預測目標。它們不會把被遮蔽的文字從輸入中移除，也不保證模型無法學到與之相關的關聯。要選擇哪些行為是理想的，仍然取決於產生這個遮罩的檢查與標註。

<a id="three-masks-do-different-jobs"></a>

## 三種遮罩各有不同工作

課程投影片用「遮罩」（*mask*）這個詞指稱三種不同的機制，分別出現在不同的課堂中。本頁前面提到的遮罩都是損失遮罩。投影片分別介紹每一種機制；以下的比較是本 wiki 的綜合整理。

| 遮罩 | 它控制什麼 | 它在哪裡作用 | 課程來源 |
| --- | --- | --- | --- |
| **因果注意力遮罩（causal attention mask）** | 每個 token 可以注意哪些位置：自己和更早的位置，絕不包括之後的位置。 | 在模型內部，作為注意力計算中的一個步驟。 | [第 2 講](../lectures/02-llms-for-builders.md#what-attention-does)，[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=37) |
| **觀察遮蔽（observation masking）** | 舊的工具結果是否仍完整出現在下一個提示詞中。 | 在執行框架中，於代理人執行時建構每個提示詞的過程裡。不涉及訓練。 | [第 6 講](../lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns)，[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)與[第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=67) |
| **損失遮罩** | 哪些 token 會計入訓練損失。 | 在訓練中計算損失時（在本頁中，是對代理人軌跡做監督式微調）。 | [第 11 講](../lectures/11-what-data-do-agents-need.md#anatomy-of-a-trajectory-what-is-the-model-learning-to-predict)，[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=14)；[第 12 講](../lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery)，[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63) |

以一條程式開發軌跡為例：一個測試失敗，接著代理人修改程式碼：

- **因果注意力遮罩：** 修改內容的 token 可以[注意](attention-and-usable-context.md)到出現在它們之前的測試輸出。測試輸出的 token 則無法注意到修改內容。
- **觀察遮蔽：** 幾個步驟之後，下一個提示詞可以用一個簡短的佔位符取代那段又舊又長的測試輸出。完整的輸出仍可保存在[事件紀錄](stored-history-and-model-context.md#the-record-and-the-view)中（[PDF 第 71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=71)）。
- **損失遮罩：** 在對這條軌跡做 SFT 時，修改內容的 token 是目標，除非[更細粒度的損失遮罩](#select-among-agent-outputs-too)把它們排除在外。測試輸出會被當作上下文讀取，但不是目標，如[前面所說明](#a-loss-mask-selects-targets-not-readable-context)。

觀察遮蔽與損失遮罩都可以作用在工具輸出上，但只有觀察遮蔽會在模型讀到的內容中把它隱藏或縮短，而且只發生在之後的提示詞中。

<a id="check-your-understanding"></a>

## 檢查你的理解

一條軌跡包含一個工具的測試失敗，接著是代理人的程式碼修改。為什麼要把失敗訊息保留在訓練上下文中，同時把它的 token 從預測損失中遮蔽掉？很低的模仿損失能證明這次修改修好了錯誤嗎？

一位隊友說，模型從來沒有看過某個失敗測試的紀錄，因為那份紀錄被遮蔽了。就這三種遮罩逐一來看，模型是否可能讀到那份紀錄？又是在什麼時候？
