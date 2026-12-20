<!-- translated-from: field-notes/code-specs-for-agent-assisted-development.md @ ae9970634881e4dd5c1fcec07e5514885a33cb83 -->
<a id="understanding-a-fast-growing-codebase-through-specifications-with-ai-assistance"></a>

# 借助 AI，透過規格文件理解快速成長的程式碼庫

**貢獻者：** [Ackerman666](https://github.com/Ackerman666)

**來源類型：** 個人經驗

**證據基礎：** 兩次回報的開發經驗。在模組拆分中重用驗證是實際觀察到的；韌體圖中「有規格文件」的替代路徑則明確標示為未經測試。

**課程連結：** [第 2 講：上下文工程](../lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees)；[第 6 講：上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)。

<a id="case-and-context"></a>

## 案例與背景

<a id="the-situation"></a>

### 情況

我以前都自己寫程式、自己除錯。我了解專案的架構與模組細節。

現在代理人（agent）能快速產出程式碼。我無法全部讀完，所以對系統的理解變少了。這造成了四個問題：

1. **決策不佳。** 新需求出現時，我無法充分掌握系統流程，選不出合適的修改方式。沒有明確的方向，代理人可能會過度設計解法。
2. **測試難以設計。** 我不完全了解系統如何運作，所以設計不出合適的測試情境。
3. **重構缺乏明確依據。** 為了提升效能或支援成長，我需要對系統有深入的了解，並備妥經過驗證的測試。沒有藍圖，我就無法給代理人明確的方向，而模糊的需求只會留下太多猜測的空間。提出有根據的問題，能幫助代理人快速縮小範圍。
4. **決策脈絡遺失。** 程式碼庫記錄的是商業邏輯與設計決策的結果。這些決策背後的理由可能至關重要。規格文件可以把這些理由記錄下來，讓其他人閱讀。

好的規格文件有兩個用途。它們幫助開發者理解細節，也在代理人探索程式碼庫時，提供架構背後的理由。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="how-i-set-this-up"></a>

### 我如何設定

過去，規格文件仰賴團隊習慣以及工程師親手撰寫。現在我請代理人檢視程式碼庫並產出規格文件。我使用以下流程：

1. 用 openspec 管理規格文件。
2. 為每個子系統或模組撰寫規格文件。
3. 請代理人定期掃描程式碼庫並更新規格文件，以程式碼庫作為描述的依據。由數個較低階的模型探索程式碼並討論它們的發現，再由一個較高階的模型彙整並歸檔結果。
4. 用 Mermaid 或 ASCII 圖表呈現架構、處理流程與模組互動，讓規格文件更容易閱讀。
5. 用虛擬碼呈現模組邏輯，減少閱讀負擔。
6. 如果 AI 寫的文字聽起來太不自然，就改寫成 ASD-STE100 風格，讓人更容易閱讀。

<a id="specification-update-process"></a>

#### 規格文件更新流程

```mermaid
sequenceDiagram
    participant C as Codebase (implementation facts)
    participant L as Lower-tier models (several)
    participant H as Higher-tier model
    participant S as openspec specifications

    Note over C,S: Run at regular intervals
    L->>C: 1. Explore the codebase
    C-->>L: Return code
    Note over L: 2. Discuss findings and reach conclusions
    L->>H: 3. Submit each model's conclusions
    H->>H: 4. Summarize
    H->>S: 5. Write and file specifications
```

<a id="real-cases"></a>

### 實際案例

<a id="case-1-separate-the-decision-module"></a>

#### 案例 1：拆分出決策模組

我接手一位同事的專案時，模組 A 同時負責決策與控制。一項新的商業需求要求拆出一個獨立的決策模組，也就是模組 B，並在兩者之間新增一個 API。

我先和代理人討論了這項變更，它提醒我有許多驗證程式需要修改。如果不了解架構，我自然會假設：「程式碼改了，所以測試也一定要改。」

但我早已請代理人把每個模組的互動記錄下來，並用這些規格文件理解流程。仔細一看，我可以確認既有的驗證其實是在檢查模組 B 的決策輸出——也就是說，決策邏輯本身其實沒有改變。因此，我在拆分時直接重用了既有的驗證。

這省下了工作，也避免代理人建立好幾套我無法評估的驗證標準。

**拆分前後的互動**

```mermaid
flowchart LR
    subgraph Before["Before the split"]
        A1["Module A: decisions + control"]
    end

    subgraph After["After the split"]
        direction LR
        A2["Module A: control"]
        B2["Module B: decisions"]
        ENV["Environment"]

        A2 ==>|1. Send data| B2
        B2 ==>|2. Return decisions| A2
        A2 ==>|3. Execute control| ENV
    end

    Before --> After

    V["Existing validation"] -.-> B2
```
<a id="case-2-add-firmware-locks-without-specifications"></a>

#### 案例 2：在沒有規格文件的情況下加入韌體鎖

當時我還沒有定期更新規格文件。我需要用鎖來保護一些韌體資源。程式碼中已經有一個包裝了 mutex 服務的 HAL 介面。

我和代理人討論了鎖的範圍，討論看起來很合理。但在程式碼審查時，我發現代理人另外建立了一個 HAL 介面，並用 semaphore 建了另一個鎖服務。它重複實作了既有的功能。

回頭看，我認為規格文件可以避免這個問題。代理人原本可以先讀到既有 mutex 介面的說明。

**觀察到的事件與提議的替代做法**

```mermaid
flowchart TD
    S["Requirement: lock resources"] --> Q{"Specifications available?"}
    Q -->|"No (observed incident)"| N1["Agent saw only part of the code"]
    N1 --> N2["Agent added a HAL interface using a semaphore"]
    N2 --> N3["Duplicate functionality found during review"]
    Q -.->|"Yes (proposed alternative, not tested)"| Y1["Agent could read about the existing mutex interface"]
    Y1 -.-> Y2["Agent could reuse the existing interface"]
    Y2 -.-> Y3["Change might be smaller and more consistent"]
```

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-i-learned"></a>

### 我學到的事

規格文件給了我一張可以先讀的地圖，讓我有足夠的理解去和代理人討論需求、測試與重構。

規格文件也縮小了代理人的搜尋空間。在模組拆分中，它們幫我確認既有的驗證仍然適用。在韌體案例中，代理人漏看了既有的介面並重複實作了它。這些案例顯示，規格文件可以及早把架構限制與既有能力放進代理人的上下文（context）中。它們也有助於人與人之間的交接。

<a id="course-connections"></a>

## 課程連結

<a id="connection-to-lecture"></a>

### 與課程的連結

[第 2 講：上下文工程](../lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees)說明，資訊即使放得進上下文視窗（context window），仍可能難以運用。它涵蓋了如何選擇相關檔案，以及在縮減歷史時保留所需的事實與限制（[投影片第 163–171 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=163)）。我的模組規格文件提供了一個有組織的起始上下文：架構、職責與決策理由。人和代理人再視需要檢視相關的程式碼。

[第 6 講：上下文管理模式](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)把聚焦的上下文與跨任務的連續性連結起來（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=59)）。我的流程透過把可重複使用的架構知識存放在檔案中，應用了記憶卸載（memory offloading）。先讀規格文件、之後再看程式碼細節，則是漸進式揭露（progressive disclosure）的應用（[PDF 第 64 與 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=64)）。各自獨立的探索上下文與彙整後的報告，也符合上下文隔離（context isolation）（[PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=69)）。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

不過，代理人產生的規格文件並不會自動成為事實。程式碼庫仍然是實作行為的主要來源。規格文件可能遺漏條件、誤讀設計意圖，或變得過時。因此，這個方法需要定期更新、人工檢查、程式碼審查，以及對依據規格文件所做決策的測試。過時或未經檢查的規格文件，可能比完全沒有規格文件，更容易讓人和代理人產生錯誤的信心。
