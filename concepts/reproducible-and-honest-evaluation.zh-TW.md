<!-- translated-from: concepts/reproducible-and-honest-evaluation.md @ a377683d58529d0eae54a54790021a9045d7aa75 -->
<a id="reproducible-and-honest-evaluation"></a>

# 可重現且誠實的評估

**課程來源：** [第 13 講：什麼讓分數值得信任？](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-5-what-makes-a-score-trustworthy-pdf-pages-63-71) | [PDF 第 63-69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=63)

<a id="the-question"></a>

## 問題

我們必須記錄並揭露什麼，別人才能重建一次評估並稽核其主張？

<a id="a-good-benchmark-can-still-produce-a-misleading-report"></a>

## 好的基準測試仍可能產出誤導性的報告

基準測試的設計關乎任務與評分是否有用。分數是否值得信任，還取決於實驗如何執行與報告（[PDF 第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=64)）。

| 報告品質 | 要明確交代什麼 |
| --- | --- |
| **公平** | 遵守宣告的執行框架、工具、預算、嘗試次數、設定與存取規則；揭露任何偏離。 |
| **可重現** | 固定模型、執行框架、任務集合與環境的版本；記錄組態與隨機種子。 |
| **透明** | 揭露執行次數、彙總方式、不確定性、資源與排除項目。 |
| **誠實** | 把測試與調校分開，避免挑選結果，並發布被評估的那個系統。 |

這裡的公平指的是可比較的評估條件。一個基準測試可能刻意允許使用不同的執行框架；報告應說明它支持的是哪一種比較。請見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md)。

<a id="pin-identities-not-moving-labels"></a>

## 固定身分，而不是會變動的標籤

課堂舉例說明要記錄模型快照、推理強度、溫度、執行框架版本、資料集修訂版、容器映像檔摘要值（digest）與隨機種子（[PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=66)）。像 `latest` 這樣的名稱，之後可能指向不同的內容。

**實務延伸：** 固定版本與隨機種子能提升可追溯性，但無法保證隨機性模型或外部服務產生逐位元組相同的輸出。也要記錄重新執行的程序與觀察到的變異。統計上的解讀屬於[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

<a id="separate-three-reporting-failures"></a>

## 區分三種報告上的失誤

[誠實性投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=68)指出了幾個不同的問題：

1. **在測試集上調校：** 根據測試結果反覆修改提示詞、程式碼或系統選擇，會讓那些結果變成最佳化的訊號。
2. **挑選有利的執行：** 只選擇有利的結果而不揭露取樣與選擇程序，會誤導所報告的表現。
3. **發布版本不一致：** 發布的系統與被評估的系統不同，會讓公布的結果對該版本失去支持。

在測試集上調校，並不需要模型背下了訓練範例或認出了基準測試。它可能透過工程師的開發迴圈發生。關於相關的資訊暴露風險，請見[評估污染與評估覺察](evaluation-contamination-and-awareness.md)。

<a id="repeated-trials-can-be-legitimate-evidence"></a>

## 重複試驗可以是正當的證據

重複評估可以估計單次嘗試的表現及其變異。只保留多次執行中最好的一次並標示為 `pass@1`，則改變了所測量的東西。要報告嘗試次數、彙總方式，以及任何選擇機制（包括其成本）。

課堂的報告檢查清單也要求列出被排除的任務（[PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=69)）。排除項目會改變分數涵蓋哪些案例以及分母。報告應讓讀者能區分任務失敗與環境問題，並了解每一種是如何計算的。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個團隊記錄了容器摘要值與隨機種子，卻用測試集選出最好的提示詞、報告運氣最好的一次執行，並發布了一個較新的實作。可重現性的哪些部分有被記錄？哪些主張仍然受到損害？
