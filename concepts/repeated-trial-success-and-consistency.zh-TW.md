<!-- translated-from: concepts/repeated-trial-success-and-consistency.md @ f3deac6d847ac4fb6bfb5e5a0493e198853154e6 -->
<a id="repeated-trial-success-and-consistency"></a>

# 重複試驗的成功率與一致性

**課程來源：** [第 15 講：處理非確定性](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-5-handling-nondeterminism-pdf-pages-83-88) | [PDF 第 83-88 頁](https://web.stanford.edu/class/cs329z/slides/lecture15.pdf#page=83)

**較早的課程來源：** [第 4 講：為什麼要重複同一個任務？](../lectures/04-tool-use.md#why-repeat-the-same-task-passk)

<a id="the-question"></a>

## 問題

我們需要的是在預算內有一次成功的嘗試，還是每一次嘗試都一致地成功？

<a id="state-what-is-repeated"></a>

## 說明重複的是什麼

**試驗**（trial）是在所述評估條件下對任務的一次完整嘗試。一項活動可以在一次試驗中重試數次。重複整個試驗，與利用回饋修補單次嘗試，是不同的協定；請見[評估長時間執行的代理人](evaluating-long-running-agents.md)。

| 指標 | 每個任務的問題 |
| --- | --- |
| 單次嘗試成功率 | 一次嘗試成功的頻率有多高？ |
| `pass@k` | `k` 次嘗試中至少有一次成功嗎？ |
| `pass^k` | `k` 次嘗試全部成功嗎？ |

先為每個任務計算重複試驗指標，再對整個任務集合取平均。`pass^k` 中的插入符號，並不是要我們把基準測試的整體平均值取次方。

<a id="estimate-from-observed-trials"></a>

## 從觀察到的試驗估計

對於一個記錄了 `n` 次試驗、其中 `c` 次成功的任務，且 `1 <= k <= n`：

```text
estimated pass@k = 1 - C(n - c, k) / C(n, k)
estimated pass^k = C(c, k) / C(n, k)
```

`C(a, b)` 計算從 `a` 個項目中選出 `b` 個的無序組合數，當 `b > a` 時為零。「至少一次成功」排除全部失敗的組合。「全部成功」的組合只包含成功。當 `k = 1` 時，兩個估計量都等於 `c/n`。

**實務延伸：一個共用的例子。** 五次試驗中有兩次成功，共有十個配對。其中三個配對只包含失敗，所以估計的 `pass@2 = 1 - 3/10 = 70%`。只有一個配對包含兩次成功，所以估計的 `pass^2 = 1/10 = 10%`。這是針對已觀察試驗的算術，不是對未來呼叫的保證。

如果一個任務真實的單次嘗試成功機率是 `p`，且在固定條件下各次嘗試彼此獨立，那麼它的母體機率是 `1 - (1 - p)^k` 與 `p^k`。把樣本比例代入這些式子，與基於組合的估計量並不相同。[課堂的計算範例](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#why-the-slides-two-agents-have-the-same-average)解釋了為什麼觀察到的四次試驗例子得到約 83% 與 17%，而一個假設已知為 50% 的擲硬幣則得到 75% 與 25%。

<a id="an-average-hides-where-failures-occur"></a>

## 平均值掩蓋了失敗發生在哪裡

一個在每個任務上都通過一半試驗的代理人，與一個總是通過一半任務、而其餘任務總是失敗的代理人，可能有相同的平均值。重試對前者可能有幫助，對後者那些未解決的任務卻幫助不大。整體平均值失去了這種任務層級的結構。

對於有一定失敗機率的任務，允許的嘗試次數越多，通常會讓「至少一次成功」變得更容易，而讓「全部成功」的一致性變得更難。要報告 `k`、`n`、任務數量、評分規則、排除項目，以及整個程序的成本。

<a id="match-the-metric-to-deployment"></a>

## 讓指標與部署情境相符

當候選結果可以在選出一個之前先被檢查時，`pass@k` 很有用，例如在整合前先測試的修補。它並不測量選擇器找出成功候選的能力。當嘗試會直接觸及使用者或改變現實世界時，例如購買或客服互動，`pass^k` 強調的是一致性。

兩個指標都不測量失敗的嚴重程度，也不授予採取行動的權限。兩者都會繼承評分器的錯誤。適應性重試、共享狀態與相關的失敗，都需要描述協定，而不是默默地把它們當作獨立的抽樣。請見[基準測試任務與評估協定](benchmark-tasks-and-evaluation-protocols.md)與[評估的不確定性與成本](evaluation-uncertainty-and-cost.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

[非確定性代理人測試筆記](../field-notes/testing-non-deterministic-agents.md#handling-non-determinism-repeated-runs--a-pass-rate-gate)描述了一個已部署系統的升級關卡，它以平均通過率為依據，並明確地與 `pass^k` 區分開來。這是一位貢獻者的實作選擇，不是這兩個指標可以互換的證據。

<a id="check-your-understanding"></a>

## 檢查你的理解

為什麼在五個候選中找到一個正確的修補，與執行五次顧客行動而其中一次成功，回答的是不同的問題？如果後面的嘗試會收到先前失敗的回饋，你實際上測量的是哪一種協定？
