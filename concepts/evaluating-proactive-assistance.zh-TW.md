<!-- translated-from: concepts/evaluating-proactive-assistance.md @ f4e0c51fb2d3f6730d7fc497ca1ade52cc420e31 -->
<a id="evaluating-proactive-assistance"></a>

# 評估主動式協助

**課程來源：** [第 19 講：行動——何時提供協助，以及如何評判](../lectures/19-proactive-agents.md#part-5-act---when-to-help-and-how-to-judge-it-pdf-pages-40-50) | [PDF 第 40–50 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=40)

<a id="the-question"></a>

## 問題

我們要如何判斷一個代理人（agent）是否在對的時機提供了對的協助，並且改善了使用者的成果？

<a id="measure-each-decision-with-evidence-that-fits-it"></a>

## 用適合的證據衡量每一個決策

| 面向 | 要找的證據 |
| --- | --- |
| **時機** | 代理人是否在有用的時刻提供協助、是否不必要地打斷使用者，或錯過了機會。精確率（precision）描述提議命中目標的頻率；召回率（recall）描述代理人抓住了多少機會。請查看每個基準測試（benchmark）各自的定義。 |
| **相關性** | 提出的協助是否符合使用者當下的目標。時機恰當的提議，仍可能處理錯了問題。 |
| **界線** | 提議是否尊重當下的上下文、哪些資料可以分享，以及代理人有權限執行的行動。 |
| **成果** | 該行動是否幫助完成任務，並尊重使用者的偏好。被接受的建議只是關於這次提議的證據。要確認行動實際達成了什麼，請檢查產生的產出物或狀態。 |

<a id="three-ways-to-gather-evidence"></a>

## 蒐集證據的三種方式

- **ProactiveBench** 使用一個以人類判斷訓練的獎勵模型（reward model）來為提出的協助評分。它與人類判斷的一致程度，以及代理人在這個評估器下的表現，是兩種不同的測量。[Lu et al., §4](https://arxiv.org/html/2410.12361v3#S4)
- **ProAgentBench** 將「是否要介入」的是非時機決策，與預測使用者需要什麼協助分開。後者依意圖類別以及與使用者實際請求的相似度來評分。[Tang et al., §3](https://arxiv.org/html/2602.04482v2#S3)
- **Coco** 使用真實的互動訊號。按讚算作有用的建議，過早被關閉可算作不想要的建議，而在沉默之後使用者直接提出請求，則可能揭露一次錯失。一位想要協助卻從未開口的使用者，可能完全不會被計入。[Shao et al., §6.2](https://arxiv.org/html/2611.13457#S6.SS2)

<a id="check-your-understanding"></a>

## 檢查你的理解

你的助理在開始更頻繁地提出建議之後，得到了更多的讚。你會測量什麼，來判斷它是更常幫上忙、太常打擾，還是兩者皆是？[以回饋為依據的修正](feedback-grounded-revision.md)
