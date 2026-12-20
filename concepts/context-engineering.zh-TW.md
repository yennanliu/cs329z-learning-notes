<!-- translated-from: concepts/context-engineering.md @ ca3491bf50a1d7b62b735777e8d37e6fb143d838 -->
<a id="context-engineering-for-agents"></a>

# 代理人的上下文工程

**課程來源：** [第 2 講：給代理人用的 LLM](../lectures/02-llms-for-builders.md#part-5-llms-for-agents-slides-149-173) | [PDF 第 160-173 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=160)

**延伸課程來源：** [第 6 講：上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75) | [PDF 第 56-75 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=56)

<a id="the-question"></a>

## 問題

代理人在每一步應該把什麼放進模型的上下文（context），又該把什麼排除在外或留待之後再檢索？

<a id="the-idea"></a>

## 核心觀念

代理人的上下文可以包含指令、對話歷史、記憶、工具結果與檔案（[PDF 第 162 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=162)）。上下文工程（context engineering）就是針對當下的決策，選擇並安排這些材料。它不只是寫出一份好的系統提示詞：有用的資訊在每一次工具呼叫之後都可能改變。

課堂中的[上下文腐化（context rot）範例（PDF 第 163-164 頁）](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=163)說明了為什麼只把資訊塞進上下文視窗還不夠。冗長的歷史可能讓相關事實更難被利用，處理成本也更高。模型為什麼能接受很長的輸入，卻仍然漏掉其中的某個細節，請見[注意力與可用的上下文](attention-and-usable-context.md)。實務上的選擇有：

- **選擇（Select）：** 放入當下需要的指令與證據；檢索相關的記憶或檔案，而不是全部載入（[PDF 第 166-167 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=166)）。
- **排序（Order）：** 可能的話，把新材料附加在穩定的前綴之後，讓快取的計算可以重複使用。不要讓快取效率凌駕於正確性之上（[PDF 第 168-169 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=168)）。
- **壓縮（Compact）：** 如果必須縮短歷史，要保留下一個行動所需的事實與限制條件。漏掉關鍵需求的摘要可能改變行為（[PDF 第 171 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=171)）。
- **評估（Evaluate）：** 在具代表性的任務上比較不同的上下文選擇，而不是假設上下文越多或越少一定越好（[PDF 第 170 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=170)）。

課堂也介紹了**遞迴語言模型（recursive language models）**，它們會檢視並委派處理存放在單一模型上下文之外的材料（[PDF 第 172-173 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=172)）。這是另一種設計選項，不是預設的做法。

第 6 講為上下文管理提出兩個指導原則：讓上下文聚焦在當前任務需要的東西上，並維持連續性，讓需求、限制條件、進度與有用的發現能在多次呼叫之間保存下來（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=59)）。它把設計選擇歸納為五種可以組合使用的模式：持久的事件紀錄、記憶卸載、壓縮、觀察遮蔽（observation masking），以及上下文隔離（[PDF 第 61-71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)）。這些模式如何改變送達模型的內容、同時保留原始紀錄，請見[儲存的歷史與模型上下文](stored-history-and-model-context.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

[警報調查實務筆記](../field-notes/alert-investigation.md)描述了在程式碼中選定一個技能（skill），並把已知的參數值帶到後續步驟，而不是讓模型從不斷增長的歷史中重建它們。這是降低對「模型記得每個細節」之依賴的一種方式；它是來自實務的觀察，不是課堂提出的主張。

[CLI 設定實務筆記](../field-notes/cli-calls-inherit-user-config.md#course-connections)描述了一個 web app：在本機開發時，送達模型的內容「有兩個作者：app 寫了提示詞，而 CLI 加上了我的個人設定」（"had two authors: the app wrote the prompt, and the CLI added my personal configuration."）。app 自己的紀錄只記下它送出的提示詞，被加上的設定反而出現在 CLI 的工作階段紀錄中：「檢查組合後的上下文，而不是程式碼送出的提示詞，才找到了這個落差。」（"Checking the assembled context, not the prompt the code sends, is what found the gap."）

在[個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md#a-loading-budget)中，設計固定了哪些檔案永遠在上下文中、哪些按需載入，但它預期每次新對話都會出現的一份精簡記憶檔，從來沒有被自動載入；作者的結論是「假設會被注入的內容，應該對照執行框架（harness）加以驗證」（"an assumed injection should be verified against the harness"）。作者改用的各專案交接檔是寫給下一次工作階段讀的；其中一份「在舊的進度快照開始讓新的工作階段混淆時」被拆分，而作者為它們寫下的第一條明確規則，就是排除逐項進度與逐檔變更之類的細節。

[OpenWrt 目錄選擇實務筆記](../field-notes/openwrt-directory-selection.md#approach-and-evidence)描述了作者如何事先為程式開發助理準備上下文：指令檔說明一個以 OpenWrt 為基礎的 SDK 中哪些目錄要讀、哪些要略過，並用簡短摘要代替某些目錄的完整內容，只有在助理處理那些目錄中的檔案時才附上對應的摘要。作者對每個問題都使用同一份讀取與略過清單，並提問這份清單是否應該依問題類型而定：「對某一類問題是雜訊的目錄，可能正好藏著另一類問題的證據。」（"A directory that is noise for one kind of problem may hold the evidence for another."）

[程式碼庫規格實務筆記](../field-notes/code-specs-for-agent-assisted-development.md#case-2-add-firmware-locks-without-specifications)回報了一個沒有規格的案例：一個負責加入韌體鎖的代理人另外建了第二個鎖服務，而沒有重用既有的 mutex 介面。作者現在讓代理人維護模組規格，讓人和代理人在讀程式碼之前先讀規格，並認為規格本可以讓代理人先讀到既有介面的說明；筆記把這個替代做法標示為未經測試。筆記也補充，規格可能遺漏某些條件，這也是本頁針對壓縮摘要所指出的風險。作者警告：「過時或未經查核的規格，可能比完全沒有規格，帶給人和代理人更多錯誤的信心。」（"Outdated or unchecked specifications can give people and agents more false confidence than no specifications at all."）

[使用者故事邊界實務筆記](../field-notes/user-story-and-engineering-change-boundaries.md#lessons-and-trade-offs)提問：一個 AI 輔助開發工具在提出工單或 PR 之前，應該收到什麼樣的上下文？在一則使用者故事上，這個工具似乎是沿著三個看得見的產品區塊來切分工作，而這些區塊共用部分計算與商業規則。作者會提供它多個區塊共用的規則、讀取或顯示同一個狀態的畫面，以及必須一起變動的實作部分，並由一個人確認變更的邊界。這個提議未經測試，而且這篇筆記是該工具一位使用者的單一回顧記述，不是其開發者的說法。

<a id="further-reading"></a>

## 延伸閱讀

[Route Context Just in Time](https://github.com/lopopolo/harness-engineering/blob/trunk/docs/just-in-time-context/README.md) 是一位外部實務工作者的觀點，不是史丹佛的課程教材。其中關於把 `AGENTS.md` 當作地圖、分階段提供上下文，以及讓執行者自行發現下一層的段落，說明了一個精簡的起始上下文如何在需要時把代理人導向相關文件。文章後段的上下文策展側車（context-curator sidecar）與發布控管，是超出第 2 講範圍的進階設計提案。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人有很長的工具結果歷史，但只有其中一個結果與下一個決策有關。你會在立即的上下文中保留什麼，又有哪些可以留待檢索？哪些需求必須在任何壓縮之後都保留下來？
