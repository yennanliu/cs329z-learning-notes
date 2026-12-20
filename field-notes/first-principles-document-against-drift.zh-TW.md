<!-- translated-from: field-notes/first-principles-document-against-drift.md @ 3c9bc62daa0edf51ed8c44f10862cce961ddec54 -->
<a id="agree-on-the-problem-before-the-agent-builds-a-first-principles-document-against-drift"></a>

# 在代理人動手建構之前先對問題達成共識：用第一原理文件對抗偏移

**貢獻者：** [@samantha-yu-chen](https://github.com/samantha-yu-chen)

**來源類型：** 個人經驗。2026 年與程式開發代理人合作，為一個新創產品做概念驗證（proof of concept，POC）。

**證據基礎：** 這是我對一個專案的親身陳述：POC 如何偏移、我用來讓它保持正軌的工作習慣，以及這個習慣在我的建構工作流程（常駐指示、建構提示詞和一個檢查器）中的位置。對話紀錄沒有公開。下方展示的第一原理文件只是用來說明它的樣子，不是專案的實際檔案。

**課程連結：** [第 1 講：課程預告的挑戰](../lectures/01-introduction-to-agentic-systems.md#challenges-previewed-by-the-course)（長時程偏移，投影片第 61 頁；詢問缺少的偏好，投影片第 65 頁）；[第 6 講：上下文管理](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)（在多次呼叫之間保留需求與限制）；[第 8 講：失效分類](../lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix)（任務脫軌、違反任務規格）；[第 10 講：規格 → 評估](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#specification--evaluation)；[第 1 講延伸導讀：The Mom Test 與提問框架](../lectures/01f-sycophancy-and-question-framing.md)；[上下文工程](../concepts/context-engineering.md)。

<a id="case-and-context"></a>

## 案例與背景

<a id="what-we-were-trying-to-prove"></a>

### 我們想證明什麼

這個產品是一個早期的新創專案。我們想把它做成**多租戶（multi-tenant）** 產品：多個客戶（租戶）共用同一套系統，但每個客戶的資料都留在自己的牆內。

困難之處在於產品內代理人的治理。當代理人從共享的智慧層取得記憶或上下文時，它只能看到自己租戶牆內的記憶。這涵蓋了誰能存取哪些資料、代理人如何從記憶中取得資料，以及證明它使用的上下文來自正確的地方。

在把這套機制做進產品之前，我們需要一個 POC 回答一個問題：**這種維持硬性邊界的方法真的有效嗎？** 它本來應該很小，只證明一件事。

<a id="what-happened-instead"></a>

### 實際上發生了什麼

我和程式開發代理人一起完成設計。每一步看起來都很合理：加上管理租戶的方式、加上請求處理、在周圍加上工作流程。到最後，這個 POC 長成了更接近通用服務管理平台（類似 ServiceNow 的系統）的東西，而不是一個邊界的證明。

沒有任何東西壞掉。應用程式能運作，也解決了*某個*問題。只是那不是我們原本要證明的問題。「代理人是否可能觸及牆外的記憶？」這個問題，被埋在沒人要求的功能底下。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="noticing-the-drift"></a>

### 察覺偏移

偏移在長時間的代理人對話中很常見。代理人會用最直接的路徑完成最新一則訊息要求的事，而每一步都建立在前一步之上。如果沒有人重述目標，目標就會悄悄變成「讓目前的東西更完整」。

我是在試著解釋這個 POC 證明了什麼時才察覺的：已經建好的東西，大部分都無法連回最初的問題。
<a id="the-habit-ask-for-first-principles-more-than-once"></a>

### 習慣：詢問第一原理，而且不只一次

我現在的做法是，在工作開始前和進行中，問代理人這類問題：

- 這段討論背後的第一原理是什麼？我們實際上想解決或證明什麼？
- 我們是否已經偏離了原本的問題或核心目標？
- 什麼才真正是「必須（MUST）」，什麼只是有了更好？

第一個問題我通常需要問兩次以上。第一個答案往往只是重述我們已經在做的解法。在我追問「為什麼」之後，後面的答案才會更接近核心問題。重點不是讓代理人替我找到答案，而是這些問題逼*我*自己把問題想清楚。

<a id="writing-it-down-as-a-document-the-agent-reads"></a>

### 寫成代理人會讀的文件

當我和代理人都清楚第一原理之後，我會請代理人把它寫成專案中的一份簡短文件。我不自己寫；所有內容都由代理人撰寫，而我們兩方都用它來檢查工作。這份文件是針對整個應用程式的：它在整個應用程式的生命週期中保持不變，不是只針對單一變更。它的樣子大致如下（僅為示意，不是專案的真實檔案）：

```markdown
# First principles: tenant memory boundary POC

## What we are trying to prove
An agent serving tenant A can never fetch memory or context belonging to tenant B.

## Why it matters
Customers will only trust a shared product if their data cannot leak across tenants.

## MUST (the POC fails without these)
- A hard boundary enforced outside the agent, not by the agent's own judgment.
- A way to show which tenant every piece of fetched context came from.
- A test that tries to cross the wall and is expected to fail.

## NOT in scope (nice to have, later)
- Tenant management screens, ticketing, workflows, billing.
```

<a id="checking-for-drift-during-the-conversation"></a>

### 在對話過程中檢查偏移

把文件寫下來並不是終點。在整段對話中，使用者和代理人都應該持續確認工作是否偏離了第一原理，尤其是在代理人自己沒有察覺的時候。代理人不會在做到一半時停下來說自己正在偏移，所以使用者必須主動問，例如：「你覺得我們是否正在偏離第一原理？」接著會發生兩種情況之一：

- **由人做決定。** 代理人的回答只是參考；由人決定工作是否仍在正軌上。
- **代理人重新整理它對第一原理的記憶。** 我會請它重讀那份文件，並重述我們想證明什麼。之後對話可以繼續，代理人也能幫忙把我們導回正軌。我仍然會確認它是否真的做到了。

經過幾輪對話後，人應該始終能說出自己想解決什麼、核心原則是什麼，以及想要觸及的核心問題是什麼。

<a id="where-the-first-principles-get-loaded"></a>

### 第一原理在哪裡被載入

repo 裡有一個檔案，代表代理人*能夠*讀它，不代表它*已經*讀了。在我的工作流程中，目標會透過三種方式回到代理人面前，由軟到硬排列。前兩種承載的是第一原理，涵蓋整個應用程式。第三種承載的是單一變更較窄的目標。

| 階段 | 目標如何回來 | 強度 |
| --- | --- | --- |
| 在桌面聊天中腦力激盪 | 每三到五輪，我會問核心問題是什麼、什麼必須鎖定。沒有任何東西會自動重新載入；這取決於人是否記得問。 | 一種習慣 |
| 建構 | 第一原理檔案從 repo 的常駐指示檔（`AGENTS.md`）中被引用，這個檔案的作用類似系統提示詞。在我規劃並拆解工單後，代理人會撰寫我貼進 Claude Code CLI 來執行建構的提示詞，而那份提示詞會列出開始前要讀的檔案。 | 代理人被告知要遵守的指示 |
| 檢查 | 在我的執行框架（harness）中，一個檢查器會載入每個變更的原始請求，裡面寫明那一個變更的目標，並依此評判該變更。它不依賴對話記得什麼。這與第一原理是分開的：第一原理在整個應用程式中保持不變，而每個變更有它自己的請求。 | 針對單一變更的硬性重新載入 |

這些方法都無法讓代理人一定遵守。前兩種告訴它要讀什麼；檢查器只能抓出與目標不符的變更。CLI 是否會自行載入 `AGENTS.md` 也取決於宿主環境，所以值得確認你的工具讀取的是哪個常駐指示檔。

<a id="who-decides-what-a-must-is"></a>

### 誰決定什麼是 MUST

MUST 清單是人的決定。沒有它，代理人仍然能產出一個能運作的應用程式，因為能運作的應用程式永遠有很多種。MUST 清單才是讓結果成為*我們*這個問題之答案的關鍵。除非有人告訴它，代理人無從得知哪個業務需求才是核心。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

- **能運作的結果不等於正確的結果。** 偏移後的 POC 能運作。這正是偏移很容易被忽略的原因。
- **偏移來自許多小而合理的步驟，而不是一個糟糕的步驟。** 沒有任何單一變更看起來是錯的，所以逐一審查變更抓不到它。把每個變更拿來對照最初的目標，才抓得到。
- **「核心問題是什麼？」的第一個答案，往往只是重述目前的解法。** 再問一次、追問為什麼，才是思考發生的地方。
- **寫下來的目標會比對話活得更久，但只有被載入時才有幫助。** 在聊天中重述目標能幫上一陣子。repo 裡的檔案是持久的參考：它在對話結束後仍然存在，也讓人有具體的東西可以拿來檢查變更。只有某個機制載入它時，它才會到達代理人那裡，而即使載入了，代理人也可能不遵守，所以定期確認和檢查器仍然重要。
- **「不在範圍內」和「在範圍內」一樣有用。** 列出我們刻意不做的東西，讓我和代理人都有明確的理由說不。
- **取捨：前期花時間，還是之後損失時間。** 在寫任何程式碼之前，就第一原理達成共識需要幾輪對話。在這個案例中，跳過這一步的代價大得多：一個必須重新界定範圍才能回答原本問題的 POC。
- **判斷仍然在人身上。** 代理人可以幫忙重述和質疑目標，但決定業務實際需要什麼（客戶為什麼要求這個？）是人的工作。

<a id="course-connections"></a>

## 課程連結

<a id="drift-is-one-of-the-courses-named-challenges"></a>

### 偏移是課程點名的挑戰之一

[第 1 講的挑戰地圖（投影片第 61 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=61)列出了長時程工作，問代理人如何讓相關上下文「不會被埋沒或隨時間偏移」（"from being buried or drifting over time"）。這個案例就是發生在*目標*層級的這個問題，而不只是單一事實。同一講中代理人在[詢問缺少的使用者偏好（投影片第 65 頁）](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=65)之前就採取行動的例子，與這裡發生的事很接近：缺少的輸入是 MUST 清單，而代理人用合理的猜測填補了這個空缺。

<a id="keeping-requirements-alive-across-calls"></a>

### 讓需求在多次呼叫之間持續存在

第 6 講列出上下文管理的兩個原則：讓上下文聚焦在任務需要的東西上，以及維持連續性，讓需求、限制和進度能在多次呼叫之間保留下來（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=59)；見[上下文工程（context engineering）](../concepts/context-engineering.md)）。第一原理文件是手動應用連續性原則的一種簡單方式：核心需求寫在對話之外，所以當對話變長或被摘要時，仍有一份持久的副本留存。這份副本只有在被載回模型的上下文後才有幫助。儲存一個檔案本身並不能讓需求一直擺在模型面前；在我的工作流程中，它是透過上面描述的定期確認、建構提示詞和檢查器回來的。這樣解讀是我的詮釋，不是課程的主張。

<a id="task-derailment"></a>

### 任務脫軌

[第 8 講的失效分類](../lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix)在觀察到的失效類型中列出了「違反任務或角色規格」（"disobeying task or role specifications"）、「任務脫軌」（"task derailment"）和「未能請求澄清」（"failing to ask for clarification"）。這個分類談的是多代理人系統。這個案例只涉及一個人和一個代理人，但失效看起來很類似：當任務規格只存在於早期的訊息中時，後來的工作就漸漸偏離了它。

<a id="who-checks-the-output"></a>

### 誰來檢查產出

[第 10 講](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#specification--evaluation)描述了從「規格 → 評估」（"Specification → Evaluation"）的轉變，並把「評估者 = ?」（"Evaluator = ?"）留作開放問題（[PDF 第 26-28 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=26)）。在探索性的 POC 中，我的答案是擁有這個業務問題的人。MUST 清單就像一個小型評估：無論結果在其他方面看起來多完整，只有證明了 MUST 項目所要求的事，才算通過。這是我的延伸，不是課程的內容。

<a id="how-the-question-is-framed"></a>

### 問題如何被框定

[The Mom Test 延伸導讀](../lectures/01f-sycophancy-and-question-framing.md)說明了把一個自信的結論交給模型，會誘使它附和。模糊的請求也有類似的效果：代理人會用自己的假設填補空白，然後繼續下去。問「我們實際上想證明什麼？」會把問題本身重新擺上檯面，而不是目前的解法。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="evidence-boundary"></a>

### 證據邊界

- 文件範例只是示意。真實專案的檔案包含專案特定的細節，這裡不分享。

<a id="open-questions"></a>

### 未解問題

- **在提出任何解法之前的腦力激盪階段，還有什麼方法能防止偏移？** 一旦核心問題清楚了，第一原理文件就能派上用場。在更早的腦力激盪階段，當對話在單一視窗中與代理人持續進行時，還有哪些其他方法能讓它不偏移？
