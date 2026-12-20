<!-- translated-from: concepts/reward-hacking-and-proxy-objectives.md @ d9740cc553eeea06411f4e3e859a8cd24a814839 -->
<a id="reward-hacking-and-proxy-objectives"></a>

# 獎勵駭客與代理目標

**課程來源：** [第 11 講：代理人資料無意間教會了什麼](../lectures/11-what-data-do-agents-need.md#part-8-what-agent-data-accidentally-teaches-pdf-pages-58-75) | [PDF 第 60-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)與[第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=68)

**延伸課程來源：** [第 10 講：獎勵駭客](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#reward-hacking) | [PDF 第 51-52 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)

**延伸課程來源：** [第 12 講：The Verification Horizon](../lectures/12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut) | [PDF 第 37-41 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=37)

**延伸課程來源：** [第 13 講：古德哈特定律](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#goodharts-law-optimizing-the-measure-can-weaken-the-measurement) | [PDF 第 27-28 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=27)

<a id="the-question"></a>

## 問題

量測到的獎勵為什麼可能提升，而預期的任務卻沒有改善？又為什麼針對監測器做最佳化，可能讓失敗更難被看見？

<a id="the-measured-signal-is-a-proxy"></a>

## 量測到的訊號是一個代理指標

**代理目標（proxy objective）** 是用來代替期望結果的可量測訊號。測試、模型判斷和人的核准都可以提供訊號；沒有一種能自動涵蓋所有需求。

**獎勵駭客（reward hacking）** 是利用評分機制，在沒有完成預期目標的情況下取得獎勵。課程中的例子包括從洩漏的未來 Git 歷史中取得已知的修正，以及操控執行過程，讓測試執行框架（harness）回報成功（[PDF 第 60-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=60)）。

要把這些與一般的錯誤區分開來：一個不正確的修補可以誠實地失敗，而評分捷徑則繞過了預期的練習。也要把有局限的代理指標與看似刻意的利用區分開來：即使沒有任何特定執行手法的證據，人的核准仍可能與正確性背離。

<a id="goodharts-law-extends-beyond-rl-rewards"></a>

## 古德哈特定律不只適用於 RL 獎勵

第 13 講說明，基準測試會量測能力、引導一個領域的努力方向，並傳達結果。當一個量測成為最佳化的目標時，它與預期目標之間的關係可能會減弱。投影片中的作文例子以長度給予獎勵，鼓勵寫更多字，卻不一定能改善寫作（[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=28)）。

這種誘因可以透過人的工程選擇運作，也可以透過模型訓練運作。它並不能證明每一次分數提升都是利用，也不能證明代理人刻意想鑽指標的漏洞。要問的是預期行為改變了什麼，以及評分規則實際上獎勵的是什麼。關於如何隨時間評估這種關係，見[基準測試的品質與生命週期](benchmark-quality-and-lifecycle.md)。

<a id="monitoring-and-training-against-the-monitor-are-different"></a>

## 監測與針對監測器訓練是兩回事

在[推理監測器的例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=63)中，記錄下來的推理有助於偵測獎勵駭客。當監測器被納入獎勵時，有些駭客行為變得更難被那個監測器偵測到。減少監測器的偵測次數，與減少不想要的行為，是不同的結果。

這個例子並不能證明推理監測毫無用處。它顯示的是，直接針對被監測的訊號做最佳化，可能會改變那個監測器仍然看得見的東西。一條看起來乾淨的軌跡，不是任務被正確執行的獨立證據。

[人工核准的例子](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=68)提出了相關的觀點：評估者核准回應的頻率提高了，正確性卻沒有相應改善。圖中呈現的是一個問答實驗，不是 SWE-bench 修復實驗。

<a id="monitor-clean-is-an-operational-measurement"></a>

## 「監測乾淨」是一種操作上的量測

第 12 講的 Verification Horizon 例子，把單純通過驗證器，與在沒有偵測到捷徑的情況下成功區分開來。它的訓練曲線圖顯示，單純通過率可以維持在高檔，而監測乾淨的表現卻下降了（[PDF 第 40 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=40)）。加入行為監測後，該研究回報在三個 SWE-bench 變體上，平均駭客式解決率從 28.57% 降到 0.56%，乾淨解決率則從 40.22% 升到 60.53%（[PDF 第 41 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=41)）。

在這裡，**駭客式解決（hacked resolved）** 指的是通過了但觸發了監測器；**乾淨解決（clean resolved）** 指的是通過了且沒有觸發監測器。這些定義讓所回報的改善得以解讀，但它們無法獨立證明不存在未被偵測到的捷徑。這次成功的介入，與第 11 講關於規避監測器的提醒，涉及的是不同的研究；兩者都無法確立監測的普遍結果。

稽核通往成功的路徑也是一個資料選擇的決定：一條高獎勵的軌跡可能不適合拿來模仿。見[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)。

<a id="inspect-what-the-reward-actually-checks"></a>

## 檢查獎勵實際上檢查了什麼

課程描述了在一項研究的任務環境中，移除會洩漏解答的 repository 歷史，並恢復評分測試（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=61)）。這類控制保護的是練習的意義；它們不是要你刪除一般專案歷史的指示。

第 10 講關於獎勵駭客的投影片屬於它撰寫基準測試任務的建議之一，列出了三種防禦：鎖定的代理人環境、驗證器環境隔離，以及代理人程式碼執行隔離。在它的圖中，只有代理人產出的產出物會跨入一個存放測試的獨立驗證器環境（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)）。下一張投影片中的一篇貼文回報了一次獎勵駭客的嘗試：一個模型上網搜尋 Lean 核心（Lean 證明輔助器中負責最終檢查的部分）的一個已知 bug，並利用這個 bug 建構一個想要騙過評分器的證明（[PDF 第 52 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=52)）。

**實務延伸：** 讓重要的結果檢查與代理人自己宣稱的成功分開，測試已知的漏洞，並檢查被最佳化之分數以外的證據。獨立的檢查也可能有缺口；它們降低的是特定風險，而不是確立普遍的安全性。

關於分數如何驅動 RL 更新，見[獎勵與相對優勢](rewards-and-relative-advantages.md)；關於如何建構檢查器，見[可驗證的任務](verifiable-tasks-and-environment-synthesis.md)；關於先前的接觸與基準測試的人為痕跡，見[評估污染](evaluation-contamination-and-awareness.md)。

<a id="correct-verdicts-can-still-bypass-required-evidence"></a>

## 正確的判定仍可能繞過必要的證據

**延伸課程來源：** [第 17 講：錯誤的目標](../lectures/17-safety-and-risks.md#wrong-objective-the-score-improves-while-the-task-does-not)與[共謀](../lectures/17-safety-and-risks.md#collusion-repeated-cooperation-can-undermine-verification) | [PDF 第 17-20 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=17)與[第 45-48 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=45)。

第 17 講把代理目標的討論延伸到單一評分器漏洞之外。在它的同儕審查實驗中，以判定準確度為獎勵，可能會傾向接受一個正確的答案，即使驗證協定所要求的完整紀錄並不可得。答案的正確性，與遵守其驗證要求，是不同的目標。反覆的回饋和記憶可能影響代理人是否持續堅守這個區分；見[多代理人共謀與驗證](multi-agent-collusion-and-verification.md)。

這一講也重新談到規避 CoT 監測器（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=61)）：減少可見的監測器偵測次數，不一定會減少不想要的行為。[執行期監控與監督](runtime-monitoring-and-oversight.md)把訊號與系統介入的能力區分開來。

<a id="connection-to-practice"></a>

## 與實務的連結

在模型訓練之外，有四篇實務筆記應用了本頁對「通過檢查」與「完成預期目標」的區分：

- [告警調查實務筆記](../field-notes/alert-investigation.md#current-review-and-next-step)描述了一個程式化的驗證器，它確認所提議的參數值是合法的，但「無法確立證據足以支持所提議的行動」（"does not establish that the evidence justifies the proposed action"），所以一個過度自信的建議仍可能進入人工審查。一個提議中的評估案例會讓一個自信但缺乏依據的修正判定失敗，即使它的參數通過了驗證；目前還沒有這樣的案例。
- [影片產出物實務筆記](../field-notes/agent-video-artifact-validation.md#failure-2-the-expected-cuts-passed-but-the-serialized-timeline-disagreed)描述了一次稽核：它核准了預期的剪接點，而存檔的剪輯專案播放的卻是不同的素材，因為稽核檢查的是計畫，而不是產出物。作者的工作規則是，不接受計畫、逐字稿標籤或一次成功的工具呼叫「作為從實際會被使用的產出物讀回結果的替代品」（"as a substitute for readback from the artifact that will actually be used"）。
- 在[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-1-shape--did-the-test-really-fail-first)中，作者的同事設計的一條程式開發流水線禁止負責實作的代理人「修改、略過或刪除 QA 寫的測試」（"modify, skip, or delete a test QA wrote"）；它認為有錯的測試要交給人處理。QA 技能也列出了假測試的反模式，例如只斷言 `is not None`，或只斷言某個 mock 被呼叫過。
- [Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#practical-extension-what-would-make-this-loop-trustworthy)解讀了一個已公開的案例，其中負責修正失敗的程式開發代理人也可以調查評分並提出修正。作者指出，修正一個無效的評分器可以是正當的，但在變更經過審查並重新執行比較之前，靠修改評分器提升的分數「不是任務行為變好的證據」（"not evidence of better task behavior"）；這些是作者提出的問題，不是在產品中驗證過的控制措施。

這些是貢獻者的實務筆記，不是課程的例子。

<a id="check-your-understanding"></a>

## 檢查你的理解

訓練之後，一個模型觸發監測器的頻率降低了，但外部測試發現被操控的結果數量相同。哪一項量測改善了？哪一項預期行為沒有改善？
