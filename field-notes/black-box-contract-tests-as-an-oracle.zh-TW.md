<!-- translated-from: field-notes/black-box-contract-tests-as-an-oracle.md @ 792f41ff39936719187df237862bcf458e5f270b -->
<a id="black-box-contract-tests-as-an-oracle-when-an-agent-rewrites-a-service-without-source-code"></a>

# 當代理人在沒有原始碼的情況下重寫服務時，以黑箱契約測試作為神諭

**貢獻者：** [@gotraveltoworld](https://github.com/gotraveltoworld)

**來源類型：** 個人經驗

**證據基礎：** 貢獻者自己使用程式開發代理人（Claude Code）重寫服務的經驗，依據 repository 中的檢查包裝腳本、隔離的容器測試環境、觀察筆記、契約規格，以及分別針對舊版容器映像檔與重寫後服務所記錄的測試執行。公司、服務、合作夥伴與協定名稱都以通用描述取代。確切的映像檔摘要值、指令與測試數量都被省略，所以讀者無法從本篇驗證這些數字。

**課程連結：** [可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md#three-components-make-an-executable-exercise)；[評分器設計與證據](../concepts/grader-design-and-evidence.md#separate-criteria-evidence-and-the-grader)；[工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md#separate-the-layers)；[第 10 講：一個範例任務的剖析](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#anatomy-of-an-example-task)；[第 12 講：任務效度](../lectures/12-data-selection-and-quality.md#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34)

<a id="case-and-context"></a>

## 案例與背景

<a id="a-rewrite-with-no-source-code"></a>

### 沒有原始碼的重寫

我需要重寫一個舊的後端服務，它的原始碼 repository 已經遺失。產出物倉庫中只剩下該服務 staging 與正式環境建置的已編譯容器映像檔，加上一個配套的對外轉送映像檔，以及一份不完整的營運文件，而文件內容並不總是與實際執行中的服務行為相符。

直接把這個任務交給程式開發代理人（agent），就沒有任何獨立的事實基準。如果代理人從不完整的文件推斷需求，又同時撰寫實作與測試，那麼測試通過只代表新程式碼符合代理人自己的假設。

本篇要回答的問題是：在讓程式開發代理人重寫服務之前，如何把一個已編譯的容器映像檔當作行為神諭（oracle），並把它可觀察的回應轉換成一個黑箱驗證器（verifier）。

<a id="why-docs-and-source-free-guessing-fail"></a>

### 為什麼依靠文件與無原始碼的猜測會失敗

舊服務位於一個內部 HTTP API、一個外部合作夥伴端點，以及一個訊息代理之間。在探索期間把真實流量送到外部合作夥伴，會觸發真實的寫入，而舊的容器映像檔也可能在啟動腳本或連結器參數中寫死了端點或憑證。

為了讓代理人能安全地探索、又不會憑空發明需求，我把工作分成兩個階段。第一階段把舊的容器映像檔當作行為神諭，把一個隔離的容器測試執行框架（harness）所觸發的可觀察行為，記錄在一套黑箱契約測試中。第二階段在代理人重寫服務時，以這套凍結的測試作為驗證器。

```mermaid
flowchart LR
  IMG["Legacy container images"] --> EXT["Bounded static wrappers (secret scan, masked metadata, symbols)"]
  IMG --> HAR["Controlled container test environment (fake HTTP, broker emulator, deny proxy)"]
  EXT --> EV["Observation notes"]
  HAR --> EV
  EV --> SPEC["Contract spec (low-confidence claims split to open questions)"]
  SPEC --> SUITE["Contract test suite (target switched via CONTRACT_IMAGE)"]
  SUITE -->|"Phase 1 baseline check"| IMG
  SUITE -->|"Phase 2 acceptance gate"| NEW["Rewritten service image"]
```

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="step-1-bounded-static-inspection-for-interface-discovery"></a>

### 步驟 1：有界的靜態檢查，用於發現介面

在執行任何舊容器之前，包裝腳本會從每個映像檔中取出已編譯的服務執行檔，並找出可供黑箱探測的結構線索。比較 staging 與正式環境的建置，確認兩個映像檔帶有完全相同的服務執行檔。

機密掃描器會先對取出的執行檔執行，只印出比對數量與規則名稱，從不印出比對到的字串。一個建置中繼資料包裝程式會遮蔽內嵌連結器參數中的值，只印出變數名稱，讓寫死在裡面的憑證不會進入代理人的上下文。

接著，一個符號列舉腳本會從未剝除符號的執行檔中取出套件與函式名稱，給代理人一份具體的地圖，列出下一步要探測的網頁框架、訊息代理函式庫與處理器名稱。由於這個 repository 沒有安裝主機層級的權限 hooks 來阻擋直接讀檔或檢查映像檔的指令，讓機密不進入模型上下文，仰賴的是包裝程式在標準輸出中遮蔽敏感值，以及專案指示要求代理人只透過這些腳本檢查映像檔。

<a id="step-2-a-controlled-container-test-environment-with-a-deny-proxy"></a>

### 步驟 2：帶有拒絕代理伺服器的受控容器測試環境

為了安全地觀察執行時期的行為，每個已知的外部相依都在一個由測試執行器控制的本機容器測試環境中被替換掉。

- 可設定的 HTTP 相依指向本機的錄製用假伺服器，記錄方法、路徑、標頭、查詢字串與請求本文。
- 訊息代理指向本機模擬器，而不是雲端基礎設施。
- 容器啟動時直接把進入點覆寫為執行檔，讓舊的啟動腳本無法以寫死的參數連到外部端點。
- 對外網路防護結合了兩層。`HTTP_PROXY` 與 `HTTPS_PROXY` 都指向一個錄製用的拒絕代理伺服器，它對每個經由代理的對外請求都回傳 403；同時，容器主機覆寫（`--add-host`）把已知的第三方主機名稱對應到 loopback，所以忽略代理變數的直接連線仍會在本機失敗，而不會連到網際網路。

這些防護合在一起，攔截了這套設定所涵蓋的流量路徑（被跳過的啟動腳本、可設定的端點、會遵守代理設定的 HTTP 與 HTTPS 用戶端，以及有對應的主機名稱），但並沒有整體阻擋容器的對外網路。對於會遵守代理設定的 HTTP 與 HTTPS 用戶端，拒絕代理伺服器把無聲的對外假設變成明確的 403 失敗，並記錄每一個被請求的主機。

契約測試會斷言代理伺服器記錄的目標清單，只包含從文件與第一階段觀察筆記中確認的預期外部目的地。如果舊執行檔透過會遵守代理設定的 HTTP 呼叫了一個未記載的主機，測試會立刻揭露該主機名稱。

<a id="step-3-observation-notes-then-specification-then-contract-tests"></a>

### 步驟 3：先觀察筆記，再規格，再契約測試

每一個觀察到的行為，在成為重寫的需求之前，都會經過三份不同的產出物。

首先，來自靜態包裝程式與容器測試執行的原始發現，會寫進編號的觀察筆記。其次，這些事實會被提升到一份契約規格中，規格把每個行為 ID 連結到支持它的觀察筆記，並標示其信心等級。第三，只有經過驗證的行為，才會成為契約測試中的黑箱斷言。

信心低的說法，例如在測試環境中無法觸發的行為，或只從符號名稱推斷出的路徑，會放進一份開放問題文件。它們從未被寫成測試斷言，所以早期的猜測不會固化成錯誤的需求。

<a id="step-4-one-verifier-suite-switched-by-contract_image"></a>

### 步驟 4：以 `CONTRACT_IMAGE` 切換的同一套驗證測試

契約測試從一個環境變數（`CONTRACT_IMAGE`，另有一個配套變數用於轉送映像檔）取得目標容器映像檔。在第一階段，測試對舊映像檔執行，直到每個被固定下來的行為都通過，涵蓋 HTTP 探測、酬載形狀、錯誤狀態碼、逾時處理與代理隔離。

在第二階段，代理人以測試驅動開發（Test-Driven Development）實作重寫後的服務，並把 `CONTRACT_IMAGE` 指向新建置的映像檔。完成的條件是：通過凍結的契約測試、通過內部模組的新單元測試，以及假伺服器在舊版與重寫版執行期間所記錄的 HTTP 酬載與訊息代理訊息，在位元組層級上一致。

當產品需求刻意新增或改變行為時，例如請求去重，那些檢查放在一個由 `CONTRACT_NEW=1` 啟用的獨立測試群組中，並以明確的規格決策記錄下來。不在重寫範圍內、已退役的整合，則從一開始就從凍結的基準中略去。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-held"></a>

### 哪些守住了

- **作為行為神諭，已編譯的執行檔勝過過時的文件。** 在受控測試環境中執行舊執行檔，揭露了真實的逾時行為、標頭處理與路由細節，而這些都是不完整的營運文件漏掉或寫錯的。
- **拒絕代理伺服器與 loopback 主機覆寫能抓出隱藏的對外相依。** 把代理環境變數指向一個錄製用的 403 代理伺服器，能確定性地捕捉會遵守代理設定之用戶端寫死的 HTTP 與 HTTPS 呼叫，而 loopback 主機覆寫則能阻擋對已知外部網域的直接呼叫。忽略代理變數、透過原始 socket 連到任意外部 IP 或未對應網域的用戶端，仍需要阻擋容器的對外網路才能攔住。
- **遮蔽用的包裝程式與工作流程紀律結合，能保護上下文。** 把執行檔檢查隔離在遮蔽用的包裝程式後面，讓代理人能發現函式庫與處理器對應，而不會在一般檢查中洩漏機密；不過要強制禁止存取原始檔案，仍需要主機層級的檔案權限或 hooks。
- **把觀察與猜測分開，能避免虛假的確定性。** 把未經驗證的推論放進開放問題檔案，讓契約測試誠實地反映舊執行檔實際證明了什麼。

<a id="the-trade-off"></a>

### 取捨

這個模式驗證的是外部可觀察的契約，而不是內部架構或程式碼品質。因為它只會觸發黑箱探測知道如何觸發的路徑，所以舊執行檔中的死碼或罕見分支，除非有靜態線索促使設計專門的探測，否則仍在契約測試之外。

建構假伺服器、接上訊息代理模擬器與拒絕代理伺服器，也會在寫任何重寫程式碼之前，增加前期的設定成本。對一個簡單的腳本來說，這些設定的成本會超過效益。對一個原始碼已遺失、又有真實外部副作用的服務來說，先針對舊執行檔凍結驗證器，讓代理人的重寫從一開始就有所依據。

<a id="course-connections"></a>

## 課程連結

這些連結是我對課程筆記的詮釋，並非課程本身的主張。

- **在執行之前合成環境與驗證器。** [可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md#three-components-make-an-executable-exercise)把一個可執行的練習描述為任務指示、環境與驗證器三者，提到第 10 講指出測試應該檢查產生的行為，而不是代理人如何產生它，並說明在第 10 講與第 12 講中，參考解答如何在代理人試驗執行之前，驗證環境與驗證器。在這裡，第一階段在第二階段的重寫任務開始之前，以舊執行檔作為參考產出物，合成了容器化環境與契約測試驗證器。
- **分開標準、證據與評分器。** [評分器設計與證據](../concepts/grader-design-and-evidence.md#separate-criteria-evidence-and-the-grader)區分了定義成功的標準、評估期間檢查的證據，以及進行檢查的評分器（grader）。在這裡，契約規格定義了標準，依據的是第一階段編號的觀察筆記，而未經驗證的猜測則被隔離在開放問題檔案中。在測試執行期間，程式碼評分器（`CONTRACT_IMAGE` 測試）只檢查容器測試環境蒐集到的執行時期證據，包括 HTTP 回應、假伺服器的請求日誌、訊息代理模擬器的訊息，以及拒絕代理伺服器的紀錄。
- **任務效度與公平的需求。** [第 12 講](../lectures/12-data-selection-and-quality.md#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34)警告不要使用會強制未明說細節的測試。讓契約測試嚴格地只對 HTTP、訊息代理訊息與代理目標做黑箱檢查，使重寫後的服務能改變內部結構，同時保持外部相容。
- **橫跨代理人主機與測試容器的執行邊界。** [工具介面與執行邊界](../concepts/tool-interfaces-and-execution-boundaries.md#separate-the-layers)把模型請求的內容，與主機應用程式允許並執行的內容分開。在這個工作流程中，靜態包裝腳本給了程式開發代理人一個遮蔽過的檢查介面，而仰賴專案指示而非主機權限 hooks，代表代理人的執行框架並沒有強制阻擋直接讀檔。一旦代理人觸發測試執行，容器進入點覆寫、loopback 主機對應與拒絕代理伺服器，就會對所涵蓋的流量路徑施加執行時期控制：跳過舊的啟動腳本、把列出的網域名稱導向 loopback，以及攔截會遵守代理設定之用戶端的對外 HTTP 與 HTTPS 呼叫；不過預設的 Docker bridge 網路仍然不會阻擋對未對應主機或原始 IP 的直接連線。
- **與驗證關卡的對比。** [代理人管線驗證關卡](agent-pipeline-verification-gates.md)在有原始碼庫、且由不同角色撰寫與把關測試的情況下，防止程式開發代理人為自己的工作評分。本案例處理的是那之前的一步：當沒有原始碼庫留下時，必須先從舊產出物中萃取出驗證器。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

- **單一案例的個人經驗。** 本篇反映的是一個技術堆疊中的一次服務重寫，沒有與直接依據文件或僅依靠靜態分析進行重寫做對照比較。
- **涵蓋範圍取決於探測能觸及多遠。** 舊執行檔中未觸及的分支，無法只靠黑箱契約測試驗證；任何在部署後才發現的行為，都需要在契約測試中新增一個迴歸案例。
- **擴大刻意的差異。** 這個專案處理少量刻意變更的方式，是從基準測試中略去已退役的整合，並把新行為放在 `CONTRACT_NEW=1` 後面。在端點眾多且持續演變的大型遷移中，什麼樣的測試結構，能讓刻意的破壞保持可稽核，又不會讓相容性基準變成一堆功能旗標拼湊而成的東西？
