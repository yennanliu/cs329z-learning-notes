<!-- translated-from: field-notes/worktree-test-database-isolation.md @ 902c6165b1fb5d62a0203d8f70bf2f4ebfaed134 -->
<a id="worktrees-isolated-the-code-but-not-the-test-database"></a>

# Worktree 隔離了程式碼，卻沒有隔離測試資料庫

**貢獻者：** [@minanyang](https://github.com/minanyang)

**來源類型：** 個人經驗。

**證據基礎：** 一起發生於 2026-09-10 的跨工作區資料庫干擾事件，以及日期為 2026-09-11 的實作與驗證紀錄。專案、任務與資料庫名稱都已匿名化；原始紀錄不公開。圖示是說明用的示意圖。沒有執行變更前後在可靠度或效能上的對照比較。

**課程連結：** [第 8 講：Worktree 隔離](../lectures/08-multi-agent-systems.md#worktree-isolation-separate-editing-then-integrate)，[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=63)；[工作區隔離與整合](../concepts/workspace-isolation-and-integration.md)。

<a id="case-and-context"></a>

## 案例與背景

我使用程式開發代理人（agent）開發一個分散在多個儲存庫中的應用程式。每個任務都有自己的 Git worktree。代理人在那裡修改程式碼並執行測試，然後由另一個代理人審查這些工作。

工作檔案是分開的，但整合測試依賴一個在 Docker 中執行的本機 SQL Server 執行個體。建立 worktree 時，設定工具會從主要 checkout 複製環境檔。每個 worktree 都有自己的副本，但這些副本中的資料庫名稱完全相同。

因此，不同任務有不同的程式碼目錄，它們的測試卻仍然讀寫同一組資料庫。

在 2026-09-10，任務 A 的工作階段重建了共用資料庫，重新套用了 schema 與種子資料。任務 B 當時正在完成驗證，它記錄的測試基準線（baseline）卻不再成立：失敗數從 3 變成 18，而整合測試帳號也不見了。

任務 B 的工作檔案並沒有被覆寫，但另一個工作階段改變了它用來驗證的環境。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="check-where-the-tests-actually-connect"></a>

### 檢查測試實際連到哪裡

調查發現，worktree 設定只複製了設定檔，卻沒有為任務分配資料庫：

```text
Worktree A ──┐
             ├── Shared local databases
Worktree B ──┘
```

這個機制與事件相符：任務 A 重建資料庫後，任務 B 依賴的 fixture 與帳號都變了。上面的失敗數是事件紀錄中的觀察，不是在其他條件保持不變下所做實驗的結果。

<a id="allocate-databases-by-task"></a>

### 依任務分配資料庫

變更之後，SQL Server 執行個體仍然是共用的，但每個任務都分到自己的一對資料庫：

```text
Task A's repository worktrees -- Task A's database pair
Task B's repository worktrees -- Task B's database pair
```

分配單位是任務，而不是個別儲存庫的 worktree。一個任務可能同時修改 API 與 schema 兩個儲存庫；這些 worktree 需要連到同一組資料庫，才能一起測試它們的行為。

設定工具把資料庫名稱改成包含任務識別碼。一個建置指令會依據分支上的基準資料、種子資料、fixture 與 migration 檔案來準備環境。

它把資料庫名稱記錄在任務目錄下的一份 manifest 中，讓清理程序知道哪些資源屬於該任務。

<a id="keep-cleanup-within-the-same-boundary"></a>

### 讓清理也守在同一個邊界內

分配獨立的資料庫，也帶來了清理的責任。如果任務 A 的清理可以刪掉任務 B 的資料庫，隔離仍然會失敗。

因此，清理指令透過指定的本機 Docker 容器執行，把目標限制在任務專屬的資料庫名稱，並檢查 manifest 中的任務是否與資料庫名稱的後綴相符。沒有 manifest 時，它不會猜測要刪除什麼。

<a id="what-was-actually-verified"></a>

### 實際驗證了什麼

實作紀錄包含完整的建置、重新執行與清理循環：建立任務的兩個資料庫、檢查 migration 狀態、重新執行建置，並在 dry run 之後刪除指定的資源。

在紀錄中那次 Node `test:local` 測試套件的執行裡，主要 checkout 的環境設定曾被暫時改成選用該任務的資料庫，之後再還原。結果是 **780 個通過、2 個失敗**；這兩個失敗被記錄為既有的基準線失敗。這顯示該測試套件確實是對著任務專屬的資料庫執行並得到這些結果。它並不顯示所有測試問題都已解決，也不構成「兩個 worktree 同時重建與測試」的對照測試。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

**獨立的設定檔並不等於獨立的環境。** 每個 worktree 都有自己的 `.env`。干擾的邊界取決於這些檔案所選用的資源。

**隔離單位需要與協作單位一致。** 這個實作為每個任務分配一對資料庫，相關的儲存庫 worktree 都設定成使用這一對。它並沒有讓同一任務內任意的並行測試執行變得安全；那些執行仍然共用資料庫狀態。

**測試基準線需要一個可辨識的環境。** 如果另一個工作階段可以在驗證期間重建資料庫，那麼「目前有多少測試失敗」的紀錄就很難用來判斷一項程式碼變更。

代價是額外的資源配置與清理，以及更多需要保持一致的東西：程式碼版本、migration 檔案、資料庫名稱與 manifest。獨立的資料庫並沒有把 SQL Server 執行個體的運算資源分開。

<a id="course-connections"></a>

## 課程連結

[第 8 講，PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=63)談的是代理人編輯同一個工作目錄的情況：給每個代理人一個獨立的 checkout 與分支，然後合併貢獻、解決衝突，並測試合併後的結果。

這個案例保留了這種安排，卻碰上了工作檔案之外的可變狀態。代理人沒有覆寫彼此的程式碼，卻可能透過共用資料庫改變彼此的驗證環境。

我的實務延伸是：不只列出每個代理人可以修改哪些檔案，也列出它可以重建、寫入與清理哪些測試資源。

這不是課程給出的資料庫隔離處方。課堂提供的是工作區分離與整合的架構；資料庫分配來自這次實作。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

這是來自單一系統的事件與實作紀錄。沒有對照實驗去量測這項變更減少了多少失敗，或對開發產出造成了什麼影響。

每個任務一對資料庫，讓設定正確的任務擁有各自的資料庫狀態。這裡描述的驗證並沒有測試代理人是否可能刻意選用另一個任務的資料庫，因此它並未建立一個存取控制邊界。這種安排也沒有解決任務內部的測試污染、共用執行個體上的資源爭用，以及針對已部署環境的 E2E 隔離。

重建也取決於基準資料的來源。即使建置器只重播分支上的 migration 檔案，一份已經包含其他任務變更的基準資料，仍可能產生一次成功的建置，卻沒有確立預期的 schema 邊界。

當程式碼被 rebase、schema 往前推進，或某個任務需要並行的測試執行時，這個邊界應該如何更新或再細分？
