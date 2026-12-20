<!-- translated-from: concepts/workspace-isolation-and-integration.md @ 8f201c04cb58a3940603f71b8452188124607bfa -->
<a id="workspace-isolation-and-integration"></a>

# 工作區隔離與整合

**課程來源：** [第 8 講：worktree 隔離](../lectures/08-multi-agent-systems.md#worktree-isolation-separate-editing-then-integrate)、[CooperBench](../lectures/08-multi-agent-systems.md#cooperbench-individual-success-does-not-establish-team-success) 與[工程蜂群](../lectures/08-multi-agent-systems.md#separate-workspaces-shared-integration-point) | [PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=63)、[第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=74)與[第 88 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=88)

<a id="the-question"></a>

## 問題

如果代理人各自編輯專案的不同副本，我們避免了哪些衝突？又還剩下哪些？

<a id="separate-editing-from-integration"></a>

## 把編輯與整合分開

第 8 講提議使用分開的 checkout 與分支，以減少代理人工作時的互相干擾，之後再進行合併、解決衝突，並測試合併後的結果。它的編譯器案例研究在容器中使用分開的本地 clone；這與隔離原則相同，但不需要特定的 `git worktree` 指令。

| 邊界 | 它有助於什麼 | 還剩下什麼 |
| --- | --- | --- |
| **分開的工作檔案** | 一個工作者的本地編輯不會立即覆蓋另一個工作者的工作檔案。 | 變更可能分歧，或做出互不相容的假設。 |
| **透過 Git 整合** | 合併各方貢獻，並揭露文字層面的衝突。 | 乾淨的合併仍可能引入行為上的衝突。 |
| **在合併後的程式碼上測試** | 檢查在受測條件下各功能是否能一起運作。 | 測試涵蓋範圍與驗證器品質限制了證據的強度。 |

CooperBench 讓這個區別變得具體：代理人各自獨立處理相容的功能需求，接著它們的修補被合併，並在合併後的程式碼上執行兩個功能的測試。局部完成不足以確立團隊成功。

<a id="ownership-still-matters"></a>

## 所有權仍然重要

角色分工指派任務，資源分工劃分可編輯的區域，協商則解決相互競爭的計畫（[PDF 第 65-67 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=65)）。這些模式與隔離的工作區相輔相成。兩個代理人可以編輯不同的檔案，卻對連接它們的 API 意見不一。

**實務延伸：** 假設 A 改變了一個函式的回傳型別，而 B 在另一個分支上更新了一個呼叫端。即使 B 使用的是舊型別，Git 仍可能乾淨地合併兩個檔案。先定義介面約定，再測試合併後的行為。關於讓這份約定保持可見，請見[共享狀態與任務所有權](shared-state-and-task-ownership.md)。

<a id="workspace-separation-is-not-complete-security-isolation"></a>

## 工作區分離不等於完整的安全隔離

**實務延伸：** 光是分開的目錄或 checkout，並不能隔離憑證、資料庫、部署目標或網路服務。容器會引入額外的邊界，而其實際設定很重要。要明確找出共享的資源與存取控制；不要從「工作區」（workspace）這個詞推論出安全保證。這與[代理人執行框架設計](agent-harness-design.md)相關。

<a id="connection-to-practice"></a>

## 與實務的連結

[植入缺陷實務筆記](../field-notes/code-review-rules-planted-defects.md#problems-found-while-running-the-test)描述在一個小型 Python repository 上測試程式碼審查規則，以審查與修正的回合進行：審查代理人檢查一項變更，變更被修正，修正內容再於第 2 回合接受審查。測試期間，一個審查者的工作副本「差點在它底下被改掉」：作者「差點在第 1 回合審查者仍在讀取的目錄中提交第 2 回合的修正」。審查者引用的程式碼與測試輸出顯示，它是在提交之前讀取那些檔案的，因此結果被保留下來。之後的第 2 回合測試改為使用 repository 的另一份副本。作者把這次險些出事與本頁「把編輯與整合分開」連結起來，稱之為「審查者與作者共用一個目錄時的同一個問題：審查者的證據取決於它讀取時檔案沒有變動」。這是一位貢獻者的系統，不是課程範例。

[測試資料庫隔離實務筆記](../field-notes/worktree-test-database-isolation.md)描述了另一種邊界：代理人已經有各自的 worktree，但複製過來的環境檔案讓它們指向同一組本地資料庫。一個工作階段的重建使另一個任務的測試基準線失效。貢獻者為每個任務配置一對資料庫，由該任務的各個 repository worktree 共用，並把清理工作綁定到一份清單（manifest）。所記錄的建置與測試執行，確立的結果比受控的並行隔離實驗要窄。這是第一手經驗，與課程的主張分開。

<a id="check-your-understanding"></a>

## 檢查你的理解

兩個代理人在各自的 clone 中修改不同的檔案。合併成功了，但一個整合測試失敗，因為它們假設了不同的 API 行為。哪個邊界發揮了作用？缺少的是哪一份約定？
