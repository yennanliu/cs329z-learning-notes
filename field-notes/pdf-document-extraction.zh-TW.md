<!-- translated-from: field-notes/pdf-document-extraction.md @ 931d713ed91a8aa49c734f55751c4d5ac15da1e5 -->
<a id="pdf-extraction-choosing-the-next-verification-step"></a>

# PDF 擷取：選擇下一個驗證步驟

**貢獻者：** [AllenLi0110](https://github.com/AllenLi0110)

**來源類型：** 個人經驗與設計反思

**證據基礎：** 建構一個擷取工作流程的經驗，透過一份虛構的報告與一個簡化的設計來說明。由模型選擇的驗證及其評估是設計上的反思，不是經過測量的改進。

**課程連結：** [工作流程與代理人](../concepts/workflows-vs-agents.md)；[第 1 講](../lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control)；[投影片第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=56)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-workflow"></a>

### 工作流程

這篇筆記取材自我使用 OCR 與 LLM 建構 PDF 擷取與歸檔工作流程的經驗。困難之處包括文字與表格、縮寫、事件描述，以及圖片。我一開始專注於提升準確度，讓使用者需要審查的不確定欄位變少。

課程提出了另一個問題：**當擷取結果不確定時，由誰選擇下一個檢查？**

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="one-fictional-report"></a>

### 一份虛構的報告

我用一份虛構的報告與一張簡化的示意圖，來說明設計上的選擇與學到的教訓。

| 不確定性 | 可能的下一個檢查 |
| --- | --- |
| 一個不清楚的字元，或一個出現在錯誤表格欄位中的值 | 檢查附近的儲存格與標題；必要時重試 OCR。 |
| 一個可讀但不熟悉的縮寫「RPL」 | 查閱報告的圖例說明或一份核准的詞彙表。 |
| 「Replacement is planned after inspection」（檢查後計畫更換） | 閱讀上下文；計畫並不能確立事件已經發生。 |
| 一張零件的照片 | 若有可用的工具，檢視圖片與圖說；光憑物件本身無法確立安裝時間。 |

再跑一次 OCR 可能可以釐清字母；理解它們的意思則可能需要詞彙表。在這些檢查之間做選擇，讓程式碼與模型決策之間的界線變得具體。

<a id="design-and-lessons-learned"></a>

### 設計與學到的教訓

這張示意圖說明了驗證決策可以如何在程式碼與模型之間分工。模型根據可用的證據選擇檢查；程式碼則控制允許使用的工具、執行上限、驗證與歸檔。審查者可以檢視原始值、候選值、來源與行動紀錄。

```mermaid
%%{init: {"htmlLabels": false, "flowchart": {"htmlLabels": false}}}%%
flowchart TD
  P["PDF<br/>Text, tables, images"] --> E["Code: prepare and extract<br/>Text / OCR / LLM"]
  E --> C{"Unresolved<br/>evidence?"}
  C -->|Yes| M["Model<br/>Choose next check"]
  C -->|No| V["Code: validate evidence<br/>Apply archive rules"]
  M -->|Selected check| T["Code: check action and limits<br/>Run tool and log result"]
  T -->|New evidence| M
  T -->|Cannot continue| H["Human review<br/>or keep unresolved"]
  M -->|Candidate and sources| V
  M -->|Defer| H
  V -->|Rules met| R["Archive"]
  V -->|Review needed| H
```

OCR 重試應該真的重新處理圖片。達到上限，或重複的行動不再增加證據時，就停止。保留人工修正與尚未解決的值；歸檔並不代表保證正確。

進一步的評估可以在相同的虛構報告上，使用經過獨立檢查的答案，比較由模型選擇的檢查與固定的檢查。測量項目會包括正確性、錯誤的自動接受、人工審查的工作量、時間與成本。光憑模型的信心或成功的工具呼叫，無法確立正確性。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-i-learned"></a>

### 我學到了什麼

一個擷取欄位的 LLM，可以是步驟由程式碼固定的工作流程中的一部分。代理人則讓模型選擇一個被允許的行動，並用它的結果決定下一步。同一個模型可以做這兩種工作。

我的心得是：把已知的對應關係與可重複的檢查放在程式碼中，而在解讀證據會決定下一個有用檢查的地方，使用模型的判斷。

<a id="course-connections"></a>

## 課程連結

[第 1 講的控制區分](../lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control)問的是由誰選擇下一步。這份虛構的報告讓這個區分變得具體：固定的詞彙表查詢與由模型選擇的檢查，可以使用相同的工具，只是把決策指派給不同的對象。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

這份報告是虛構的，示意圖說明的是一種設計。上面提議的比較，並沒有確立由模型選擇的檢查能減少審查工作量或提升正確性。

<a id="questions-to-explore"></a>

### 值得探索的問題

1. 如果程式碼總是選擇查詢詞彙表，只因為縮寫是由 LLM 擷取的，這個流程就算是代理式的嗎？
2. 什麼樣的證據可以支持把描述或圖片中的事件記錄為已完成？
3. 哪些不確定性能從模型選擇的檢查中獲得足夠的好處，足以抵銷其額外的成本？
