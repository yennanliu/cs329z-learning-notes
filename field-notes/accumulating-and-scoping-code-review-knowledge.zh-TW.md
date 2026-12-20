<!-- translated-from: field-notes/accumulating-and-scoping-code-review-knowledge.md @ acaa43b45d48e113cf899adcb93a1e13feafa13b -->
<a id="accumulating-and-scoping-code-review-knowledge-across-repositories"></a>

# 跨 repository 累積程式碼審查知識並界定其適用範圍

**貢獻者：** [@gotraveltoworld](https://github.com/gotraveltoworld)

**來源類型：** 個人經驗

**證據基礎：** 自 2026 年 7 月起，在多個 repository 上營運一個常駐的 PR 審查機器人（由討論串觸發規則擷取）以及一個依路徑界定範圍的本機程式碼審查技能，所做的直接觀察。

**課程連結：** [第 15 講：偏誤與驗證判斷](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#part-4-biases-and-validating-judgment-pdf-pages-69-82)；[評審偏差與驗證](../concepts/judge-biases-and-validation.md)；[以模型進行評判](../concepts/model-based-judging.md)；[代理人的上下文工程](../concepts/context-engineering.md#the-idea)；[提示詞注入與信任邊界](../concepts/prompt-injection-and-trust-boundaries.md#track-authority-not-just-suspicious-wording)

<a id="case-and-context"></a>

## 案例與背景

在多個前端與後端 repository 上執行 LLM 程式碼審查，會暴露出通用程式撰寫先驗與特定程式碼庫實際需求之間的落差。一個只讀 diff 的模型評審，常常把正當的在地慣用寫法標記為缺陷，卻把細微的在地不變條件當成無關緊要的風格建議。

我們在各個 repository 上運作兩個互補的審查工作流程。一個常駐的 PR 審查機器人會在新進的 PR 上張貼發現，而一個隨需執行的本機審查技能則在審查前或審查期間針對分支執行。

兩個工作流程都遇到了同樣的兩個問題。第一，在即時審查中發現的團隊規則，除非之後有人手動編輯提示詞檔案，否則就會消失。第二，單一共用的審查提示詞無法順利套用到技術堆疊、錯誤處理約定與風格容忍度各不相同的 repository 上。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="capturing-rules-during-live-reviews-with-explicit-intent"></a>

### 在即時審查中以明確意圖擷取規則

我們不讓代理人自動擷取所有的審查討論串，而是要求在 PR 討論中由人明確觸發。當審查者發現一個反覆出現的模式或機器人的錯誤時，就在該討論串中回覆一行指令（`learn: <rule>`）。

接著，一個自動滾動更新的 PR 會把這條規則寫進受保護分支上、有版本控管的各 repository 學習檔，之後的審查會把這個檔案注入審查提示詞。要求明確的指令，可以讓雜亂的討論不會進入規則檔，不過我們觀察到擷取語法很脆弱。打成相近的變體，例如把 `learn:` 打成 `learning:`，會讓規則被默默忽略，直到有人去檢查受保護分支上的目標檔案才發現。

從受保護分支而不是受審 PR 的工作樹讀取學習檔，也能確保學習檔本身不會被受審的 PR 修改。這縮小了透過 diff 編輯竄改該檔案的可能，不過完整的信任邊界仍取決於誰可以張貼 `learn:` 指令、滾動更新的 PR 如何被核准，以及機器人是否會從工作樹讀取其他檔案。

<a id="distilling-and-scoping-context-for-cross-project-accuracy"></a>

### 提煉並界定上下文的範圍，以提高跨專案的準確度

為了讓審查符合每個 repository 的慣例，我們把各技術堆疊過去的人工審查意見提煉成模組化的指引檔。本機審查執行器不會在每個 diff 上載入所有規則，而是檢查哪些目錄有變更，只載入核心標準加上相符的技術堆疊模組。

每個模組都包含要標記什麼，以及它在該程式碼庫中為什麼重要，並附上一份專門的常見誤判清單。來自我們 repository 的例子顯示，上下文的說明和規則本身一樣重要。

- **diff 之外的上下文。** 審查模型把一個驗證中介軟體上的路由路徑大小寫標記為存取控制錯誤，因為 diff 沒有顯示下游的權限輔助函式會把大小寫正規化。我們在規則清單中記錄了這個行為之後，在之後抽查的執行中就沒有再看到這個誤判。
- **通用先驗凌駕在地慣例。** 通用先驗標記了一個團隊標準的翻譯輔助函式別名、一個單一語系產品中缺少的次要語系檔，以及一個正當但在鄰近檔案中剛好很少見的鏈式查詢語法。
- **嚴重程度校準錯誤。** 審查模型把後端處理函式中直接回傳原始 HTTP 狀態的寫法降級為次要建議，即使繞過專案明確定義的錯誤類別，會讓全域處理器無法區分用戶端錯誤與內部 500 錯誤。記錄這個下游後果，讓審查者和模型有明確的依據把它視為必須修正的問題。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

- **即時擷取規則需要明確的人類意圖，但也要驗證是否成功寫入。** 討論串層級的指令讓審查時擷取規則的阻力很低，又不會讓未經審核的聊天內容汙染知識庫。由於前綴打錯會讓規則被默默完全丟棄，審查者仍需要一個快速的方法，確認規則已經寫進受保護分支上的檔案。
- **在規則旁邊解釋其機制與例外。** 告訴審查評審哪些東西不該標記時，如果上下文也說明了下游的不變條件、預期的嚴重程度，以及規則是否只適用於目前 diff 中被修改的行，效果會更好。
- **依 repository 與變更路徑界定指引的範圍。** 只在相符的目錄有變更時才載入特定技術堆疊的規則，可以讓提示詞大小保持有限，而不是把每個技術堆疊的規則都注入每一次審查。取捨在於維護成本，因為擷取在 PR 機器人各 repository 學習檔中的規則，與整理在本機技能指引中的規則，在分開維護時可能逐漸分歧。

<a id="course-connections"></a>

## 課程連結

[第 15 講](../lectures/15-llm-as-judge-and-evaluation-infrastructure.md#autometrics-learn-an-evaluator-from-a-small-human-labeled-set)與[評審偏差與驗證](../concepts/judge-biases-and-validation.md#learn-criteria-and-weights-from-human-feedback)探討了評估者如何從人類回饋中學習標準，而不是依賴一份通用的評分準則。我們的 `learn:` 迴圈與提煉出的誤判清單，是在日常實務中逐步套用這個想法，但[驗證上的缺口](../concepts/judge-biases-and-validation.md#practical-extension-reserve-evidence-for-validation)仍然存在。新增一條規則針對的是觀察到的案例，並沒有保留的基準測試來驗證它能否泛化，或檢查新規則是否壓制了真陽性。

[以模型進行評判](../concepts/model-based-judging.md#specify-the-judgment-before-choosing-a-model)指出，當評審缺少正確的評分準則或狀態證據時，流暢的理由並不能證明判定正確。提供各專案的下游說明，能把模糊的先驗變成可檢查的專案特定標準。本機執行器依路徑條件載入，也對應了[代理人的上下文工程](../concepts/context-engineering.md#the-idea)中的「選擇」（`Select`）做法，不過我們沒有和一次載入所有規則的做法進行對照比較。

只從受保護分支而不是 PR 工作樹讀取學習檔，符合[提示詞注入與信任邊界](../concepts/prompt-injection-and-trust-boundaries.md#track-authority-not-just-suspicious-wording)的原則，讓受審 diff 中的編輯碰不到那份規則檔。與[用植入缺陷測試審查規則](code-review-rules-planted-defects.md)相比，我們的工作流程是從即時 PR 而不是植入的錯誤來校準規則，而且它也有[從觀察提升為規則](observation-to-rule-promotion.md)中指出的、缺少規則退役步驟的問題。這些連結是我對課程概念如何應用於程式碼審查的解讀，不是課堂提出的主張。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

- **沒有保留資料的驗證。** 從即時審查中新增的規則，是由人在之後的 PR 上抽查，而不是對照一份凍結的已標註評估集來檢查。我們沒有新增規則前後的精確率或召回率的量化數據。
- **規則漂移與膨脹。** 隨著時間過去，只能附加的學習檔可能累積過時或重疊的規則。如何定期修剪、合併或淘汰規則，又不失去辛苦得來的誤判例外，仍是開放問題。
- **跨審查介面的同步。** 讓 PR 審查機器人學到的規則與本機隨需審查技能保持一致，目前仍仰賴人工回填。
