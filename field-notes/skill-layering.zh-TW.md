<!-- translated-from: field-notes/skill-layering.md @ 659a00d8f9a4d751c56267ac926d764459c299ca -->
<a id="skill-layering-from-one-workflow-file-to-separate-stages-and-skills"></a>

# 技能分層：從一個工作流程檔案到分開的階段與技能

**貢獻者：** [Ackerman666](https://github.com/Ackerman666)

**來源類型：** 個人經驗

**證據基礎：** 比較我把工作流程技能拆分成多層前後的 Markdown 檔案。我檢查了階段步驟與技能規則存放在哪裡，以及這些檔案如何互相引用。圖表經過簡化。這項分析只使用文件內容。在這次比較中，我沒有執行任務，也沒有量測結果。

**課程連結：** [學習與重複使用程序](../concepts/learning-and-reusing-procedures.md)；[上下文工程](../concepts/context-engineering.md)。

<a id="case-and-context"></a>

## 案例與背景

我一開始把主要的開發工作流程階段放在同一個 `SKILL.md` 檔案中。這些階段包括需求釐清、設計、規劃與實作。

這個版本已經會引用外部技能，但入口檔案中仍然有許多階段細節。例如，它選擇了 Grilling 技能，接著又規定要如何提問並等待回答。它選擇了 Planning 技能，接著又列出詳細的計畫要求。

這個檔案有三項職責：**提供階段入口、定義階段步驟，以及規定部分技能的方法。** 隨著工作流程擴大，入口檔案也可能跟著變大。被引用的技能有所變更時，也需要回頭檢查工作流程中的指示。

接著我做了兩項變更。第一，我把每個階段移到各自獨立的檔案中。第二，我把詳細的方法留在被引用的技能裡。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="before-the-main-stages-shared-one-file"></a>

### 之前：主要階段共用一個檔案

下圖簡化了先前的 SKILL 檔案結構。為了和後來的版本比較，它呈現四個階段。這些階段已經會引用外部技能，但它們主要的指示仍然留在入口檔案中。

```mermaid
flowchart TB
  subgraph O["One SKILL.md"]
    A["Requirements stage<br/>Questions and clarification rules"]
    B["Design stage<br/>Design steps and document requirements"]
    C["Planning stage<br/>Task breakdown and plan requirements"]
    I["Implementation stage<br/>TDD, coding standards, and verification"]
  end
  A -.refers to.-> G["Grilling skill"]
  B -.refers to.-> D["Design skill"]
  C -.refers to.-> P["Planning skill"]
  I -.refers to.-> T["TDD skill"]
  I -.refers to.-> R["Coding standards skill"]
```

<a id="after-each-layer-has-a-separate-responsibility"></a>

### 之後：每一層各有獨立的職責

在後來的版本中，入口層使用主要的 `SKILL.md` 列出各個階段及其檔案。階段層把詳細的階段指示放在獨立的 Markdown 中。每個階段再引用它在技能層中需要的技能。

| 層 | 它回答的問題 | 內容 |
| --- | --- | --- |
| 入口層：主要的 `SKILL.md` | 有哪些階段可用？我要怎麼選擇一個？ | 階段入口、檔案位置與共用的限制條件 |
| 階段層：階段檔案 | 這個階段如何執行與結束？ | 輸入、步驟、技能引用、輸出，以及進入下一階段的條件 |
| 技能層：技能檔案 | 適用哪些方法與規則？ | Grilling、TDD、程式撰寫規範與其他方法的具體指示 |

```mermaid
flowchart TB
  O["Entry layer: main SKILL.md<br/>Stage entry points and shared constraints"]
  O --> A["Stage layer: survey.md<br/>Requirements clarification"]
  O --> B["Stage layer: design.md<br/>Design"]
  O --> C["Stage layer: plan.md<br/>Planning"]
  O --> I["Stage layer: implement.md<br/>Implementation"]
  A -.refers to.-> G["Skill layer: Grilling skill"]
  B -.refers to.-> D["Skill layer: Design skill"]
  C -.refers to.-> P["Skill layer: Planning skill"]
  I -.refers to.-> T["Skill layer: TDD skill"]
  I -.refers to.-> R["Skill layer: Coding standards skill"]
```

這張圖呈現的是職責，不是完整的檔案結構。實線箭頭從入口層指向階段檔案。虛線箭頭表示讀取技能的指示。

<a id="find-a-stage-file-from-its-entry-point"></a>

### 從入口找到階段檔案

下面的目錄樹呈現入口層與階段層的一種可能安排。名稱與路徑只是範例，不是完整的原始目錄。

```text
<skill-name>/
├── SKILL.md              # Entry layer: stage entry points and shared constraints
└── references/
    ├── survey.md         # Stage layer: requirements clarification
    ├── design.md         # Stage layer: design
    ├── plan.md           # Stage layer: planning
    └── implement.md      # Stage layer: implementation
```

外部技能沒有顯示在這個目錄樹中。它們不必放在工作流程技能的目錄裡。上面的圖呈現了階段檔案如何引用它們。

例如，入口檔案可以為階段選擇定義這樣的慣例：

```text
<skill-name> : survey
    → Read references/survey.md
    → Read and use the skills specified by the stage
```

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="give-new-stages-their-own-files"></a>

### 讓新階段擁有自己的檔案

要新增一個階段，就在入口層加上它的入口，並把它的細節放進一個階段檔案。這讓詳細的階段指示不會出現在入口檔案中。維護者可以在該階段自己的檔案中修改並審查它。

指示文字的總量可能維持不變，甚至增加。不過，每個檔案的職責更清楚。維護者可以修改設計階段，而不必在整個工作流程中搜尋它的規則。

<a id="reduce-changes-caused-by-skill-updates"></a>

### 減少技能更新所引起的變更

階段檔案應該說明何時使用 TDD，以及要記錄哪些驗證結果。TDD 技能則應該包含詳細的測試方法。

階段層可以要求代理人遵循 TDD 與程式撰寫規範。它不應該重複這些規範的詳細規則。

如果階段檔案重複了 TDD 的規則，維護者就必須讓兩份副本保持一致。把這些規則放在技能層，可以減少重複的更新與互相衝突的指示。

<a id="replace-skills-within-a-stage"></a>

### 在階段內替換技能

階段層定義要完成的工作。被引用的技能提供方法。這種分離讓維護者可以挑選符合需求的技能，而不必把方法細節加進階段檔案。

例如，實作階段可以引用另一個社群的 TDD 技能。維護者更新的是引用，而不是把新的測試方法複製到階段指示中。

只要替代的技能符合同樣的階段要求，維護者就可以替換技能，而不必重寫階段步驟。

<a id="course-connections"></a>

## 課程連結

[第 7 講筆記](../lectures/07-agent-memory-architectures.md#skill-files-package-instructions-for-selective-loading)展示了一個會引用更詳細指示的 `SKILL.md` 檔案。在我的設計中，主要檔案指向階段檔案。每個階段檔案再引用該階段需要的技能。

[第 6 講筆記](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75)描述了在需要時才載入技能細節，而不是把所有指示都放進初始提示詞。這種檔案結構讓代理人只讀取所選的階段及其需要的技能。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

這篇筆記著重在檔案結構與維護職責。未來的比較可以追蹤技能更新後有多少檔案需要變更。也可以檢查代理人是否讀取了必要的檔案，並遵循階段的完成條件。這些結果有助於評估這個設計在實務上的好處。
