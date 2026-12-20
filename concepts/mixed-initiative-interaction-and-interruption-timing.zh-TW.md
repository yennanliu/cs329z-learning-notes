<!-- translated-from: concepts/mixed-initiative-interaction-and-interruption-timing.md @ 40fc34a7eb5c419e7df6c3da09279e7ebfc5d7ee -->
<a id="mixed-initiative-interaction-and-interruption-timing"></a>

# 混合主導互動與打斷時機

**課程來源：** [第 19 講：混合主導系統](../lectures/19-proactive-agents.md#when-is-the-evidence-strong-enough-to-help) | [PDF 第 12–13 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=12)與[第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=27)

<a id="the-question"></a>

## 問題

代理人什麼時候該保持安靜、提出問題、主動提供協助，或直接採取行動？

<a id="weigh-the-benefit-of-helping-against-the-cost-of-getting-it-wrong"></a>

## 權衡提供協助的好處與出錯的代價

在**混合主導**（mixed-initiative）系統中，使用者或系統都可以發起互動。Horvitz 的例子比較了隨著系統越來越確信使用者有某個特定目標時，採取行動與等待的期望值。GUMBO 把類似的想法應用在建議上：它估計一則建議有多大可能幫得上忙，再權衡有用協助的好處、不必要打斷的代價，以及錯過協助機會的代價。[Horvitz 的論文](https://www.microsoft.com/en-us/research/publication/principles-mixed-initiative-user-interfaces/) · [第 19 講：GUMBO 的決策規則](../lectures/19-proactive-agents.md#gumbo-decides-whether-a-suggestion-is-worth-an-interruption)

同樣的信心程度可以支持不同的選擇。會議開始前幾分鐘的提醒，可能值得立刻顯示；一則不確定、也沒有期限的提醒，或許等使用者有空時再提出比較好。對使用者目標的信心、一則建議在此刻的價值，以及執行該行動的權限，是三個彼此獨立的判斷。

<a id="practical-extension"></a>

## 實務延伸

一個行事曆助理發現了衝突。如果衝突很可能自行解決，它可以保持安靜；也可以詢問哪個會議優先，或主動提議草擬一則改期訊息。真正送出訊息則需要另一道授權檢查。[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md) · [評估主動式協助](evaluating-proactive-assistance.md)

<a id="check-your-understanding"></a>

## 檢查你的理解

如果兩場會議都在五分鐘後開始，你的決定會如何改變？在送出訊息之前，你仍然會檢查什麼？
