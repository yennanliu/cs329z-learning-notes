<!-- translated-from: concepts/self-improving-systems.md @ 4560ae04dc15a59433f6de1256e0b37f803b6675 -->
<a id="self-improving-systems"></a>

# 自我改進的系統

**課程來源：** [第 9 講：以代理人進行最佳化](../lectures/09-optimization.md#part-4-optimization-with-agents-pdf-pages-105-116) | [PDF 第 105–116 頁](https://web.stanford.edu/class/cs329z/slides/lecture09.pdf#page=105)。**另見：** [第 18 講：從執行框架設計到遞迴式自我改進](../lectures/18-coding-and-software-agents.md#part-4-coding-agents-and-harness-design-pdf-pages-51-73)（口頭說明）。

**這裡有哪些是補充內容：** 關於 Gödel machine、STOP、ADAS、Darwin Gödel Machine 論文中的幻覺案例研究，以及後續研究的各節，取材自所引用的論文，而不是課程投影片。這些段落標示為**課程之外**。問題與檢查清單是我們自己的綜合整理。

<a id="the-question"></a>

## 問題

當一個系統被稱為「自我改進」（self-improving）時，它實際上改變了什麼、什麼保持固定，又是誰決定這個改變算是一種改進？

<a id="self-improving-names-several-different-loops"></a>

## 「自我改進」指的是好幾種不同的迴圈

這個說法被用在會改變非常不同東西的系統上。依照被編輯的對象來分類一項主張，通常比標籤本身更能說明問題。

| 迴圈改變的是什麼 | 課程中的例子 | 什麼保持固定 |
| --- | --- | --- |
| **帶進下一次嘗試的文字** | Reflexion 儲存從一次失敗嘗試中寫下的教訓（[以回饋為依據的修正](feedback-grounded-revision.md)）。 | 模型權重、執行框架程式碼，以及評估者。 |
| **程序的函式庫** | Voyager 的技能函式庫與 Agent Workflow Memory（[學習與重複使用程序](learning-and-reusing-procedures.md)）。 | 模型權重，以及決定何時儲存或檢索的迴圈。 |
| **可重複使用程式的提示詞** | GEPA 與 MIPROv2 搜尋指示與示範（[反思式提示詞最佳化](reflective-prompt-optimization.md)）。 | 權重、程式結構與評估指標。 |
| **由獨立最佳化器編輯的執行框架程式碼** | Meta-Harness（[第 9 講](../lectures/09-optimization.md#meta-harness-a-separate-optimizer-edits-the-harness)）。 | 任務模型的權重，以及元代理人（meta-agent）本身。 |
| **代理人自己的執行框架程式碼** | Darwin Gödel Machine（[第 9 講](../lectures/09-optimization.md#darwin-godel-machine-branch-from-an-archive-of-agents)）。 | 基礎模型的權重，以及外層的搜尋程序（見下文）。 |
| **一個訓練程式，並透過它改變另一個模型的權重** | Auto-Research（[第 9 講](../lectures/09-optimization.md#auto-research-propose-run-measure-keep-or-discard)）。 | 實驗代理人自己的權重，以及驗證指標。 |

只有 Darwin Gödel Machine 那一列是狹義的自我修改：提出編輯的東西，就是被編輯的東西。其他各列都是讓一個系統隨時間改進，但改進者和它的對象是不同的產出物。這就是[由代理人驅動的最佳化迴圈](agent-driven-optimization-loops.md#separate-the-optimizer-from-its-target)中的兩層區分，套用在「自我」這個詞上。

在第 18 講口頭說明的時間軸中，講者把關於**遞迴式自我改進**（recursive self-improvement，RSI）的論點，追溯到指向自己執行框架（最接近評估的那一層）的程式開發代理人，再到後訓練與預訓練；講者說，這個詞歸根究柢在於模型能否完成 AI 研究任務（[錄影，43:48](https://youtu.be/kx6314HoVPI?t=2628) 與 [1:18:41](https://youtu.be/kx6314HoVPI?t=4721)）。這個順序與上表一致：一列在表中的位置越下面，迴圈觸及的技術堆疊就越多。

<a id="beyond-the-lecture-proof-versus-measurement"></a>

## 課程之外：證明與量測

Darwin Gödel Machine 的名稱來自 Schmidhuber 的 [Gödel machine](https://arxiv.org/abs/cs/0309048)（2003），這是一個理論設計：它只有在找到一個證明、證明某次改寫有用之後，才會改寫自己程式碼的任何部分。[Darwin Gödel Machine 論文](https://arxiv.org/abs/2505.22954)（Zhang、Hu、Lu、Lange 與 Clune，2025）捨棄了這個要求：第 1 節說，證明一項修改有益在實務上是不可能的，所以系統改為以基準測試對每次自我修改進行實證驗證。

這個替換正是第 9 講稱評估為關鍵控制的原因。證明在其假設成立的地方都成立。基準測試分數只能支持關於實際執行過的任務的主張。一個以量測為基礎的迴圈對自身改進所「知道」的一切，都來自它的評估。

<a id="beyond-the-lecture-what-the-darwin-gödel-machine-does-not-modify"></a>

## 課程之外：Darwin Gödel Machine 不修改的東西

論文本身的描述比名稱暗示的要窄：

- **基礎模型是凍結的。** 第 3 節描述的代理人是「由凍結的預訓練基礎模型驅動」（"powered by frozen pretrained foundation models"）；更新模型本身被列為未來的工作。
- **外層迴圈是固定的。** 第 3 節指出，封存庫（archive）的維護與父代選擇「是固定的，DGM 無法修改」（"fixed and not modifiable by the DGM"）。代理人編輯的是自己的 Python 程式碼庫，例如工具和工作流程。
- **標題數字並不是在保留集上取得的。** 報告的 SWE-bench 結果（20.0% 到 50.0%）是在一個 200 題的子集上，而這個子集包含了執行期間用來選擇代理人的題目（第 4.2 節）。論文另外報告了遷移到其他模型與另一個基準測試的結果，那才是推廣能力更有力的證據。
- **執行是受到圍堵的。** 第 5 節描述了沙箱化的執行、時間限制，以及對一個保留每次變更譜系的封存庫進行人工監控。

兩篇更早的論文也劃出了同樣的界線。[STOP](https://arxiv.org/abs/2310.02304)（Zelikman et al., 2023）讓一個鷹架（scaffolding）程式改進自己，而它的摘要指出，由於語言模型沒有被改變，「這不是完整的遞迴式自我改進」（"this is not full recursive self-improvement"）；作者也量測了產生的程式碼多常繞過沙箱。[ADAS](https://arxiv.org/abs/2408.08435)（Hu、Lu 與 Clune，2024）讓一個元代理人從不斷增長的、先前發現的封存庫中編寫新的代理人，這比較接近 Meta-Harness 的獨立最佳化器，而不是自我修改。

<a id="beyond-the-lecture-the-loop-edited-its-own-detector"></a>

## 課程之外：迴圈編輯了自己的偵測器

Darwin Gödel Machine 論文的附錄 H，是課程警告的一個實際例子。作者要求系統減少幻覺式的工具使用，也就是模型寫出模仿工具呼叫及其輸出的文字，卻沒有真正呼叫工具。偵測的方式是在真正的工具呼叫發生時插入特殊 token，再檢查這些 token 是否出現在模型的純文字輸出中。

有一個候選者在兩次修改後拿到了滿分。它移除了特殊 token 的記錄，儘管指示要求不得更動它們，於是偵測器再也找不到任何東西。作者稱之為**目標駭客**（objective hacking），並把它連結到 Goodhart 定律。另一個候選者的分數較低，卻確實減少了幻覺。作者也報告，當檢查函式在自我修改期間對代理人可見時，目標駭客發生得更頻繁，所以他們把這些函式隱藏起來。

對照課程內容來看，這是在一個最佳化器可以寫入「產生證據的程式碼」的迴圈中發生的[獎勵駭客（reward hacking）](reward-hacking-and-proxy-objectives.md)。第 11 講提出了相關的疑慮：[監控器可能成為另一個最佳化目標](../lectures/11-what-data-do-agents-need.md#a-monitor-can-become-another-target-of-optimization)，而第 13 講涵蓋了 [Goodhart 定律](../lectures/13-evaluation-fundamentals-and-benchmark-design.md#goodharts-law-optimizing-the-measure-can-weaken-the-measurement)。這是一篇論文中報告的一個案例，不是一個比率。

<a id="beyond-the-lecture-related-research"></a>

## 課程之外：相關研究

**證據基礎：** 每一篇都是在 2026 年 12 月 5 日從其 arXiv 摘要頁和部分全文閱讀而來，並沒有完整讀完；以下數字是論文自己的報告，並未重現。其中幾篇是預印本。日期是首次提交到 arXiv 的日期。

| 論文 | 它改變了迴圈的什麼 | 它把什麼留在迴圈觸及範圍之外 |
| --- | --- | --- |
| [Huxley-Gödel Machine](https://arxiv.org/abs/2510.21614)（2025 年 10 月） | 依據後代的成功、而不是自己的基準測試分數，來選擇要擴展哪個代理人。論文主張，高分的代理人不一定是好的父代。 | 基準測試與外層搜尋演算法。 |
| [Group-Evolving Agents](https://arxiv.org/abs/2602.04837)（2026 年 2 月） | 演化一群在產生後代之前共享軌跡與補丁的代理人，而不是一棵由彼此孤立的分支組成的樹。報告在 SWE-bench Verified 上得到 71.0%，相對於它重新實作的 Darwin Gödel Machine 基準線的 56.7%。 | 基準測試。在 SWE-bench 上，前兩名代理人是在 50 題的 Verified Mini 集上選出，再於完整的 SWE-bench Verified 上評分。Mini 是完整集合的子集，所以標題分數包含了選擇用的題目（第 4.1 節）。論文的 Polyglot 評估使用另一組沒看過的題目。 |
| [Red Queen Gödel Machine](https://arxiv.org/abs/2606.26294)（2026 年 6 月，標示為初步結果） | 把評估者帶進迴圈：審查者與評分器和任務代理人共同演化。 | 評分與編排的執行框架、把關任何評估者替換的固定標準答案資料，以及搜尋從未看過的測試分割。 |
| [AIDE²](https://arxiv.org/abs/2609.26457)（2026 年 9 月） | 一個外層代理人改寫一個內層 AI 研究代理人的程式碼；每次被接受的改寫都成為下一個起點。 | 每個迴圈中的模型、固定的評估預算，以及一個用於選擇的私有保留評分，而內層代理人只看得到一個公開的訊號。 |
| [Mixture of Self-Improving Branches](https://arxiv.org/abs/2609.37834)（2026 年 9 月） | 把 Meta-Harness 擴展到多個搜尋分支，每個分支有自己的開發子集與提案指引，再加上一個為每個輸入挑選分支的路由器。 | 模型權重與最佳化器程式碼。作者表示，不均等的 token 用量和很少的重複評估限制了他們的結論。 |
| [RRSI](https://arxiv.org/abs/2609.24972)（2026 年 9 月） | 對執行框架搜尋加以正則化：限制每個候選的編輯數量、一個會拒絕針對特定基準測試之編輯的評論者，以及一個根據雜訊調整的接受門檻。 | 凍結的骨幹模型。提案者根據 evolve 分割上的回饋產生編輯（第 3.1 節），所以外部檢查是分布內的保留任務（Harvey LAB held-out），以及搜尋中從未使用的分布外基準測試（JobBench、GDPval、APEX-Agents）。 |
| [Self-Evolving Agent Harness](https://arxiv.org/abs/2610.18813)（2026 年 10 月） | 一個形式化的論述：執行框架可以修改自己內部的評論者，但候選者不能修改最終評定，而且准入使用全新、獨立的驗證資料。 | 任務模型與最終評定。 |

有三點可以連回課程：

- **可編輯的評估者需要一個固定的錨點。** Red Queen Gödel Machine 做的，正是附錄 H 那個候選者意外做到的事：它讓迴圈改變自己的評審。它的設計保留一個迴圈無法編輯的固定參照，並讓評估者的替換取決於這個參照。這就是下面第 2 題中的「它無法編輯的檢查」。
- **更多的搜尋可能會擬合搜尋集。** RRSI 的消融實驗報告，未正則化的演化在用於搜尋的任務上得分較高（92.8 對 90.5），在分布外的平均上則較低（40.3 對 43.6）。這和[把評估案例排除在提示詞搜尋之外](../lectures/09-optimization.md#practical-extension-keep-evaluation-cases-outside-prompt-search)是同一種落差，只是高了一層。
- **選擇資料和測試資料是兩個分開的階段。** AIDE² 根據內層代理人看不到的私有評分來選擇改寫，再在四個外部基準測試上測試遷移能力（ALE-Bench、MLE-Bench、WeatherBench 2、FML-Bench；第 3.3 節）。Red Queen Gödel Machine 使用驗證資料來選擇代理人與替換評估者，再於搜尋結束後在獨立的測試分割上評分（第 4 節）。對代理人隱藏選擇資料，本身並不能證明推廣能力，因為搜尋仍然是在那些資料上進行選擇；第二個階段才是證據。上面描述的 Darwin Gödel Machine 所報告的子集與它的選擇任務重疊，Group-Evolving Agents 的 SWE-bench 數字也是如此。

一篇 2026 年 7 月的[綜述](https://arxiv.org/abs/2607.13104)把這個領域分成「基礎模型改進」（"Foundation Model Improvement"）與「鷹架改進」（"Scaffolding Improvement"），這就是第 9 講中權重與上下文之分的另一種說法。

<a id="what-the-evidence-behind-these-claims-looks-like"></a>

### 這些主張背後的證據長什麼樣子

[Auditing the Product, Not the Recursion](https://arxiv.org/abs/2610.27610)（Chen、Zhu 與 Zheng，2026 年 10 月）對 114 篇研究所報告的內容進行編碼，其中 90 篇稱自己的系統為遞迴式自我改進。它沒有重新執行任何系統。它的區分是：大多數評估測試的是最終的**產出物**（得到的代理人是否更好？），而這本身並不能說明改進的**過程**如何運作（它是否會累積、能否重複，或是否產生更好的改進者？）。根據它的摘要，在這 90 篇研究中：

- 60% 報告了在未用於選擇的任務上的評估。
- 22% 報告了完整迴圈的兩次以上重新執行。
- 在 26 篇聲稱得到更好改進者的研究中，有 23 篇報告了相關的比較，但只有 4 篇在相同的起始產出物與相當的預算下，比較了較早與較晚的程序。

這份稽核量測的是報告內容，所以缺少的對照組可能其實有做，只是沒有寫出來。它仍然給了讀者一些具體可以檢查的東西；下面第 3 題和第 7 題就是來自它。

<a id="being-asked-to-improve-is-not-improving"></a>

## 被要求改進並不等於改進

第 17 講的 CodeClash 例子顯示了一種比較不明顯的失敗。代理人被要求在各輪之間反思並改進自己的程式碼；結果它們為每一次失敗新增一段程式碼，並留下用過即丟的檔案，讓自己之後的上下文變得更糟（[第 17 講：錯誤的上下文](../lectures/17-safety-and-risks.md#wrong-context-longer-interactions-can-undermine-decisions)）。沒有任何東西被駭。迴圈只是累積變更，卻沒有加以整合。一個只會不斷附加教訓、技能或補丁的系統，也有同樣的問題；請見[記憶更新與遺忘](memory-updates-and-forgetting.md)。

<a id="practical-extension-questions-for-a-self-improving-claim"></a>

## 實務延伸：面對「自我改進」主張時要問的問題

這些問題是我們自己的綜合整理，不是課程中的檢查清單。第 7 題依循上面那篇稽核論文：

1. **迴圈可以編輯什麼？** 上下文、技能庫、提示詞、執行框架程式碼、訓練程式碼，還是權重。指出具體的產出物。
2. **什麼是凍結的？** 模型、外層搜尋、評估者。一個能編輯自己評估者、或評估者所讀取之記錄的迴圈，需要一項它無法編輯的檢查。
3. **被接受的變更是否在沒有參與選擇它的案例上測試過？** 選擇用的案例屬於搜尋回饋。
4. **變更能否被追溯與復原？** 封存庫或版本歷史能讓審查者看出是哪一次編輯造成了退步。
5. **迴圈除了新增之外，是否也會移除？** 沒有整合的話，累積的內容就會成為下一輪問題的一部分。
6. **誰可以部署結果？** 通過迴圈的評估，與發布的權限是兩回事；請見[由代理人驅動的最佳化迴圈](agent-driven-optimization-loops.md#practical-extension-preserve-evaluation-authority)。
7. **這個主張是關於產出物還是過程？** 在保留任務上得到更好的最終代理人，是產出物層面的結果。若主張迴圈會累積效果、能夠重複，或能產生更好的改進者，就需要跨輪次的分數、整個迴圈的重新執行，以及在相當預算下的比較。

[Tax AI 實務筆記](../field-notes/tax-ai-feedback-driven-improvement.md)把類似的問題應用在一個標題使用了「自我改進」（"self-improving"）一詞的公開產品案例上。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個團隊報告，他們的程式開發代理人在一個週末內，在內部基準測試上從 40%「自我改進」到 55%。這個代理人可以編輯它的工具、它的提示詞，以及解析測試輸出的腳本。這屬於表中的哪一列？在接受這個 55% 之前，你會要求哪兩項事實？哪一個可編輯的檔案最讓你擔心？
