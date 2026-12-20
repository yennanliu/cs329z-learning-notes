<!-- translated-from: concepts/verifiable-tasks-and-environment-synthesis.md @ d365c2f243acbd8e718cef83015cb1a38cefb08b -->
<a id="verifiable-tasks-and-environment-synthesis"></a>

# 可驗證的任務與環境合成

**課程來源：** [第 11 講：合成的任務與環境](../lectures/11-what-data-do-agents-need.md#part-6-synthesized-tasks-and-environments-pdf-pages-46-51) | [PDF 第 47-51 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=47)

**延伸課程來源：** [第 10 講：範例任務](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#anatomy-of-an-example-task)與[撰寫任務](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#part-5-writing-tasks-pdf-pages-43-54) | [PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=38)與[第 43-53 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)

**延伸課程來源：** [第 12 講：任務效度](../lectures/12-data-selection-and-quality.md#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34) | [PDF 第 15-24 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=15)

**延伸課程來源：** [第 13 講：任務設定與評估協定](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification) | [PDF 第 32-37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=32)

<a id="the-question"></a>

## 問題

我們要如何建構一個任務、一個可執行的環境和一個檢查器，為代理人提供有用的練習？

<a id="three-components-make-an-executable-exercise"></a>

## 三個組成部分構成一個可執行的練習

| 組成部分 | 程式開發的例子 | 工具使用的例子 |
| --- | --- | --- |
| **任務指示** | 描述一個要修復的 bug。 | 描述一筆期望的訂單更新。 |
| **環境** | 一個附有相依套件和可執行工具的 repository。 | 一個位於工具介面背後的資料庫。 |
| **驗證器** | 能偵測 bug 並檢查修復結果的測試。 | 與預期結果狀態的比較。 |

指示說明目標；環境提供行動與觀察；驗證器（verifier）評判結果。光是一個生成的 issue，既無法提供可執行的任務，也無法提供結果檢查。一旦建構完成，這套設定就能產生許多次[推演（rollout）](agent-trajectories-and-loss-masking.md)。

第 10 講用一個範例任務展示了同樣的三個部分：一個要從 2D 示意圖產生 3D 模型檔案（STEP）的指示、一個建立容納該示意圖之容器的 Dockerfile，以及檢查所產生物件之性質（而不是代理人如何產生它）的測試（[PDF 第 38 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=38)）。它對撰寫任務的建議是：指示要完整明確，但簡潔自然；環境要盡可能模擬實際上線的使用情境；驗證器的檢查要與指示的需求一一對應（[PDF 第 45-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=45)）。它所展示的任務格式也包含一個解答腳本（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)），而後面的一張投影片說明，解答是用來除錯驗證器和環境的（[PDF 第 53 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=53)）。

<a id="construct-tasks-from-code-or-tool-state"></a>

## 從程式碼或工具狀態建構任務

第 11 講說明了三種做法：

- **SWE-smith：** 引入會讓既有測試失敗的程式碼變更、撰寫 issue 描述，並把任務與執行環境一起打包（[PDF 第 48-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=48)）。
- **R2E-Gym：** 利用 commit、生成的測試，以及把程式碼變更回譯（back-translation）成問題描述的方式，建立可執行的任務（[PDF 第 50 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=50)）。
- **AgentScaler：** 建立有狀態的工具使用環境，其中包含模擬資料庫和涉及相依呼叫的任務（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=51)）。真實的 API schema 定義了介面；它們並不意味著會呼叫正式上線的服務。

在程式開發任務中，**fail-to-pass 測試**在有 bug 的版本上失敗，修復後則通過。針對既有行為的檢查有助於偵測回歸（regression）。在工具使用任務中，比較最終狀態可以揭露一次失敗的寫入，即使代理人的最後訊息聽起來是正確的。軌跡檢查和狀態檢查回答的是不同的問題；見[評估工具使用](evaluating-tool-use.md)。

<a id="keep-collection-and-agent-performance-metrics-separate"></a>

## 把資料蒐集指標與代理人表現指標分開

SWE-smith 的**產出率（yield）** 是生成的候選中至少讓一個測試失敗的比例。它不是代理人解決的任務比例。同樣地，每個生成候選的成本，不一定等於每個保留任務的成本。下游的基準測試表現量測的則完全是另一個階段。

**實務延伸：** 一個可重複的驗證器讓蒐集獎勵成為可能，但只限於它所檢查的條件。在把高獎勵解讀為廣泛的正確性之前，先驗證任務設定和檢查器的涵蓋範圍。見[獎勵駭客（reward hacking）](reward-hacking-and-proxy-objectives.md)和[使用者與環境模擬](user-and-environment-simulation.md)。

<a id="validate-acceptance-criteria-and-execution-controls"></a>

## 驗證驗收標準與執行控制

第 12 講把產生可執行的任務，與檢查其獎勵是否有意義區分開來：

- **公平的需求：** SWE-bench Verified 找出了那些要求可見請求中沒有提到之細節的測試。一個正確的替代實作，不應該只因為與某個未說明的參考細節不同就失敗（[PDF 第 15-18 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=15)）。
- **分層驗證：** APIGen 檢查格式、執行，以及與請求在語意上的一致性。光是可執行，並不能確立一次呼叫完成了所請求的任務（[PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=19)）。
- **執行控制：** CodeMidas 要求未解決的起始設定在全新容器中失敗兩次、參考解答通過四次，然後在推演後檢查資料洩漏和驗證器的判定（[PDF 第 20-24 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=20)）。這些控制能排除特定的缺陷，但不能證明驗證器是完整的。

效度與[難度](task-difficulty-and-adaptive-curricula.md)是分開的：一個值得信賴的任務，對目前的訓練方法而言仍可能產生沒有資訊量的結果。

<a id="executable-tasks-still-need-evaluation-conditions"></a>

## 可執行的任務仍然需要評估條件

第 13 講把請求、環境和驗證規則稱為**任務設定（task formulation）**。一個可執行的練習本身並沒有規定代理人有幾次嘗試機會、它的停止限制、模型設定、允許的存取權限，或如何彙總多次執行的結果。這些屬於**評估協定（evaluation protocol）**（[PDF 第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=37)）。

同一個建構出來的任務，視其用法，可以用於訓練練習，也可以用於保留集（held-out）評估。產生一個驗證器讓分數得以計算；它並不會自動讓那個分數成為公平的比較，也不會確立[基準測試品質](benchmark-quality-and-lifecycle.md)。兩者的區別見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

在模型訓練之外，有七篇實務筆記應用了本頁將任務、環境與驗證器配對的做法，以及驗證器只涵蓋它所檢查之條件的觀點：

- [Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md#example-a-missing-rental-property-field)解讀了一個已公開的迴圈，它把經過審查的從業人員更正，轉成給程式開發代理人的有界任務，每個任務都打包了「代表性輸入、預期輸出、軌跡、程式碼和驗證指令」（"representative inputs, expected outputs, traces, code, and validation commands"），放在一個與唯讀正式環境證據分開的 worktree 中。作者補充說，預期輸出和評分規則本身也必須經過驗證，而且作者沒有檢查過那份私有實作。
- [預埋缺陷實務筆記](../field-notes/code-review-rules-planted-defects.md#the-fixture)在一個退款功能的小型 Python repository 上測試審查者規則，其中預埋了「事先已知答案的問題」（"issues whose answers were known in advance"），並給每位審查者相同的模型和提示詞，以及唯讀權限，好讓每一次遺漏都能被計數。每個版本的規則都抓到了新引入的 bug，所以這個測試資料無法顯示新規則是否能找到更多 bug。
- [影片產出物實務筆記](../field-notes/agent-video-artifact-validation.md#proposed-regression-tests-not-yet-established-as-a-benchmark)提出一個測試資料：在一個原本有效的雙軌剪輯中加入全域偏移，再搭配一個評分器，解析序列化後的輸出專案，並且「即使代理人的規劃軌跡聲稱剪接點正確」（"even if the agent's planning trace claimed the right cuts"）也判定失敗。這些測試只是提案；作者沒有在不同代理人、剪輯軟體或影片之間量測過它們。
- [非確定性代理人測試實務筆記](../field-notes/testing-non-deterministic-agents.md#lessons-and-trade-offs)檢查一個正式上線之維運代理人的工具呼叫、回答相關性，以及回答是否以工具回應為依據，但「沒有人檢查最終的系統狀態是否正確」（"nobody checks whether the final system state is correct"）。在離線環境中，以 0.5 為門檻的部分給分，仍可能讓一個錯誤的帳號 ID 通過；最終狀態比較已列入計畫。
- 在[驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-1-shape--did-the-test-really-fail-first)中，作者的同事設計了一條流水線，讓負責實作的代理人在寫程式碼之前重新執行 QA 的新測試，而該測試必須以斷言失敗或缺少符號的匯入錯誤而失敗：「環境錯誤不算紅燈。」（"An environment error does not count as red."）一項突變檢查（mutation check）會故意破壞正式程式碼，以確認測試能分辨壞掉的程式碼與正常的程式碼，不過作者指出，隨機破壞的那一行可能位於新測試從未觸及的路徑上。
- [告警調查實務筆記](../field-notes/alert-investigation.md#current-review-and-next-step)規劃從人工標記的失敗中建立評估案例，分別檢查證據與參數、分析，以及對建議行動的支持程度。當順序不影響正確性時，它們會接受任何有效的工具呼叫順序，而且一個案例「不應在現有證據無法確定修正方式時，要求完美的修正」（"should not demand a perfect fix when the available evidence cannot determine one"）；目前還沒有建立任何案例。
- [參考答案實務筆記](../field-notes/extraction-scores-and-changing-ground-truth.md#course-connections)檢視了一份文件擷取的參考表格，其中預期的結束日期來自一條原始文件並未說明的業務規則。作者將它與第 12 講中 SWE-bench Verified 那個要求特定措辭的測試做比較，那個措辭是「在代理人沒有收到的 PR 討論中決定的」（"decided in a PR discussion the agent did not receive"），並得出結論：在擷取器的輸出能被評分之前，任務必須說明它是否包含那條填補規則，以及擷取器可以使用哪些來源。

這些是貢獻者的實務筆記，不是課程的例子。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個語言模型產生了令人信服的 issue 描述，但相依套件無法安裝，測試也從未執行。缺少了什麼？如果一個代理人聲稱資料庫更新成功了，哪一項獨立的狀態檢查可以驗證這個說法？
