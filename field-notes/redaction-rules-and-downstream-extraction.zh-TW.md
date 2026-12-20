<!-- translated-from: field-notes/redaction-rules-and-downstream-extraction.md @ aa486f7d41591d91533e8339b13167a36a5016cd -->
<a id="investigating-a-required-address-masked-by-a-two-path-pipeline"></a>

# 調查一個被雙路徑流水線遮住的必要地址

**貢獻者：** [@ericweichun](https://github.com/ericweichun)

**來源類型：** 審查一條文件處理流水線的個人經驗；提議的診斷範例。

**證據基礎：** 非公開的樣本審查與工程討論。我發現了過度遮蔽、核對了需求，並要求重新測試。工程師調查了偵測路徑，並回報部分改善。失敗表是合成的示意，不是從系統還原出的追蹤紀錄。撰寫時使用了 AI 輔助。

**課程連結：** [評估工具使用](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/evaluating-tool-use.md)；[以回饋為依據的修正](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/feedback-grounded-revision.md)；[第 13 講：評估基礎](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/lectures/13-evaluation-fundamentals-and-benchmark-design.md)。

<a id="case-and-context"></a>

## 案例與背景

我發現，在經過我們遮蔽流水線處理的文件中，必要的機構地址有一部分被遮住了。這個工作流程的政策允許這些地址保留下來供擷取使用，而私人地址則必須被遮蔽。

擷取的 schema 仍然要求機構地址。我請團隊也檢查其他必要欄位，然後在交付前重新建置並重新測試。

<a id="approach-and-evidence"></a>

## 做法與證據

一位工程師解釋，系統透過兩條路徑偵測敏感內容：OCR 文字與文件影像。遮罩的位置也取決於 OCR 文字與邊界框。

在檢查提示詞（prompt）時，這位工程師懷疑文字路徑缺少了一條指示，也就是把允許保留的機構地址排除在遮蔽之外。在其中一個提示詞中看到排除指示，並不能解釋我們正在審查的那些遮罩。兩條路徑都需要檢查。缺少的指示仍然是一個可能的原因。

在之後的一次討論中，工程師回報，在我提供的小型樣本集上，修正後部分地址變得可見。其他結構相同的頁面仍有部分被遮蔽。我們也看到相鄰的機構資訊被遮住，而金額的遮蔽則是另一個尚未解決的問題。完整的流水線還沒有重新執行。

這次後續追蹤給了我們更具體的回歸案例：一個地址已經變得可讀的頁面、一個結構相似但地址仍不可讀的頁面，以及地址以外仍需要檢查的欄位。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

偵測器的選擇，與遮罩實際覆蓋的範圍，需要各自的證據。一份在允許保留的機構地址旁邊放了私人地址的合成文件，可以說明兩種不同的失敗：

| 示意的失敗 | 能夠區分它的證據 | 該去哪裡調查 |
| --- | --- | --- |
| 文字偵測器選了允許保留的機構地址來遮蔽 | 該地址出現在這條路徑選出的範圍中 | 它的分類指示與排除規則 |
| 用於遮蔽的選取只包含私人地址，但渲染出的遮罩也蓋住了允許保留的地址 | 兩條路徑的輸出，以及遮罩器實際使用的選取，都不包含允許保留的地址 | 文字到邊界框的比對，以及遮罩渲染 |

這些是合成的診斷範例。在選取正確、遮罩位置錯誤的情況下，光是修改提示詞，會讓遮罩位置仍然沒有被測試到。

下一次審查時，我會把每個偵測器選出的文字與渲染出的遮罩一起保留，然後檢查擷取 schema 所要求的欄位。版面相似的失敗頁面，應該和已改善的頁面一起放進那次審查。

修正也必須保持對私人內容的遮蔽。讓必要的地址變得可讀，只是其中一項驗收條件。我會在固定文件、擷取設定與參考答案的情況下，比較不同版本的遮蔽結果。任何未遮蔽的基準線（baseline），都需要一個被授權處理它的環境。

<a id="course-connections"></a>

## 課程連結

[評估工具使用](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/evaluating-tool-use.md)把呼叫、軌跡與結果的證據分開。我在這裡借用這個區分：偵測器的回應有助於解釋一個決定，而渲染出的文件則顯示實際被遮住了什麼。必要欄位的擷取需要它自己的結果檢查。

[以回饋為依據的修正](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/concepts/feedback-grounded-revision.md)要求能夠引導更正的證據。結構相似、卻仍然失敗的那一頁，是比一句「提示詞已經更新」的保證更有用的回饋。

[第 13 講](https://github.com/bohr109/cs329z-learning-notes/blob/7a535b2b27c785489ca1d3c45e6ff6f5baaece08/lectures/13-evaluation-fundamentals-and-benchmark-design.md)問的是，在一個陳述清楚的任務與協定下，什麼才算成功。在這裡，任務同時包括遮住私人內容，以及保留下游所需、允許保留的內容。這些是我對課程筆記的應用。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

非公開紀錄支持觀察到的過度遮蔽，以及樣本層級的部分改善。它們並不能確立單一的根本原因，也沒有量測到擷取正確率的恢復。

提議中的比較在這些紀錄中尚未完成。它仍需要確定這項政策是否在兩條偵測路徑中都有被套用，以及遮罩渲染是否保留了必要的欄位。
