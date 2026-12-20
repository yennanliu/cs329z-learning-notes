<!-- translated-from: field-notes/course-pdfs-parsed-once-for-agents.md @ 2e978793c48a739b066c6996749f7d28cbce2a9e -->
<a id="parse-once-read-by-section-keeping-course-pdfs-out-of-an-agents-context"></a>

# 解析一次，按章節閱讀：讓課程 PDF 不進入代理人的上下文

**貢獻者：** [@chilfox](https://github.com/chilfox)

**來源類型：** 個人經驗。

**證據基礎：** 觀察到的：在我建構這個工具之前，我的學習工作階段中出現的問題（那些工作階段沒有保留下來），以及之後我使用這個工具的情況，包括下文描述的一次已去識別化的閱讀工作階段。檢查過的：該工具在其公開 repository [course-material-parser](https://github.com/nilkong/course-material-parser) 中的設計。量測過的：只有在我自己電腦上的一次轉換逾時。答案品質和上下文使用量沒有量測；流程圖是簡化的示意。

**課程連結：** [上下文工程](../concepts/context-engineering.md)；[第 6 講：上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)。

<a id="case-and-context"></a>

## 案例與背景

我會搭配一個程式開發代理人讀書，並問它關於課程 PDF 的問題：課堂投影片，以及幾百頁長的教科書。在建構這個工具之前，我讓代理人自己處理每份 PDF。我在不同工作階段中觀察到同樣的問題：

- **每個工作階段都有臨時腳本。** 代理人每次都會寫一個新的擷取腳本。腳本和它的輸出佔用了上下文，它選用的工具每次不同，品質也是。當腳本有錯時，重寫它又佔用更多上下文。
- **公式和圖片遺失。** 像 `pdftotext` 這樣的純文字擷取無法讓數學公式保持可讀，而且會略過圖片。圖表往往承載著一張投影片的重點，但代理人完全沒有跡象知道那裡有一張圖。
- **先搜尋，才閱讀。** 對於一個關於教科書某一節的問題，代理人必須先找到目錄，再推算該節在哪幾頁，然後才去讀。那一節通常只是書中的一小部分；搜尋及其腳本所佔用的上下文，遠多於答案所需。
- **重複昂貴的轉換。** 用具備版面感知能力的解析器轉換一本長篇教科書，需要大量運算。在我自己電腦上的一次量測中，在我改變公式的處理方式之前，一本 898 頁的教科書沒能在 20 分鐘的逾時限制內完成。每個工作階段都重新轉換一次並不實際。

隨著上下文被搜尋和擷取工作填滿，代理人回答的品質明顯下降。問題變成：**這些工作中，有哪些應該完全離開閱讀代理人的上下文？**

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="parse-once-read-through-two-commands"></a>

### 解析一次，透過兩個指令閱讀

這個技能用 [Docling](https://github.com/docling-project/docling) 把每份 PDF 轉換一次，並把結果存放在一個本機資料庫中。代理人只能透過兩個命令列工具使用它：`parse` 用來建立資料，`read` 用來讀取資料。代理人不需要知道檔案存放在哪裡、如何排列，或它們的中繼資料長什麼樣子。它不會列出資料夾，也不會撰寫擷取腳本。

一次閱讀工作階段通常使用三個指令：`read list` 找到資料，`read toc` 查看它的章節，`read get` 印出一節、一章或選定的投影片。印出的文字會用 `<page N>` 標示每個區塊來自的原始頁面，並用 `<visual>` 標示每張偵測到的圖片。當某張圖片很重要時，`read render` 會產生該頁的影像讓代理人檢視，所以代理人從不需要自己處理 PDF。

```mermaid
flowchart TD
  subgraph Parse["Parse session (once per PDF)"]
    P["Code: convert PDF<br/>with Docling"] --> S["Code: list detected<br/>section headers"]
    S --> A["Agent: plan split into<br/>chapters and sections"]
    A --> V["Code: validate plan"]
    V --> U{"User: approve?"}
    U -->|Changes| A
    U -->|Approve| L["Code: store in library"]
  end
  subgraph Read["Reader sessions (many)"]
    L --> T["Agent: read toc"]
    T --> G["Agent: read get<br/>one section"]
    G --> R{"Agent: visual<br/>matters?"}
    R -->|Yes| I["Code: render page<br/>Agent: view image"]
    R -->|No| X["Agent: answer"]
    I --> X
  end
```

<a id="one-reading-session"></a>

### 一次閱讀工作階段

在一次工作階段中，我請代理人為一份已經解析過、來自某門機器學習課程的 27 頁課堂投影片撰寫學習筆記。它對工具做了三次呼叫：

1. `read toc`，確認哪一份投影片對應這堂課。
2. `read get`，把整份投影片以文字印出。
3. `read render`，用於 27 頁中的 16 頁。

它根據文字選擇要渲染的頁面，包括它在推理中注意到「只包含圖像」（"contain only visuals"）的頁面。接著它把這些頁面影像與文字對照檢視。它沒有撰寫擷取腳本，也從未去找 PDF 在哪裡。工作階段其餘的部分都用在筆記本身。

<a id="splitting-textbooks-from-a-script-to-an-agent-with-approval"></a>

### 切分教科書：從腳本到經過核准的代理人

工具的第一個版本用固定的腳本把教科書切分成章節。它經常切得太多或太少。在某本書中，偵測到的標題包含第 13 章和第 15 章，卻沒有第 14 章，於是腳本把第 14 章併入了相鄰的章節。

目前的版本把轉換留在程式碼中，但把切分的決定交給代理人。轉換完成後，`parse` 會回傳 Docling 偵測到的章節標題及其頁碼，作為證據，而不是權威性的大綱。負責解析的代理人閱讀這份清單，而不是整本書，並提出每一章、每一節從哪裡開始。當清單有疑點時，例如缺少某個章號，它會檢查那幾頁並自行標示邊界。接著由程式碼驗證這份計畫，使用者必須核准所提出的切分，才會被儲存。每份計畫都綁定到它所針對的那一次轉換，所以過時或不相符的計畫會被拒絕，而不會被套用到錯誤的書上。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="move-repeatable-work-out-of-the-reading-agents-context"></a>

### 把可重複的工作移出閱讀代理人的上下文

對我來說，主要的教訓是：與問題無關的工作，根本不應該出現在閱讀代理人的上下文中。轉換、儲存、找到 PDF、找出某一節的頁碼，這些在每個工作階段中都一樣。在閱讀工作階段開始之前，用程式碼一次做完，就能把閱讀者的上下文留給資料和問題。

取捨在於閱讀單位是事先固定的。關於某一節的問題回答起來很便宜；關於某個術語的問題，則只有在代理人猜對該術語出現在哪裡時才便宜（見[限制與開放問題](#limits-and-open-questions)）。

標記讓關於圖片的決定留在代理人手上，同時預設不載入圖片。`<visual>` 告訴代理人那裡有一張圖片，`<page N>` 告訴它要渲染哪一頁。渲染始終是選擇性的，並且只限於重要的頁面（由代理人決定）。

<a id="put-the-instructions-in-the-tool-not-the-skill-file"></a>

### 把指示放在工具裡，而不是技能檔案裡

技能檔案告訴代理人的，幾乎只有如何呼叫這兩個工具，以及何時該停下來詢問使用者。每個指令怎麼用、每個錯誤怎麼復原，都寫在工具裡：它們的 `--help` 輸出、它們的回應和它們的錯誤訊息。簡短的工作流程指南只保留工具無法表達的內容，例如如何把一本教科書分成章節，以及何時請使用者核准。這能避免指令細節和實作彼此脫節，因為兩者會一起修改。

每一則警告或錯誤都會說明出了什麼問題，以及如何修正。例如，當整章超過設定的大小時，`read get` 會回傳：

> chapter … is … characters, over the limit of …; read its reading units one at a time with --id, or re-run with --confirm only if the whole chapter is needed

（意思是：這一章有若干字元，超過上限；請用 --id 一次讀一個閱讀單位，或只有在確實需要整章時才加上 --confirm 重新執行。）

第一部分讓代理人決定要告訴使用者還是繼續。第二部分讓它每次遇到同樣的錯誤時，不必猜測該怎麼修正。設定問題，例如缺少模型，會被標示為由使用者來修正。

<a id="keep-judgment-in-the-loop-where-structure-is-unreliable"></a>

### 在結構不可靠的地方，讓判斷留在迴圈中

程式碼處理可以確定性地檢查的部分：轉換、計畫驗證、頁碼範圍，以及計畫與其轉換之間的連結。代理人處理無法這樣檢查的部分：判斷哪個偵測到的標題真的是一章或一節，以及找出偵測器漏掉的邊界。使用者核准一次結果，之後每個閱讀工作階段都依賴它。固定的腳本無法從不完整或不一致的 PDF 結構中復原；而要求代理人讀完整本書，又會把這個工具原本要消除的上下文成本帶回來。

<a id="course-connections"></a>

## 課程連結

[上下文工程（context engineering）](../concepts/context-engineering.md)包括挑選下一次模型呼叫需要的東西，而不是把所有東西都載入（[第 2 講，投影片第 166-167 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=166)）。依我的詮釋，這個工具在工作階段開始之前就做了這個選擇：閱讀代理人請求的是已解析的節、章、投影片或渲染後的頁面，從不自己擷取原始 PDF。

[第 6 講的上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns)包括**記憶卸載（memory offloading）**，也就是把有用的資訊存放在提示詞之外，需要時再取回。在這裡，已解析的資料庫存放在每個閱讀工作階段之外，並按章節檢索。把解析和閱讀分成不同的工作階段，也類似於**上下文隔離（context isolation）**（[PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=69)）：解析工作階段冗長的轉換輸出和規劃工作，從不會進入閱讀者的上下文。

[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md#where-agent-skills-fit)頁面把技能所下的指示，與承載呼叫的介面區分開來。在這個案例中，我把大部分的指示從技能檔案移到了工具自己的說明和錯誤訊息中。

切分的決定符合[工作流程與代理人](../concepts/workflows-vs-agents.md)中的那個問題：由誰選擇下一步？第一個版本把它固定在程式碼中；目前的版本讓代理人在程式碼檢查的範圍內選擇切分點，並經使用者核准。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

- **沒有比較性評估。** 我沒有比較使用與不使用這個工具時的 token 用量、呼叫次數或答案品質。這裡描述的改善是我自己的經驗，以及我對上下文使用情況的觀察。
- **沒有語意搜尋。** 這個工具最適合針對特定章、節或一組投影片的問題。對於關於某個特定術語的問題，代理人只有在該術語出現在標題中，或它猜對了章節時，才能找到它。
- **依賴 Docling 的偵測。** 當章節標題缺漏或錯誤時，負責解析的代理人必須檢查頁面，使用者也必須審查切分結果。解析後的文字也含有辨識錯誤，例如投影片標題中亂碼的非拉丁文字，以及偶爾出現的公式錯誤。在我的使用中，閱讀工作階段仍能從周圍的文字理解內容。

<a id="question-to-explore"></a>

### 值得探索的問題

一節本身已經是一個[檢索單位](../concepts/retrieval-units-and-indexing.md)。針對章節的語意搜尋應該放在這個工具裡，還是放在另一個回傳章節 id 讓它讀取的獨立工具中？
