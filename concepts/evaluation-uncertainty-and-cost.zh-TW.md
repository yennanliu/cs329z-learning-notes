<!-- translated-from: concepts/evaluation-uncertainty-and-cost.md @ 283cb2a8e8978ead1854c72ca6dfe5132e14e513 -->
<a id="evaluation-uncertainty-and-cost"></a>

# 評估的不確定性與成本

**課程來源：** [第 13 講：透明的報告](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#transparent-show-uncertainty-and-resource-use) | [PDF 第 67–69 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)

**其他課程來源：** [第 15 講：解讀報告中的量測](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#read-the-reported-numbers-as-different-kinds-of-evidence)與[處理非確定性](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-5-handling-nondeterminism-pdf-pages-83-88)

<a id="the-question"></a>

## 問題

把多次執行之間的差異、不確定性與資源使用都納入考量之後，較高的分數還能確立系統比較好嗎？

<a id="read-more-than-the-first-score-column"></a>

## 不要只看第一欄分數

課堂上的排行榜範例報告了以下數字（[PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=67)）：

| 投影片上標示的系統 | pass@1 | 報告的 CI | 每項任務成本 | 輸出 token 數 | 步數 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `claude-fable-5 [max]` | 70% | +/-4% | $21.63 | 119k | 88 |
| `gpt-5.5 [xhigh]` | 67% | +/-6% | $7.23 | 46k | 82 |

這些是課堂上 2026 年 7 月 DeepSWE 範例的數字，每項任務執行四次，使用 mini-SWE-agent 執行框架（harness），不是一份最新的排行榜報告。第一個系統的估計值高出三個百分點，而每項任務的成本大約是另一個的三倍。

這些資訊並沒有規定要選哪個系統。它說明了為什麼單看分數，會遺漏做效能與資源決策時所需的證據。

<a id="distinguish-the-estimate-from-its-uncertainty"></a>

## 區分估計值與它的不確定性

點估計值總結了量測到的表現。信賴區間則描述在建構它的方法之下的統計不確定性。投影片把它的區間標示為 CI，但沒有在這裡說明信賴水準或計算方式；不要從顯示的寬度去推斷這些細節。

**實務延伸：** 單憑兩個區間是否重疊，並不是對兩者表現差異的正式檢定。它也不能確立兩個系統是等價的。評估差異需要知道底層的評估設計，並使用適當的比較方法。本頁不會介紹超出課堂範圍的區間估計方法或顯著性檢定程序。

<a id="state-what-repeated-runs-estimate"></a>

## 說明多次執行估計的是什麼

重複嘗試可以估計單次嘗試的成功率及其變異。「幾次嘗試中只要有任何一次成功就算成功」所回答的問題，和彙總各次嘗試結果所回答的問題不同。只挑出一次幸運的結果並稱之為 `pass@1`，會掩蓋這個區別。

連同不確定性一起報告任務數量、每項任務的執行次數、彙總方式與排除項目。區間並不能修補有偏差的任務選擇，或未揭露的協定變更。請參考[可重現且誠實的評估](reproducible-and-honest-evaluation.md)與[評估長時間執行的代理人](evaluating-long-running-agents.md)。

[重複試驗的成功率與一致性](repeated-trial-success-and-consistency.md)提供了逐任務的 `pass@k` 與 `pass^k` 估計量，並解釋它們回答的不同問題。不要用把整個基準測試（benchmark）的平均值取次方的方式來計算一致性：不同任務的成功模式可能差異很大。額外的嘗試估計的是一個定義好的量；它們不會自動消除任務選擇偏差或評分器錯誤。

<a id="identify-what-the-number-measures"></a>

## 辨識數字量測的是什麼

第 15 講報告了幾種不能互相替換的量測：

| 量測 | 意義 | 它不是什麼 |
| --- | --- | --- |
| 任務成功率 | 依照任務的評分規則被接受的嘗試所佔的比例。 | 對那些規則的獨立驗證。 |
| 評估者與人類的一致率 | 在參考案例上判定相符的比例。 | 被評估代理人的成功率，或普遍適用的評審準確率。 |
| Spearman 或 Kendall 相關係數 | 項目排名之間的關聯。 | 評分完全一致，或答對的百分比。 |
| Pearson 相關係數 | 數值分數之間的線性關聯。 | 相同的分數尺度，或判斷正確的證明。 |

強相關可能與校準差異並存，而相近的整體成功率也可能掩蓋了互相抵消的偽陽性與偽陰性。[以模型進行評判](model-based-judging.md)解釋了評分機制；[評審偏差與驗證](judge-biases-and-validation.md)涵蓋參考標籤、系統性影響與保留集檢查。請把統計不確定性與評估者的有效性當成兩個分開的問題。

<a id="treat-resources-as-part-of-the-result"></a>

## 把資源當成結果的一部分

課堂把成本、token 與步數和成功率一起報告。這些描述的是資源使用的不同面向；光是步數較少，不能確立成本較低，光是成本較低，也不能確立任務表現較好。

**實務延伸：** 根據預期用途的限制來比較系統，而不是把每個結果都變成一個普遍適用的排名。額外的嘗試與驗證可以改善結果，同時消耗更多資源。記錄整個程序的成本（包括挑選的成本），並檢查[評估協定](benchmark-tasks-and-evaluation-protocols.md)是否支持所提出的主張。請參考[推論時擴展](inference-time-scaling.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個系統報告 70% 的成功率，成本是另一個報告 67% 的系統的三倍，而兩者的區間互相重疊。從這些數字你可以得出什麼結論？還有什麼尚未解決？你會要求哪些額外的設定與執行資訊？
