<!-- translated-from: concepts/synthetic-demonstrations-and-data-provenance.md @ cceb4a39873e97b7c6940e187b6b3db9857fa659 -->
<a id="synthetic-demonstrations-and-data-provenance"></a>

# 合成示範與資料來源

**課程來源：** [第 11 講：人類示範](../lectures/11-what-data-do-agents-need.md#part-3-human-demonstrations-pdf-pages-19-28)、[挖掘的資料](../lectures/11-what-data-do-agents-need.md#part-4-mined-from-the-web-and-world-pdf-pages-29-37)與[合成的軌跡](../lectures/11-what-data-do-agents-need.md#part-5-synthesized-trajectories-pdf-pages-38-45) | [PDF 第 22-45 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=22)

<a id="the-question"></a>

## 問題

一個示範的哪些部分是觀察到的、執行過的、推斷出來的，或事後生成的？這個來源為什麼重要？

<a id="track-the-origin-of-each-field"></a>

## 追蹤每個欄位的來源

**來源**（provenance）指的是資訊從哪裡來、如何產生。一個示範可能混合了多種來源：

| 來源 | 例子 | 它確立了什麼 |
| --- | --- | --- |
| 直接記錄 | 在人類示範期間擷取的畫面狀態與鍵盤事件。 | 被記錄的互動確實發生了。 |
| 執行過程中生成 | 代理人在瀏覽器中照著教學操作，記錄行動與實際的回應。 | 那些行動在該環境中執行過，並產生了那些回應。 |
| 從觀察推斷 | 一個逆向動態模型從畫面變化重建行動標籤。 | 模型對行動的估計，而不是直接擷取的輸入事件。 |
| 離線合成 | 一個 LM 寫下步驟或解釋，但沒有執行它們。 | 一個生成的候選示範，而不是實際成功的證明。 |

這些區別是從課堂的例子中歸納出來的，並不是讓某一種來源普遍最好的排名。即使是忠實記錄的互動，也可能沒有完成任務。

<a id="instruction-first-and-interaction-first"></a>

## 先有指令與先有互動

[軌跡合成概覽](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=39)對比了兩種順序：

- **先有指令：** Synatra 從一個任務或教學出發，離線寫下步驟。AgentTrek 也使用教學引導，但會執行一次新的瀏覽器操作；這是不同的執行選擇。
- **先有互動：** OS-Genesis 與 NNetNav 從探索開始，事後才生成描述已達成行為的指令。這是反向任務合成，或事後標註（hindsight labeling）。

推斷出的任務標籤可能錯誤描述一次真實的執行。同樣地，事後加上的解釋並不會記錄人類示範者的內在想法。[Mind2Web/OpenCUA 的比較](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=28)區分了原始行動與另外加入的合成推理。

<a id="inverse-dynamics-recovers-missing-actions"></a>

## 逆向動態還原缺少的行動

正向動態（forward dynamics）從一個狀態與行動預測下一個狀態。**逆向動態**（inverse dynamics）則從觀察到的狀態變化估計行動。VideoAgentTrek 利用這個想法，從螢幕錄影中還原點擊與按鍵（[PDF 第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=36)）。其結果是推斷出的標籤，可能有歧義；它與輸入紀錄器所提供的證據並不相同。

**實務延伸：** 打包資料時，要保留欄位來源、來源版本、執行狀態與驗證結果。一個篩選器接受了某個範例，確立的只是該篩選器檢查過的部分，而不是完全正確。關於示範如何成為訓練目標，請見[代理人軌跡](agent-trajectories-and-loss-masking.md)與[蒸餾](distillation-and-on-policy-learning.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

有一篇實務筆記把本頁「追蹤每個欄位來源」的觀點，應用在從商業文件擷取的紀錄上，而不是示範上。[OCR 到 ERP 實務筆記](../field-notes/ocr-to-erp-validation-gates.md#what-the-batch-files-show)描述一個信用狀流程，其中一個機器人把擷取出的資料列輸入 ERP：當程式碼無法對應某家銀行或某位客戶，或找不到交貨日期時，它會填入一個替代值、讓該列通過，並只在執行日誌中記錄這次替代。在貢獻者的批次中（大多是測試執行），「65 筆符合條件的資料列中，有 47 筆帶有程式填入的值」；在一個貢獻者表示是針對正式環境 ERP 執行的批次中，有一筆被機器人標記為完成的資料列帶有兩個佔位值，而它在工作簿中的那一列沒有任何標記指出其中任何一個。這是貢獻者的經驗，不是課程範例。

[參考答案實務筆記](../field-notes/extraction-scores-and-changing-ground-truth.md#lessons-and-trade-offs)追蹤了一份用來為文件擷取評分的參考表中，預期值的來源。文件中可見的日期、由商業規則提供的結束日期，以及存在於後台紀錄但不在文件中的地址，各自需要不同的修正方式；作者提議記錄「每個有爭議的值旁邊的證據或商業規則，以及它的確認狀態」。作者把這標示為一種提議的審查格式，而不是一份已完成、經共同確認的參考集。這同樣是貢獻者的經驗，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一段真實的螢幕錄影搭配了模型生成的行動標籤與推理。哪些部分是觀察到的？哪些是推斷或合成的？還需要什麼證據，才能確立任務成功完成？
