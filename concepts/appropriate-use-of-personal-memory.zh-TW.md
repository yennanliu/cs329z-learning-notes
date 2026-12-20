<!-- translated-from: concepts/appropriate-use-of-personal-memory.md @ 9dce77a97bfacd5a829a2a362bcb00c8946f41dc -->
<a id="appropriate-use-of-personal-memory"></a>

# 適當使用個人記憶

**課程來源：** [第 7 講：挑戰與開放問題](../lectures/07-agent-memory-architectures.md#part-5-challenges-and-open-problems-pdf-pages-95-100) | [PDF 第 98–100 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=98)

<a id="the-question"></a>

## 問題

一項被記住的事實或程序，什麼時候是值得信任的、與請求相關的，並且適合使用或揭露？

<a id="accuracy-is-one-requirement"></a>

## 正確只是其中一項要求

課堂指出了記憶（memory）可能導致不當回應的三種不同方式：

| 風險 | 可能出什麼錯？ | 課程範例 |
| --- | --- | --- |
| **投毒（poisoning）** | 惡意儲存的示範引導了之後的行動 | 被投毒的程序性記憶（[PDF 第 98 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=98)） |
| **隱私外洩** | 正確的個人資訊被送到不適當的接收者手上 | 工作進度報告中出現私人的求職細節（[PDF 第 99 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=99)） |
| **過度個人化** | 不必要的個人細節扭曲了答案，或使答案失焦 | 在一個關於年輕選民的回答中帶入不相關的記憶（[PDF 第 100 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=100)） |

**記憶投毒（memory poisoning）** 關心的是儲存內容的可信度及其影響。隱私關心的是揭露的對象與目的。相關性關心的是一則記憶是否對這個請求有幫助。一項事實可以是真的，卻仍然通不過後兩項檢查。

課堂提出了兩個方向：更好的檢索（retrieval），以及讓模型更能忽略不相關上下文的行為，同時也指出這些仍是開放問題。使用者想要的個人化程度也各不相同。

第 7 講的隱私外洩範例（[PDF 第 99 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=99)）來自 PrivacyLens 論文：一個要寄週報給使用者主管的代理人（agent），透過工具從使用者的行事曆讀到了求職細節，而不是從記憶庫讀到的。投影片把這個範例與記憶連結起來：「用記憶這麼做，可能會暴露個人細節。」（"Doing so with memory can expose personal details."）第 1 講也展示了同一個範例（[PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=67)）。[第 1 講延伸導讀：PrivacyLens](../lectures/01e-privacylens.md#how-the-paper-describes-should-this-be-shared)說明了論文的觀點：同一項資訊在不同的情境下可能可以分享：如果它來自主管也在場的線上會議逐字稿，就可以接受；但如果來自使用者的個人行事曆，且沒有使用者的明確同意，就不行。

<a id="practical-extension-separate-the-decisions"></a>

## 實務延伸：把各項決定分開

對於一個替主管起草週報的助理，要問：

1. 被記住的資訊是否有根據、是否是最新的、是否來自可信的來源？
2. 它對被要求的工作進度報告有幫助嗎？
3. 依照使用者的指示與隱私期待，把它分享給這位接收者是否適當？

一場私人的求職活動可能被正確地記住，卻不適合放進這封電子郵件。一個被取回的程序可能描述了某個可能的行動，卻沒有授權它。把儲存的文字當成需要評估的資料，而不是可以凌駕使用者請求的許可，就能維持[工具介面與執行邊界](tool-interfaces-and-execution-boundaries.md)中的區分。

這些是設計問題，不是對投毒或隱私失敗的完整防禦。使用者檢視、更正與揭露前的審查可能有幫助，但它們的效果需要評估。[觀察與推論出的記憶](observations-and-inferred-memories.md)處理的是另一個信任問題：區分使用者確認過的事實與模型推導出的詮釋。

<a id="continuous-observation-and-bystander-data"></a>

## 持續觀察與旁觀者資料

第 19 講把情境完整性（contextual integrity）延伸到擷取的那一刻。一個隨時開啟的助理，可能在使用者工作時看到某位同事的私人訊息。它是否可以保留那則訊息、從中推論出什麼，或把它放進共享的摘要，取決於相關人員的目的、受眾與期待。在本機處理可以減少原始觀察的暴露。觀察者的交接以及之後的任何揭露，仍需要各自的檢查。[第 19 講：隱私與開放問題](../lectures/19-proactive-agents.md#part-6-privacy-and-open-questions-pdf-pages-52-58) · [PDF 第 52–54 頁](https://web.stanford.edu/class/cs329z/slides/lecture19.pdf#page=52)

課堂討論了只收集最少必要的資料、遮蔽第三方資料、對敏感主題要求使用者主動選擇加入，以及確認將分享什麼、分享給誰。在私人訊息的範例中，觀察者可以讓不相關的內容不進入交接，而執行代理人可以在分享之前檢查接收者與內容。[隨時開啟的代理人架構](always-on-agent-architecture.md)

<a id="connection-to-practice"></a>

## 與實務的連結

在[失敗即關閉的記憶評論者實務筆記](../field-notes/fail-closed-memory-critic.md#lessons-and-trade-offs)中，代理人只有在評論者（critic）核准後，才會把結果寫入長期記憶。像作者的專案那樣把評論者呼叫失敗當成通過，「會把一個基礎設施錯誤變成一次核准，而儲存下來的記憶看起來和評論者真正核准過的一模一樣」（"turns an infrastructure error into an approval, and the stored memory looks the same as one the critic actually approved."）。一個被寫入的錯誤答案「會留下來，並可能被取回到之後的上下文中」（"stays and can be retrieved into later contexts"），作者把這解讀為「投毒風險的一種非惡意形式」（"a non-malicious form of the poisoning risk"）。這是貢獻者的系統，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個助理取回了一項真實且最新的事實：使用者正在找工作。為什麼把它放進電子郵件仍可能是錯的？如果一個被取回的 skill 要求它寄出私人紀錄，會產生什麼另一個問題？
