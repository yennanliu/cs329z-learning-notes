<!-- translated-from: field-notes/principle-driven-change.md @ ac2caf73f2debada988353f3ff9746071e647715 -->
<a id="working-with-an-agent-define-principles-before-design-and-verification"></a>

# 與代理人協作：在設計與驗證之前先定義原則

**貢獻者：** [Ackerman666](https://github.com/Ackerman666)

**來源類型：** 個人經驗與工作流程設計。

**證據基礎：** 我與代理人一起簡化一個決策模組的經驗，以及我記錄在 `principle-driven-change` 技能中的工作流程。所述的改善是個人觀察。我沒有量測差異。

**課程連結：** [第 6 講：上下文管理](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)；[第 18 講：歸納式與演繹式合成](../lectures/18-coding-and-software-agents.md#inductive-and-deductive-synthesis)。

<a id="case-and-context"></a>

## 案例與背景

<a id="summary"></a>

### 摘要

當我與代理人一起進行設計變更時，它的提案往往沿用現有的程式碼結構。這些提案看起來合理，但有些已經不再服務於模組原本的目的。

我改變了起點。首先，代理人和我一起找出模組的設計原則。經我核准後，我們把它們記錄在一個 Markdown 檔案中。接著我們用這些原則來進行設計討論和測試。

這篇筆記描述了問題、我所做的改變，以及由此產生的技能：`principle-driven-change`。

<a id="the-system"></a>

### 系統

我設計了一個負責做決策的演算法模組。這篇筆記稱它為**決策模組**。系統有多個控制模組。每個控制模組都與一個決策模組互動。決策模組選擇操作，控制模組執行操作。

決策模組有兩條設計原則：

- **原則 1：決策之間沒有內部狀態。** 每次決策只使用控制模組提供的最新資訊。它不得依賴前一次決策的內部狀態。
- **原則 2：在一次回應中回傳完整的操作。** 如果目前的資訊足夠，就回傳執行該操作所需的一切。控制模組不應需要再發出一次決策請求。

第一個版本完成後，模組之間的 API 有不必要的欄位。互動規則也有不必要的步驟。我開始和代理人討論如何簡化。

<a id="the-agent-followed-the-existing-structure"></a>

### 代理人沿用了現有結構

我建議對現有設計做一些修改。有些欄位可以移除，有些欄位功能相同，有些互動規則可以合併。代理人根據我的建議和程式碼庫提出修改方案。

它的提案常有兩個問題：

- 它們改變了現有結構，卻沒有簡化系統的運作規則。
- 有些提案違反了那兩條設計原則。

我必須給代理人更多提示詞來修正它的方向。

<a id="my-explanation"></a>

### 我的解釋

我認為問題始於我們的第一個問題。我們都問了：「我們要怎麼修改這段程式碼？」我們沒有先問：「這個模組必須解決什麼問題？」

現有的程式碼庫提供了關於目前系統的證據。它不應該設定新設計的邊界。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="start-with-principles"></a>

### 從原則開始

我改變了新增或修改功能的流程：

1. 請代理人找出必須維持成立的設計原則。以程式碼庫、開發紀錄和模組的預期目的作為來源。
2. 與代理人討論這些原則。使用行為驅動開發（behavior-driven development，BDD）中的一般案例、邊界案例和反例。找出遺漏的案例和不清楚的原則。
3. 核准原則，然後記錄在 Markdown 檔案中。
4. 請代理人從第一原理重新思考需求：從問題及其必要限制出發。使用已核准的原則和程式碼證據來提出設計。

這些原則顯示哪些限制是真正的需求，哪些只是目前實作遺留下來的東西。依我的經驗，代理人的設計之後更貼近模組的預期目的。

```mermaid
flowchart LR
    subgraph before["Before: Start with code"]
        direction TB
        a1["Existing codebase"] --> a2["Human suggests changes"]
        a2 --> a3["Agent adjusts the existing structure"]
        a3 --> a4["Proposal departs from the intended purpose"]
        a4 -->|"Human corrects the direction"| a3
    end
    subgraph after["After: Start with principles"]
        direction TB
        b1["Codebase, development records, intended purpose"] --> b2["Agent identifies design principles"]
        b2 --> b3["Test principles against cases and counterexamples"]
        b3 --> b4["Human approves; record in Markdown"]
        b4 --> b5["Agent designs from the principles"]
        b4 --> b6["Define verification targets from the principles"]
    end
    before ~~~ after
```

<a id="use-the-same-principles-for-verification"></a>

### 用同樣的原則進行驗證

核准之後，我用這些原則來定義測試驅動開發（test-driven development，TDD）的測試。我不使用現有程式碼的行為來決定預期結果。

設計和驗證共享同一個基礎。測試問的是模組是否服務於它的預期目的。原則也有助於讓測試保持聚焦。

<a id="record-the-process-as-a-skill"></a>

### 把流程記錄成技能

我把這個流程記錄在一個名為 `principle-driven-change` 的技能中。它適用於在實作之前需要設計工作的任務。例子包括新功能、跨模組的變更，以及對協定或介面的變更。

<a id="core-rule"></a>

#### 核心規則

`design.md` 是設計決策的唯一權威。它包含討論期間核准的所有原則。

實作與審查代理人透過閱讀文件來了解已核准的決策。它們不讀討論紀錄。它們仍會檢查相關的程式碼和驗證證據。

書面原則因此為設計和驗證提供了共同的基礎。

<a id="roles"></a>

#### 角色

| 角色 | 職責 | 限制 |
| --- | --- | --- |
| Main | 蒐集事實。主導原則討論。撰寫 `design.md` 和 `requirement.md`。分派工作。評估審查發現。在不執行程式碼的情況下檢查程式碼（靜態審查）。更新現有規格。 | 不實作變更。 |
| Developer | 依據 `design.md` 和 `requirement.md` 實作與測試。在 `handoff.md` 中記錄結果。 | 不修改設計，也不擴大範圍。 |
| Reviewer | 在不修改檔案的情況下審查。針對 `design.md` 中的驗證目標重新執行檢查。 | 不修改程式碼，也不讀討論紀錄。 |

Reviewer 必須從書面原則中取得設計意圖。這可以暴露 `design.md` 中不清楚的陳述。審查通過並不證明文件是完整的。

<a id="workflow"></a>

#### 工作流程

```mermaid
flowchart LR
    subgraph discuss["Discussion"]
        direction TB
        s1["1. Collect facts"] --> s2["2. Discuss principles"]
        s2 --> g1(["Gate 1: User approves principles"])
        g1 --> s3["3. Try scenarios; write documents"]
        s3 --> g2(["Gate 2: User approves documents"])
    end
    subgraph execute["Execution"]
        direction TB
        s4["4. Developer implements"] --> s5["5. Reviewer reviews"]
        s5 -->|"Blocking finding"| s4
        s5 -->|"Approve"| s6["6. Main performs static review"]
        s6 -->|"Issue found"| s5
    end
    subgraph wrap["Completion"]
        direction TB
        s7["7. Update existing specifications"] --> s8["8. Suggest commits"]
    end
    discuss --> execute --> wrap
```

<a id="how-the-experience-maps-to-the-skill"></a>

#### 經驗如何對應到技能

| 案例中的做法 | 技能中的規則 |
| --- | --- |
| 把程式碼庫當作證據，而不是設計邊界。 | 在步驟 1 中，為每個主張附上檔案位置或指令輸出。在步驟 2 中，先確認由誰決定事實，再選擇機制。 |
| 重新思考設計，而不只是調整現有結構。 | 在步驟 2 的每一輪中，再問一次：「有沒有更簡單的方式？」 |
| 用一般案例、邊界案例和反例檢驗原則。 | 在步驟 2 中檢驗原則。在步驟 3 中，用暫時性的腳本試驗每個情境。 |
| 在使用書面原則之前先取得人的核准。 | 關卡 1 核准原則。關卡 2 核准 `design.md` 和 `requirement.md`。 |
| 不要只為了配合程式碼而修改原則。 | 請使用者決定如何處理原則與程式碼之間意料之外的衝突。在做出決定之前，不要改寫原則。 |
| 從原則推導出驗證目標。 | 試跑用來確認某個情境是否可能發生。從原則推導預期結果。不要把試跑的輸出複製成預期結果。 |
| 審查程式碼是否遵循原則。 | 在步驟 6 中，逐一比對每條原則與程式碼。通過測試不能取代這項審查：測試可能遺漏了某條原則。 |

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-changed"></a>

### 改變了什麼

這些是我的觀察。我沒有做對照比較。

**我保有了對系統的理解。** 原則文件同時為代理人和我提供上下文。我不必閱讀大量程式碼，就能理解每個模組的預期目的和運作規則。

**設計決策改善了。** 在這個案例中，我認為代理人更能從底層需求出發進行推理，並找到更簡單的設計。

**驗證的目的更清楚了。** 原則幫助我理解每個測試在檢查什麼，也幫助我找出遺漏的情境。

這讓我對設計和測試更有信心。我把時間從逐行審查程式碼，轉移到需求、原則、設計決策和驗證目標上。

<a id="costs-and-uses"></a>

### 成本與用途

這個流程需要討論、試跑、文件維護和兩道核准關卡。對於設計已有共識的小型變更，這些步驟可能增加不必要的工作。

架構幫助我理解整個系統。原則幫助我理解每個模組的預期目的和運作規則。

在這個工作流程中，原則有三個用途：

- 為代理人提供上下文。
- 引導我的設計決策。
- 幫助我評估測試是否符合需求。

<a id="course-connections"></a>

## 課程連結

<a id="preserve-requirements-in-the-agents-context"></a>

### 在代理人的上下文中保留需求

[第 6 講的上下文管理筆記](../lectures/06-agent-design-patterns-and-scaffolds.md#keep-the-next-decision-focused-without-losing-continuity)描述了兩個目標：聚焦在目前的任務上，以及在多次呼叫之間維持連續性。相關的需求和限制必須在之後的決策中仍然可用。筆記指出來源是 [PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=59)。

這個案例把這些目標應用到設計交接上。Main 把已核准的原則記錄在 `design.md` 中。Developer 和 Reviewer 閱讀那份文件，而不是從討論中重建決策。

兩者的連結在於任務上下文的挑選與保留。它並不能證明一份文件就能防止設計錯誤。

<a id="start-from-explicit-constraints"></a>

### 從明確的限制出發

[第 18 講](../lectures/18-coding-and-software-agents.md#inductive-and-deductive-synthesis)描述了演繹式合成（deductive synthesis），它從形式化需求出發，推導出滿足這些需求的程式。筆記指出來源是 [PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=19)。

我的工作流程與它方向相同：在選擇實作之前先就原則達成共識。不過，透過討論找出這些原則是我的做法。這個工作流程並不提供形式化證明。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

- **原則可能是錯的。** 人的核准可能遺漏某個需求或例外。當設計和測試使用同一套原則時，兩者可能共享同一個錯誤。
- **文件要如何保持最新？** 原則一旦變更，就需要再次檢查受影響的規則。讓文件和程式碼保持一致，仍是一項維護工作。
