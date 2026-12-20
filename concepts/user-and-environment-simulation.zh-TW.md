<!-- translated-from: concepts/user-and-environment-simulation.md @ fd600bd6ed7c12393bc6527bfe29e81cbc0f4355 -->
<a id="user-and-environment-simulation"></a>

# 使用者與環境模擬

**課程來源：** [第 11 講：模擬的使用者與環境](../lectures/11-what-data-do-agents-need.md#part-7-simulated-users-and-environments-pdf-pages-52-57) | [PDF 第 53-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=53)

<a id="the-question"></a>

## 問題

模型模擬的是人，還是代理人行動的後果，兩者有什麼不同？

<a id="identify-the-simulated-role"></a>

## 辨認被模擬的角色

| 角色 | 模擬器提供什麼 | 光憑這一點無法確立什麼 |
| --- | --- | --- |
| **使用者** | 請求、對問題的回答、偏好與反應。 | 工具是否執行了，或是否正確地改變了狀態。 |
| **環境回應** | 一個行動之後預測的下一個狀態或觀察，以及獎勵。 | 這些後果在預期的真實系統中是否會發生。 |

這些選擇可以組合使用。一個模擬的顧客可以與代理人對話，而代理人的工具呼叫則在一個程式化的資料庫上執行。另一種設定則可以用 LM 來預測資料庫的回應。把兩者都稱為「模擬」，不應掩蓋它們在執行證據上的差異。

<a id="three-examples-different-uses"></a>

## 三個例子，不同的用途

**tau-bench** 使用一個 LM 顧客、領域政策，以及資料庫 API 工具。它的基準測試會把最終的資料庫狀態與目標做比對（[PDF 第 54 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=54)）。模擬使用者支援可重複的評估；它並不會自動讓產生的執行紀錄成為訓練資料。

**APIGen-MT** 先建立並檢查帶有參考行動與輸出的任務藍圖。接著，一個模擬使用者與代理人及可執行的 API 互動，產生多輪的軌跡，再與參考進行比較（[PDF 第 55-56 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=55)）。檢查藍圖與檢查某一次特定執行，是分開的步驟。

**DreamGym** 使用一個經驗模型來預測文字形式的狀態轉移與獎勵，供 RL 練習使用，以減少對昂貴的真實環境推演（rollout）的依賴（[PDF 第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=57)）。代理人選擇行動；經驗模型預測後果。它的圖示還包含儲存的經驗，以及由課程設計生成的任務變化。

<a id="safety-testing-can-simulate-consequences-without-executing-them"></a>

## 安全性測試可以模擬後果而不實際執行

**延伸課程來源：** [第 17 講：模擬工具使用](../lectures/17-safety-and-risks.md#discover-risks-before-deployment-emulate-tool-use) | [PDF 第 58-59 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=58)。

**ToolEmu** 在代理人選擇行動時，使用 LM 來模擬工具回應與環境狀態。接著由一個評估器檢視產生的軌跡是否有風險。模擬的刪除或付款後果，可以揭露候選的失敗情況，而無需確立真的有檔案被刪除或真的有錢被轉出。

接下來的隱私搜尋例子結合了組態、模擬互動與一個最佳化器，來探索攻擊與候選防禦。在這裡，模擬為搜尋提供評估回饋，而不是自動產生 RL 訓練資料。發現的失敗或防禦能否遷移，取決於模擬器對工具行為與狀態的呈現有多忠實；在把結果當作部署證據之前，要先在預期的環境中驗證。關於一個結果面對目前候選攻擊時的局限，請見[適應性攻擊與安全評估](adaptive-attacks-and-safety-evaluation.md)。

<a id="scalable-practice-can-teach-simulator-errors"></a>

## 可擴展的練習也可能教會模擬器的錯誤

課堂明確警告，代理人可能學到模擬器的錯誤。預測出的獎勵是訓練設定的一部分，並不是真實世界成功的獨立證明。

**實務延伸：** 在可行時，用獨立的證據測試學到的行為能否遷移到預期的環境。例如，一個過度配合的使用者模擬器可能省略困難的釐清問題，而一個環境模型可能對不受支援的操作預測成功。這些是示意性的風險，不是針對所引用系統的額外測量結果。

相關的區別請見[資料來源](synthetic-demonstrations-and-data-provenance.md)、[可驗證任務的建構](verifiable-tasks-and-environment-synthesis.md)與[獎勵駭客](reward-hacking-and-proxy-objectives.md)。

<a id="connection-to-practice"></a>

## 與實務的連結

有一篇實務筆記讓模型扮演本頁中的使用者角色來測試一個程式開發代理人外掛，並點出了本頁描述的風險：模擬使用者的行為可能與真實使用者不同。[hooks 與 skills 實務筆記](../field-notes/hooks-as-guardrails-skills-as-advice.md#evidence-boundary)執行了一個十一階段的情境，其中另一個程式開發代理人工作階段扮演該外掛的新手使用者；沒有任何真人參與，而外掛請使用者確認危險指令的對話框也從未展示給任何人看。作者提醒，扮演新手的代理人「可能會把請求說得比真正的新手更清楚」，這會讓「外掛的 skills 在適用時是否有被載入」這方面的結果看起來比實際更好。這是貢獻者的經驗，不是課程範例。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個顧客模型同意退款已經完成，但工具的資料庫沒有任何變化。這個模型模擬的是哪個角色？應該由什麼證據來判定退款任務是否成功？
