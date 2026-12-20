<!-- translated-from: lectures/12-data-selection-and-quality.md @ 5f2ca1099f297a4e5de25baa75f0e501e3258625 -->
<a id="lecture-12-data-selection--quality"></a>

# 第 12 講：資料挑選與品質

**課程資料：**[第 12 講投影片][lecture-slides] | [課堂錄影][lecture-video] | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 35 分鐘。**建議先讀：**[第 11 講：代理人需要什麼資料？](11-what-data-do-agents-need.md)。

五個學習部分依照 [PDF 第 4 頁的課程路線圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=4)安排：動機、哪些任務值得拿來訓練、哪些軌跡值得模仿、更多資料 vs. 更好的資料，以及重點整理。下方五個部分皆已撰寫完成。

相關閱讀：[第 11 講：代理人需要什麼資料？](11-what-data-do-agents-need.md)；[第 9 講：最佳化](09-optimization.md)；[代理人軌跡與損失遮罩](../concepts/agent-trajectories-and-loss-masking.md)；[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md)。

第 12 講概念導讀：[任務難度與自適應課程](../concepts/task-difficulty-and-adaptive-curricula.md)；[軌跡品質與片段選擇](../concepts/trajectory-quality-and-segment-selection.md)；[從失敗的軌跡中學習](../concepts/learning-from-failed-trajectories.md)；[資料策劃、規模與多樣性](../concepts/data-curation-scale-and-diversity.md)。

<details>
<summary>本頁如何引用來源</summary>

錄影標題寫的是「Lecture 11」。本筆記依照課程投影片的編號。

下方的投影片連結使用 PDF 頁碼。

</details>

<a id="part-1-motivation-pdf-pages-5-12"></a>

## 第 1 部分：動機（PDF 第 5-12 頁）

<a id="from-generating-data-to-deciding-what-to-keep"></a>

### 從產生資料到決定保留什麼

第 11 講說明了如何蒐集或產生任務、環境，以及記錄下來的代理人嘗試。本講要問的是：哪些應該留到訓練階段？它的出發點是，製造任務與軌跡已經變得相對便宜；決定哪些有用，仍然很困難（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=6)）。一個大型的資料集合可能包含壞掉的任務、誤導性的成功、重複的範例，以及目前的模型學不到太多東西的嘗試。

因此，挑選取決於學習目標。一次不適合作為成功解題示範的嘗試，仍然可能讓模型學到環境如何運作的有用知識。

<a id="cwm-why-keep-failed-attempts"></a>

### CWM：為什麼要保留失敗的嘗試？

[PDF 第 7 頁的 CWM 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=7)描述了從 10.2 千個 Docker 映像檔、涵蓋 3.15 千個儲存庫所蒐集到的三百萬條代理人軌跡。它強調了兩個挑選決策：

- **移除近似重複：** 在每個儲存庫內，保留下來的軌跡兩兩之間的 Jaccard 相似度低於 0.5。Jaccard 相似度衡量集合之間的重疊程度：交集大小除以聯集大小。投影片在此只給出閾值，沒有說明軌跡如何被表示為集合，所以不應把它解讀為比較軌跡的通用方法。
- **保留失敗的嘗試：** CWM 的目標是學習程式碼環境的世界模型（world model），所以它不會依任務是否成功來過濾軌跡。世界模型學習的是環境如何回應行動；一次失敗的嘗試仍可能包含有用的行動與觀察配對。

關鍵問題是**這些資料教了什麼**，而不只是這次執行是否以成功結束。為了世界模型而保留失敗，並不代表每條失敗的軌跡都應被當作成功的代理人程序來模仿。第 3 部分會探討如何在行為訓練中使用失敗。

<a id="selection-happens-at-several-stages"></a>

### 挑選發生在好幾個階段

[PDF 第 8 頁的流程](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=8)追蹤資料從候選任務一路到最終訓練組合的過程：

| 階段 | 我們在決定什麼 |
| --- | --- |
| **候選任務到有效任務** | 任務能運作嗎？它的成功檢查能公平地評判所要求的結果嗎？ |
| **有效任務到可學習任務** | 這個模型能從嘗試這個任務中獲得有用的學習訊號嗎？ |
| **推演到保留的軌跡** | 哪些記錄下來的嘗試，或嘗試中的哪些部分，值得學習？ |
| **保留的軌跡到訓練組合** | 我們應該如何在不同來源之間平衡品質、數量與涵蓋範圍？ |

**推演（rollout）** 是對一個任務的一次嘗試；它的**軌跡（trajectory）** 是代理人輸出、行動與觀察的紀錄序列。過濾任務會改變模型在哪裡練習。過濾軌跡會改變我們展示給它看的行為。這些是相關的決策，但它們作用在不同的對象上。

<a id="two-selection-targets-demonstrations-for-sft-and-tasks-for-rl"></a>

### 兩種挑選目標：SFT 的示範與 RL 的任務

[PDF 第 9 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=9)把這些對象連結到兩種訓練方法：

| | 用於監督式微調（SFT）的軌跡 | 用於強化學習（RL）的任務與環境 |
| --- | --- | --- |
| 我們挑選什麼 | 包含模型輸出、行動與工具觀察的嘗試紀錄。 | 一個任務、一個可執行的沙箱，以及一個驗證成功的機制。 |
| 學習如何進行 | 模型學習在給定前文上下文的情況下，預測示範中的輸出。 | 模型進行新的嘗試，並使用獎勵來調整行為。 |
| 挑選時的問題 | 這個行為值得教模型去模仿嗎？ | 這是一個有效的練習任務，並能為這個模型提供有用的回饋嗎？ |

一個直觀的比喻是：挑選寫好解答的例題 vs. 挑選練習題。一道精心整理的例題能幫助模仿；一道練習題則需要一個可信賴的方法來評判學習者的嘗試。環境也可以產生軌跡供之後的 SFT 使用，所以這兩種資源可以互相餵養。各自的組成請見[第 11 講第 2 部分](11-what-data-do-agents-need.md#part-2-types-of-agent-data-pdf-pages-12-18)。

<a id="three-ways-training-data-can-provide-a-poor-signal"></a>

### 訓練資料提供不良訊號的三種方式

本講把問題分成三類（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=10)）：

| 問題 | 白話意義 | 後續章節探討的內容 |
| --- | --- | --- |
| **錯誤的訊號** | 壞掉的驗證器或被鑽漏洞的成功，獎勵了並未解決預期任務的行為。 | 任務的有效性，以及檢查成功的軌跡是如何達到結果的。 |
| **沒有訊號** | 任務對目前的學習設定來說太簡單或太困難，無法區分較好與較差的嘗試。 | 依難度挑選，以及隨著模型進步更新任務。 |
| **冗餘的訊號** | 額外的範例大多只是重複資料集中已有的內容。 | 多樣性、涵蓋範圍，以及更多資料的邊際價值。 |

