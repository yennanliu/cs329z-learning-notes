<!-- translated-from: concepts/next-action-prediction.md @ cc44ad8af318c11e50d5db60e9a34ae5833c4836 -->
<a id="next-action-prediction"></a>

# 下一個行動預測

**課程來源：** [第 19 講：預測——下一個行動](../lectures/19-proactive-agents.md#part-4-predict---the-next-action-pdf-pages-31-38) | [PDF 第 31–38 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=31)

<a id="the-question"></a>

## 問題

代理人（agent）要如何利用最近與過去的互動，預測使用者接下來會做什麼？

<a id="read-the-prediction-as-a-sequence-of-user-events"></a>

## 把預測理解為一連串的使用者事件

模型接收一段最近事件的視窗，並預測一段未來事件的視窗。一個事件可以由一個行動標籤搭配一張螢幕截圖組成。在三次按下鬧鐘貪睡之後，一個可能的預測是再按一次貪睡，接著關掉鬧鐘並打開手機。視窗的大小決定了模型能看到多少最近的上下文，以及它被要求預測多少個事件。[第 19 講：NAP 的表示法](../lectures/19-proactive-agents.md#what-is-the-model-trying-to-predict)

**NAPsack** 透過收集螢幕截圖與輸入事件、加以壓縮，再用視覺語言模型為行動加上標籤來提供範例。好幾次點擊與滑鼠移動可能會變成一個標記為拖曳的動作。**LongNAP** 加入了檢索。它先解讀最近的事件，檢索相關的過去觀察與推理，然後同時運用兩者來預測接下來的步驟。[LongNAP 論文](https://arxiv.org/html/2603.05923)

<a id="read-the-score-against-its-target"></a>

## 對照目標來解讀分數

LongNAP 評估預測的方式，是把預測與使用者之後實際做的事情比較，並用一個 LLM 評審為語意相似度評分。行動標籤與評審都會影響分數的意義。即使預測準確，仍然無法回答使用者是否需要協助、哪種協助會有用，以及代理人是否可以執行這個行動。[第 19 講：預測結果](../lectures/19-proactive-agents.md#read-the-result-as-a-prediction-score) · [混合主導互動與打斷時機](mixed-initiative-interaction-and-interruption-timing.md)

<a id="check-your-understanding"></a>

## 檢查你的理解

一個助理預期使用者在打開一份審查之後，會傳訊息給一位合作者。什麼樣的過去行為可以支持這個預測？還需要什麼進一步的證據，才足以支持主動提議幫忙草擬這則訊息？
