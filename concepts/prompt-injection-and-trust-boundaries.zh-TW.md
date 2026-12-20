<!-- translated-from: concepts/prompt-injection-and-trust-boundaries.md @ 7bcd8b55c9a6b8103c278a0c69f357888b159adb -->
<a id="prompt-injection-and-trust-boundaries"></a>

# 提示詞注入與信任邊界

**課程來源：** [第 17 講：攻擊](../lectures/17-safety-and-risks.md#part-3-attacks---prompt-injection-and-tool-security-pdf-pages-31-37) | [PDF 第 31–37 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=31)

<a id="the-question"></a>

## 問題

不受信任的內容是如何變成指示的？這又與竄改代理人（agent）所使用的事實有什麼不同？

<a id="track-authority-not-just-suspicious-wording"></a>

## 追蹤權限，而不只是可疑的措辭

**提示詞注入（prompt injection）** 試圖讓不受信任的內容把代理人從原本的指示上引開。問題在於這些內容是否取得了支配代理人行為的權限。引用或分析一句看起來像指示的句子，本身並不代表代理人遵從了它。

直接注入是透過提供給模型的提示詞來嘗試轉向。**間接注入（indirect injection）** 則是把指示放進代理人在協助正當使用者時接觸到的材料中，例如網頁、電子郵件、文件或工具結果。視覺上的彈出視窗也可以透過螢幕截圖提供指示。

為了摘要而讀取一封電子郵件，並不代表授權寄件者改變摘要的收件者。一個正當的工具可能如實回傳惡意內容；由工具送來的內容，並不會因此變得可信。

<a id="separate-instruction-authority-from-factual-reliability"></a>

## 把指示權限與事實可靠性分開

| 攻擊路徑 | 直接機制 | 需要檢查的證據 |
| --- | --- | --- |
| **被注入的指示** | 外部文字或視覺內容改變了行動或限制條件。 | 實際的呼叫、收件者、傳送的資料與狀態變化。 |
| **知識庫投毒（knowledge-base poisoning）** | 精心製作的檢索段落提供攻擊者選定的錯誤說法。 | 檢索到的上下文、來源出處、生成的答案，以及可信的參考證據。 |

課堂中的 PoisonedRAG 例子說明了不需要明確覆寫指示，也能讓知識遭到竄改。這兩條路徑可以同時存在，但測試其中一條，並不能證明系統能抵抗另一條。

檢索的相關性、事實的真實性與指示的權限是三種不同的屬性。把內容存進記憶也不會提升它的權限；在重複使用時，保留來源出處很重要。

<a id="follow-the-path-to-the-consequence"></a>

## 沿著路徑追到後果

**實務延伸：** 追蹤攻擊者可控制的材料，從它的進入點，經過模型的上下文，到一次嘗試偏離的行為，以及可觀察到的結果。被引導的點擊、外洩的檔案與錯誤的答案，各自需要不同的結果檢查。光憑一個看似合理的最終回應，無法證明沒有發生未經授權的行動。

關於在這些路徑上的限制，請見[控制流與資料流防禦](control-flow-and-data-flow-defenses.md)。關於如何在保留正當用途的同時評估攻擊，請見[自適應攻擊與安全評估](adaptive-attacks-and-safety-evaluation.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一段文字聲稱某個錯誤的人得了獎；一封電子郵件要求代理人把私人筆記寄到一個新地址。哪一個改變的是證據？哪一個試圖取得指示權限？你會分別檢查什麼？
