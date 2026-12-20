<!-- translated-from: concepts/always-on-agent-architecture.md @ 5e4a5eee6b5c2ea3eecccaae8ba864b39370f30c -->
<a id="always-on-agent-architecture"></a>

# 常駐式代理人架構

**課程來源：** [第 19 講：感知——常駐迴圈](../lectures/19-proactive-agents.md#part-2-perceive---the-always-on-loop-pdf-pages-15-20) | [PDF 第 15–20 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=15)與[第 46–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=46)

<a id="the-question"></a>

## 問題

代理人（agent）要如何在互動之間保持可用，同時只以短暫的執行來使用模型？

<a id="separate-the-event-the-run-and-the-session"></a>

## 區分事件、執行與工作階段

事件接收器與排程器可以在模型呼叫之間保持可用。一個傳入的事件或到期的計時器會**觸發（trigger）** 一次執行。**觀察（observation）** 則為這次執行的決策提供證據。同一個行事曆事件可以同時扮演兩種角色，而執行過程中的行事曆查詢則是按需提供證據。一個**工作階段（session）** 可以橫跨好幾次執行。執行可以在等待新資訊或核准時保存進度並結束。當回覆送達時，它可以在同一個工作階段中觸發另一次執行。[第 19 講：持續循環中的一次短暫執行](../lectures/19-proactive-agents.md#one-brief-run-in-an-ongoing-cycle)

OpenClaw 的例子把接收訊息的閘道與按需執行的模型分開。Coco 則把持續運作的**觀察者（observer）**（負責判斷是否要提供協助）與**執行代理人（execution agent）**（在工作被交接時接收相關上下文）分開。這是在不同的位置上，把可用性、觀察與執行分開。[第 19 講：OpenClaw](../lectures/19-proactive-agents.md#openclaw-separates-the-gateway-from-model-execution) · [第 19 講：Coco](../lectures/19-proactive-agents.md#coco-separates-observation-from-execution)

<a id="practical-extension"></a>

## 實務延伸

對於排程的行事曆檢查，要記錄是哪個事件啟動了這次執行、哪些進度需要在執行結束後保留下來，以及在繼續執行之前，回覆必須指向什麼。重試的執行應該檢查提議的變更是否已經套用過。要界定觀察者擷取什麼，以及它傳給執行代理人什麼。[持久執行與重試](durable-execution-and-retries.md) · [適當使用個人記憶](appropriate-use-of-personal-memory.md)

<a id="check-your-understanding"></a>

## 檢查你的理解

計時器喚醒了代理人，而使用者在一小時後核准了它提議的變更。每一次執行分別是由哪個事件啟動的？代理人在採取行動之前必須恢復哪些資訊？
