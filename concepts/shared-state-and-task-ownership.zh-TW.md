<!-- translated-from: concepts/shared-state-and-task-ownership.md @ 57368d51b8f8273339ccfc5ed9119563644885d6 -->
<a id="shared-state-and-task-ownership"></a>

# 共享狀態與任務所有權

**課程來源：** [第 8 講：協調基礎設施](../lectures/08-multi-agent-systems.md#part-4-coordination-infrastructure-and-patterns)與[工程群體](../lectures/08-multi-agent-systems.md#part-6-case-study---engineering-swarm) | [PDF 第 52–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=52)與[第 87–89 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)

<a id="the-question"></a>

## 問題

代理人（agent）要如何知道目前的計畫、每項任務由誰負責，以及哪些過去的經驗是有用的？

<a id="give-different-records-different-jobs"></a>

## 讓不同的紀錄負責不同的工作

| 紀錄 | 主要問題 | 典型內容 |
| --- | --- | --- |
| **對話紀錄或追蹤紀錄（transcript or trace）** | 發生了什麼事？ | 訊息、工具呼叫與觀察。 |
| **任務帳本（task ledger）** | 目前的工作狀態是什麼？ | 目標、事實、計畫、負責人、相依關係、阻礙與進度。 |
| **任務認領（task claim）** | 目前由誰承接這項工作？ | 一筆在工作者之間同步、對所有人可見的所有權紀錄。 |
| **共享經驗記憶** | 先前的工作能教這個團隊什麼？ | 檢索到的經歷、任務之間的關係，以及歸納出的教訓。 |

有了帳本，工作者就不必從整份對話紀錄中重建目前的計畫。在 Magentic-One 中，任務帳本記錄事實、推測與計畫；另一份獨立的進度帳本則檢查完成狀況、迴圈、進度，以及下一位發言者（[PDF 第 55 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=55)）。

G-Memory 處理的是跨經驗的回想：它的洞察圖保留抽象概念，查詢圖為相關任務建立索引，互動圖則保留代理人之間的互動（[PDF 第 58–60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=58)）。目前的任務指派與先前任務的教訓可以存放在同一處，但用途不同。請見[代理人記憶的類型與表示方式](agent-memory-types-and-representations.md)。

<a id="ownership-needs-a-lifecycle"></a>

## 所有權需要生命週期

編譯器案例研究展示了認領工作、在本地實作、透過 Git 整合，然後釋出認領的流程。之後的工作階段會讀取進度檔案（[PDF 第 87–88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=87)）。認領傳達的是所有權；它並不能證明承諾的修改已經實作或驗證。

**實務延伸：** 有用的任務紀錄會明確寫出負責人、相依關係、預期結果與驗收證據。過時的認領可能卡住工作，兩個工作者也可能依據不同版本的計畫行動。要決定更新如何讓大家看見、互相衝突的認領如何處理，以及被放棄的工作如何重新指派。這些是設計上的問題，不是寫一份 Markdown 檔案就能保證的。

角色分工分配任務；資源分工設定修改的邊界；協商則修訂協議。[工作區隔離與整合](workspace-isolation-and-integration.md)提供了另一種互補的機制，讓各方能獨立編輯。兩者都無法取代「承諾是否已兌現」的檢查；請見[多代理人協調失敗](multi-agent-coordination-failures.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

對話紀錄顯示 A 原本負責某項任務，但目前的帳本把它指派給 B。分派工作時應該依據哪一份紀錄？在把 B 的任務標記為完成之前，還需要什麼證據？
