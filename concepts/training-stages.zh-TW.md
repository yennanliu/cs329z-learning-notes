<!-- translated-from: concepts/training-stages.md @ ea4e9591db74be1895ab40b0cbbc051f3e8af4cc -->
<a id="pretraining-midtraining-and-posttraining"></a>

# 預訓練、中期訓練與後訓練

**課程來源：** [第 2 講：語言模型訓練](../lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118) | [PDF 第 92-118 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=92)

**延伸課程來源：** [第 9 講：權重最佳化](../lectures/09-optimization.md#part-3-weight-optimization-pdf-pages-70-104) | [PDF 第 70-104 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=70)

<a id="the-question"></a>

## 問題

當語言模型從廣泛學習文字，進展到遵循指令並解決專門任務時，改變的是什麼？

<a id="the-stages"></a>

## 各個階段

在基本的語言模型訓練中，文字裡的下一個 token 是已知的。模型為它預測一個機率；當模型給實際 token 的機率太低時，就更新權重來降低**損失（loss）**（[PDF 第 93-100 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=93)）。後面的階段改變的是這種學習所使用的資料或回饋：

| 階段 | 改變了什麼 | 主要目的 |
| --- | --- | --- |
| **預訓練（Pretraining）** | 大量、廣泛的資料經過擷取、過濾、去重複與混合。 | 從許多種類的文字中學到一般模式。 |
| **中期訓練（Midtraining）** | 資料組合轉向目標領域，例如程式碼或數學。 | 在以指令為重點的訓練之前，先強化這些領域的能力。 |
| **後訓練（Posttraining）** | 範例與回饋著重於期望的回應與任務結果。 | 塑造模型遵循指令與解決任務的方式。 |

後訓練可能包括以範例請求與回應進行的**指令微調（instruction fine-tuning）**、**人類偏好（human preference）** 比較，以及使用測試或完全比對等**可驗證獎勵的強化學習（reinforcement learning with verifiable rewards）**（[PDF 第 112-116 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=112)）。這些方法並不會讓回饋變得萬無一失。人類的判斷可能彼此不一致，而驗證器（verifier）也可能獎勵一個通過了薄弱檢查、卻沒有達成真正目標的輸出。課堂中的 SWE-Smith 例子會建立以程式碼庫為基礎的任務與測試，用於代理人（agent）專屬的訓練（[PDF 第 117-118 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=117)）。

<a id="posttraining-methods-use-different-signals"></a>

## 後訓練方法使用不同的訊號

第 9 講比較了三種設定（[PDF 第 104 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=104)）：

| 方法 | 軌跡從哪裡來 | 什麼引導權重更新 |
| --- | --- | --- |
| **SFT** | 蒐集來的示範。 | 要模仿的參考 token／行動。 |
| **RL** | 圖示設定中由學生模型產生的嘗試。 | 任務獎勵。 |
| **On-policy 蒸餾（on-policy distillation）** | 目前學生模型的嘗試。 | 教師模型在學生產生的前綴上給出的 token 機率。 |

SFT 描述的是一種訓練方法；蒸餾描述的是從教師模型轉移知識。用教師模型產生的示範進行 SFT，本身就是蒸餾。它和圖中的 on-policy 方法的差別，在於訓練軌跡（trajectory）的來源與所提供的回饋。請見[蒸餾與 on-policy 學習](distillation-and-on-policy-learning.md)和[獎勵與相對優勢](rewards-and-relative-advantages.md)。

訓練階段指的是模型開發中的各個階段；這些方法可以在同一個階段內組合使用。只把同樣的示範當作提示詞上下文重複使用，並不會更新模型權重。請見[少樣本示範](few-shot-demonstrations-and-bootstrapping.md)和[選擇最佳化策略](lm-programs-and-optimization.md#choose-and-combine-strategies)。

<a id="agent-data-connects-environments-to-training-methods"></a>

## 代理人資料把環境與訓練方法連結起來

[第 11 講：代理人資料的類型](../lectures/11-what-data-do-agents-need.md#part-2-types-of-agent-data-pdf-pages-12-18)說明同一個環境如何提供許多次推演（rollout）（[PDF 第 13-17 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=13)）。把這些推演的軌跡整理成示範輸出，可以用於 SFT；為嘗試評分，則能為 RL 提供獎勵。環境是用來進行嘗試的設定，本身並不是一份記錄下來的解答。

在圖示的 SFT 設定中，代理人輸出的 token 是預測目標，而指令與工具結果則作為這些預測的條件。損失遮罩（loss mask）會讓只屬於上下文的 token 不直接計入預測損失；它並不會讓模型讀不到這些 token。請見[代理人軌跡與損失遮罩](agent-trajectories-and-loss-masking.md)。關於建立練習用的設定，請見[可驗證任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

<a id="why-it-matters-for-agents"></a>

## 為什麼這對代理人很重要

建構代理人的人應該知道，哪些行為可能來自模型訓練，哪些則必須由周邊系統提供：工具、上下文、驗證與核准。建構代理人並不需要訓練一個新模型。訓練階段能解釋模型的部分長處與限制；它們無法取代應用層級的評估。

<a id="check-your-understanding"></a>

## 檢查你的理解

如果一個模型能寫出流暢的文章，卻難以遵守工具呼叫的約定，哪一個訓練階段最直接關係到遵循指令的行為？你仍然會在模型之外保留哪些檢查？