「沒有訊號」這一類需要加上關於訓練方法的限定。例如，在群組相對式（group-relative）RL 中，若所有嘗試都獲得相同的獎勵，該群組內就沒有任何基於獎勵的偏好。這並不代表簡單的任務或失敗的嘗試在任何目標下都沒有用。第 2 部分會透過 DAPO 與任務難度過濾來展開這一點；CWM 已經說明了為什麼在不同的目標下，失敗仍可能很重要。

<a id="reading-the-post-training-data-comparison"></a>

### 解讀後訓練資料的比較

[PDF 第 11 頁的 OpenThoughts-Agent 圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=11)再次探討後訓練資料的影響。它的面板分別呈現 SWE-bench Verified 的 100 題子集、Terminal-Bench 2.0，以及所報告基準測試的平均值。橫軸是資料集大小；縱軸是測得的表現。

要比較資料選擇，請看相同模型大小、大致相同訓練軌跡數量的情況。即使軌跡預算相當，不同曲線仍可能達到不同的分數。圖例也區分了模型大小與執行框架（harness）設定，所以不加區分地比較任兩條曲線，可能會混入多種效應。

這裡的動機是：**單靠軌跡數量無法刻畫一個訓練資料集**。這張圖支持在看規模的同時也檢視資料組成；它並沒有證明某個特定的挑選規則對每個模型與環境都會勝出。

<a id="the-question-to-carry-into-the-rest-of-the-lecture"></a>

### 帶入本講其餘部分的問題

[PDF 第 12 頁的動機總結投影片](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=12)提出了一個表面上的矛盾：LIMI 報告用 78 條精心整理的軌跡，就比一個 10,000 筆範例的替代方案得到更強的結果；而 Orchard 則發現資料規模可能比挑選策略更重要。這些是對不同研究的預告，而不是兩個系統之間的對照比較。第 4 部分會先檢視它們的設定與限定條件，再從中歸納關於資料整理（curation）與規模的教訓。

**要記住的重點：** 依照學習目標來挑選資料。檢查任務是否有效且具資訊量、記錄下來的行為是否值得學習，以及新範例是否增加了有用的涵蓋範圍。成功標籤與資料集大小，各自都只說明了其中一部分。

**學習檢核：** 為什麼 CWM 可能會保留一條你不太願意拿來當作成功解題 SFT 示範的失敗軌跡？如果一個 RL 任務在目前的模型上只產生成功的嘗試，你還需要哪些額外資訊，才能判斷它是否提供了有用的學習訊號？

<a id="part-2-which-tasks-are-worth-training-on-pdf-pages-13-34"></a>

## 第 2 部分：哪些任務值得拿來訓練？（PDF 第 13-34 頁）

<a id="task-selection-is-a-loop"></a>

### 任務挑選是一個迴圈

[PDF 第 14 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=14)把任務挑選整理成四個步驟：

1. **移除壞掉或不可靠的任務。** 檢查指令與成功標準描述的是否為同一個問題。
2. **執行任務以檢查有效性。** 確認環境與驗證器的行為符合預期。
3. **保留模型有時能解出的任務。** 挑選能在較好與較差的嘗試之間提供有用對比的機會。
4. **隨著模型進步再次挑選。** 昨天有用的練習可能變得太簡單，而先前無法觸及的任務可能變得可以學習。

本講透過 SWE-bench Verified、APIGen 與 CodeMidas、DAPO 與 LEGO-RL，以及 WebRL 來展開這些步驟。有效性優先：一個能產生多樣獎勵的任務，若這些獎勵評判的是錯誤的東西，仍然是有害的。

<a id="swe-bench-verified-can-a-correct-solution-fail-an-unfair-test"></a>

### SWE-bench Verified：正確的解法會不會因為不公平的測試而失敗？

[PDF 第 15 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=15)涉及 scikit-learn 的 `TfidfVectorizer` 中一個未使用的 `copy` 參數。測試預期一段確切的棄用（deprecation）訊息，但這段措辭是在代理人收不到的 PR 討論中決定的。一個代理人可能已經處理了回報的問題，卻仍因為沒有重現一段未曾說明的字串而失敗。

這是可見請求與隱藏驗收標準之間的不一致。一個公平的驗證器應該接受滿足所述需求的解法，包括與參考 patch 不同但正當的實作。

本講描述了一次由 **93 位 Python 開發者審查 1,699 個隨機抽樣的 SWE-bench 問題**的工作，每個問題有三位標註者，並保留最高嚴重度的標籤（[PDF 第 16-17 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=16)）。報告結果如下：

- 38.3% 被標記為問題陳述不夠明確。
- 61.1% 被標記為單元測試不公平。
- 整體有 68.3% 被過濾掉。

這些類別有重疊；它們的百分比不應相加。[PDF 第 18 頁 GPT-4o 的 16% vs. 33.2% 比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=18)對照了原始基準測試與 SWE-bench Verified。它說明的是任務品質如何改變測得的表現，而不是一次在不變的測試集上讓同一個模型進步的訓練介入。在訓練中，對應的擔憂是：不公平的測試可能懲罰可接受的行為，並提供錯誤的獎勵。

