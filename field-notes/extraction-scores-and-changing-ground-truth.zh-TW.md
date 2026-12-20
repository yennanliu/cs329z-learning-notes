<!-- translated-from: field-notes/extraction-scores-and-changing-ground-truth.md @ b0c67c9a940a4a9f774a92e236ac89e4b77890ef -->
<a id="where-did-the-reference-answer-come-from"></a>

# 參考答案從哪裡來？

**貢獻者：** [@ericweichun](https://github.com/ericweichun)

**來源類型：** 審查文件擷取結果與釐清商業規則的個人經驗。

**證據基礎：** 我參與樣本與分數審查的經驗、私人會議紀錄，以及後續的修正。批次核對由一位同事執行。案例是跨多次討論、經過匿名化的描述，不是公開的樣本，也不是受控實驗。以 AI 輔助撰寫草稿。

**課程連結：** [第 12 講：資料選擇與品質](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/lectures/12-data-selection-and-quality.md)；[第 13 講：評估基礎與基準測試設計](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/lectures/13-evaluation-fundamentals-and-benchmark-design.md)。

<a id="case-and-context"></a>

## 案例與背景

我協助審查一個文件擷取專案的結果，對照的是顧客提供的參考表。我們希望在評估之後的模型變更時，能重複使用這些答案。審查過程中，我們發現有些值是從文件複製而來，有些值是由商業慣例提供，還有些資訊存放在顧客的後台系統中。

我審查了挑選出的樣本與結果、準備報告，並把有爭議的規則帶回去釐清。詳細的批次核對由一位同事負責。

<a id="approach-and-evidence"></a>

## 做法與證據

有些不一致是缺少標籤。一位同事檢查了原始文件，補上參考表遺漏的日期。

一個結束日期的分歧則需要不同的決定。來源文件並沒有明確給出結束日期，但它的參考答案卻包含了一個。一位同事暫時把這個欄位視為缺漏，並要求釐清。在後來的一次業務討論中，我們確認了這類文件在缺少結束日期時，會使用文件的列印日期。

會議紀錄也描述了一些機構地址，它們存在於後台紀錄中，卻不在對應的文件裡。這引出了一個關於評估時可用輸入的問題：擷取器應該只讀取文件，還是可以使用來自其他地方的資訊？

這些是從多次討論中濃縮出來的各自獨立的觀察。這些紀錄並不能確立單一樣本在每次修訂中的完整歷史。

我要求把已經確定的答案寫回可重複使用的表格中。一位同事解釋，有些有爭議的變更仍然缺少顧客的確認。我們討論過答案，但下一次審查仍然遇到了這些答案尚未解決的版本。整份報告被接受，並沒有解決每一個有爭議的標籤。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

預期值的來源，改變了需要修正的東西：

| 審查中發現的不一致 | 需要的決定 |
| --- | --- |
| 日期在文件中可見，卻不在參考表中 | 對照原始文件修正標籤 |
| 文件缺少結束日期，而業務流程提供了一個 | 說明任務是否包含那條填值規則，以及它涵蓋哪些文件類型 |
| 地址存在於後台紀錄中，卻不在文件裡 | 說明系統可以使用哪些來源，以及它是否能存取這些來源 |

對於只限於讀取文件的任務，缺少的結束日期可以正當地保持缺漏。如果任務包含一條約定好的填值規則，預期結果就會改變。為任一種任務評分，都需要先確定這個區別。

在未來的審查中，我會在每個有爭議的值旁邊記錄證據或商業規則，以及它的確認狀態。尚未解決的解讀會在該紀錄中保持可見。這是一種提議的審查格式；專案紀錄並沒有顯示一份已完成、經共同確認的黃金標準集（golden set）。

<a id="course-connections"></a>

## 課程連結

[第 12 講的 SWE-bench Verified 例子](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/lectures/12-data-selection-and-quality.md#swe-bench-verified-can-a-correct-solution-fail-an-unfair-test)描述了一個測試，它要求的確切訊息措辭是在一次代理人沒有收到的 PR 討論中決定的。它檢視的是可見的指示與驗收標準是否描述了同一個任務。我們的日期分歧，在擷取與商業預設值上提出了同樣的問題。

[第 13 講](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification)把所要求的交付成果、可用的環境與驗證規則分開。在這個案例中，這些選擇決定了一個值應該被讀取、推導，還是從其他來源取得。這是我把課程筆記應用到這次審查上的解讀。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

底層的紀錄是私人的。我沒有完整的歷史提示詞與工具輸入，無法確立每次模型執行收到了哪些規則或外部資訊。我也沒有一份在單一裁定後的參考版本下，重新為所有已儲存輸出評分的比較。

尚未完成的工作是找出哪些決定已經進入共享的答案表，哪些仍需要確認。在那之前，這些紀錄無法支持「修正參考答案改善了模型」這樣的主張。
