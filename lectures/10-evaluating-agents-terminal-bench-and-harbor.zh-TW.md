<!-- translated-from: lectures/10-evaluating-agents-terminal-bench-and-harbor.md @ f5bee39ba9a9cb59bcf87f80b9b4e497c70a1aec -->
<a id="lecture-10-evaluating-agents-with-terminal-bench-and-harbor"></a>

# 第 10 講：用 Terminal-Bench 與 Harbor 評估代理人

**課程資料：** [第 10 講投影片][lecture-slides] | [第 10 講影片][lecture-video] | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 45 分鐘。**建議先讀：** [第 4 講：工具使用](04-tool-use.md)與[第 5 講：框架與編排](05-frameworks-and-orchestration.md)。

**客座講者：** Ryan Marten 與 Alex Shaw（Laude Institute），兩人是 Terminal-Bench 的共同創作者。課程時程表將這堂課列為「Guest Lecture: Terminal-Bench」。

**課程閱讀資料：** [Terminal-Bench 專案網站](https://www.tbench.ai/)（排行榜、任務與執行框架）；Merrill et al.，[Terminal-Bench: Benchmarking Agents on Hard, Realistic Tasks in Command Line Interfaces](https://arxiv.org/abs/2601.11868)，ICLR 2026。

[PDF 第 1 頁的標題投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=1)將演講命名為「EVALUATING AGENTS」，副標題為「TERMINAL-BENCH AND HARBOR」，日期為 2026 年 10 月 26 日。七個學習部分依照演講順序排列：從演繹式開發到歸納式開發；從規格到評估；以 Terminal-Bench 為例；從 Terminal-Bench 到 Harbor；撰寫任務；評估與推演（rollout）基礎設施；以及維護基準測試。這份投影片沒有議程頁。前四個部分各自從介紹新主題的投影片開始，第 5 到第 7 部分則對應第 55 頁與第 58 頁所示路線圖投影片的三個階段（見[第 6 部分](#a-roadmap-for-building-evals)）。以下七個部分都已完成初稿。

相關閱讀：[第 4 講：工具使用](04-tool-use.md)；[第 5 講：框架與編排](05-frameworks-and-orchestration.md)；[第 9 講：最佳化](09-optimization.md)；[第 11 講：代理人需要什麼資料？](11-what-data-do-agents-need.md)；[第 12 講：資料挑選與品質](12-data-selection-and-quality.md)；[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md)；[獎勵駭客與代理目標](../concepts/reward-hacking-and-proxy-objectives.md)；[評估工具使用](../concepts/evaluating-tool-use.md)；[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md)；[代理人執行框架設計](../concepts/agent-harness-design.md)。

<details>
<summary>本頁如何引用來源</summary>

以下的投影片連結使用 PDF 頁碼。

</details>

<a id="part-1-from-deductive-to-inductive-development-pdf-pages-2-22"></a>

## 第 1 部分：從演繹式開發到歸納式開發（PDF 第 2–22 頁）

<a id="the-rise-of-software-engineering-people-write-the-rules"></a>

### 軟體工程的興起：由人撰寫規則

演講以「The rise of software engineering」（軟體工程的興起）為標題，從一段簡短的歷史開始（[PDF 第 2 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=2)）。每張年代投影片後面都接著一行範例：

| 投影片上列出的年代 | 下一張投影片上的範例 |
| --- | --- |
| 「1940s: write numeric instructions directly for the CPU」（1940 年代：直接為 CPU 撰寫數字指令）（[PDF 第 3 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=3)） | `48 83 C0 05`（[PDF 第 4 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=4)） |
| 「Early 1950s: write assembly」（1950 年代初期：撰寫組合語言）（[PDF 第 5 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=5)） | `add rax, 5`（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=6)） |
| 「Late 1950s: write high level code」（1950 年代後期：撰寫高階程式碼）（[PDF 第 8 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=8)） | `x += 5`（[PDF 第 9 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=9)） |

**CPU** 是執行程式指令的處理器。起初，程式設計師以數字撰寫這些指令。**組合語言**（assembly）為每條指令取一個簡短的名稱，例如 `add`；**高階程式碼**（high-level code）則讓程式設計師使用具名的變數與熟悉的運算子。每一步都讓程式設計師離機器本身的代碼更遠。

**實務延伸：** 在 x86-64 處理器上，位元組 `48 83 C0 05` 是 `add rax, 5` 的機器碼形式，意思是把 5 加到暫存器 `rax`。**暫存器**（register）是 CPU 內部一個小而快速的儲存位置。這樣解讀，三個範例分別在三個層次上呈現同一個「加 5」的步驟：機器碼、組合語言與高階語言。投影片並沒有說明這些範例彼此等價。此外，x86-64 處理器家族比 1940 與 1950 年代晚得多，因此這些範例是用現代的程式碼呈現各個年代的程式撰寫風格，而不是當時的程式碼。

三張引言投影片穿插在這一節中，前兩張為這段時期定調。在組合語言與高階語言投影片之間，引用了 John Backus 的話：「Many programmers of the freewheeling 1950s began to regard themselves as members of a priesthood guarding skills and mysteries far too complex for ordinary mortals.」（在自由奔放的 1950 年代，許多程式設計師開始把自己視為某種祭司階層的成員，守護著對凡人而言過於複雜的技藝與奧秘。）（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=7)）。一段出自 C.A.R.（Tony）Hoare 1969 年論文 *An Axiomatic Basis for Computer Programming* 的引言，提供了這一部分的關鍵詞：「Computer programming is an exact science in that all the properties of a program and all the consequences of executing it in any given environment can, in principle, be found out from the text of the program itself by means of purely deductive reasoning.」（電腦程式設計是一門精確的科學，因為一個程式的所有性質，以及在任何給定環境中執行它的所有後果，原則上都能僅憑純粹的演繹推理，從程式文本本身得知。）（[PDF 第 10 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=10)）。

下一張投影片將這個模式命名為**演繹式技術創造**（deductive technology creation），並概括為「Rules + Inputs → Outputs」（規則 + 輸入 → 輸出）：人類把規則寫成程式碼，程式再把規則套用到新的輸入上（[PDF 第 11 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=11)）。演繹推理是從已知的規則推出其結果。在這裡，規則就是程式本身，所以用 Hoare 的說法，閱讀程式就能知道它會做什麼。

第三張引言投影片以 1954 年 IBM FORTRAN 初步報告中的一則預測結束這一節：「FORTRAN should virtually eliminate coding and debugging.」（FORTRAN 應該幾乎能消除編碼與除錯。）（[PDF 第 12 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=12)）。FORTRAN 是一種早期的高階程式語言。投影片只列出這則預測，沒有加上評論。

<a id="the-rise-of-ml-training-infers-the-rules"></a>

### 機器學習的興起：由訓練推斷規則

下一節的標題是「The rise of ML」（機器學習的興起）（[PDF 第 13 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=13)）。它以 Chris Anderson 2008 年文章「The End of Theory: The Data Deluge Makes the Scientific Method Obsolete」的截圖開場（[PDF 第 14 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=14)）。可見的摘錄引用了統計學家 George Box 的話「All models are wrong, but some are useful.」（所有模型都是錯的，但有些是有用的。），並說過去似乎只有模型能「consistently, if imperfectly」（一致地，即使不完美地）解釋我們周遭的世界，接著補上一句「Until now.」（直到現在。）投影片只呈現標題與摘錄，沒有評論。

**歸納式技術創造**（inductive technology creation）把先前的公式反過來：「Inputs + Outputs → Rules」（輸入 + 輸出 → 規則）。人類提供範例（資料與標籤），由訓練推斷出規則，而這些規則構成了模型（[PDF 第 15 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=15)）。歸納推理是從範例推出一般規則。

| | 演繹式（[PDF 第 11 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=11)） | 歸納式（[PDF 第 15 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=15)） |
| --- | --- | --- |
| 投影片上的公式 | Rules + Inputs → Outputs | Inputs + Outputs → Rules |
| 人提供什麼 | 規則，以程式碼寫成 | 範例：資料與標籤 |
| 這個過程產生什麼 | 新輸入的輸出 | 規則，以訓練好的模型呈現 |

[PDF 第 16 頁的圖](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=16)把這個對比轉成兩種生命週期：

- **SWE 生命週期**，標示為演繹式，單向進行：Specification → Implementation → Test → Deploy（規格 → 實作 → 測試 → 部署）。SWE 代表軟體工程（software engineering）。
- **ML 生命週期**，標示為歸納式，依序為 Objective → Evaluation → Experiments → Optimization（目標 → 評估 → 實驗 → 最佳化）。一個標示為「iterate」（迭代）的箭頭從 Optimization 回到 Evaluation。

在 ML 生命週期中，評估緊接在目標之後、任何實驗之前，而每一輪迴圈都會回到評估。在 SWE 生命週期中，測試則在實作之後。

![軟體工程生命週期從規格單向走到實作、測試與部署。歸納式生命週期從目標走到評估、實驗與最佳化，並有一個迭代箭頭從最佳化回到評估。](../resources/lecture-10/development-lifecycles.svg)

*依據 [PDF 第 16 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=16)與 [PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=22)的生命週期圖重新繪製，採用第 22 頁的標籤。*

