<!-- translated-from: concepts/prefill-decode-and-kv-cache.md @ 1d3bf93e9cb487ae03c332ad42ae4f41889e1c29 -->
<a id="prefill-decode-and-the-kv-cache"></a>

# 預填、解碼與 KV 快取

**課程來源：** [第 2 講：語言模型推論](../lectures/02-llms-for-builders.md#part-4-language-model-inference-slides-119-148) | [PDF 第 120-135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=120)

<a id="the-question"></a>

## 問題

為什麼長提示詞會延後回應開始的時間，而長答案則是在回應開始之後才花時間？

<a id="two-phases-of-inference"></a>

## 推論的兩個階段

**預填**（prefill）處理提示詞，並為其中的 token 準備注意力資訊。許多提示詞位置可以一起處理。接著**解碼**（decode）依序產生輸出 token：每一個下一個 token 都取決於已經產生的 token。[課堂的時間軸（PDF 第 123 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=123)把預填放在重複的解碼步驟之前。

這個區分帶來兩個有用的測量值（[PDF 第 135 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=135)）：

- **首個 token 時間（time to first token）：** 使用者要等多久才看到輸出。提示詞處理會影響它，排隊與第一個解碼步驟也可能有影響。
- **每個輸出 token 的時間（time per output token）：** 模型開始輸出後，繼續產生的速度有多快。

對於完整注意力的模型，**KV 快取**（KV cache）會儲存先前計算過的 key 與 value，讓解碼可以重複使用它們，而不必每次都重新計算整段歷史。這節省了計算，但會使用隨上下文成長的記憶體（[PDF 第 133 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=133)）。課堂也提到，更改已經被快取的前綴可能使快取無法重複使用；在穩定的前綴之後加入新資訊，通常比把它插在那些 token 之前更便宜（[PDF 第 168-169 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)）。

**要分清楚的名稱：** *decoder-only Transformer* 是一種架構；*解碼方法*（decoding method）是從機率中挑選 token 的方式；*解碼階段*（decode phase）是推論中逐個 token 產生的那一部分。

<a id="why-it-matters-for-agents"></a>

## 為什麼這對代理人很重要

代理人可能反覆送出不斷增長的歷史，並收到許多簡短的回應。這種模式可能讓預填成本變得重要，即使每個答案都很短。在決定要縮短輸入、更換模型或服務設定，還是最佳化輸出生成之前，先測量兩個階段。[推論時擴展](inference-time-scaling.md)處理的是另一個問題：是否要花*更多*計算來改善答案。

<a id="connection-to-practice"></a>

## 與實務的連結

有兩篇實務筆記描述了每次呼叫都會送出的輸入：

- [CLI 設定實務筆記](../field-notes/cli-calls-inherit-user-config.md#course-connections)描述一個網頁應用程式，它的 Claude Code CLI 呼叫除了應用程式的提示詞之外，還帶上了作者的個人設定。在開發機器上進行的一天、10 次執行的 A/B 測試中，使用 `--safe-mode` 略過該設定後，每次呼叫的輸入 token 減少了約 74,000 個，依提示詞類型不同約為 66% 到 84%；筆記中的這些數字來自一份未經獨立驗證的摘要。作者沒有測量延遲，並將這項減少解讀為「輸入端的節省；模型的生成沒有任何改變」。
- [兩階段路由實務筆記](../field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md#1-prefill-latency-penalty-the-kv-cache-tax)描述第一個版本在每則訊息都送出六個工具結構描述，對於簡短的行動裝置提示詞而言，它們佔了輸入上下文的 98% 以上。作者報告，在雲端 API 端點上，預填這些內容使首個 token 時間的中位數從 340 ms 上升到 2,180 ms；現在路由器在對話性訊息中不再送出任何工具結構描述。該筆記的證據基礎說明，其使用者群組與組態各不相同，而且「這些比較並不是配對的 A/B 試驗」。

這些是貢獻者的系統，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人等了很久才印出第一個字，接著很快就完成了。你會先調查哪個階段？如果它立刻開始，但每個字都印得很慢，又會有什麼不同？
