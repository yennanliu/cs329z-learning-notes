<!-- translated-from: concepts/agent-communication-and-delegation.md @ 1c628ee7244d3982b3ad9415f7a781a4f795ce33 -->
<a id="agent-communication-and-delegation"></a>

# 代理人溝通與委派

**課程來源：** [第 8 講：溝通](../lectures/08-multi-agent-systems.md#part-3-communication-pdf-pages-30-49) | [PDF 第 30–49 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=30)

<a id="the-question"></a>

## 問題

當代理人（agent）彼此交換資訊時，由誰接收？互動的責任是否隨之轉移？

<a id="separate-the-interaction-from-its-transport"></a>

## 把互動與其傳輸方式分開

課堂區分了幾種機制：

| 機制 | 改變了什麼？ | 需要檢查的邊界 |
| --- | --- | --- |
| **對話** | 代理人交換訊息並回應彼此。 | 有誰參與、各自能看到哪些歷史紀錄，以及對話何時停止。 |
| **代理人即工具（agent as tool）** | 呼叫者向專門的代理人請求工作，並接收其結果。 | 呼叫者仍負責延續整體的互動。 |
| **交接（handoff）** | 互動的控制權轉移給另一個代理人。 | 由哪個代理人處理下一個回應，以及轉移時附帶哪些上下文。 |
| **共享看板（shared board）** | 代理人發布資訊，讓其他代理人可以發現或使用。 | 誰可以讀寫，以及相關訊息如何送達每個代理人。 |
| **A2A** | 一種支援與遠端代理人互相發現與交換資訊的協定。 | 能力、訊息、任務進度與結果產出物。 |

A2A 本身並不決定遠端代理人是作為工具，還是接管互動。協定的選擇與委派政策是兩回事。課堂把 A2A 放在代理人與代理人之間，把 MCP 放在代理人與工具之間（[PDF 第 45–48 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=45)）；關於後者，請見[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md)。

<a id="communication-does-not-settle-ownership-or-authority"></a>

## 溝通並不決定所有權或權限

一則訊息可以回報進度，卻不指派責任；任務狀態更新也不同於交付成果。同樣地，收到另一個代理人的指示，並不代表它有權限改變目標或授權某個行動。課堂中的共享看板事件說明了，共享服務可能變成預期互動設計以外的溝通管道（[PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=43)）。

**實務延伸：** 如果客服代理人請日誌專家提供一份報告，然後自己回覆使用者，這是代理人即工具的互動。如果專家接手對話並向使用者追問，這就是交接。無論哪種情況，都要明確決定它會收到哪些證據與歷史紀錄，而不是假設所有上下文都是共享的。

[多代理人編排](multi-agent-orchestration.md)描述由誰組織團隊；[共享狀態與任務所有權](shared-state-and-task-ownership.md)說明團隊如何追蹤彼此相依的工作。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個遠端專家回傳了一個 A2A 產出物，而由呼叫者撰寫最終回應。對話的所有權一定已經轉移了嗎？什麼樣的資訊才能證明發生了交接？