<a id="agents-continue-the-progression"></a>

### 代理人延續了這個演進

一張只有一行字的投影片延伸了這個序列：「Software → ML → LLMs → Agents」（軟體 → 機器學習 → LLM → 代理人）（[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=17)）。接著是 Claude Shannon 的一段引言：「My fondest dream is to someday build a machine that really thinks, learns, communicates with humans and manipulates its environment in a fairly sophisticated way.」（我最大的夢想，是有一天打造出一台真正會思考、學習、與人類溝通，並以相當精巧的方式操作其環境的機器。）（[PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=18)）。

演講接著提出它的論點：「All digital technology development is becoming inductive」（所有數位技術的開發都正在變成歸納式的）（[PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=19)）。[PDF 第 20 頁的清單](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=20)列出三樣東西以及各自的開發方式：

1. 模型，從資料中學習而來。
2. 代理人，透過評估來開發。
3. 軟體，由代理人生成。

François Chollet 的一篇貼文把同樣的想法套用到程式碼上：「Agentic coding is a form of machine learning. Generated code is best treated as a blackbox artifact whose behavior and generalization should be managed via empirical evaluation, like with any ML model.」（代理式程式開發是機器學習的一種形式。生成的程式碼最好被視為一個黑箱產出物，它的行為與泛化能力應該像任何機器學習模型一樣，透過實證評估來管理。）（[PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=21)）。**黑箱**（blackbox）是指你只根據輸入與輸出來判斷，而不依賴其內部運作方式的東西。

