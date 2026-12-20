<!-- translated-from: concepts/observations-and-inferred-memories.md @ 3051de885905c495097b594f806c29edd742d7ec -->
<a id="observations-and-inferred-memories"></a>

# 觀察與推論出的記憶

**課程來源：** [第 7 講：反思式記憶整合](../lectures/07-agent-memory-architectures.md#pattern-3-reflective-memory-consolidation-pdf-pages-50-56) | [PDF 第 50–56 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=50)

<a id="the-question"></a>

## 問題

我們要如何區分代理人（agent）觀察到的東西與它推論出的東西，並避免一個推論變成不容質疑的事實？

<a id="experience-and-interpretation-have-different-roles"></a>

## 經驗與詮釋扮演不同的角色

Reflexion 把一次經過評估的嘗試，轉成給之後嘗試的一則教訓。Generative Agents 則把較高層次的反思（reflection）與計畫，加進一條同時包含觀察（observation）的串流中（[PDF 第 51–55 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=51)）。反思可以讓經驗更容易被重複使用，但它也加入了詮釋。

| 記憶的種類 | 它代表什麼 |
| --- | --- |
| **觀察或事件片段（episode）** | 對發生了什麼或被回報了什麼的紀錄 |
| **摘要** | 對資料的濃縮描述 |
| **反思或推論** | 從資料中推導出的教訓、關係或更廣泛的結論 |

這些類別可能重疊：摘要可能包含推論，而觀察也可能有誤或不完整。區分它們，有助於辨識一個主張所依據的證據。課堂在回顧架構時明確提醒，反思式的抽象化可能引入沒有根據的結論（[PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=66)）。

<a id="confidence-weighted-propositions-in-a-user-model"></a>

## 使用者模型中帶信心權重的命題

第 19 講的**通用使用者模型（General User Model，GUM）** 把推論出的知識或偏好，表示為帶有信心估計的命題。一則要求投影片的訊息是一個觀察。「說話者拖延了準備投影片」這個主張，則加入了一個關於投影片為何尚未完成的推論。GUM 會在新證據出現時取回相關的命題，並可以合併或修訂它們，包括它們的信心。之後一則說明截止日期已經延後的訊息，可能會改變這個詮釋。[第 19 講：GUM 如何更新它的模型](../lectures/19-proactive-agents.md#how-gum-updates-its-model) · [PDF 第 24–25 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=24)

信心描述的是這個推論正確的可能性。根據它提出的建議是否有幫助，則需要另外判斷時機與使用者的需求。[混合主導互動與打斷時機](mixed-initiative-interaction-and-interruption-timing.md)

<a id="practical-extension-preserve-the-basis-for-a-conclusion"></a>

## 實務延伸：保留結論的依據

三次早班機的訂位是事件片段。「使用者偏好早班機」是一個推導出的主張。價格或會議行程也可能是這些選擇的原因。「使用者總是偏好早班機」則加入了一個更強的主張，而那些事件片段並不足以確立它。

為了讓這類推論可以被審查，要保留支持它的事件片段、它的適用範圍，以及使用者是否確認過。當之後的證據與它矛盾時，就要修訂它。這些是從課堂所述取捨推導出的設計建議，不是課堂介紹的所有架構都實作了的來源追溯系統。**來源追溯（provenance）** 指的是資訊從哪裡來、如何被推導出來。

保留來源追溯並不保證正確，但它讓檢查結論成為可能。[記憶更新與遺忘](memory-updates-and-forgetting.md)討論修訂；[以回饋為依據的修正](feedback-grounded-revision.md)討論一則有用的教訓需要什麼證據。對經驗進行反思不一定要改變模型權重：產生出的文字可以透過上下文（context）提供。

<a id="connection-to-practice"></a>

## 與實務的連結

有三篇實務筆記描述了刻意保留結論依據的系統：

- [驗證關卡實務筆記](../field-notes/agent-pipeline-verification-gates.md#layer-2-meaning--is-the-conclusion-grounded-and-was-the-verification-actually-run)描述了一條程式開發流水線，它的實體分析 skill 要求決策日誌「把 API 規格明確寫出的內容，與為了讓 schema 可用而推論出的內容分開」（"separate what the API specification states from what was inferred to make a schema work,"），並為每一個被否決的候選實體記錄理由。作者把這條規則對應到本頁：「保留結論的依據」（"keep the basis for a conclusion"）。
- [個人代理人作業系統實務筆記](../field-notes/personal-agent-os-memory.md#reading-this-against-lecture-7)描述了一條記憶整合流水線，它的日誌範本把「我學到了什麼」與「洞見與想法」分開，而洞見卡片帶有一個 `source:` 路徑。作者把這個路徑視為本頁所建議的來源追溯。
- [從觀察到規則的實務筆記](../field-notes/observation-to-rule-promotion.md#from-observation-to-rule)描述了一個每週執行的工作：當帶有日期的觀察達到某個門檻（其中包括「被驗證超過一次」（"verified more than once"））時，就把它提升為壽命較長的規則，而被提升的條目會保留它的證據。作者把提升解讀為保留了本頁所建議的來源追溯，但該工作的清理步驟接著會把已提升的觀察從觀察檔中刪除，這「把那份來源追溯從工作檔中移除了」（"removes that provenance from the working file"）。原始觀察仍保存在封存中，而這個工作沒有任何步驟會重新檢查它們，或讓失去支持的規則退役。

[推論歸屬實務筆記](../field-notes/inferred-attribution-in-durable-memory.md#approach-and-evidence)追溯了失去這份依據時發生了什麼：摘要「把含糊的代名詞換成了名字」（"replaced ambiguous pronouns with names"），專案頁面繼承了這些陳述，之後的回答便使用了這些被點名的行為者。作者的撰寫規則現在要求，在筆記被濃縮進專案頁面時，推論歸屬的標記必須保留下來；作者把這描述為對紀錄撰寫方式的要求，而不是對遵循程度的量測。

這些是貢獻者的系統，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個助理觀察到重複的早班機訂位，並推論出一個永久的偏好。哪些證據支持這個主張？還有什麼替代解釋？如果使用者之後選了晚班機，應該改變什麼？
