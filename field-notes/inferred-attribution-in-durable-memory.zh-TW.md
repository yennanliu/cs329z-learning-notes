<!-- translated-from: field-notes/inferred-attribution-in-durable-memory.md @ 83aea2523d78d8d40e9ccdf5eb834e02959b4d61 -->
<a id="approving-a-memory-correction-did-not-verify-the-claim"></a>

# 核准一項記憶更正，並沒有驗證那個主張

**貢獻者：** [@ericweichun](https://github.com/ericweichun)

**來源類型：** 維護一個由代理人輔助的知識系統的個人經驗。

**證據基礎：** 非公開的事件與更正紀錄、目前的撰寫規則，以及對結構檢查的檢視。我要求進行調查、授權批次變更，並更正個別的詮釋。歷史重播的結果是根據紀錄報告的，並沒有在這裡重新執行。歸屬表已經匿名化。撰寫時使用了 AI 輔助。

**課程連結：** [觀察與推論出的記憶](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/observations-and-inferred-memories.md)；[記憶更新與遺忘](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/memory-updates-and-forgetting.md)；[以回饋為依據的修正](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/feedback-grounded-revision.md)。

<a id="case-and-context"></a>

## 案例與背景

我核准了一批由代理人（agent）提出、針對我的知識系統的更正，之後卻必須親自推翻其中個別的更正。在其中一個案例中，代理人改變了某場會議中「我們」所指的組織。它仍然只挑了單一個組織。而我知道，說話者指的是一個聯合團隊。

這批更正本身已經是一次修復的嘗試。一位同事遇到共用助理的回答把行動歸給了錯誤的人或組織。我要求追溯這些錯誤，並檢查其他筆記。

<a id="approach-and-evidence"></a>

## 做法與證據

調查發現，摘要把含糊的代名詞換成了名字。專案頁面繼承了這些陳述，之後的回答便使用了這些被點名的行為者。因此，好幾個頁面可能重複同一個沒有根據的解讀。

修復期間重讀逐字稿，並沒有釐清每一項歸屬。聯合團隊的案例經過了下面的順序。組織名稱已被替換；背後的專案主張則省略不提。

| 階段 | 記錄的行為者 | 依據 |
| --- | --- | --- |
| 較早的專案摘要 | 組織 A | 對「我們」的一種解讀 |
| 代理人的批次更正 | 組織 B | 一個新的逐字稿詮釋，沒有經過我的個別確認 |
| 我後來的更正 | 聯合團隊 | 我對參與者與討論內容的第一手了解 |

代理人有時間戳記，也有一個說得過去的文法解讀。它的修訂仍然漏掉了一個可能的指涉對象。我允許套用這批更正，並沒有為那個句子提供任何額外的證據。

撰寫規則現在會區分「我尚未個別審查、由代理人推導出的更正」與「我直接確認過的更正」。它們也要求在筆記被濃縮進專案頁面時，推論歸屬的標記必須保留下來。這些是對紀錄撰寫方式的要求，不是對整個儲存區遵循程度的量測。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

代理人可以正確記錄「我授權了某項變更」，同時對被變更的主張是錯的。我希望紀錄同時保留這兩項事實。否則，之後的讀者可能會把操作紀錄上我的名字，當成一個我從未檢查過的詮釋的證據。

事件後續追蹤也暴露了提議中阻擋規則的一個缺口。偵測器的 `exact` 類別依賴既有的時間戳記。原本那些錯誤的陳述沒有時間戳記，因此落入 `fuzzy`；只阻擋 `exact` 會讓它們通過。

記錄下來的替代方案，檢查的是會議筆記中一個範圍更窄、可觀察的結構：選定的、新加入且被強調的關係主張，它們點名了某個已知的一方，卻既沒有逐字稿時間戳記，也沒有推論或更正標記。這讓「缺少證據」成為暫停受影響變更、送交審查的理由。

時間戳記或標記可能滿足這項檢查，而行為者仍然是錯的。這個關卡給了審查者一個著手調查的地方；釐清「我們」指誰，仍然需要上下文，包括像聯合團隊這樣的候選對象。我沒有重新執行事件紀錄中描述的歷史重播。

<a id="course-connections"></a>

## 課程連結

[觀察與推論出的記憶](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/observations-and-inferred-memories.md)說明摘要可能包含推論。在這裡，把代名詞換成名字，在記憶整合開始之前就引入了推論。

[記憶更新與遺忘](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/memory-updates-and-forgetting.md)問的是新資訊應該如何修訂既有的記憶。這個案例增加了一項實務上的限制：紀錄必須區分授權修訂的人與驗證其內容的人。

[以回饋為依據的修正](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/feedback-grounded-revision.md)問的是什麼證據支持一項更正。在這個案例中，對同一份逐字稿的另一種解讀，仍然漏掉了一個由我的第一手知識所補上的指涉對象。這些是我對課程筆記的應用。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

來源紀錄不公開，而表格省略了可識別的細節。人的回憶也可能不完整。目前沒有長期的歸屬正確率量測。

目前的關卡只檢查會議筆記中被加入文字的特定形式。它不會追蹤一個主張經過每個專案頁面與最終答案的路徑。這種傳播需要另外的檢查，尤其是當之後的摘要丟掉了原本的推論標記時。