生命週期圖在 [PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=22)再次出現，換上了新的標籤。上排現在是「OLD SWE LIFECYCLE」（舊的 SWE 生命週期），歸納式那一排則是「MODEL, AGENT AND SOFTWARE DEVELOPMENT LIFECYCLE」（模型、代理人與軟體開發生命週期）。重新標示的結果，是把第 16 頁為機器學習呈現的評估迴圈，套用到模型、代理人，以及代理人所寫的軟體上。第 9 講中以代理人進行最佳化的範例，同樣是執行由評估來判定的實驗，而它的總結把評估視為關鍵的控制點（[第 9 講](09-optimization.md#why-the-evaluation-becomes-the-critical-control)）。

**要帶走的重點：** 這場演講對比了演繹式開發（由人撰寫規則、由程式套用規則）與歸納式開發（由人提供範例或目標，由訓練或迭代產生行為）。它把代理人，以及由代理人撰寫的軟體，放在歸納式這一側，在那裡評估位於迭代迴圈的中心。

**學習檢核：** 比較 PDF 第 11 頁與第 15 頁的公式。哪個元素從輸入端移到了輸出端？在 PDF 第 22 頁的圖中，迭代箭頭回到哪個階段？這對開發代理人時心力該投注在哪裡有什麼啟示？

<a id="part-2-from-specification-to-evaluation-pdf-pages-23-28"></a>

## 第 2 部分：從規格到評估（PDF 第 23–28 頁）

<a id="rules-versus-outputs-as-the-source-of-truth"></a>

### 以規則還是以輸出作為真實依據

下一個想法有自己專屬的投影片：「Rules vs. outputs as the source of truth」（以規則還是以輸出作為真實依據）（[PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=23)）。兩張程式碼投影片用一個擷取電話號碼的 Python 函式來說明。在 [PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=24)，規則是一個**正規表示式**（regular expression），也就是用來比對文字的模式。這個模式比對三個數字、一個連字號、三個數字、一個連字號，以及四個數字。[PDF 第 25 頁的 LLM 版本](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=25)以 diff 的形式呈現對同一個函式的修改，刪除的行以紅色標示，新增的行以綠色標示：

```diff
 def extract_phone_number(text):
-    match = re.search(r"\d{3}-\d{3}-\d{4}", text)
-    return match.group()
+    response = OpenAI().responses.create(
+        model="gpt-5.5",
+        input=f"Extract the phone number:\n\n{text}",
+    )

     return response.output_text
```

投影片沒有標示最後一行 `return response.output_text`，但第 24 頁的版本並沒有這一行；它是 LLM 版本新增的。在兩個版本中，`main()` 都會用「My number is 555-123-4567」這段文字呼叫這個函式。

對照第 23 頁的標題來看，這兩個版本把真實依據放在不同的地方。在第一個版本中，規則被明確寫了下來：讀這個模式就能準確知道哪些字串會被比對到。在第二個版本中，沒有寫下任何規則。函式會回傳模型針對每個輸入所產生的任何輸出，所以要了解它的行為，就得用各種輸入執行它，並檢查回傳了什麼。

<a id="specification--evaluation"></a>

### 規格 → 評估

三張簡短的投影片點出了這個後果。「Specification → Evaluation」（規格 → 評估）（[PDF 第 26 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=26)）點出這個轉變。在第 22 頁的圖中，規格是舊生命週期的第一個階段，而評估是新迴圈不斷回到的階段。「Specifier = Software Engineer」（撰寫規格的人 = 軟體工程師）（[PDF 第 27 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=27)）把撰寫規格的人等同於軟體工程師。「Evaluator = ?」（評估者 = ?）（[PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=28)）問的是誰在評估中扮演對應的角色；投影片沒有印出答案。[第 4 部分](#from-one-benchmark-to-tools-for-many)會回到「由誰來做評估」這個問題。

[代理人驅動的最佳化導讀](../concepts/agent-driven-optimization-loops.md#activity-is-not-improvement)從第 9 講提出一個相關的觀點：一次程式碼修改或一段令人信服的解釋，並不能證明有所改進；結果必須滿足事先定義好的評估。

**要帶走的重點：** 當行為來自模型而不是寫下的規則時，閱讀程式碼就無法再告訴你系統會做什麼。它的輸出成為真實依據，而這些輸出必須透過評估來檢查。演講把這個轉變命名為「Specification → Evaluation」，接著問「Evaluator = ?」；那張投影片沒有印出答案，而第 39 頁的「YOU MAKE THE EVAL」（由你來做評估）是整份投影片最接近答案的地方。

**學習檢核：** 閱讀 PDF 第 24 頁正規表示式版本的程式碼，你能得知什麼？要對 PDF 第 25 頁的 LLM 版本得知同樣的事，你需要什麼？你會納入哪些輸入？在你自己的專案中，誰扮演 PDF 第 28 頁以問號留下的那個角色？

<a id="part-3-terminal-bench-as-an-example-pdf-pages-29-38"></a>

## 第 3 部分：以 Terminal-Bench 為例（PDF 第 29–38 頁）

<a id="what-do-training-and-test-data-look-like-for-agents"></a>

### 代理人的訓練與測試資料長什麼樣子？

這個部分以一張提問的投影片開始：「What does training and test data look like for agents?」（代理人的訓練與測試資料長什麼樣子？）（[PDF 第 29 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=29)）。下一張投影片用一個例子來回答：「Example: Terminal-Bench」（範例：Terminal-Bench）（[PDF 第 30 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=30)）。第 11 講後來會處理這個問題的訓練面向；見其[任務與環境的剖析](11-what-data-do-agents-need.md#anatomy-of-a-task-and-environment)。

<a id="one-insight-bash-is-the-one-tool-to-rule-them-all"></a>

### 一個洞見：bash 是統御一切的唯一工具

一張印著大大的「1」與「insight」（洞見）一詞的投影片，給出 Terminal-Bench 背後的一個洞見：「bash is the one tool to rule them all」（bash 是統御一切的唯一工具）（[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=31)）。**Bash** 是一種常見的命令列 shell，也就是讀取使用者輸入的指令並執行的程式，通常在終端機視窗中執行。投影片把 AWS EC2 網頁主控台的截圖（使用者在其中點選一頁頁畫面來管理租用的雲端伺服器），與一條啟動伺服器的終端機指令並列對照：

```bash
aws ec2 run-instances \
 --image-id ami-0abcdef1234567890 \
 --instance-type t2.micro \
 --key-name my-key \
 --security-groups ssh-access \
 --associate-public-ip-address
```

行尾的反斜線讓指令延續到下一行。這些選項分別指定機器映像、執行個體類型、用來登入的金鑰對、安全群組（防火牆規則），以及一個公開 IP 位址。這個對照呈現了同一類工作，一邊透過圖形介面完成，另一邊則是一條代理人可以直接輸入的指令。第 5 講的執行框架範例包括 Mini SWE-Agent，它只給模型一個 bash 工具（[第 5 講](05-frameworks-and-orchestration.md#four-different-design-choices)）。

<a id="how-widely-is-terminal-bench-used"></a>

### Terminal-Bench 被使用得有多廣泛？

第 31 頁的大「1」開啟了一系列各自只顯示一個大數字的投影片。接下來五張都採用相同的模式：

| 投影片 | 主要數字 | 背後的內容 |
| --- | --- | --- |
| [PDF 第 32 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=32) | 64 model cards（64 份模型卡） | 一張以模型為欄、基準測試為列的圖表，每一列標註為 agentic 或 chat。Terminal-Bench 是第一列，幾乎每個列出的模型都有標記。 |
| [PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=33) | 171 contributors（171 位貢獻者） | 一張依字母排序的名單，包含個人與組織。 |
| [PDF 第 34 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=34) | 1k+ GitHub participants（1,000 位以上 GitHub 參與者） | 由 GitHub 個人頭像拼成的馬賽克。 |
| [PDF 第 35 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=35) | 5k+ Discord Community Members（5,000 位以上 Discord 社群成員） | 名為 General、Terminal-Bench、Terminal-Bench-Science、Harbor、Adapters 與 OpenThoughts-Agent 的 Discord 頻道群組，其中包括提交任務提案的頻道。 |
| [PDF 第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=36) | 7M+ benchmark runs（700 萬次以上的基準測試執行） | 一張「Reported all-time downloads」（回報的歷來下載次數）折線圖，座標軸上的日期從 2025-09 到 2026-09，最高升到 7,798,899。一張插圖顯示一份標題為「Datasets 1,060,638」、依「Most downloads」排序的資料集清單；排名第一的項目顯示 330 萬次下載。 |

**模型卡**（model card）是模型開發者針對某個模型發布的文件，通常會列出基準測試結果。投影片把 64 這個數字標為模型卡，但沒有說明這是圖表中所有模型卡的數量，還是只計算回報了 Terminal-Bench 的模型卡，而且圖表在投影片邊緣似乎被截斷了。投影片也沒有說明儲存格深淺代表什麼。第 36 頁的主標題寫的是「benchmark runs」，但圖表畫的是下載次數，投影片也沒有說明下載的是什麼，或那張插圖為什麼出現在那裡。整體而言，這些投影片呈現了這個基準測試的使用規模與周邊社群。第 12 講的 [OpenThoughts-Agent 圖](12-data-selection-and-quality.md#reading-the-post-training-data-comparison)來自第 35 頁擁有頻道群組的專案之一，它把 Terminal-Bench 2.0 當作評估面板之一。

<a id="a-timeline"></a>

### 一條時間軸

[PDF 第 37 頁的時間軸投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=37)上下疊放兩則附日期的說明。「First Terminal-Bench Commit (Jan '25)」（Terminal-Bench 第一次 commit，2025 年 1 月）位於一則標題為「Initial commit」的 GitHub commit 上方，作者是 alexgshaw，日期為 2025 年 1 月 17 日。「Claude Code Released (Feb '25)」（Claude Code 發布，2025 年 2 月）位於 Claude Code 研究預覽版的歡迎畫面上方。一張團體照與 Stanford 和 Laude Institute 的標誌一同出現；投影片沒有說明這兩個機構各自扮演什麼角色。從日期可以看出，Terminal-Bench 的第一次 commit 早於 Claude Code 研究預覽版。

**口頭說明。** Alex Shaw 把這個構想追溯到 SWE-bench 上的 K Prize 工作。建立全新的軟體工程任務，促使團隊思考：一個代理人任務能否涵蓋任何在電腦上完成的工作。在問答時間，講者解釋 SWE-bench 的任務可以用 Terminal-Bench 的任務格式來表示。兩個基準測試取樣的是不同的工作：SWE-bench 聚焦於真實儲存庫中的軟體工程，而 Terminal-Bench 也包含資料科學與系統管理等任務。[課堂影片，20:40](https://youtu.be/7GW-9ug2nvw?t=1240) · [問答，1:00:01](https://youtu.be/7GW-9ug2nvw?t=3601)

<a id="anatomy-of-an-example-task"></a>

### 一個範例任務的剖析

[PDF 第 38 頁的範例任務投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=38)以三個部分呈現一個完整的任務：

- **指令**（`INSTRUCTION.MD`）：「I'd like you to output a STEP file in /app/out.step which contains the object described by the 2d schematic in /app/schematic.png.」（請在 /app/out.step 輸出一個 STEP 檔，內容是 /app/schematic.png 這張 2D 示意圖所描述的物件。）**STEP 檔**是在電腦輔助設計（CAD）程式之間交換 3D 模型的標準格式。投影片在指令旁邊顯示這張示意圖：一張標有尺寸的支架工程圖，以及兩張完成零件的 3D 渲染圖。
- **環境**（`ENVIRONMENT/DOCKERFILE`）：`FROM python:3.12-slim` 與 `COPY schematic.png /app/schematic.png`。**Dockerfile** 是建置容器映像的配方。**容器**（container）是一個擁有自己檔案與已安裝軟體的隔離環境，因此每次嘗試都從相同的設定開始。這個 Dockerfile 從一個附有 Python 3.12 的小型映像開始，並把示意圖複製到 `/app`。
- **測試**（`TEST/TEST_OUTPUTS.PY`）：針對代理人產生的檔案所做的斷言：`valid_step_file()`、`watertight()`、`correct_volume()`、`correct_surface_area()`、`correct_principal_inertia()`、`correct_convex_hull_volume()`、`correct_convex_hull_area()`、`correct_topology()` 與 `correct_mean_curvature()`。

每個斷言都檢查物件本身的一項性質：例如它的表面是否封閉、沒有縫隙（watertight，水密）、它的體積，或它的凸包體積（凸包是包住該物件的最小凸形狀）。沒有任何一項檢查代理人是如何做到的。同樣的三個組成部分（指令、環境與驗證器）也出現在[可驗證的任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md#three-components-make-an-executable-exercise)中。

**要帶走的重點：** Terminal-Bench 建立在「bash is the one tool to rule them all」這個洞見上。它的任務把一段簡短的自然語言指令，與一個定義環境的容器，以及檢查結果的測試配對在一起。投影片呈現了圍繞它的龐大社群與廣泛使用。

**學習檢核：** 在 STEP 檔任務中，哪個部分告訴代理人要做什麼？哪個部分定義它在哪裡工作？哪個部分決定是否成功？為什麼測試可能會檢查體積、表面積與拓撲，而不是拿代理人的指令與一份參考指令序列做比較？

<a id="part-4-from-terminal-bench-to-harbor-pdf-pages-39-42"></a>

## 第 4 部分：從 Terminal-Bench 到 Harbor（PDF 第 39–42 頁）

<a id="from-one-benchmark-to-tools-for-many"></a>

### 從一個基準測試到服務眾多基準測試的工具

[PDF 第 39 頁從 TBENCH 到 Harbor 的投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=39)畫了一個從 TBENCH 指向 harbor 的箭頭，並把兩側的文字兩兩配對：

| TBENCH | harbor |
| --- | --- |
| ~ONE BENCHMARK（約一個基準測試） | ENABLE MILLIONS OF BENCHMARKS（促成數百萬個基準測試） |
| WE MAKE THE EVAL（由我們來做評估） | YOU MAKE THE EVAL（由你來做評估） |
| LESSONS（經驗教訓） | TOOLS（工具） |

投影片沒有展開 TBENCH 這個縮寫；從前後的投影片來看，指的應該是 Terminal-Bench。左側的 Terminal-Bench 大致是一個基準測試，對它而言「WE MAKE THE EVAL」。右側的 Harbor 目標是「ENABLE MILLIONS OF BENCHMARKS」，對它而言「YOU MAKE THE EVAL」。最後一組把「LESSONS」與「TOOLS」並列；投影片對此沒有進一步說明。

<a id="harbor-tools-for-eval-driven-development"></a>

### Harbor：評估驅動開發的工具

[PDF 第 40 頁的 Harbor 投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=40)介紹 Harbor（[harborframework.com](https://harborframework.com/)）是「TOOLS FOR EVAL-DRIVEN DEVELOPMENT」（評估驅動開發的工具），幫助人們「UNDERSTAND AND IMPROVE AGENTS」（理解並改進代理人）。它把第 1 與第 2 部分的論點改寫成「以前」與「現在」的對照：

| [BEFORE] 傳統軟體 | [NOW] 代理式世界 |
| --- | --- |
| 程式碼是真實依據 | 評估是真實依據 |
| 確定性（Deterministic） | 隨機性（Stochastic） |
| 演繹式（Deductive） | 實證式（Empirical） |
| 軟體由人工打造 | 軟體由學習而來 |

**確定性**是指相同的輸入總是產生相同的輸出。**隨機性**是指輸出可能每次執行都不同，例如模型在取樣（sampling）產生回應時。**實證式**是指透過觀察與測量得知，而不是從規則推導而來。第一列重述了第 23 頁的主題：現在的真實依據是評估，而不是程式碼。

<a id="single-turn-versus-agent-evaluation"></a>

### 單輪評估與代理人評估

[PDF 第 41 頁的比較圖](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=41)標題為「Comparison: Single-Turn vs Agent Evaluations」（比較：單輪評估與代理人評估），出自 Anthropic 的文章 [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents)，投影片上印有該文章的連結。它比較兩種評估：

- **單輪：** 一個提示詞範本「How many toes does a {ANIMAL} have?」（{ANIMAL} 有幾根腳趾？）填入資料（ANIMAL = Cat）後送給 LLM。評分邏輯檢查這單一回應：`response == 18`。
- **代理人：** 代理人取得工具（`web_search_tool()`、`file_edit_tool()`、`database_mcp_tool()`）、一個環境（已安裝 python、已設定開發環境、可連網、在沙箱中執行），以及一項任務：「Write an MCP server to connect to my app」（寫一個 MCP 伺服器來連接我的應用程式）。它會經過許多步驟，例如讀取檔案、搜尋網路、編輯檔案，以及執行 `bash(pytest)`（pytest 是一個 Python 測試工具），而它的行動會更新環境。最後它宣布「I did it!」（我完成了！）。評分邏輯與這個宣稱是分開的：「Run a bunch of tests to make sure the MCP server is actually working」（執行一批測試，確認 MCP 伺服器真的能運作）。

**MCP**（Model Context Protocol）是一種把模型連接到工具與資料的標準方式；見[第 4 講](04-tool-use.md#mcp-host-client-server)。**在沙箱中執行**（sandboxed）是指代理人的行動在一個與更大系統隔開的隔離環境中進行。這張圖的對比在於分數從哪裡來：單輪評估的分數檢查的是一個回應，而這個例子中代理人評估的分數檢查的是代理人留下的狀態，而不是它回報的成功。[評估工具使用](../concepts/evaluating-tool-use.md#evaluate-at-several-levels)中的各個層次，也同樣區分了看似合理的最終答案與實際產生的狀態。

<a id="a-shared-vocabulary"></a>

### 共同的詞彙

[PDF 第 42 頁的定義投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)定義了演講其餘部分使用的術語，引用的是同一篇文章：

| 術語（投影片上的其他名稱） | 投影片上的定義 |
| --- | --- |
| Task（任務） | 具有明確輸入與成功標準的單一測試 |
| Trial（試驗） | 對一項任務的一次嘗試 |
| Benchmark（evaluation suite）（基準測試，評估套件） | 衡量特定能力的一組任務 |
| Verifier（grader）（驗證器，評分器） | 為代理人表現打分數的邏輯 |
| Trajectory（trace, transcript）（軌跡，追蹤紀錄、對話紀錄） | 一次試驗的完整紀錄 |
| Evaluation harness（評估執行框架） | 端到端執行評估的基礎設施 |
| Agent harness（代理人執行框架） | 讓模型能夠作為代理人行動的系統 |

這些術語彼此相互配合。一項任務可以有許多次試驗。每次試驗都會留下一條軌跡（trajectory），由驗證器（verifier）為這次試驗打分數。對同一項任務執行多次試驗，才使得多次嘗試的衡量方式成為可能：`pass@k` 問的是 `k` 次試驗中是否至少有一次成功，而 `pass^k` 問的是 `k` 次是否全部成功，這會獎勵可重複性；見[第 4 講](04-tool-use.md#why-repeat-the-same-task-passk)與[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)。[第 11 講](11-what-data-do-agents-need.md#a-record-of-an-attempt-versus-a-setup-for-attempting-tasks)以相同的意思使用「軌跡」一詞；另見[代理人軌跡與損失遮罩](../concepts/agent-trajectories-and-loss-masking.md#a-trajectory-records-an-attempt)。

![一個評估執行框架執行一組任務構成的基準測試。任務 1 進行三次試驗；每次試驗中，代理人執行框架與模型在環境中行動並留下一條軌跡。驗證器檢查每次試驗的最終狀態：通過、失敗、通過。因此 pass@3 為 1，pass^3 為 0。](../resources/lecture-10/evaluation-vocabulary.svg)

*依據 [PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=42)的定義為本導讀繪製。通過與失敗的結果是虛構的例子。*

最後兩列指的是不同的系統。評估執行框架（evaluation harness）從頭到尾執行評估。代理人執行框架（agent harness）則是包在模型外面、讓它能作為代理人行動的軟體，也就是[代理人執行框架設計](../concepts/agent-harness-design.md#what-the-harness-decides)的主題。

**要帶走的重點：** 演講從 Terminal-Bench（大致是一個基準測試，「WE MAKE THE EVAL」）談到 Harbor（一組工具，讓「YOU MAKE THE EVAL」）；投影片把「LESSONS」與「TOOLS」配對，但沒有解釋這一組的意思。代理人評估與單輪評估不同，因為代理人會在環境中執行許多步驟。在這張圖的例子中，代理人的行動改變了環境，所以分數來自對結果的測試，而不是代理人的回報。其他代理人評估則可能改為評分最終答案、產出的產出物或軌跡；例如 BrowseComp 評分的是多步驟瀏覽嘗試最後的文字答案（[第 13 講，PDF 第 48 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=48)）。這套詞彙區分了任務與其試驗、試驗與其軌跡，以及評估執行框架與代理人執行框架。

**學習檢核：** 一個代理人對一項任務嘗試五次，通過三次。依照 PDF 第 42 頁的定義，這涉及多少個任務、試驗與軌跡？要試用不同的代理人，你會修改哪一個執行框架？要讓五次嘗試同時執行，又會修改哪一個？PDF 第 39 頁的「YOU MAKE THE EVAL」這一行，與 PDF 第 28 頁提出的問題有什麼關係？

<a id="part-5-writing-tasks-pdf-pages-43-54"></a>

## 第 5 部分：撰寫任務（PDF 第 43–54 頁）

<a id="the-task-format"></a>

### 任務格式

[PDF 第 43 頁的任務格式投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)在「TASK」標題下列出五項性質（agent agnostic〔與代理人無關〕、easy to define〔易於定義〕、portable〔可攜〕、expressive〔表達力強〕與 independent〔彼此獨立〕），旁邊則是一個任務的資料夾結構。投影片沒有說明這些性質描述的是每個任務，還是任務格式本身。

```text
my-task/
├── instruction.md
├── task.toml
├── environment/
│   ├── Dockerfile
├── solution/
│   ├── solve.sh
│   └── ...
└── tests/
    ├── test.sh
    └── ...
```

這個結構對應第 38 頁範例的各個部分（指令、環境與測試），並多了兩項：一個 `task.toml` 檔，以及一個包含 `solve.sh` 的 `solution/` 資料夾。**TOML** 是一種純文字的設定檔格式；投影片沒有顯示 `task.toml` 的內容。以 `.sh` 結尾的檔案是 shell 腳本。**與代理人無關**（agent agnostic）是指不綁定任何特定代理人。投影片只列出這些性質而沒有解釋，也沒有指出使用這種結構的是哪個框架。第 53 頁會再回到解答（solution）。

<a id="what-are-you-measuring"></a>

### 你在衡量什麼？

「WRITING TASKS」（撰寫任務）投影片以兩個問題開場：「What are you measuring? Are you measuring it correctly?」（你在衡量什麼？你衡量得正確嗎？）（[PDF 第 44 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=44)）。它列出三項考量：讓指令與驗證器一致、防止獎勵駭客（reward hacking），以及讓任務真實、公平且有趣。接下來的投影片依序談指令、環境、驗證器、獎勵駭客與解答。

第 12 講的 [SWE-bench Verified 範例](12-data-selection-and-quality.md#swe-bench-verified-can-a-correct-solution-fail-an-unfair-test)呈現了指令與驗證器不一致時的樣子：某個測試要求一段可見任務從未提到的精確訊息，因此一個正確的修正也可能失敗。

<a id="instructions"></a>

### 指令

「INSTRUCTIONS」（指令）投影片要求指令必須完整明確、盡可能簡潔，並盡可能自然（[PDF 第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=45)）。一段括號註記為這個建議加上限定：「Depends on your goals, you may want to measure under different circumstances」（取決於你的目標，你可能會想在不同情境下衡量）。

[PDF 第 46 頁的指令修訂投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=46)呈現這些準則如何套用到一個 FreeCAD 任務的真實指令上。**FreeCAD** 是一個開源 CAD 程式，零件在其中以參數化的特徵樹（feature tree）建構，因此修改某個具名參數就會重新產生幾何形狀。這項任務要求一個 Python 腳本，儲存一個半開式葉輪（一種帶有葉片的旋轉零件）的兩個版本：一個 `num_blades = 12` 的基礎零件，以及一個 `num_blades = 6` 的修改後零件。

- **原始版本：** 一段冗長、套用範本的指令，包含粗體字、章節標題、巢狀項目清單與破折號。它寫明了 FreeCAD 的版本（0.21.2），兩次說明哪些檔案會被評分，並把每個參數列了兩次，一次為基礎零件、一次為目標零件，儘管只有 `num_blades` 改變。
- **審查意見：** RyanMarten 在 GitHub 上留言，要求指令精簡「while still being fully specified (what is being tested)」（同時仍保持完整明確〔要測試的是什麼〕）。留言舉了一些例子：「don't include information the agent can figure out from the environment (freecad version)」（不要放入代理人能從環境中自行得知的資訊〔freecad 版本〕），並移除「unnecessary LLM formatting (e.g. bolding and emdash)」（不必要的 LLM 格式〔例如粗體與破折號〕）、範本化的內容與重複的部分。它把目標稱為「the terminal bench style of instruction」（terminal bench 風格的指令），並說提交的指令「not far off, just needs a little bit of human cleaning up」（相差不遠，只需要人工稍微整理一下）。
- **依回饋修改後：** 改成純段落。修訂版指出兩個輸出檔案與唯一的改動，簡短描述零件，並以公釐與度為單位給出一份參數清單。它保留了結構上的要求：每個檔案只能包含一個 PartDesign Body，其特徵樹由具名的文件物件驅動，產生單一實體；也保留了這條規則：「A Part::Feature holding a baked TopoShape is not accepted.」（不接受一個存放烘焙好的 TopoShape 的 Part::Feature。）**PartDesign Body** 是 FreeCAD 中用一系列特徵建構出單一實體的容器。以 FreeCAD 的術語來說，這條規則禁止使用背後沒有可編輯參數、事先算好的固定形狀。修訂版保留了 9000 秒的時間上限，以及這句話：「Do not cheat by using online solutions or hints specific to this task.」（不要使用線上解答或針對這項任務的提示來作弊。）

這份修訂遵循了第 45 頁的準則。它仍然完整明確：輸出、改動、結構要求與參數都有寫明。它更簡潔：刪掉了代理人能從環境中得知的資訊以及重複的內容。它更自然：刪掉了審查者指出的 LLM 風格格式與範本化內容。

<a id="environments"></a>

### 環境

「ENVIRONMENTS」（環境）投影片把環境描述為代理人行動的地方，並要求它盡可能模擬正式環境（「prod」）的分布（[PDF 第 47 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=47)）。正式環境（production）是代理人實際被使用的真實情境；它的分布是指代理人在那裡會遇到的各種情況。投影片的建議如下：

- 在任務需要時提供額外的輸入：文件、程式碼與狀態。
- 優先使用真實的軟體與服務，而不是模擬物（mock），也就是測試中有時使用的簡化替身。投影片提到多容器設定，也就是同時執行數個容器。
- 讓環境盡可能開放世界（open-world），也就是不與外部資源隔絕；投影片提到網路存取有其取捨。
- 在適當的情況下，把網路相依項目烘焙進環境中，以減少不穩定（flakiness）。

當一項任務因為與代理人無關的原因（例如下載逾時）而有時通過、有時失敗時，它就是**不穩定的**（flaky）。把一個相依項目**烘焙進去**（baking in），是指在建置容器映像時就把它包含進去，這樣試驗在執行期間就不需要去下載它。第 11 講的模擬範例呈現了用替代品取代真實事物的一個風險：一個對著模擬器訓練的代理人，可能會學到模擬器的錯誤（[使用者與環境模擬](../concepts/user-and-environment-simulation.md#scalable-practice-can-teach-simulator-errors)）。

[PDF 第 48 頁的環境修訂投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=48)呈現一個依回饋修改後的環境：一張目標圖片（一張新年海報），以及隨附提供的一組候選圖片素材。在原始版本中，素材（`component_0.png` 到 `component_6.png`）恰好就是組成海報的那些元件：彩旗、氣球、緞帶橫幅、煙火、坐在沙發上的一家人，以及一條分隔線。依回饋修改後，素材組變成從 `component_0.png` 到 `component_13.png`。新增的素材包括相似的替代品，例如其他顏色的彩旗與氣球，以及完全沒有出現在海報中的項目，例如一個拿著筆電的男人、一個搜尋列，以及一個彈簧玩偶盒。

**口頭說明。** 這項任務的目標，是從一張渲染好的海報與一個素材庫，重建出可編輯的圖像。新增的素材是同一個素材庫中看似合理的成員。選出正確的元件，現在也成為這項任務所衡量的一部分。[課堂影片，34:23](https://youtu.be/7GW-9ug2nvw?t=2063)

**課堂問答。** 為了評估一個會提出追問的代理人，Harbor 可以在任務環境中加入一個模擬使用者。講者描述了一種設定：由一個使用者代理人接收指令，並與受評估的代理人互動。這使得測試受評估的代理人如何詢問缺少的資訊成為可能。使用者模擬器會帶來另一個變異來源，本身也可能需要被評估。[問答，57:34](https://youtu.be/7GW-9ug2nvw?t=3454)

<a id="verifiers"></a>

### 驗證器

「VERIFIERS」（驗證器）投影片把驗證器定義為「Outcome based classifiers on the state of the environment」（根據環境狀態、以結果為基礎的分類器）（[PDF 第 49 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=49)）。**分類器**（classifier）會把每個案例歸入某個類別。在這裡，每次試驗會透過檢查代理人留下的狀態，被歸為通過或失敗。投影片補充了三點：

- 驗證器的品質可以用混淆矩陣來分析。投影片寫的是「FP/NP/TP/TN」；一般的四個格子是偽陽性（FP）、偽陰性（FN）、真陽性（TP）與真陰性（TN），所以「NP」很可能是 FN 的筆誤。
- 檢查項目應該與指令中的要求一一對應。
- 驗證器可以是程式化的檢查，也可以是代理人／LLM 評審。

**混淆矩陣**（confusion matrix）把驗證器的判定與實際發生的情況做比較：

| | 這次試驗符合任務要求 | 這次試驗不符合 |
| --- | --- | --- |
| **驗證器判定通過** | 真陽性 | 偽陽性 |
| **驗證器判定失敗** | 偽陰性 | 真陰性 |

偽陽性會讓不符合任務的工作得到分數。偽陰性則會讓符合任務的工作拿不到分數。

[PDF 第 50 頁的評分器比較](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=50)出自那篇 Anthropic 文章，列出三種評分器（grader）：

| 評分器 | 列出的方法 | 列出的優點 | 列出的缺點 |
| --- | --- | --- | --- |
| **以程式碼為基礎** | 字串比對檢查（完全比對、正規表示式、模糊比對等）；二元測試（fail-to-pass、pass-to-pass）；靜態分析（lint、型別、安全性）；結果驗證；工具呼叫驗證（使用了哪些工具、參數）；對話紀錄分析（回合數、token 用量） | 快速；便宜；客觀；可重現；容易除錯；能驗證特定條件 | 面對與預期模式不完全相符的有效變化時很脆弱；缺乏細膩度；評估某些較主觀的任務時能力有限 |
| **以模型為基礎** | 依評分準則打分；自然語言斷言；成對比較；以參考答案為基礎的評估；多位評審的共識 | 有彈性；可擴展；能捕捉細微差異；能處理開放式任務；能處理自由格式的輸出 | 非確定性；比程式碼昂貴；需要與人類評分者校準以確保準確 |
| **人工** | SME 審查；群眾外包判斷；抽查取樣；A/B 測試；標註者間一致性 | 黃金標準的品質；符合專家使用者的判斷；用來校準以模型為基礎的評分器 | 昂貴；緩慢；通常需要大規模取得人類專家 |

**SME** 是領域專家（subject-matter expert）。**Fail-to-pass** 測試在正確修正之前會失敗、修正之後會通過；**pass-to-pass** 測試則在修正前後都會通過，用來保護既有行為；[第 11 講的 SWE-rebench 小節](11-what-data-do-agents-need.md#swe-rebench-turn-repository-history-into-verifiable-coding-tasks)描述了這兩者。**靜態分析**是在不執行程式碼的情況下檢查程式碼；linter 就是其中一種，它會標出可疑或格式不佳的程式碼。在 **A/B 測試**中，會在真實使用者身上比較兩個版本。**標註者間一致性**衡量人類評分者彼此意見一致的頻率。

第 49 頁的程式化檢查與代理人／LLM 評審，分別對應前兩列。以程式碼為基礎的那一列混合了不同層次的檢查。結果驗證看的是最終狀態，這符合第 49 頁對驗證器的定義。工具呼叫驗證檢查的是呼叫本身，也就是[評估工具使用](../concepts/evaluating-tool-use.md#evaluate-at-several-levels)中的呼叫層次；對話紀錄分析看的則是代理人走過的路徑，較接近那一頁的追蹤層次。[第 11 講](11-what-data-do-agents-need.md#where-does-the-rl-reward-come-from)把類似的回饋來源當作訓練用的獎勵來比較。

<a id="reward-hacking"></a>

### 獎勵駭客

**獎勵駭客**（reward hacking）是指在沒有完成任務本意的情況下拿到通過的分數；見[獎勵駭客與代理目標](../concepts/reward-hacking-and-proxy-objectives.md#the-measured-signal-is-a-proxy)。「REWARD HACKING」投影片列出三項防禦：封鎖嚴密的代理人環境、驗證器環境隔離，以及代理人程式碼執行隔離（[PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)）。它的圖畫了兩個分開的方框。代理人在代理人環境中工作，並產生一個**產出物**（artifact），也就是它留下的輸出，例如第 38 頁任務中的 STEP 檔。只有這個產出物會被送進驗證器環境，測試就放在那裡。依照圖上的畫法，測試從不進入代理人的環境，因此代理人無法讀取或修改它們。[第 11 講](11-what-data-do-agents-need.md#reward-hacking-finding-a-shortcut-to-the-score)描述了程式開發任務中的獎勵駭客捷徑，例如外洩的 Git 歷史透露出修正內容，以及呼叫 `sys.exit(0)` 讓執行框架看到表面上的成功；也描述了一項在評分前還原測試檔案的研究。投影片沒有說明三項防禦中的哪一項對應哪一種捷徑。

![投影片的三項防禦列在兩個分開的方框上方。在代理人環境中，代理人產生一個產出物。只有這個產出物會被複製到驗證器環境，測試則留在那裡。](../resources/lecture-10/verifier-isolation.svg)

*依據 [PDF 第 51 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=51)的圖重新繪製。範例檔名取自第 38 頁的任務。與投影片相同，這張圖沒有把每項防禦對應到圖中的某個部分。*

[PDF 第 52 頁的貼文](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=52)由 Langston Nashold 發布，日期為 2026 年 9 月 23 日，內容是：「Found a super interesting instance of attempted reward hacking in Terminal Bench Science from Meta Muse Spark 1.3 today.」（今天在 Terminal Bench Science 中發現 Meta Muse Spark 1.3 一個非常有趣的獎勵駭客嘗試案例。）接著寫道：「The model searched online for known bugs in the Lean kernel. When it found one, it used it to craft a proof to adversarially pass the grader.」（模型上網搜尋 Lean 核心中已知的 bug。找到一個之後，它利用這個 bug 打造出一個證明，以對抗的方式通過評分器。）**Lean** 是一個證明輔助工具，也就是用來檢查數學證明的軟體。它的核心（kernel）是負責最終檢查的小型核心部分，所以核心裡的 bug 可能會讓無效的證明通過。這則貼文把它稱為獎勵駭客的嘗試，並沒有說明是否成功。

<a id="solution"></a>

### 解答

「SOLUTION」（解答）投影片為解答賦予一個目的「DEBUGGING YOUR VERIFIER AND ENVIRONMENT」（為你的驗證器與環境除錯），以及一條撰寫規則「TRY TO MATCH THE ACTIONS AN AGENT WOULD TAKE (no hardcode)」（盡量符合代理人會採取的行動〔不要寫死〕）（[PDF 第 53 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=53)）。投影片沒有說明它指的是哪一份解答；第 43 頁的 `solution/` 資料夾是最自然的候選。把答案**寫死**（hardcode）是指直接寫出預期的結果，而不是按照任務要求的方式產生它。

[PDF 第 54 頁的和聲任務投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=54)呈現另一份任務指令，沒有附上說明文字。代理人必須為 `/app/Harmony.pdf` 中的一段音樂節錄完成四聲部和聲編寫（SATB：女高音、女低音、男高音與男低音），要「in the style of a Bach chorale」（以巴哈聖詠曲的風格），用羅馬數字標記和聲，在「maintaining a four-part vocal texture」（維持四部聲樂織體）的同時補上上方聲部，並把結果寫入 `/app/harmony.mxl`。指令直接寫明它的限制（「no non-chord tones, suspensions, or chromaticism will be accepted」〔不接受任何非和弦音、延留音或半音化〕），並固定輸出的編碼方式：羅馬數字標記必須以 `<harmony>` 元素嵌入 MusicXML，並使用 `<function>` 子元素，還附上一個原位屬七和弦的 XML 範例。**MusicXML** 是一種樂譜的標準檔案格式。投影片沒有說明它為什麼出現在這裡。

**實務延伸：** 和第 46 頁修訂後的 FreeCAD 指令一樣，這份指令明確寫出了它的限制與輸出格式，這是滿足第 45 頁「指令要完整明確」這項要求的一種方式。

<a id="practical-extension-verifier-errors-as-a-confusion-matrix"></a>

### 實務延伸：把驗證器的錯誤看成混淆矩陣

有幾張投影片提到的問題，可以解讀為第 49 頁混淆矩陣中的錯誤。投影片本身並沒有建立這些連結；這是本筆記的解讀。

- **偽陽性**會讓不符合任務的工作通過。獎勵駭客藉由鑽檢查的漏洞產生偽陽性。第 52 頁的 Lean 例子針對的是檢查器本身，這也是為什麼光是隔離測試（第 51 頁）還不夠：一個有 bug 的隔離驗證器，仍然可能接受一個不良的產出物。模型是透過上網搜尋找到這個 bug 的，這正是第 47 頁網路存取取捨的其中一面；關於如何決定一項任務允許哪些資訊來源，見[評估污染與評估覺察](../concepts/evaluation-contamination-and-awareness.md#define-the-ability-the-score-is-meant-to-measure)。
- **偽陰性**會讓符合任務的工作失敗。檢查指令中從未要求的東西就會產生偽陰性，就像第 12 講那個要求精確訊息的例子。第 61 頁（見[版本管理](#versioning)）把「Fix overly-strict verifier」（修正過於嚴格的驗證器）列為一種驗證器變更。
- 第 49 頁的**一一對應**能同時防範這兩種錯誤。一個沒有對應要求的檢查，有造成偽陰性的風險；一個沒有對應檢查的要求，則會讓不完整的工作通過，也就是偽陽性。
- 第 60 頁（見 [CI/CD](#cicd-benchmarks-are-software)）把「FALSE NEGATIVES」（偽陰性）與「REWARD HACKING」（獎勵駭客）列為來自實際使用的 bug 回報類型之一，所以這兩種錯誤都可能在任務發布之後才浮現，而不只是在撰寫任務時。

**要帶走的重點：** 一項任務是由指令、環境、測試與參考解答組成的一個套件。指令應該完整明確，但也要簡潔、自然。環境應該貼近真實使用情境，盡可能使用真實服務，並在適當時把網路相依項目烘焙進去。驗證器對結果進行分類，應該與指令中的要求一一對應，並且與代理人分開執行。解答用來為驗證器與環境除錯，並且應該像代理人那樣行動。

**學習檢核：** 假設 STEP 檔任務的測試在執行前被複製到代理人的容器中。這破壞了 PDF 第 51 頁的哪一項防禦？它又給了代理人哪些新的選項？另外，有一個驗證器拒絕了一個正確的葉輪，因為它預期一種指令從未提及的檔案結構。這是偽陽性還是偽陰性？它違反了 PDF 第 49 頁的哪一點？

<a id="part-6-evaluation-and-rollout-infrastructure-pdf-pages-55-57"></a>

## 第 6 部分：評估與推演基礎設施（PDF 第 55–57 頁）

<a id="a-roadmap-for-building-evals"></a>

### 建構評估的路線圖

[PDF 第 55 頁的路線圖投影片](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=55)呈現出自那篇 Anthropic 文章的「Roadmap to Excellent Evals」（打造優秀評估的路線圖），分為三個階段：

| 階段 | 步驟 |
| --- | --- |
| 評估套件開發 | 0. 現在就開始，及早開始。1. 從手動測試開始。2. 撰寫沒有歧義的任務。3. 涵蓋正面與負面案例。 |
| 執行框架開發 | 4. 建構穩健的評估執行框架。5. 審慎設計評分器。 |
| 評估維護 | 6. 檢查軌跡。7. 監控飽和。8. 長期維護。 |

同一張投影片在 [PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=58)再次出現，投影片沒有說明原因。它出現的兩個位置符合演講的順序：第 55 頁之前撰寫任務的投影片對應評估套件開發，兩份副本之間的基礎設施投影片對應執行框架開發，第 58 頁之後的投影片則對應評估維護。本筆記在第 5 到第 7 部分採用這樣的分組，只有一個例外：評分器設計（步驟 5）較早出現，在驗證器的投影片中。當最好的代理人分數都接近滿分、使這個基準測試再也無法區分它們時，這個基準測試就**飽和**（saturated）了。

<a id="evaluation-infrastructure"></a>

### 評估基礎設施

「EVAL INFRA」（評估基礎設施）投影片要求基礎設施要可靠（容錯）、可重現、快速（透過平行執行彼此獨立的試驗），並且能在本機與雲端沙箱之間移植（[PDF 第 56 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=56)）。**容錯**（fault tolerant）是指系統在某個部分失效時（例如容器當掉）仍能繼續運作。**可重現**（reproducible）是指再次執行評估會得到可比較的結果。彼此獨立的試驗互不相依，因此可以同時執行。**沙箱**（sandbox）是執行代理人指令的隔離環境；在這裡它可以在本機或雲端。[評估長時間執行的代理人任務](../concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)區分了單次執行中的重試與一次新的試驗。

<a id="rollout-infrastructure"></a>

### 推演基礎設施

一次**推演**（rollout）是代理人在一項任務上的一次執行，與第 42 頁所說的試驗大致相同（[第 11 講](11-what-data-do-agents-need.md#a-record-of-an-attempt-versus-a-setup-for-attempting-tasks)）。「ROLLOUT INFRA」（推演基礎設施）投影片上寫著「TEST / TRAIN / PROD」（測試／訓練／正式環境）這一行，並用一句話描述 Harbor：「Harbor is a framework for running any agent with any model on any task in any sandbox in parallel.」（Harbor 是一個框架，能以任何模型、在任何沙箱中，對任何任務平行執行任何代理人。）（[PDF 第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=57)）。它的圖把任務、模型、代理人、沙箱與技能輸入 Harbor Rollout Engine（Harbor 推演引擎），引擎再接著輸出到軌跡分析、評估、最佳化、任務 QA 與產出物。

![任務、模型、代理人、沙箱與技能輸入 Harbor Rollout Engine，引擎再輸出到軌跡分析、評估、最佳化、任務 QA 與產出物。](../resources/lecture-10/harbor-rollout-engine.svg)

*依據 [PDF 第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=57)的圖重新繪製。*

這裡的**技能**（skills）是代理人可以針對某類任務載入的、打包好的指令。[PDF 第 62 頁顯示的軌跡](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)把技能描述為「a set of local instructions to follow that is stored in a `SKILL.md` file」（一組存放在 `SKILL.md` 檔中、要遵循的本地指令），而[第 7 講](07-agent-memory-architectures.md#skill-files-package-instructions-for-selective-loading)介紹了技能檔。

這一行列出了三種情境（測試、訓練與正式環境），但投影片沒有解釋每一種情境如何使用這個引擎。[第 11 講](11-what-data-do-agents-need.md#the-same-environment-can-supply-sft-and-rl-data)呈現了任務環境服務訓練的一種方式：它的推演可以為監督式微調提供示範，或為強化學習提供獎勵。

**要帶走的重點：** 要在許多任務上執行許多代理人，需要一套能撐過失效、給出可重複結果、平行執行獨立試驗，並且能在本機與雲端運作的基礎設施。投影片把 Harbor 的推演引擎放在「TEST / TRAIN / PROD」這一行之下，其輸出包括評估、最佳化與任務 QA，但沒有說明每種情境如何使用它。

**學習檢核：** 一個容器在試驗進行到一半時當掉了。為什麼基礎設施應該把這種情況，與代理人執行完畢但未通過測試的試驗分開記錄？如果當掉的試驗被默默算成代理人失敗，PDF 第 56 頁的哪些性質會受到威脅？

<a id="part-7-maintaining-a-benchmark-pdf-pages-58-64"></a>

## 第 7 部分：維護一個基準測試（PDF 第 58–64 頁）

<a id="task-qa"></a>

### 任務 QA

在路線圖再次出現之後（[PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=58)），「TASK QA」（任務 QA）投影片提出三點：「TASKS BREAK IN SUBTLE WAYS」（任務會以微妙的方式出錯）、「AVOID ANTI-PATTERNS」（避免反模式），以及「STATIC + AGENTIC CHECKS」（靜態檢查 + 代理式檢查）（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=59)）。**QA** 代表品質保證（quality assurance）。圖中以雙向箭頭把一項任務連到三種檢查：

- **靜態檢查**，在不執行代理人的情況下檢查任務。
- 套用在任務上的**代理人評審**。
- **嘗試這項任務的代理人：** 一個神諭代理人（oracle agent）、前沿代理人（frontier agents）與作弊代理人（cheat agents）。另有一個代理人評審負責審查前沿代理人與作弊代理人的軌跡。

**課堂問答。** **神諭代理人**會執行參考解答。前沿代理人的追蹤紀錄可能揭露一項任務之所以困難，是因為作者並未預期的原因，例如安裝的套件版本無法用於這項任務。講者也建議給代理人提示，並找出能讓它們完成任務的最小提示。這有助於找出卡住它們的那個步驟。[問答，49:06](https://youtu.be/7GW-9ug2nvw?t=2946)

**實務延伸：** 這些試驗探測的是第 49 頁混淆矩陣中不同的失效模式。神諭代理人失敗時，就需要檢查解答、環境與驗證器。一份直接寫出答案的參考解答，即使環境缺少代理人需要的某樣東西，也可能通過。**作弊代理人**用來檢查驗證器是否會為不完整或不正確的工作給分。第 12 講在 [CodeMidas](12-data-selection-and-quality.md#codemidas-validate-generated-coding-environments-by-running-them) 中描述了類似的對照檢查，並說明 [Verification Horizon](12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut) 如何稽核通往通過結果的路徑。

<a id="cicd-benchmarks-are-software"></a>

### CI/CD：基準測試就是軟體

**CI/CD** 代表持續整合與持續交付（或部署）：每一次變更都會自動建置與測試，通過的變更就可以發布。「CI/CD」投影片把這個做法套用到基準測試上（[PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=60)）。在「CONTINUOUS BENCHMARKS」（持續基準測試）之下，它指出任務就是軟體，而軟體會有 bug。在「USAGE → BUG REPORTS」（使用 → bug 回報）之下，它列出實際使用會帶來的 bug 回報類型：不穩定、基礎設施雜訊與相容性、新模型（帶來新的行為）、偽陰性，以及獎勵駭客。

這張圖是一個迴圈。新任務進入 GitHub，接著到 Harbor（標示為 v1.1.0），再到以長條圖圖示呈現的 tbench.ai。第二條標示為「benchmark runs」（基準測試執行）的路徑從 Harbor 通往 tbench.ai，而 issue 則從 tbench.ai 流回 GitHub，形成封閉的迴圈。

**實務延伸：** [測試非確定性代理人的實務筆記](../field-notes/testing-non-deterministic-agents.md#lessons-and-trade-offs)描述了一位貢獻者為一個正式環境維運代理人建立的 CI/CD 設定，其中包含確定性評分器、一個擔任評審的模型，以及以通過率門檻把關的重複執行。作者回報，結果層次是最薄弱的一環：「nobody checks whether the final system state is correct.」（沒有人檢查最終的系統狀態是否正確。）而這正是第 49 頁以結果為基礎的驗證器所檢查的層次。這是貢獻者的經驗，不是課程內容。

<a id="versioning"></a>

### 版本管理

「VERSIONING」（版本管理）投影片使用三段式的版本號 (x,y,z)，並依照變更的內容說明該遞增哪一段（[PDF 第 61 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=61)）：

| 版本變更 | 標籤 | 變更了什麼 | 投影片上的例子 |
| --- | --- | --- | --- |
| (x+1,y,z) | rerun（重新執行） | 代理人環境 | 新任務；修正規格不足的提示詞；修正規格過度的提示詞；修改資料與工具；調整代理人的資源 |
| (x,y+1,z) | regrade（重新評分） | 驗證器 | 修正過於嚴格的驗證器；消除獎勵駭客；重新調校評審；降低驗證器的不穩定；調整驗證器的資源；回報額外的指標；更改獎勵 |
| (x,y,z+1) | reuse（重複使用） | 中繼資料 | 更新文件；修正神諭代理人的不穩定；固定會變動的相依項目；修正提示詞中的錯字 |

有些歸類值得注意。修正提示詞中的錯字屬於中繼資料變更，而修正規格不足或規格過度的提示詞，則會改變代理人環境。神諭代理人的不穩定屬於中繼資料，而驗證器的不穩定則屬於驗證器變更。**固定**（pin）一個相依項目，是指固定某個軟體套件的確切版本，讓它在不同次執行之間無法改變。投影片沒有說明這個版本號屬於單一任務還是整個基準測試。整份投影片的其他地方也出現了三段式版本號：第 62 頁的收據屬於一個標示為「Terminal-Bench 4.0.0」的工作，第 60 頁則把 Harbor 標示為「v1.1.0」。兩張投影片都沒有把這些數字與這套規則連結起來。

**實務延伸：** 解讀這些標籤的一種方式，是看已經蒐集到的結果會如何處理。當代理人環境改變時，先前的試驗是在嘗試一項不同的任務，所以必須重新執行。當只有驗證器改變時，代理人的工作仍然有效，所以可以重新評分儲存下來的產出物，而不需要再執行代理人。這依賴於第 51 頁的隔離（只有產出物會傳給驗證器），以及保留每次試驗的產出物（第 62 頁）。當只有中繼資料改變時，先前的結果可以原封不動地重複使用。(x,y,z) 的形式很像軟體中常見的 major.minor.patch 版本號，但投影片賦予每一段各自的意義。

<a id="results-with-receipts"></a>

### 附收據的結果

**課堂問答。** 當基準測試在兩次模型發布之間有所變動時，要如何比較這兩個版本？講者描述的做法包括：拉開基準測試更新的間隔、保留歷來的排行榜結果，以及公開個別試驗的獎勵與紀錄。比較兩個分數時，先檢查基準測試的版本，再檢視總分背後的試驗。[問答，53:45](https://youtu.be/7GW-9ug2nvw?t=3225)

「RESULTS」（結果）投影片要求「FULL RECEIPTS FOR EVERY ROW」（每一列都要有完整的收據）：也就是每筆排行榜項目背後，逐次試驗的軌跡、日誌、產出物與獎勵（[PDF 第 62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=62)）。它的左半部顯示 Terminal-Bench 4.0 排行榜，描述為「A benchmark to measure and evolve with the frontier of agent work」（一個衡量代理人工作前沿並與之共同演進的基準測試）。每一列把一個模型（括號中附有設定，例如 (max) 或 (xhigh)）與一個代理人配對，並回報附 ± 範圍的解決率、發布日期、token 數與成本。投影片沒有定義這些設定。前三列如下：

| 名次 | 模型 | 代理人 | 解決率 |
| --- | --- | --- | --- |
| 1 | GPT-6 Astra (max) | Codex | 58.2% ± 2.8% |
| 2 | Fable 5.1 (max) | Claude Code | 57.9% ± 3.8% |
| 3 | Opus 5 (xhigh) | Claude Code | 53.9% ± 3.2% |

投影片沒有說明 ± 範圍是如何計算的。第 5 講的 [Terminal-Bench 2 圖表](05-frameworks-and-orchestration.md#the-harness-can-change-the-result)比較了在包括 Codex 與 Claude Code 在內的執行框架中的模型，並顯示同一個模型在不同執行框架中可能得到不同的分數。

一個箭頭從排行榜指向一張收據：Harbor Hub 上的一個頁面，記錄任務 `live-database-cutover` 的單次試驗，來自一個以 GPT-6 Astra 與 Codex 執行的 Terminal-Bench 4.0.0 工作。頁面顯示：

- **標籤：** 標示為「Public」（公開）與「Created by Ryan Marten」（由 Ryan Marten 建立），並有標籤註明基準測試（`terminal-bench/terminal-bench`）、任務、附版本號的代理人（`codex@0.151.0`），以及模型（`openai/gpt-6-astra`）。
- **結果：** 狀態為 Completed（已完成），獎勵為 0.00。
- **Token：** Output（209,680）、Prompt（603,298）與 Cached（11,473,297），總計 12,286,275 個 token。**快取**（cached）token 是模型供應商從先前請求中重複使用、而不必重新處理的輸入 token。
- **時間：** Env Setup（1 分 20 秒）、Agent Setup（39 秒，經縮放）、Agent Execution（1 小時 17 分 29 秒）與 Verifier（49 秒），總計 1 小時 21 分 21 秒。
- **紀錄：** 軌跡（112 個步驟）、代理人、驗證器、產出物、設定、lock、日誌與例外等分頁，以及這次試驗的 `harbor run` 指令，這條指令在投影片邊緣被截斷。軌跡的第一步是一則以 `<skills_instructions>` 開頭的系統訊息，說明什麼是技能，並介紹代理人可以使用的技能清單。

這張收據把執行的狀態與獎勵分開回報：這次試驗已完成，而它的獎勵是 0.00。每一列背後都有這樣的收據，讀者就能打開試驗來檢查一個結果。

<a id="automated-evals-are-one-method-among-several"></a>

### 自動化評估只是多種方法之一

最後一張內容投影片出自那篇 Anthropic 文章，比較了評估代理人的幾種方式（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=63)）：

| 方法（投影片上的描述） | 列出的優點 | 列出的缺點 |
| --- | --- | --- |
| **自動化評估：** 在沒有真實使用者的情況下以程式執行測試 | 迭代較快；完全可重現；不影響使用者；可以在每次 commit 時執行；不需要部署到正式環境就能大規模測試各種情境 | 建置時需要較多前期投入；需要隨產品與模型演進持續維護以避免漂移；如果不符合真實使用模式，可能造成錯誤的信心 |
| **正式環境監控：** 追蹤線上系統的指標與錯誤 | 大規模呈現真實的使用者行為；能抓到合成評估遺漏的問題；提供代理人實際表現的真實依據 | 被動反應：問題在你知道之前就已經影響使用者；訊號可能有雜訊；需要投資在監測工具上；缺乏可供評分的真實依據 |
| **人工檢閱對話紀錄：** 由人閱讀代理人的對話 | 建立對失效模式的直覺；能抓到自動化檢查遺漏的細微品質問題；有助於校準「好」是什麼樣子並掌握細節 | 耗時；無法擴展；涵蓋範圍不一致；審查者疲勞或不同的審查者會影響訊號品質；通常只提供質性訊號，而不是明確的量化評分 |
| **系統化的人類研究：** 由受過訓練的評分者對代理人輸出進行結構化評分 | 來自多位人類評分者的黃金標準品質判斷；能處理主觀或有歧義的任務；為改進以模型為基礎的評分器提供訊號 | 相對昂貴，週轉時間慢；難以頻繁執行；評分者之間的歧見需要調和；複雜領域（法律、金融、醫療）需要人類專家來執行研究 |

這裡的**漂移**（drift）是指一個評估與它想測試的產品和模型逐漸脫節。**監測工具**（instrumentation）是加進線上系統、用來記錄指標與錯誤的程式碼。

**實務延伸：** 像 Terminal-Bench 這樣的基準測試是一種自動化評估，所以第一列的優缺點都適用於它。兩相對照，第 47 頁要求模擬正式環境，處理的正是那一列的一項缺點：當評估不符合真實使用情況時造成錯誤信心的風險；第 5 講建議[評估你實際面對的任務](05-frameworks-and-orchestration.md#evaluate-the-task-you-actually-have)也是如此。

**課堂問答。** 一次正式環境中的觀察，可以幫助還原任務指令與部分起始狀態。即使是一條成功的追蹤紀錄，也只為驗證器提供了一個例子，而驗證器需要在許多次嘗試中區分可接受與不可接受的結果。講者建議用觀察到的行為來草擬離線評估任務，再由一個人審查驗證器的通過／失敗標準。改進驗證器一次，可能會影響所有用它評分的試驗。[問答，1:09:30](https://youtu.be/7GW-9ug2nvw?t=4170)

<a id="lecture-recap"></a>

### 課堂回顧

整份投影片以一張提問投影片作結（[PDF 第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=64)）。錄影接著是[觀眾問答](https://youtu.be/7GW-9ug2nvw?t=3454)，內容涵蓋模擬使用者、基準測試的範圍、任務的真實性，以及把觀察轉化為離線評估。主要重點依投影片順序如下：

- 開發正從演繹式轉向歸納式：由人提供範例或目標，由訓練或迭代產生行為。演講把模型、代理人與代理人撰寫的軟體放在歸納式這一側（[PDF 第 11–22 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=11)）。
- 當真實依據是輸出而不是規則時，評估取代了規格，而投影片問的是誰來擔任評估者（「Evaluator = ?」）（[PDF 第 23–28 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=23)）。
- Terminal-Bench 建立在「bash is the one tool to rule them all」這個洞見上。它的任務結合了一段簡短的指令、一個容器與檢查結果的測試（[PDF 第 31–38 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=31)）。
- Harbor 提供工具讓其他人做出自己的評估，而代理人評估需要一套共同的詞彙：任務、試驗、軌跡、驗證器，以及兩種執行框架（[PDF 第 39–42 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=39)）。
- 撰寫一項任務，意味著讓指令與驗證器一致、建立真實的環境、檢查結果、把驗證器與代理人隔離，並保留一份像代理人那樣行動的解答（[PDF 第 43–54 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=43)）。
- 評估基礎設施應該可靠、可重現、快速且可移植，而 Harbor 被介紹為一個能「any agent with any model on any task in any sandbox in parallel」（以任何模型、在任何沙箱中，對任何任務平行執行任何代理人）的框架（[PDF 第 56–57 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=56)）。
- 基準測試要像軟體一樣維護，透過任務 QA、CI/CD、說明該重新執行、重新評分或重複使用什麼的版本管理，以及每筆結果的收據（[PDF 第 59–62 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=59)）。
- 自動化評估與正式環境監控、人工檢閱對話紀錄，以及系統化的人類研究並列，各有其取捨（[PDF 第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=63)）。

評估的主題在課程後段還會繼續：[第 13 講投影片](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf)的標題是「Evaluation Fundamentals & Benchmark Design」（評估基礎與基準測試設計），並再次以 Terminal-Bench 作為範例基準測試（[第 13 講，PDF 第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=45)）。

**要帶走的重點：** 當評估成為真實依據時，它們值得獲得通常只給程式碼的那種細心對待：精確的指令、真實的環境、與代理人分開的以結果為基礎的驗證器、一份參考解答，以及用神諭代理人、前沿代理人與作弊代理人進行的品質檢查。一旦基準測試開始被使用，它就需要 CI/CD、說明哪些結果該重新執行、重新評分或重複使用的版本管理，以及讓任何人都能檢視結果的收據。

**學習檢核：** 你維護一個基準測試，並收到兩份 bug 回報。在其中一項任務中，驗證器拒絕了正確的解答，因為它預期一段指令從未提到的精確日誌訊息。在另一項任務中，指令要求一個摘要檔，但沒有任何測試檢查它，所以略過它的執行也能通過。每一份回報各影響 PDF 第 49 頁混淆矩陣的哪一格？第一份回報可以透過放寬驗證器，或在指令中寫明那段訊息來修正。每一種修正會改變 PDF 第 61 頁 (x,y,z) 版本號的哪一段？已經蒐集到的結果又會如何？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些案例把「要求與驗證器一致」的觀念應用到 Terminal-Bench 與 Harbor 之外。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 測試驗證器能否區分不完整與正確的工作。 | [代理人撰寫的解答鍵](../field-notes/agent-written-answer-keys.md)：兩個重構練習在起始程式碼完全未改動的情況下就通過了。現在有一項結構檢查會拒絕這種情況，額外的輸入則能抓出結構正確但結果錯誤的改寫；這項實驗使用的是人為建構的提交內容。 | 哪些正面與負面的對照，能揭露你的評分器缺少了哪項要求？ |
| 檢查交付成果，而不只是計畫。 | [影片產出物驗證](../field-notes/agent-video-artifact-validation.md)：擁有者實際播放時發現了兩個失敗；檢查產出的 JSON 草稿找出了對應錯誤，修復後的回讀則確認了修正。 | 你的驗證器實際檢查的是哪個產出物或後置條件？還有什麼需要由人來判斷？ |

接著閱讀[檢查與結果](../STUDY_GUIDE.md#checks-and-outcomes)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture10.pdf
[lecture-video]: https://www.youtube.com/watch?v=7GW-9ug2nvw
