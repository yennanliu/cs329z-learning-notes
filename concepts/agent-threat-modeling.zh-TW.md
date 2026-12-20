<!-- translated-from: concepts/agent-threat-modeling.md @ 315edcdd1425b82020834136d10e637c6fe6552b -->
<a id="agent-threat-modeling"></a>

# 代理人威脅建模

**課程來源：** [第 17 講：為什麼代理人改變了風險樣貌](../lectures/17-safety-and-risks.md#part-1-why-agents-change-the-risk-picture-pdf-pages-3-14) | [PDF 第 10–14 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=10)

<a id="the-question"></a>

## 問題

誰能影響一個代理人（agent）、透過哪些管道，而它的存取權限可能造成什麼傷害？

<a id="describe-the-system-before-choosing-a-defense"></a>

## 先描述系統，再選擇防禦

**威脅模型（threat model）** 把系統、可能的失敗，以及提議的控制措施明確寫出來。第 17 講套用了四個問題：我們在建構什麼、可能出什麼錯、我們要怎麼處理，以及我們的分析是否足夠？

對代理人來說，要描述它的工具、憑證、外部輸入、記憶（memory）、執行環境，以及預期的任務。模型的最終答案只是其中一種結果；較早的呼叫可能已經揭露了資料或改變了狀態。

| 面向 | 要具體說明什麼 |
| --- | --- |
| **行為者** | 惡意的使用者、第三方內容作者、遭入侵的元件，或走上不希望路線的代理人本身。 |
| **管道** | 直接請求、檢索到的段落、工具結果、介面觀察、記憶或訓練資料。 |
| **結果** | 資訊揭露、未經授權的行動、被竄改的證據、有害的輸出，或資源耗盡。 |
| **邊界** | 輸入在哪裡變成指示、提議的呼叫在哪裡變成執行，或資訊在哪裡離開它被允許的情境。 |

這些面向描述的是不同的機制。意外不需要外部攻擊者；濫用可能源自使用者的請求；[提示詞注入（prompt injection）](prompt-injection-and-trust-boundaries.md)則利用在一個原本正當的任務中遇到的內容。

<a id="use-stride-as-a-checklist"></a>

## 把 STRIDE 當成檢查清單

課堂把 **STRIDE** 改編到代理人上：冒充權威（spoofing）、竄改資料（tampering）、因缺乏問責而可否認（repudiation）、資訊揭露（information disclosure）、阻斷服務（denial of service），以及權限提升（elevation of privilege）。一起事件可能同時符合好幾個類別。這份檢查清單有助於列舉風險；它不會給出風險分數，也不能確立已經列舉完整。

<a id="match-controls-and-evidence-to-the-threat"></a>

## 讓控制措施與證據對應到威脅

**實務延伸：** 對於一個執行查詢的代理人，比較通用的 SQL 介面與固定的參數化查詢工具。後者限制了查詢的選擇，但兩者都仍需要檢查資源範圍、憑證，以及結果可以被送到哪裡。記錄每一項限制由哪個元件強制執行，以及要如何用測試證明它。

一次注入測試無法確立系統能抵擋所有的濫用或意外失敗。報告結果時，請說明攻擊者的存取權限、可用的預算，以及檢查了哪些結果；請參考[適應性攻擊與安全性評估](adaptive-attacks-and-safety-evaluation.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個 issue 要求代理人把私有儲存庫的細節複製到公開的 README 中。誰控制了這個輸入？哪些憑證讓這種傷害成為可能？發布的權限應該在哪裡檢查？
