<!-- translated-from: concepts/agent-memory-types-and-representations.md @ e8243cf2f0836ea597d312cfd0eca5a8603d3d72 -->
<a id="agent-memory-types-and-representations"></a>

# 代理人記憶的類型與表示方式

**課程來源：** [第 7 講：代理人記憶的類型](../lectures/07-agent-memory-architectures.md#part-2-types-of-agent-memory-pdf-pages-14-22) | [PDF 第 14-29 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=14)

<a id="the-question"></a>

## 問題

當我們說代理人「記得」時，它保留的是哪一種資訊？這些資訊又如何送達模型？

<a id="separate-role-representation-and-access"></a>

## 把角色、表示方式與存取分開

課堂使用 CoALA 來區分四種記憶角色（[PDF 第 16-20 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=16)）：

| 角色 | 它回答的問題 | 典型內容 |
| --- | --- | --- |
| **工作記憶**（working） | 現在做這個決策時，有哪些資訊可用？ | 目前的上下文：目標、訊息、觀察與檢索到的資料 |
| **情節記憶**（episodic） | 發生了什麼事？ | 對話紀錄與行動軌跡 |
| **語意記憶**（semantic） | 知道些什麼？ | 事實、偏好與一般知識 |
| **程序記憶**（procedural） | 一項任務如何執行？ | 指示、規則與技能 |

一段被檢索出來的對話，在成為工作記憶一部分的同時，仍然是情節資訊。對一段文字而言，這些角色不必是互斥的標籤。

[PDF 第 21 頁的參數式／上下文區分](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=21)問的是另一個問題。**參數式記憶**（parametric memory）透過訓練編碼在模型權重中；**上下文記憶**（context memory）則在目前的輸入中提供。檢索一個事實或技能，會改變模型能使用的內容，而不會更新它的權重。這張投影片把對話回想視為上下文記憶，而不是模型權重內一份可搜尋的日誌。

儲存方式是另一個選擇：檔案、資料庫紀錄與圖形關係，都可以表示不同的記憶類型（[PDF 第 24-28 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=24)）。語意記憶不一定需要向量搜尋；程序記憶也不一定需要特定的檔案格式。關於為什麼光是保留資訊，並不會讓它在下一次呼叫時可見，請見[儲存的歷史與模型上下文](stored-history-and-model-context.md)。

[第 1 講的記憶段落](../lectures/01-introduction-to-agentic-systems.md#agent-memory)介紹了上述四種角色中的三種（情節、語意與程序），並且只依內容來分類記憶，採用的是一種「受人類長期記憶系統啟發」（inspired by human long-term memory systems）的架構（[PDF 第 46 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=46)）。它的例子來自兩個系統。在情節與語意記憶方面，generative agents 依照新近程度、重要性與相關性檢索帶有時間戳記的事件，並從觀察中寫出反思；在程序記憶方面，Voyager 保存一個程式碼技能庫（[PDF 第 47-49 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=47)）。

<a id="current-team-state-versus-recalled-experience"></a>

## 目前的團隊狀態與回想起的經驗

[第 8 講的協調基礎設施](../lectures/08-multi-agent-systems.md#part-4-coordination-infrastructure-and-patterns)加入了多代理人的觀點（[PDF 第 54-60 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=54)）。任務帳本（task ledger）記錄目前的計畫、分派、阻礙與進度。共享的經驗記憶則回想先前有用的工作。它們可以使用類似的儲存方式，卻回答不同的問題。

G-Memory 展示了相互連結的表示方式：互動圖儲存代理人之間的互動，查詢圖為相關任務建立索引，洞見圖則保留可泛化的教訓。這些是某一個架構的組織方式，不是額外的普遍記憶類型。只有在系統把檢索到的情節或教訓提供給相關的代理人時，它們才能被用於決策。

**實務延伸：**「B 現在負責這個任務」不應被當成一條關於未來所有任務如何運作的持久教訓。要把目前的所有權與可重複使用的經驗分開，並依各自的用途更新。請見[共享狀態與任務所有權](shared-state-and-task-ownership.md)。

<a id="practical-extension-classify-one-preference"></a>

## 實務延伸：為一項偏好分類

一段關於靠走道座位的已儲存對話是情節歷史。從中擷取出的個人資料項目是語意資訊。訂位的操作指示則是程序性的。其中任何一項被放進下一個提示詞，就會在工作記憶中變得可用。這是在說明這些類別，並不是額外的課程範例。

<a id="connection-to-practice"></a>

## 與實務的連結

[個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md#reading-this-against-lecture-7)描述了一個設計，它為程序（工作流程與技能檔案）和知識（濃縮的心得）各自設立了儲存區，而進度，也就是「未完成工作的狀態」，卻沒有。結果每個進行中的專案都保留了一份交接檔案，記錄狀態、進行中的工作、下一步，以及等待作者處理的項目；作者提議為每個專案建立一個具有固定結構描述的進度儲存區。這會讓進度擁有自己的儲存區，與濃縮的心得分開，就像本頁把任務帳本與共享經驗記憶分開一樣。

這是一位貢獻者在單一系統上的經驗，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

如果一項偏好從 Markdown 檔案搬到資料庫，它的記憶類型改變了嗎？如果它被檢索進提示詞，模型的權重改變了嗎？