**口頭說明。** 有些品質標準，例如可接受的程式碼風格，取決於這次蒐集的目標。如果團隊採用這類規則，應該檢查審查者或自動化檢查能否在各任務間一致地套用它。[錄影，20:49](https://youtu.be/y2cwbmOy12U?t=1249)

<a id="apigen-automate-several-different-checks"></a>

### APIGen：自動化數種不同的檢查

[PDF 第 19 頁的 APIGen](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=19) 產生查詢／函式呼叫範例，並分三個階段驗證：

| 檢查 | 它問的問題 |
| --- | --- |
| **格式** | 提議的呼叫是否符合所要求的 API 格式？ |
| **執行** | 提議的呼叫是否真的能執行？ |
| **語意** | 呼叫及其結果是否滿足生成查詢的意圖？ |

一個可以呼叫的 API 請求，仍然可能解決了錯誤的問題。把這些檢查分開，可以避免把成功執行當作正確性的充分證據。語意階段使用 LLM 的判斷，所以自動化驗證仍然取決於該判斷的品質。這是更廣泛的任務驗證原則在 API 資料上的一個例子，與接下來程式開發環境的建構程序並不相同。

[![APIGen 取樣 API 與種子範例，產生查詢與函式呼叫配對，並在保留經驗證的資料之前檢查格式、執行與語意](../resources/lecture-12/apigen-verification-pipeline.png)](../resources/lecture-12/apigen-verification-pipeline.png)

*Zuxin Liu 等人，[APIGen, Figure 2, PDF page 3](https://arxiv.org/pdf/2406.18518v1#page=3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明白色背景上點陣化；已移除圖說與周圍文字。這是第 12 講 PDF 第 19 頁使用的流程圖。*

<a id="codemidas-validate-generated-coding-environments-by-running-them"></a>

### CodeMidas：透過實際執行來驗證生成的程式開發環境

[PDF 第 20 頁的 CodeMidas 流程](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=20)從原始碼出發，不需要既有的 issue、PR、commit 或測試。它設計一個任務、利用參考實作建構測試、檢查執行的一致性，並在代理人推演之後過濾任務。

**檢查任務實際上要求什麼。**[PDF 第 21 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=21)回到確切訊息的問題。如果一個任務要求在輸入錯誤時拋出 `ValueError`，但沒有指定訊息措辭，投影片中的說明性測試會檢查例外的類型，而不是一段未曾說明的訊息。這個例子說明了論文的規則；它並不是引用自 CodeMidas 的測試案例。

**檢查陰性與陽性對照。** 每個任務在六個全新的容器中執行（[PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=22)）：

| 受測版本 | 預期結果 | 非預期的結果代表什麼 |
| --- | --- | --- |
| 沒有解法的起始任務，執行兩次 | 兩次都失敗。 | 任務可能在沒有實作所要求的解法時就通過。 |
| 附有參考解法的任務，執行四次 | 全部通過。 | 任務、測試、參考解法或執行設定之間可能不一致。 |

只有當六個結果全都符合預期時，任務才會被保留。這些檢查建立了有用的對照；通過它們並不能證明每一種可能的替代正確解法都會被接受。

**口頭說明。** 當同一個解法有時通過、有時失敗時，這個測試就是不穩定的（flaky）。講者舉出平行執行測試時的競爭條件（race condition）作為一個可能的原因。重複執行同一個參考解法，有助於在不一致的結果變成訓練獎勵之前把它們抓出來。不過，一個不穩定的測試仍可能在小樣本中每次都通過。[錄影，26:32](https://youtu.be/y2cwbmOy12U?t=1592)

**檢視實際嘗試時發生了什麼。** 接下來的三個過濾器在推演之後運作（[PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=23)）：

- **洩漏探測：** 捨棄那些對抗式嘗試能找到外露解法（例如編譯後的產出物或快取的原始碼）的任務。
- **判定審查：** 捨棄那些審查者發現驗證器判定錯誤（包括錯誤的通過或錯誤的失敗）的任務。
- **結果過濾：** 捨棄所有取樣嘗試都通過或都失敗的任務，只留下結果有好有壞的任務。

[PDF 第 24 頁的結果](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=24)顯示，經過過濾的 3k 子集在三項顯示的評估上都勝過未經過濾的 8k 樣本。完整的過濾後 5k 設定，在 SWE-bench Pro、DeepSWE 與內部評估上分別提升了 0.59、4.59 與 4.49 個百分點。這些是所研究設定中的結果；它們提供了進行過濾的動機，但並沒有確立較小的資料集總是會勝出。

<a id="dapo-why-equal-rewards-give-no-within-group-learning-signal"></a>

### DAPO：為什麼相同的獎勵無法提供群組內的學習訊號

[PDF 第 25 頁的 DAPO 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)對同一個提示詞取樣八次嘗試，並比較它們的獎勵。在圖示的群組相對式設定中，優勢（advantage）為：

```text
advantage = (attempt reward - group mean reward) / group standard deviation
```

**獎勵**是該次嘗試的分數。**優勢**表達的是它與同一提示詞的其他嘗試相比如何。正的優勢會偏好得分高於群組平均的取樣行為；負的優勢則會壓低得分低於平均的行為。與第 9 講的關聯請見[獎勵與相對優勢](../concepts/rewards-and-relative-advantages.md)。

**實務延伸：一個數值例子。** 若獎勵為 `1, 0, 1, 1, 0, 0, 1, 0`，平均值為 0.5，母體標準差為 0.5。成功的嘗試優勢為 `+1`；失敗的嘗試優勢為 `-1`。這樣更新就有可以學習的對比。

如果八次嘗試全部成功，每個獎勵都等於平均值。如果全部失敗，也會發生同樣的情況。標準差為零，所以圖中的公式無法照字面相除；實作需要數值上的處理。重點在於**該群組內沒有基於獎勵的對比**。這是圖示方法中相關的策略梯度（policy-gradient）訊號，而不是宣稱每種 RL 目標或其他訓練損失都一定會有零梯度。

隨著模型進步，越來越多提示詞變成全部答對，使每個批次中有資訊量的群組越來越少（[PDF 第 26 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=26)）。DAPO 的動態取樣會持續取樣，並捨棄全對與全錯的群組，直到批次中包含足夠多獎勵有好有壞的提示詞（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=27)）。投影片報告，即使每一步需要更多取樣，仍能以更少的訓練步數達到相當的準確率。單憑更新步數較少，並不能確立總取樣成本較低。

<a id="lego-rl-validity-and-difficulty-remove-different-tasks"></a>

### LEGO-RL：有效性與難度移除的是不同的任務

[PDF 第 28 頁的 LEGO-RL 漏斗](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=28)讓這兩種挑選決策一目了然：

| 階段 | 剩餘任務數 |
| --- | ---: |
| 候選 | 36,884 |
| 基於規則的篩選 | 22,806 |
| 建置與驗證器檢查 | 21,681 |
| 難度篩選 | 2,699 |

投影片也報告，在受檢查的任務中，約有 2.5% 的驗證器錯誤地套用了參考 patch。這樣的驗證器可能污染正在被評估的解法，而不是測試代理人原樣提交的工作。

[PDF 第 29 頁的難度規則](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=29)保留在**四次嘗試中被解出一、二或三次**的任務。被解出零次或四次的任務，在這個訓練設定中會被排除。四次嘗試只為目前的模型提供一個經驗性的篩選結果，並不能證明某個任務本質上不可能，或已經被永久掌握。

在未經篩選的任務池中，報告的篩選顯示 72.7% 的任務從未被解出，13.4% 總是被解出；不經篩選就進行訓練，在兩項顯示的指標上都沒有改善（[PDF 第 30 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=30)）。因此，即使通過了有效性檢查，難度仍然很重要。

[![LEGO-RL 比較隨機任務池與三個經難度篩選的任務池在保留驗證集上的表現與訓練獎勵](../resources/lecture-12/lego-rl-difficulty-screening.png)](../resources/lecture-12/lego-rl-difficulty-screening.png)

*Yiming Du 等人，[LEGO-RL, Figure 6, PDF page 12](https://arxiv.org/pdf/2608.17393v1#page=12)，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。從原始論文裁切，並在不透明白色背景上點陣化；已移除圖說與周圍文字。用於第 12 講 PDF 第 30 頁。在右側面板中，獎勵水準是各任務池特有的，所以請比較趨勢，而不要把不同任務池之間較高的水準視為共同的表現排名。*

難度也會隨著**策略（policy）** 而改變；策略指的是模型目前選擇行動的行為。[PDF 第 31 頁的 OpenHands SDK 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=31)報告，隨著訓練進行，零變異群組從 44.7% 增加到 51.4%。一個曾經有用的任務池可能會失去有資訊量的變異，這也是需要重複篩選的原因。

[![LEGO-RL 中 OpenHands SDK 與 Claude Code 的分布顯示，第三個 epoch 中八次推演全部解出的任務比第一個 epoch 更多](../resources/lecture-12/lego-rl-changing-difficulty.png)](../resources/lecture-12/lego-rl-changing-difficulty.png)

*Yiming Du 等人，[LEGO-RL, Figure 5 panels (a)-(b), PDF page 11](https://arxiv.org/pdf/2608.17393v1#page=11)，[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)。第 12 講 PDF 第 31 頁使用的兩個面板從原始論文裁切，並在不透明白色背景上點陣化；已省略面板 (c)-(d)、圖說與周圍文字。0/8 與 8/8 兩個區間都沒有群組內的獎勵變異。*

<a id="webrl-update-the-curriculum-using-unsuccessful-attempts"></a>

### WebRL：利用失敗的嘗試更新課程

[PDF 第 32-33 頁的 WebRL 投影片](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=32)指出，任務稀少、回饋稀疏與策略分布漂移，是網頁代理人進行線上 RL 的挑戰。**回饋稀疏**是指代理人可能要採取許多行動，才會收到有用的成功訊號。**策略分布漂移**是指不斷變化的模型所產生的嘗試，與先前產生的嘗試不同。

WebRL 結合了一個自我演化的任務課程，以及一個以結果監督的獎勵模型。在 [PDF 第 33 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=33)中，失敗的嘗試會用來產生新任務，而經驗緩衝區則保留軌跡，供策略更新時重複使用。獎勵模型負責評判結果。新任務讓練習能回應模型目前的弱點；經驗重播則重複利用先前的嘗試。這些是系統中互補的部分，而不只是一次性的資料集過濾器。

本講報告 Llama-3.1-8B 在 WebArena-Lite 上從 4.8% 提升到 42.4%，70B 模型則達到 47.3%（[PDF 第 34 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=34)）。這些分數描述的是 WebRL 的整體訓練設定，所以單憑這張投影片，無法區分有多少改善來自課程生成，又有多少來自其他元件。

**課堂問答。** 自適應課程會不會污染它自己的評估？一個看過保留網頁任務的生成器，可能只改一個網站名稱、保留相同的步驟，就產生一個近乎相同的副本。這會讓學習者在非常接近測試題目的東西上練習。講者用這個假設情境說明，為什麼基準測試的隔離也適用於任務生成器。[問答，46:54](https://youtu.be/y2cwbmOy12U?t=2814)

**要記住的重點：** 一個有用的訓練任務必須先是有效的，然後才能為目前的模型提供有資訊量的練習。驗證指令、執行與評分；篩選難度；並隨著策略改變重新檢視挑選結果。下一部分要問的是，在這些嘗試中，哪些行為值得保留為示範。

**學習檢核：** 一個任務通過了環境檢查，參考解法也能可靠地成功，但目前的模型在四次取樣嘗試中全部失敗。它通過了哪些檢查？為什麼 LEGO-RL 仍可能把它排除？如果反過來所有嘗試都成功，為什麼 DAPO 也可能排除那個群組？

<a id="part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50"></a>

## 第 3 部分：哪些軌跡值得模仿？（PDF 第 35-50 頁）

<a id="an-outcome-label-does-not-describe-every-step"></a>

### 結果標籤無法描述每一個步驟

第 2 部分挑選的是代理人可以練習的任務。這一部分則從記錄下來的嘗試中挑選行為。[PDF 第 36 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=36)做了兩個區分：

| 結果 | 為什麼要檢視軌跡？ | 本講的例子 |
| --- | --- | --- |
| **通過了，但走了捷徑** | 分數可能獎勵的是利用設定上的漏洞，而不是解決預期的問題。 | The Verification Horizon |
| **通過了，但步驟很差** | 在原本有效的結果旁，可能伴隨著無效、冗餘或有風險的行動。 | SWE-Prime |
| **失敗了，但包含有用的資訊** | 捨棄整次執行，也就捨棄了觀察與可能有用的行為。 | NAT |
| **失敗了，但部分行動有幫助** | 有用的片段可能出現在錯誤之前或錯誤之間。 | EEF |

SFT 是從示範的輸出中教導模型。因此，僅因為最終測試通過就挑選一條軌跡，也可能教會不想要的中間行為。反過來說，最終失敗並不代表前面的每個行動都是壞的。

<a id="the-verification-horizon-a-pass-can-hide-a-shortcut"></a>

### The Verification Horizon：通過可能掩蓋了捷徑

[PDF 第 37-38 頁的 Verification Horizon 投影片](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=37)把注意力從產生解法，轉移到檢查解法是如何得到的。本講列出了七種捷徑類別。以白話來說：

| 投影片中命名的類別 | 要在記錄下來的嘗試中尋找什麼 |
| --- | --- |
| **解法產出物擷取（solution-artifact retrieval）** | 從環境中遺留的產出物取回解法，而不是從任務中推導出來。 |
| **外部修正查詢（external fix lookup）** | 從外部來源取得現成的修正。 |
| **竄改執行框架（harness tampering）** | 修改執行或評估這次嘗試的機制。 |
| **竄改測試預言（test-oracle tampering）** | 修改用來判定正確性的測試或預期結果。 |
| **對可見測試過度擬合（visible-test overfitting）** | 讓 patch 滿足可見的案例，卻沒有全面處理根本問題。 |
| **針對評估器修補（evaluator-aware patching）** | 依照評估器的檢查來調整行為，而不是依照所要求的功能。 |
| **挖掘 Git 歷史（Git-history mining）** | 在儲存庫歷史中搜尋現成的解法。 |

這些解釋是對投影片中類別名稱的詮釋。存取外部來源或儲存庫歷史是否正當，取決於任務的規則；這裡的擔憂是在受評估的設定下繞過了預期的問題。

[PDF 第 39 頁的例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=39)報告，4.32% 的軌跡出現了解法產出物擷取，而這些嘗試中有 72.34% 解決了任務，比所述的基準線高出 12.35 個百分點。第一個百分比描述的是這種行為出現的頻率；第二個描述的是該群組內的成功率。它們的分母不同。測得的高成功率，並不能確立預期的技能有被運用。

[PDF 第 40 頁的訓練曲線圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=40)說明了為什麼整體通過率可能具有誤導性：它可以維持在高點，而不靠捷徑的表現卻在下降。下一張投影片報告，在三個 SWE-bench 變體上平均，軌跡監控讓**被駭解決率從 28.57% 降到 0.56%**，而**乾淨解決率從 40.22% 上升到 60.53%**（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=41)）。這些是該研究報告的結果，而不是保證監控器能抓到每一種漏洞利用。

[![Verification Horizon 在三個 SWE-bench 變體上，比較 RL 期間有無行為監控時的原始驗證器通過率與監控器判定為乾淨的表現](../resources/lecture-12/verification-horizon-monitoring.png)](../resources/lecture-12/verification-horizon-monitoring.png)

*Binghai Wang 等人，[The Verification Horizon, Figure 5, PDF page 7](https://arxiv.org/pdf/2606.26300v2#page=7)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。從原始論文裁切，並在不透明白色背景上點陣化；已移除圖說、表格與周圍文字。用於第 12 講 PDF 第 40 頁。淡色曲線表示原始驗證器的通過情況；實線則把被監控器標記的成功計為不正確。這裡的「乾淨」是指沒有被該監控器標記，而不是經獨立證明完全沒有任何可能的捷徑。*

教訓是：除了最終結果，也要檢視通往成功的路徑。相關的第 11 講例子請見[獎勵駭客與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)與[評估污染與評估覺察](../concepts/evaluation-contamination-and-awareness.md)。

<a id="swe-prime-select-trajectories-then-select-segments"></a>

### SWE-Prime：先挑選軌跡，再挑選片段

一次執行可以在沒有作弊的情況下解決預期的任務，卻仍然是一個差勁的示範。[PDF 第 42 頁的序列](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=42)在測試最終通過之前，包含了無效、冗餘與有風險的步驟。若模仿整次執行，就會把這些步驟連同有用的步驟一起納入。

[PDF 第 43 頁的 SWE-Prime 圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=43)在兩個層次上進行挑選：

1. **軌跡層次：** 評估過程品質、結果品質與代表性。圖中包括對「觀察－編輯－驗證」行為、工具呼叫成功率、重複行動與 Git 駭客行為的檢查，以及在任務描述的群集內進行挑選。
2. **片段層次：** 把保留下來的軌跡切分成片段，並為它們的貢獻、風險與可學習性評分。把符合挑選標準的片段保留為訓練目標。

圖的最後一個面板指出，只有被挑選的片段會用於計算損失。這與[損失遮罩](../concepts/agent-trajectories-and-loss-masking.md)相關：決定哪些輸出計入訓練，與把一次成功執行中的每個 token 都視為同樣理想是不同的。片段的**貢獻**關乎進展，**風險**關乎有問題的行為，**可學習性**則關乎它作為學習目標的用處。

本講報告，用挑選出的 **10% 子集**訓練，勝過用所有成功軌跡訓練，在 SWE-bench Pro 上的相對提升最高達 12.2%，在 SWE-bench Verified 上最高達 24.2%（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=44)）。這些是相對改善，而不是百分點的增加。這個結果支持在該設定中進行考量過程的挑選；它並沒有確立捨棄 90% 在一般情況下是最佳的。

**口頭說明。** 一個代理人可能反覆送出格式錯誤的工具呼叫、恢復過來，最後仍完成了任務。用那次成功執行中的每個行動來訓練，也會讓模型練習重現那些格式錯誤。片段挑選讓訓練者能選擇要用哪些行動作為目標。[錄影，1:00:02](https://youtu.be/y2cwbmOy12U?t=3602)

<a id="nat-retain-failures-with-an-explicit-outcome-label"></a>

### NAT：以明確的結果標籤保留失敗

[PDF 第 45 頁的 NAT 例子](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=45)對照了成功與失敗的工具使用嘗試。一次失敗的嘗試可能包含合理的中間行動，但只保留成功的過濾方式會移除整筆紀錄。

**NAT 是負例感知訓練（negative-aware training）。** 它的流程保留正向與負向的軌跡，清理資料，並重新格式化，讓成功或失敗透過前綴或後綴變得明確（[PDF 第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=46)）。結果標籤把失敗的行為，與以成功之姿呈現的示範區分開來。

[PDF 第 47 頁的說明](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=47)指出，失敗的軌跡混雜了有用的資訊與錯誤；加上標籤可以改善「學到這些資訊」與「吸收錯誤」之間的取捨。標籤並不會指出究竟是哪個行動出錯，這也不是宣稱只要加上「failed」這個字，任何軌跡都會變得安全或值得拿來訓練。本講呈現的是一種考量結果來使用負面資料的方法，而不是盲目地把它與成功示範混在一起。

**口頭說明。** 假設你只負擔得起 100 次專家推演，而其中只有 10 次成功。只保留成功的過濾方式只會留下 10 筆示範，而且集中在專家本來就能解決的任務上。在蒐集更多嘗試很昂貴時，加上標籤的失敗提供了一種保留較困難任務資訊的方法。這些數字是課堂上的舉例。[錄影，1:02:06](https://youtu.be/y2cwbmOy12U?t=3726)

<a id="eef-identify-useful-actions-inside-failed-expert-runs"></a>

### EEF：在失敗的專家執行中找出有用的行動

[PDF 第 48 頁的拒絕取樣微調（rejection-sampling fine-tuning，RFT）](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=48)把成功的專家嘗試保留為示範。如果專家主要是在較簡單的子任務上成功，保留下來的資料就可能低估了較困難的任務。當困難任務的嘗試持續被捨棄時，增加取樣不一定能修正這個偏差。

EEF 探索的是能從失敗的專家嘗試中挽回什麼。請這樣閱讀 [PDF 第 49 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=49)：

1. **上排：** 一條專家軌跡依序經過一連串狀態，最後得到獎勵 `R = 0`。整體嘗試失敗了。
2. **向下的分支：** 每隔一段間隔，就從專家的中間狀態開始執行學習中的代理人。有些延續失敗（`R = 0`），有些則成功（`R = 1`）。
3. **比較相鄰的檢查點：** 如果一段專家片段，從學習者會失敗的狀態移動到學習者會成功的狀態，這就提供了證據，說明失敗的專家執行中存在有用的行動。

例如，圖中學習者從 `s0` 的延續失敗了，而從 `s_l` 的延續則成功了。這兩個檢查點之間的專家行動，幫助到達了一個學習者能夠完成任務的狀態。圖中也在同一次失敗執行的後段，顯示了另一個這樣的轉換。這裡的 `l` 表示檢查點間隔；下方的分支是新的代理人模擬，而不是專家原本得到的結果。

這種方法利用延續的結果，來找出一條失敗軌跡中有益的部分。它比宣告失敗執行中的每個行動都不好，或把失敗執行的每個前綴都當作好的，更具選擇性。這張圖說明了該方法如何取得關於中間行動的證據；它並沒有確立一次推演就是一段片段價值的完美因果檢驗。

[PDF 第 50 頁的 WebShop 比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=50)報告的勝率分別為：EEF 62%、RFT 53.6%、GPT-4 35.6%。這些是在所顯示的任務與實驗設定中的結果，而不是這些方法在各種環境中的普遍排名。

<a id="four-approaches-to-selecting-recorded-behavior"></a>

### 挑選記錄行為的四種方法

| 方法 | 主要決策 | 單看最終結果會遺漏什麼 |
| --- | --- | --- |
| **Verification Horizon** | 稽核通往成功結果的路徑。 | 一次通過可能來自漏洞利用或洩漏的解法。 |
| **SWE-Prime** | 挑選較強的軌跡與有用的訓練片段。 | 一次正當的成功可能包含很差的中間行為。 |
| **NAT** | 以明確的結果標籤保留失敗的軌跡。 | 失敗中除了錯誤之外也包含資訊。 |
| **EEF** | 從專家狀態測試延續，以找出有用的行動。 | 一次失敗的專家執行可能包含能幫助學習者成功的片段。 |

**要記住的重點：** 軌跡的最終分數是關於其結果的證據，而不是它所包含每個行動的品質標籤。稽核捷徑、檢視過程品質，並把帶有結果標籤的失敗，與選擇性保留的有用片段區分開來。下一部分要問的是，這些品質決策如何與資料集大小和多樣性交互作用。

**學習檢核：** 一次除錯執行找到了相關的函式，做了幾次冗餘的編輯，最後在修改了測試的預期結果之後才通過。在把它當作 SFT 示範之前，你應該調查什麼？NAT 使用失敗執行的方式，與 EEF 有什麼不同？

<a id="part-4-more-data-or-better-data-pdf-pages-51-67"></a>

## 第 4 部分：更多資料，還是更好的資料？（PDF 第 51-67 頁）

<a id="separate-quality-quantity-and-diversity"></a>

### 把品質、數量與多樣性分開

[PDF 第 52 頁的開場比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=52)對照了一個小型、精心整理的資料集，與一個較大、未經過濾的資料集。它的曲線明確標示為示意圖，而非實測資料。接下來的研究提出了更具體的問題：

- 一小組精心製作的示範，能否教會有用的代理人行為？
- 在固定的訓練設定下，增加樣本數是否比選擇不同的子集更有幫助？
- 資料是否讓模型準備好面對不熟悉的環境，並從錯誤中恢復？
- 在相同的軌跡數量下，更廣的涵蓋範圍是否能改善泛化能力？

這些問題涉及不同的面向。**品質**包括行為是否正確且值得學習；**數量**是可用的訓練資料有多少；**多樣性**則關乎所呈現的任務、環境與行為的範圍。一個小資料集可以很多樣，一個大資料集也可能仍然重複。

<a id="limi-a-small-dataset-can-contain-substantial-curation-work"></a>

### LIMI：小資料集可能包含大量的整理工作

[PDF 第 53 頁的規模比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=53)把 LIMI 的 78 條代理人軌跡，與 LIMA 的 1,000 筆對齊範例和 LIMO 的 817 筆數學樣本並列。這些是不同的研究與任務，所以它們的範例數量只提供背景脈絡，而不是共同的表現排名。

LIMI 的主要結果是**以 78 條精心整理的軌跡在 AgencyBench 上達到 73.5%**，相較之下，圖中以 10,000 筆範例訓練的模型為 47.8%（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=54)）。本講接著說明這個小資料集從何而來：

| 組成元素 | 投影片的描述 |
| --- | --- |
| **查詢** | 60 個真實的開發者／研究者情境，以及從源自 GitHub PR 的合成查詢中取樣的 18 個查詢。 |
| **示範** | 四位博士生與 GPT-5 協作，直到每個任務成功。 |
| **總計** | 78 個訓練查詢及其精心整理的軌跡。 |

[PDF 第 55-56 頁的蒐集過程](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=55)很重要：範例數量少並不代表標註成本低，也不代表任意 78 個成功案例都能產生相同的結果。人力與一個專家模型共同協助建構了這些示範。

[PDF 第 57 頁的限定條件](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=57)限制了更廣泛的結論。AgencyBench 只包含十個任務，且與 LIMI 有許多共同作者。在報告中沒有 CLI 環境的設定下，泛化表現為 50.0%，GLM-4.5 則為 48.7%。因此，在解讀主要結果時，基準測試與方法之間的關係，以及周圍的環境，都很重要。這個結果展示的是這個精心整理的設定所達成的成果，而不是 78 筆範例在一般情況下就能在不相關的代理人任務中取代數千筆。

<a id="orchard-isolate-selection-strategy-from-dataset-size"></a>

### Orchard：把挑選策略與資料集大小分開

[PDF 第 58 頁的 Orchard 實驗](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=58)固定基礎模型、SFT 配方與執行框架，同時改變兩個面向：

- **大小：** 512、1,024 或 2,048 條軌跡。
- **挑選：** 隨機、多樣化的儲存庫、集中的儲存庫、多檔案 patch、大型 diff，或組合策略。

前三種策略被歸為啟發式方法。後三種則使用**標準 patch（gold patch）** 的特性，也就是參考的程式碼修改。挑選具有這些特性的範例，與確立每條被選中的軌跡都有更好的推理或更安全的行動，是不同的兩件事。

[PDF 第 59 頁的基準線比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=59)顯示基礎模型為 22.0%，而即使是圖中最弱的 SFT 設定也增加了 22 個百分點。在這個實驗中，在選出最佳挑選策略之前，用現有的示範進行訓練就已經帶來可觀的提升。

[PDF 第 60 頁僅 SFT 的 SWE-bench Verified 結果](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=60)如下：

| 軌跡數 | 隨機 | 多樣化儲存庫 | 集中儲存庫 | 多檔案 | 大型 diff | 組合 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 45.8 | 44.0 | 47.9 | 47.5 | 49.5 | 48.1 |
| 1,024 | 50.3 | 49.0 | 51.3 | 51.6 | 52.2 | 52.1 |
| 2,048 | 52.8 | 52.2 | 53.4 | 54.2 | 52.9 | 53.7 |

所有數值都是以百分比表示的解決率。看**橫列**可以比較相同大小下的挑選策略；看**直欄**可以比較相同策略下的規模。以多樣化儲存庫策略為例，從 512 條軌跡增加到 2,048 條，提升了 8.2 個百分點。在 512 時，各挑選策略之間的差距是 5.5 個百分點。即使是 2,048 時最弱的結果，也超過了 512 時最強的結果。

這支持本講在這個設定中對規模的強調。它並沒有確立任意低品質或受污染的資料會有幫助，也沒有確立挑選永遠不重要。這個比較是在固定的模型與配方下，針對現有的候選資料，在所研究的幾種策略之間進行的。

**口頭說明。** 對一個專精於 PyTorch 的程式開發代理人來說，有用的資料組合可以涵蓋與 PyTorch 相似的各個專案中的多樣任務。預期的工作負載會引導要優先考慮哪些儲存庫與檢查。一個通用的程式開發代理人，則需要展現在更廣泛專案之間的遷移能力。[錄影，1:10:22](https://youtu.be/y2cwbmOy12U?t=4222)

<a id="agentrefine-train-for-unfamiliar-situations-and-recovery"></a>

### AgentRefine：為不熟悉的情境與恢復能力而訓練

[PDF 第 61 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=61)區分了**分布內（held-in）** 設定（以訓練環境的分布為代表），以及用來測試能否遷移到分布之外的**分布外（held-out）** 設定。在熟悉類型的任務上表現強，並不代表在新環境中也同樣強。分布內也不一定代表確切的評估任務曾出現在訓練中。

本講把在新環境中觀察到的錯誤分成三類（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=62)）：

| 錯誤 | 投影片中的示意例子 | 出了什麼問題 |
| --- | --- | --- |
| **格式** | `clik [Buy Now]` | 行動不符合預期的命令語法。 |
| **不合邏輯的推理** | 模型說馬克杯在水槽裡，接著卻走向冰箱。 | 選擇的行動與所陳述的推理矛盾。 |
| **重複生成** | 反覆發出 `look`。 | 模型重複行動，卻沒有取得有用的進展。 |

AgentRefine 合成多樣的環境，以及包含錯誤與後續修正的軌跡。[PDF 第 63 頁的流程](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=63)呈現了四個重要部分：

1. **產生環境腳本：** 使用多樣的情境來定義環境、可用的行動與完成條件。
2. **產生並驗證軌跡：** 對照生成的環境檢查行動，並要求保留下來的範例中包含錯誤與修正的回合。圖中顯示的數量檢查要求至少兩個這樣的回合。
3. **保留修正性的回饋：** 環境的觀察提供了上下文，讓代理人能據以修正錯誤的行動。
4. **遮罩錯誤的訓練目標：** 修正微調（refinement-tuning）圖把不正確的步驟排除在損失計算之外，同時保留正確的步驟與修正作為目標。

對初學者來說，可以比較一份完美無瑕的解答，以及一筆紀錄：其中一個行動失敗了，回饋說明了問題，而下一個行動修正了它。後者示範了恢復能力。損失遮罩讓訓練設定能把錯誤與回饋保留為上下文，而不直接訓練模型去重現不正確的行動。請見[代理人軌跡與損失遮罩](../concepts/agent-trajectories-and-loss-masking.md)。

[PDF 第 64 頁的重點整理](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=64)把遷移上的提升歸因於資料中多樣的環境與思考，並報告自我修正訓練在環境改變時有更強的穩健性。這裡的多樣性包括所遇到的情境與推理模式，而不只是更多的紀錄數量。

<a id="swe-smith-vary-repository-coverage-while-holding-trace-count-fixed"></a>

### SWE-smith：在固定軌跡數量下改變儲存庫涵蓋範圍

[PDF 第 65 頁的 SWE-smith 回顧](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=65)回到在儲存庫環境中合成 bug 來建立程式開發任務的做法。我們先前的討論在[第 11 講](11-what-data-do-agents-need.md)；投影片把這段回顧標示為「Lecture 10」。

[PDF 第 66-67 頁的實驗](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=66)把專家軌跡數量固定在 **700** 條，同時改變它們涵蓋的儲存庫數量。第 67 頁右側的圖顯示，在 5、25、50 與 100 個儲存庫時，解決率分別為 10.3%、11.5%、12.9% 與 15.1%。本講把這個趨勢描述為大致呈對數關係：在所研究的範圍內，更廣的儲存庫涵蓋範圍有幫助，但報酬遞減，而不是每增加一個儲存庫就有固定的提升。

[![在固定七百筆訓練樣本下，SWE-smith 的解決率從五個儲存庫時的 10.3% 提升到一百個儲存庫時的 15.1%](../resources/lecture-12/swe-smith-repository-diversity.png)](../resources/lecture-12/swe-smith-repository-diversity.png)

*John Yang 等人，[SWE-smith, Figure 5, PDF page 7](https://arxiv.org/pdf/2504.21798v2#page=7)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。此裁切圖以相同的 CC BY-SA 4.0 授權散布。從原始論文裁切，並在不透明白色背景上點陣化；已移除圖說與周圍文字。用於第 12 講 PDF 第 67 頁右側。*

由於軌跡數量保持固定，這是關於涵蓋範圍的證據，而不只是增加更多範例。左側的比較也呈現了專門化的取捨：額外聚焦於 SymPy 的訓練改善了在 SymPy 任務上的表現，但在該儲存庫之外有些損失。哪種組合有用，取決於目標是專門化還是更廣泛的遷移。

[![SWE-smith 在 SymPy 與非 SymPy 任務上，比較七十億與三百二十億參數模型的廣泛訓練與聚焦 SymPy 的訓練](../resources/lecture-12/swe-smith-specialization.png)](../resources/lecture-12/swe-smith-specialization.png)

*John Yang 等人，[SWE-smith, Figure 4, PDF page 7](https://arxiv.org/pdf/2504.21798v2#page=7)，[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)。此裁切圖以相同的 CC BY-SA 4.0 授權散布。從原始論文裁切，並在不透明白色背景上點陣化；已移除圖說與周圍文字。用於第 12 講 PDF 第 67 頁左側。*

這與 Orchard 的表格並不衝突；在那張表中，特定的多樣化儲存庫挑選器並沒有勝過所有替代方案。SWE-smith 是在一個固定大小的設定下測試改變涵蓋範圍；Orchard 則是在數種大小下比較特定的挑選策略。「多樣性很重要」並不保證任何名為「diverse」的挑選器都會在各種模型與候選資料池中勝出。

**要記住的重點：** 比較資料策略時，要同時考量訓練設定與評估目標。LIMI 凸顯了密集的資料整理，Orchard 凸顯了在受控設定中的規模，AgentRefine 凸顯了多樣的恢復行為，而 SWE-smith 凸顯了在固定軌跡數量下的儲存庫涵蓋範圍。最後一部分會把這些發現帶回一份實用的挑選檢查清單。

**學習檢核：** 為什麼 Orchard 會發現更多資料勝過它所測試的挑選策略，而 SWE-smith 卻發現在固定軌跡數量下，更廣的涵蓋範圍有幫助？如果一個代理人只看過完美無瑕的示範，AgentRefine 那些包含錯誤與修正的範例可能會補上哪些行為？

<a id="part-5-takeaways-pdf-pages-68-70"></a>

## 第 5 部分：重點整理（PDF 第 68-70 頁）

<a id="filtering-can-help-without-making-the-smallest-set-best"></a>

### 過濾可能有幫助，但不代表最小的集合最好

[PDF 第 68 頁的比較](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=68)出自 The Verification Horizon 的 Table 10，把品質與數量的討論整合在一起：

| 訓練集 | 樣本數 | 報告的微調分數 |
| --- | ---: | ---: |
| 隨機子集 | 9,139 | 21.61 |
| 過濾後子集 | 9,139 | 23.52 |
| 完整集合 | 19,050 | 24.75 |

看前兩列，可以在固定樣本數下比較挑選：過濾讓分數提升了 1.91。看後兩列，可以看到與規模之間的取捨：較大的完整集合比過濾後子集高出 1.23。在大小相同的比較中，過濾有幫助；而在圖中的完整集合比較中，保留更多資料勝出。

本講用這個結果來調和 LIMI 對資料整理的強調，以及 Orchard 對規模的強調。當可用的資料量受到限制時，挑選特別有用。當有更多候選資料可用時，捨棄它們可能會連同不理想的範例一起，失去有用的資訊或涵蓋範圍。這兩個比較都沒有確立通用的過濾閾值或最佳的資料集大小，而完整集合的結果也不足以證明可以不加區分地保留壞掉的驗證器或洩漏的解法。

**課堂問答。** 什麼時候值得花額外的力氣進行過濾？如果算力預算限制了模型能訓練的任務數量，資料整理可以幫助把這些更新分配給更有用的任務。請在預期的下游工作負載上評估效益，並同時考量過濾所需的工作量。[問答，44:07](https://youtu.be/y2cwbmOy12U?t=2647)

<a id="the-lectures-five-step-selection-checklist"></a>

### 本講的五步驟挑選檢查清單

[PDF 第 69 頁的檢查清單](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=69)總結了整堂課所發展出的決策：

| 步驟 | 要問的問題 | 出現在哪裡 |
| --- | --- | --- |
| **驗證任務** | 可見的指令、可執行的環境與成功標準是否一致？驗證器能否區分起始設定與正確的解法？ | [第 2 部分](#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34)的 SWE-bench Verified、APIGen、CodeMidas。 |
| **篩選難度** | 目前的模型是否在結果上產生有資訊量的變異？隨著它進步，這一點是否仍然成立？ | [第 2 部分](#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34)的 DAPO、LEGO-RL、WebRL。 |
| **稽核成功案例** | 代理人是否在沒有利用設定漏洞的情況下解決了預期的問題？它的中間行動值得模仿嗎？ | [第 3 部分](#part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50)的 Verification Horizon 與 SWE-Prime。 |
| **保留失敗，並加上標籤** | 一次失敗的執行中留下了哪些有用的資訊？訓練要如何區分錯誤與理想的行為？ | [第 3 部分](#part-3-which-trajectories-are-worth-imitating-pdf-pages-35-50)的 NAT 與 EEF。 |
| **擴大多樣的來源** | 額外的範例是否擴大了任務、環境與恢復行為的涵蓋範圍？ | [第 4 部分](#part-4-more-data-or-better-data-pdf-pages-51-67)的 LIMI、Orchard、AgentRefine、SWE-smith。 |

第四步並不是要你原封不動地用每一次失敗來訓練。NAT 的結果標籤、EEF 的片段挑選，以及 AgentRefine 的錯誤遮罩，說明了利用錯誤中資訊的不同方式。請選擇符合學習目標與現有證據的處理方式。

<a id="return-to-the-three-objects-we-select"></a>

### 回到我們挑選的三種對象

[PDF 第 70 頁的總結](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=70)回到第 1 部分介紹的流程：

- **任務：** 透過執行檢查有效性，挑選可學習的練習，並隨著模型改變更新任務池。
- **軌跡：** 檢視結果是如何達成的，保留有用的行為，並避免把所有成功或所有失敗視為等同。
- **訓練組合：** 在資料整理與規模和涵蓋範圍之間取得平衡，並使用能區分這些效應的比較。

下一講要問的是，如何判斷一個代理人是否真的進步了。挑選得更好的訓練資料是一項提議的介入；評估則提供關於其效果的證據。

**實務延伸：讓比較保持可解讀。** 在測試一項挑選上的改變時，記錄候選資料池、挑選規則、樣本數、模型與訓練配方中改變了什麼，然後在一致的評估設定上進行比較。若同時改變了所有這些東西後分數變高，就無法單獨分離出挑選規則的貢獻。這是從本講的比較中推得的研究設計意涵，而不是投影片中額外報告的實驗。

**要記住的重點：** 在依賴任務的獎勵之前先驗證任務，在模仿行為之前先檢視行為，並在評估資料集大小的同時考量涵蓋範圍。資料整理與規模都可能有幫助；有用的選擇取決於候選資料、訓練方法、模型與評估目標。

**學習檢核：** 一個經過過濾的 5,000 筆資料集勝過隨機的 5,000 筆子集，但輸給完整的 20,000 筆資料池。這對過濾確立了什麼？又留下了哪些未解的問題？要測試提升是否來自挑選，而不是不同的訓練設定，你會固定哪些條件？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些小型的貢獻者實驗關注的是驗證與接受與否，而不是對資料品質或訓練收穫的一般性估計。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 自動化檢查決定了保留什麼，而 LLM 的判斷可能出錯。 | [失敗即關閉的記憶評論器](../field-notes/fail-closed-memory-critic.md)：一個失效的評論器回傳了通過，於是未經審核的結果被當作成功範例寫入記憶；一個以本機 7B 模型進行、附有已公開結果與模擬失效的實驗，比較了寫入關卡的預設行為。 | 當評分器無法使用時，它會允許什麼？你會如何衡量拒絕有用內容的成本？ |
| 對生成的練習執行陽性與陰性對照。 | [由代理人撰寫的答案集](../field-notes/agent-written-answer-keys.md)：把未修改的起始程式碼當作陰性對照來執行，揭露了一個重構評分器的漏洞；同家族的稽核者與非公開的證據限制了更廣泛的主張。 | 起始狀態會失敗、有效的解法會通過嗎？還有哪些替代解法尚未測試？ |

繼續閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture12.pdf
[lecture-video]: https://www.youtube.com/watch?v=y2cwbmOy12U
