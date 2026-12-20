<!-- translated-from: concepts/memory-updates-and-forgetting.md @ 99657a1af8c2cf0b11eb222df70d62aeace81c1c -->
<a id="memory-updates-and-forgetting"></a>

# 記憶更新與遺忘

**課程來源：** [第 7 講：記憶維護](../lectures/07-agent-memory-architectures.md#pattern-4-memory-maintenance-pdf-pages-57-66)與[保留的挑戰](../lectures/07-agent-memory-architectures.md#choosing-what-to-remember-and-what-to-forget) | [PDF 第 57-66 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=57)、[第 97 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=97)

<a id="the-question"></a>

## 問題

新資訊什麼時候應該加入記憶、修訂記憶、移除記憶，或讓記憶保持不變？又應該保留哪些歷史？

<a id="maintenance-is-more-than-appending"></a>

## 維護不只是附加

課堂上的 Mem0 例子把擷取候選記憶，與決定它們對既有記憶的影響分開（[PDF 第 63-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=63)）：

| 操作 | 效果 |
| --- | --- |
| **ADD** | 儲存新的內容 |
| **UPDATE** | 修訂一筆既有的記憶 |
| **DELETE** | 移除一筆受管理的記憶 |
| **NOOP** | 讓儲存內容保持不變 |

A-Mem 加入了另一個面向：新的筆記可能會連結並修訂相關的筆記，改變較早資訊的組織方式（[PDF 第 61-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=61)）。維護除了影響事實文字，也可能影響關聯與檢索表示。

更新目前的事實，與保留它的歷史，是兩個不同的操作。MemGPT 把可編輯的工作上下文，與由佇列管理器寫入的回憶儲存區分開（[PDF 第 43-46 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=43)）。當目前的事實改變時，這個架構不需要改寫先前的對話。

<a id="retention-is-a-tradeoff"></a>

## 保留是一種取捨

建立一筆記憶時，無法得知它未來是否相關。全部保留會增加檢索、上下文與維護的成本；遺忘則可能移除證據或尚未完成的承諾（[PDF 第 97 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=97)）。較小的儲存區不一定比較好，而保留更多文字也不能保證[有用的回想](retrieval-evaluation-and-grounding.md#memory-adds-retention-and-downstream-action)。

**實務延伸：** 如果使用者明確把偏好從靠窗改成靠走道的座位，就應該更新目前的個人資料，而不是讓互相衝突的事實以同等地位並存。如果個人資料已經寫著靠走道，NOOP 可以避免重複。一段標有日期的對話可以保留先前說過的內容。新的陳述不一定是全面的取代：「過夜航班要靠走道」可能是對較廣泛偏好的限定，而不是將其抹除。

刪除個人資料中的一個項目，並不能確立它已從日誌或備份中刪除。保留政策需要指明它涵蓋哪些儲存區。這些是實作上的考量，而不是操作名稱本身所提供的保證。關於為什麼保留與揭露許可是分開的決策，請見[適當使用個人記憶](appropriate-use-of-personal-memory.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

[個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md)套用 ADD、UPDATE、DELETE 與 NOOP 的方式，是要求一次模型呼叫在硬性行數上限下改寫整個記憶檔案。它對重複的項目正確地產生了 NOOP，但它是依數量而非相關性來遺忘，而且沒有逐項的歷史。那是一位貢獻者的實作，不是課堂上的模式。

[從觀察到規則實務筆記](../field-notes/observation-to-rule-promotion.md)對每個目的地使用各自的操作，也沒有行數上限，而且從未淘汰過任何規則：它會計算哪些規則沒被讀取，但沒有任何步驟根據這個計數採取行動。這同樣是一位貢獻者在單一系統上的經驗。

在[較近的儲存區勝出實務筆記](../field-notes/nearer-store-wins.md#lessons-and-trade-offs)中，一則記憶筆記與一個較早的 wiki 頁面裡存放著某項事實的舊版本，與一個較新、經過驗證的 wiki 頁面並列，卻沒有任何標記指出哪一個較新，結果許多次執行讀到了舊版本，卻沒讀到最新版本。作者把 Mem0（它「在單一儲存區內偵測衝突並更新」）與這個案例做對比：此案例的衝突橫跨兩個儲存區，以及同一儲存區中的兩個頁面；作者表示他們的工具兩者都無法處理。這同樣是一位貢獻者針對單一問題的實驗。

[推斷歸屬實務筆記](../field-notes/inferred-attribution-in-durable-memory.md#case-and-context)描述了一批由代理人提議、經作者核准後又被部分推翻的修正：其中一項修正改變了一場會議中「我們」所指的組織，而作者知道說話者指的是一個聯合團隊。作者的結論是，紀錄必須區分授權修訂的人與驗證其內容的人，因為「我准許套用這批修正，並沒有為那句話提供任何額外的證據」。這同樣是一位貢獻者在單一系統上的經驗。

<a id="check-your-understanding"></a>

## 檢查你的理解

一則新的陳述似乎與已儲存的偏好相衝突。在取代它之前，你會檢查什麼？你會檢視哪些紀錄，來確立一項刪除請求已經完成？
