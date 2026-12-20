<!-- translated-from: field-notes/auditor-event-extraction.md @ 2908ae771e3e7a27224ec48259e0ee8868255c5d -->
<a id="auditor-reconstructing-file-activity-records-from-inconsistent-events"></a>

# Auditor：從不一致的事件重建檔案活動紀錄

**貢獻者：** [@chrwu](https://github.com/chrwu)

**來源類型：** 個人經驗與規劃中的改進

**證據基礎：** 貢獻者對建構 Auditor 以及非正式審查擷取結果的描述。文中的 URL 是示意格式；自動化的正確性評估仍在規劃中。

**課程連結：** [結構化輸出與驗證](../concepts/structured-output-and-validation.md)；[工作流程與代理人](../concepts/workflows-vs-agents.md)；[第 1 講：工具使用](../lectures/01-introduction-to-agentic-systems.md#tool-use)；[第 1 講：複合系統與控制](../lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-system"></a>

### 系統

我建構了 Auditor，一個以 LLM 為基礎的代理人，它把上游事件轉換成一份乾淨的使用者檔案操作紀錄：誰、對哪個檔案、在哪裡做了什麼。每個事件理應帶有時間戳記、位置、檔名與檔案 ID。實際上，上游的產生者在如何組織這些資料上差異很大，而且沒有一種通用的程式化方法能處理我們看過的所有格式。

<a id="approach-and-evidence"></a>

## 做法與證據

預期的欄位常常不在結構描述（schema）預期的位置。位置、檔案 ID 與檔名可能不在各自命名的欄位裡，而是串接在另一個欄位中，例如一個 URL：`.../host-xxx/fileid-123/filename.pdf`。為某一種上游格式撰寫的固定解析器，遇到下一種格式就會壞掉；這裡的失效模式（failure mode）不是格式錯誤的資料，而是依照另一種慣例、格式完全正確，卻與程式碼預期不同的資料。由於 LLM 相對擅長解讀自由形式的文字，我讓 Auditor 檢視一個事件的所有欄位，辨認資訊實際所在的位置，並把它組合成一份一致的活動紀錄。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-i-learned"></a>

### 我學到了什麼

最接近課程內容的設計問題是**由誰決定去哪裡找**。純程式碼的工作流程需要事先為每一種上游格式準備規則或樣式，而新的或改變過的格式會無聲地失敗，或需要新增規則。Auditor 則是接收整個事件，並針對每個欄位決定要從其命名的位置讀取值，還是辨認出它嵌在另一個欄位的值裡，就像人會在 URL 路徑中認出 `fileid-123` 一樣。這是一個把責任交給模型的理由，而這個理由的具體依據是：下一個有用的行動（要去哪個欄位找）取決於對每個案例都不同的證據的解讀，而不是因為擷取的每個部分都需要移交給模型。

我還沒解決的是驗證結果。[結構化輸出與驗證](../concepts/structured-output-and-validation.md)的框架在這裡很有用：Auditor 主要處理的是**形狀**，也就是輸出是否符合預期的結構描述，部分處理了**意義**，也就是 `fileid-123` 是否真的是檔案 ID，而不是比方說一個剛好長得很像的主機識別碼。我還沒有一種程式化的方法，可以在不信任模型自身擷取結果的前提下檢查意義。欄位有被填入，並不能證明所記錄的活動是正確的。

<a id="course-connections"></a>

## 課程連結

這個案例把[工作流程與代理人](../concepts/workflows-vs-agents.md)連結到在事件中去哪裡找的選擇。[結構化輸出與驗證](../concepts/structured-output-and-validation.md)區分了紀錄具有預期的形狀，以及其欄位指出了正確的活動；後者在這裡仍是評估上的缺口。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="current-review-and-next-step"></a>

### 目前的審查與下一步

目前的評估是非正式的。沒有自動化的方法可以檢查擷取出的紀錄是否正確，所以看起來不確定或不一致的擷取結果仍需要人來檢視。這是我接下來最想補上的缺口：針對我們看過的各種上游格式，建立帶有已知正確紀錄的評估案例，這樣對 Auditor 提示詞或邏輯的修改，就能對照一組固定的預期輸出來檢查，而不是依賴抽查。這個評估迴圈還在規劃中，尚未實作。

<a id="open-question"></a>

### 開放問題

哪些上游格式常見到足以採用固定的程式化規則，而不是每次都依賴 Auditor 的判斷？把它們移出模型的範圍，真的會減少審查的工作量，還是只是改變錯誤被抓到的位置？
