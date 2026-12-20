<!-- translated-from: concepts/multi-agent-orchestration.md @ dfd9bd48c32921c7d9e0184908ac1cc96c19b320 -->
<a id="multi-agent-orchestration"></a>

# 多代理人編排

**課程來源：** [第 8 講：單代理人與多代理人系統](../lectures/08-multi-agent-systems.md#part-1-single-vs-multi-agent-systems-pdf-pages-7-15)與[編排模式](../lectures/08-multi-agent-systems.md#part-2-multi-agent-orchestration-patterns-pdf-pages-16-29) | [PDF 第 7–29 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=7)

<a id="the-question"></a>

## 問題

什麼樣的任務能從多個代理人（agent）中受益？又由誰決定它們之間如何分配工作？

<a id="start-with-the-work-then-choose-the-arrangement"></a>

## 先看工作，再選擇安排方式

多代理人（multi-agent）系統把責任分散給多個代理人。在單一代理人的迴圈中重複呼叫模型或同時進行工具呼叫，本身並不構成多代理人系統。這些代理人可以共用同一個底層模型；重要的區別在於工作與決策如何分配。

第 8 講介紹了四種安排方式（[PDF 第 18–21 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=18)）：

| 安排方式 | 工作如何組織 | 需要檢視的取捨 |
| --- | --- | --- |
| **獨立式** | 代理人各自工作，最後彙整它們的輸出。 | 互動較少，但相依關係與重複工作可能沒有被解決。 |
| **集中式** | 由編排者（orchestrator）委派工作並合併結果。 | 委派方式明確，但編排者需要承擔額外的上下文與決策成本。 |
| **去中心化** | 代理人以對等的身分彼此協調。 | 互動有彈性，但會多出所有權與共識上的問題。 |
| **混合式** | 中央監督與選定的對等互動並存。 | 需要管理更多的溝通選擇與邊界。 |

這些描述的是團隊的組織方式。[工作流程與代理人](workflows-vs-agents.md)問的是另一個問題：由程式碼還是模型選擇下一步。程式化的執行框架（harness）可以在代理人自行挑選任務的同時維持執行，就像課堂中的[工程群體案例研究](../lectures/08-multi-agent-systems.md#part-6-case-study---engineering-swarm)那樣。

<a id="compare-against-a-single-agent-baseline"></a>

## 與單代理人基準線比較

檢查這個任務是否有可以拆開的工作、互補的專長，或[有用的替代嘗試](inference-time-scaling.md#more-agents-and-correlated-answers)。接著衡量整個系統的品質、成本與延遲。更多的代理人可能帶來更多的模型呼叫、溝通、重複的上下文與整合工作。課堂中的任務比較顯示，表現取決於工作負載與安排方式，而不只是代理人的數量（[PDF 第 22–23 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=22)）。

**實務延伸：** 搜尋三個彼此獨立的文件集合，可能提供可以平行處理的工作。修改一個 API 以及所有呼叫它的程式，則會產生需要所有權與整合的相依關係。兩個任務都可以使用多個代理人，但第二個任務需要的不只是同時分派工作者。

關於互動的邊界，請見[代理人溝通與委派](agent-communication-and-delegation.md)。關於維護相依關係與所有權，請見[共享狀態與任務所有權](shared-state-and-task-ownership.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個主導代理人委派了兩項獨立的搜尋，並根據它們的報告撰寫答案。這裡出現的是哪一種編排安排？在斷定它比單一代理人更好之前，你應該衡量哪些額外成本？
