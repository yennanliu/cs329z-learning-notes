<!-- translated-from: lectures/18-coding-and-software-agents.md @ 2b6ce2c2f5ba99c6d9cfbe4b7bd99e3f705cb861 -->
<a id="lecture-18-coding--software-agents"></a>

# 第 18 講：程式開發與軟體代理人

**課程資料：** [第 18 講投影片][lecture-slides] | [課堂錄影][lecture-video] | [課程時程表](https://cs329z.stanford.edu/)

**閱讀時間：** 約 45 分鐘。**建議先讀：** [第 6 講：ReAct](06-agent-design-patterns-and-scaffolds.md#react-think-act-observe-repeat)與[第 13 講：評估基礎與基準測試設計](13-evaluation-fundamentals-and-benchmark-design.md)。

[PDF 第 2 頁的課程路線圖](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=2)分為五個部分：什麼是程式開發代理人（coding agent）、寫程式的機器簡史、早期的評估、程式開發代理人與執行框架（harness）設計，以及較新的基準測試。

**口頭說明：如何閱讀這一講。** 講者提到，同學們已經從作業中認識了 HumanEval、SWE-bench 與 Terminal-Bench 等基準測試（[錄影，1:22](https://youtu.be/kx6314HoVPI?t=82)），並請同學不要把這一講當成新內容來讀，而是把它當成貫穿其中的研究主軸以及它如何演變，這解釋了為什麼一個基準測試會接著另一個出現。同學們現在使用的簡單執行框架 mini-SWE-agent，並不代表從來沒有人試過複雜的執行框架：SWE-agent 的工具曾被嘗試過許多變化，最後走到簡單的執行框架是刻意的選擇。

相關閱讀：[第 6 講的 ReAct](06-agent-design-patterns-and-scaffolds.md#react-think-act-observe-repeat)、[代理人執行框架設計](../concepts/agent-harness-design.md)，以及[基準測試任務與評估協定](../concepts/benchmark-tasks-and-evaluation-protocols.md)。

概念參考：[以執行為基礎的程式碼評估](../concepts/execution-based-evaluation-of-code.md)與[程式開發用的代理人－電腦介面](../concepts/agent-computer-interfaces-for-coding.md)。

<details>
<summary>本頁如何引用來源</summary>

錄影標題寫的是「Lecture 15」。本筆記依照課程投影片的編號。

投影片連結使用 PDF 頁碼。

有些重點來自講者口頭所說，而不是投影片。這些內容會以附時間戳記連結的方式引用[課堂錄影][lecture-video]，例如「錄影，47:38」。一則引用標示的是所引用那段話的開始位置，接下來的段落會一直依循講者的說法，直到出現另一則引用為止；直接引述講者的詞句則各自附有引用。每個時間戳記都是一行自動字幕的開頭（字幕行之間約相隔 8 秒，與被引用的那一行相隔不會超過 13 秒），所以那段話會在連結時間之後的 13 秒內開始。由於字幕是機器產生的，含有辨識錯誤，口頭內容會以轉述呈現，只引述簡短、不會產生歧義的詞句。講者的個人意見與保留性的說法，會標明是講者的看法，而不是當作已發表的研究結果來呈現。

</details>

<a id="part-1-what-is-a-coding-agent-pdf-pages-3-11"></a>

## 第 1 部分：什麼是程式開發代理人？（PDF 第 3–11 頁）

<a id="from-generating-code-to-working-in-an-environment"></a>

### 從生成程式碼到在環境中工作

[PDF 第 3–4 頁的開場投影片](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=3)從一個包含 OpenHands、Claude Code、Codex 與 Cursor 等工具的類別開始。接著這一講把焦點縮小到它要研究的行為：模型能在一個工作環境中行動、看到結果，並用這個結果決定接下來要做什麼。

[PDF 第 5–6 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=5)重新回顧 **ReAct**。在第 5 頁的搜尋範例中，一次搜尋的結果會影響下一個查詢。第 6 頁的圖以更一般的方式呈現同樣的概念：代理人對環境送出一個行動（action），環境則回傳一個觀察（observation）。在程式開發中，搜尋資訊只是眾多可能行動之一，其他還有讀取檔案、編輯檔案或執行測試。

[![一個語言代理人對其環境採取行動，並接收觀察，以作為下一個行動的依據](../resources/lecture-18/coala-action-observation.png)](../resources/lecture-18/coala-action-observation.png)

*Theodore R. Sumers et al.，[CoALA，圖 1B，PDF 第 2 頁](https://arxiv.org/pdf/2309.02427v3#page=2)，出現在第 18 講 PDF 第 6 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。B 小圖從原始論文裁切並轉為點陣圖。*

<a id="what-the-terminal-based-definition-includes"></a>

### 以終端機為基礎的定義包含哪些部分

[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=7)為這一講定義的程式開發代理人，是 ReAct 設定的一種版本：透過終端機運作，並以 Bash 表達所採取的行動。以下說明如何閱讀它的 SWE-agent 圖：

[![SWE-agent 透過代理人—電腦介面與電腦交換指令與回饋](../resources/lecture-18/swe-agent-interface.png)](../resources/lecture-18/swe-agent-interface.png)

*John Yang et al.，[SWE-agent，圖 1，PDF 第 1 頁](https://arxiv.org/pdf/2405.15793v3#page=1)，出現在第 18 講 PDF 第 7 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

| 組成部分 | 在迴圈中的角色 |
| --- | --- |
| **模型** | 根據任務與目前為止的觀察，選擇下一個行動。 |
| **代理人—電腦介面（agent-computer interface，ACI）** | 提供用於各種行動的指令，例如瀏覽儲存庫、搜尋、檢視與編輯檔案。它也決定回饋如何呈現給模型。 |
| **環境** | 包含指令所操作的終端機、檔案與程式。一次編輯可能改變之後的指令所讀取或執行的內容。 |

這是這一講的研究設定。ACI 讓模型能夠使用終端機，也給研究者一個在比較代理人時可以調整的變因。第 4 部分會回頭說明為什麼指令設計與回饋格式很重要。[PDF 第 8 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=8)介紹的任務，範圍從修正既有儲存庫中的 issue，到從零開始建構一個程式。

**口頭說明：這個定義固定的是情境，而不是任務。** 講者把 ReAct 描述為一個概念框架，它並不規定環境、行動或觀察是什麼（[錄影，4:41](https://youtu.be/kx6314HoVPI?t=281)）。依照講者的定義，程式開發代理人就是在終端機上實例化的 ReAct：環境是命令列，行動是 Bash 指令，觀察是標準輸出，而模型可以四處查看哪些檔案改變了。任務一開始比較狹窄，例如函式補全，以及傳統的軟體工程工作，像是撰寫能讓單元測試通過的程式碼。由於終端機情境能容納許多種任務，範圍後來擴展到更多領域。

<a id="read-a-programbench-trace-one-step-at-a-time"></a>

### 一步一步閱讀一條 ProgramBench 追蹤紀錄

[PDF 第 9–11 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=9)呈現一次 ProgramBench 執行中三個接續的行動。代理人列出工作區的內容，找到一個 README、一些素材與一個執行檔。接著它閱讀專案資料，了解這個程式做什麼。之後，它查詢執行檔的說明與版本資訊，以進一步了解它的介面。這些投影片呈現的是執行開頭的探索步驟。

**觀察**與**狀態改變**之間的區別很重要。目錄列表或說明訊息提供模型資訊。寫入檔案的指令則會同時改變之後的指令所操作的工作區。在這兩種情況下，下一個決定都可能取決於前一個行動揭露或改變了什麼。

**要帶走的重點：** 程式開發代理人會利用來自環境的回饋，選擇接下來要做什麼。介面決定了它能採取哪些行動，以及會得到什麼樣的證據。把代理人當作一個系統來評估時，這些細節都很重要。

**學習檢核：** 一個代理人執行一項測試，看到失敗，編輯一個檔案，再執行一次測試。哪些步驟是行動？哪些結果是觀察？哪一步改變了環境？第二次的測試結果能告訴你關於那次編輯的什麼資訊？

<a id="part-2-a-brief-history-of-machines-that-code-pdf-pages-12-25"></a>

## 第 2 部分：寫程式的機器簡史（PDF 第 12–25 頁）

<a id="from-compiling-a-program-to-synthesizing-one"></a>

### 從編譯程式到合成程式

[PDF 第 12–15 頁的歷史概覽](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=12)從編譯器開始，把它視為自動程式設計的一種早期形式。編譯器接收某人用較高階語言（例如 Fortran）寫成的程式，並把它翻譯成較低階的表示方式（例如組合語言）。**程式合成**（program synthesis）則從對期望行為的描述開始，產生一個滿足該描述的程式。描述的種類決定了系統必須推斷什麼，以及它能如何檢查自己的結果。

<a id="inductive-and-deductive-synthesis"></a>

### 歸納式合成與演繹式合成

| | 歸納式合成 | 演繹式合成 |
| --- | --- | --- |
| **核心原則** | 搜尋一個符合範例的程式。 | 從形式化規格推導出一個程式。 |
| **系統得到什麼** | 輸入／輸出範例，例如 `1 → 2`、`2 → 5` 與 `3 → 10`。 | 一份形式化規格，例如「對每個整數 `x`，回傳 `x*x + 1`。」 |
| **如何產生程式** | 搜尋可能程式所構成的空間，並用範例檢查候選程式。 | 用證明或保持正確性的改寫來引導推導。 |
| **它保證什麼** | 程式符合給定的範例。 | 一個有效的推導顯示程式滿足規格。 |
| **挑戰** | 範例可能無法完整表達預期的行為。 | 形式化規格本身可能無法正確表達預期的行為。 |

在**歸納式合成**（inductive synthesis）中，規格由輸入／輸出範例組成。系統搜尋可能程式所構成的空間，並用範例檢查候選程式。[PDF 第 16–18 頁的一系列投影片](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=16)從遞迴的 Lisp 程式開始，展示遺傳程式設計（genetic programming）在搜尋修補程式上的相關應用，接著說明結合兩個候選程式的片段如何能產生一個更好的程式。

在 [PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=18)，目標配對是 `1 → 2`、`2 → 5` 與 `3 → 10`。候選程式 `x*x + x` 與 `x + 1` 各自只符合第一組配對。圖中從第一個候選程式取出平方項，從第二個取出常數，組成 `x*x + 1`，它符合全部三組。這說明了由分數引導的搜尋：保留有希望的候選程式、改變它們的結構，然後再檢查一次。符合範例只能確立程式在那些輸入上的行為。其他程式也可能符合同樣的範例，卻在新的輸入上有不同的行為。

在 [PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=19)，**演繹式合成**（deductive synthesis）從形式化的要求開始，例如限制條件或不變量。不變量（invariant）是在計算過程中指定的位置必須維持為真的性質。證明或保持正確性的改寫會引導推導。**構造即正確**（correct by construction）是指正確性是由那次推導得出的，且是相對於所陳述的規格與假設而言。規格本身仍然必須捕捉到使用者想要的行為。

**口頭說明：演繹式合成在哪些地方仍然重要。** 講者的比喻是在 Lean 中撰寫證明，或為一個最佳化問題設定限制條件（[錄影，10:57](https://youtu.be/kx6314HoVPI?t=657)）：先建立限制條件，再找出一個程式並證明它滿足這些條件。講者認為，演繹式合成仍然存在於數學與其他形式化的領域，以及高精確度的程式設計中，例如把衛星送上月球（[錄影，12:48](https://youtu.be/kx6314HoVPI?t=768)）。在那裡，無法承受輸入／輸出配對沒能完整涵蓋預期行為的風險，程式應該是可證明正確的，也就是空間中沒有任何輸入會被錯誤處理。講者提到，這一講不會進一步介紹這背後的形式化方法。

<a id="natural-language-and-neural-models-broaden-the-coding-tasks"></a>

### 自然語言與神經網路模型擴展了程式開發任務

[PDF 第 20–21 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=20)介紹以自然語言描述期望行為的方式，並區分神經網路模型的兩種角色。依照這一講的框架，**神經程式歸納**（neural program induction）學習表現得像一個程式，例如對新的輸入產生預期的輸出。**神經程式合成**（neural program synthesis）則產生一個可以檢視與執行的明確程式。

**口頭說明：「軟體的自然性」論點。** 講者介紹了一篇在語言模型出現之前的論文，當時神經網路方法主要在電腦視覺領域起飛，講者稱之為一個有趣的想法（[錄影，13:45](https://youtu.be/kx6314HoVPI?t=825)）。它的概念是「the naturalness of software」（軟體的自然性）（[錄影，14:02](https://youtu.be/kx6314HoVPI?t=842)）：數十年來，程式語言從適合機器的方向，逐漸轉向適合人的方向，有了軟體最佳實踐、文件，以及為了可讀性而設計的 Python 與 JavaScript 等語言。依照講者的說法，這篇論文主張以自然語言作為規格或許已經不遠，尚待解決的問題是補上最後一層，也就是軟體工程師把自然語言規格轉換成可運作程式的那一層。

接下來的四張投影片說明研究者在語言模型方法進入程式碼領域時探索過的幾項任務：

| 範例 | 它做什麼 |
| --- | --- |
| [code2vec，PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=22) | 學習方法主體的數值表示，並用它來預測方法名稱。投影片展示一個反轉陣列的方法。[論文](https://arxiv.org/abs/1803.09473) |
| [NL2Bash，PDF 第 23 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=23) | 把英文描述對應到 shell 指令。投影片顯示某些請求有多種指令寫法。[論文](https://arxiv.org/abs/1802.08979) |
| [CodeBERT，PDF 第 24 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=24) | 學習自然語言與程式碼的表示，支援從文字查詢找到程式碼等任務。投影片把一個函式與它的文件配對。[論文](https://arxiv.org/abs/2002.08155) |
| [CodeBLEU，PDF 第 25 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=25) | 利用 token 重疊、語法結構，以及值在程式中如何流動，為生成的程式碼對照參考程式碼打分數。[論文](https://arxiv.org/abs/2009.10297) |

**口頭說明：早期的神經網路論文嘗試了什麼。** 依照講者的說法，最早的論文使用針對特定任務的模型（[錄影，15:40](https://youtu.be/kx6314HoVPI?t=940)），例如一個依語言標記程式碼、或預測接下來會出現哪種實體（型別定義、變數名稱、指派）的分類器，並與啟發式方法進行基準比較。當 BERT 與 ELMo 在 2017 到 2018 年左右出現時，自然會產生的問題是：程式碼也是文字，那麼如果在程式碼上執行同樣的訓練目標會怎樣？例如用來讓程式碼檢索變得更容易。講者指出，code2vec 的想法來自 word2vec。

**口頭說明：NL2Bash 仍然是一次性生成。** NL2Bash 從自然語言請求端到端地產生 Bash 指令（[錄影，17:42](https://youtu.be/kx6314HoVPI?t=1062)），但講者強調，這仍然是序列到序列（sequence-to-sequence）的時代，離代理人還很遠。模型不會在環境中嘗試任何東西：它只生成一次，而它的輸出是以模糊文字比對的方式，與作者寫好的指令比較來評分。

**口頭說明：編碼器、解碼器，以及如何證明指標的合理性。** 編碼器模型把程式碼與自然語言轉換成向量（[錄影，18:36](https://youtu.be/kx6314HoVPI?t=1116)），並探討嵌入（embedding）空間中的相似度，是否比文字比對更能檢索到程式碼；講者說，那段時期的論文大致發現確實如此。解碼器與編碼器—解碼器模型則探索填補程式中的空白。講者提到 Daniel Fried 在 Meta 撰寫的一篇論文，以中間填空（fill-in-the-middle）作為訓練目標：不同於預測下一個 token 的因果語言建模，模型會使用空白前後的程式碼，而程式碼正是展示這個訓練目標有效的好場域。CodeBLEU 把 BLEU 改編為數種相似度指標的加權組合（[錄影，20:08](https://youtu.be/kx6314HoVPI?t=1208)），而要證明這類指標的合理性，方法是顯示它對人類神諭（oracle）或執行結果判定為一致的配對給出高分，對行為不同的配對給出低分。

**要帶走的重點：** 一個程式可以符合範例、滿足形式化規格，或與參考程式相似。每一種情況告訴我們的，是關於它行為的不同資訊。第 3 部分要探討的是：當基準測試會執行生成的程式碼並檢查結果時，會有什麼改變。

**學習檢核：** 有兩個程式都符合第 18 頁的三個範例。一個使用公式，另一個則在表格中查找這三個輸入。這些範例能告訴你關於這兩個程式的什麼資訊？有哪些額外的證據能幫助你區分它們？

<a id="part-3-evaluation-i---from-code-similarity-to-real-software-tasks-pdf-pages-26-50"></a>

## 第 3 部分：評估 I——從程式碼相似度到真實的軟體任務（PDF 第 26–50 頁）

[PDF 第 26–27 頁的鋪陳](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=26)接續第 2 部分結束的地方。神經網路模型能夠生成程式，而為這些程式評分的一種方式，是把它們與參考程式碼做比較。接著這一講提出三個問題。程式碼的行為正確嗎？模型能利用回饋改進它嗎？它能在既有的儲存庫中做到這件事嗎？

<a id="observation-1-execute-the-code-to-check-its-behavior"></a>

### 觀察 1：執行程式碼來檢查它的行為

在 [PDF 第 29 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=29)，一個遞迴的階乘解法看起來與以迴圈寫成的參考解法差異很大，但 `factorial(5)` 仍然回傳 `120`。另一個候選解法與參考解法非常相似，但它的迴圈漏掉了最後一個因數，回傳 `24`。執行檢查能抓到相似度分數可能漏掉的差異。

**口頭說明：像人類一樣寫程式，還是解決任務。** 講者說，階乘的例子也引出一個在使用 Claude Code 與 Codex 等工具時值得再思考的問題（[錄影，23:38](https://youtu.be/kx6314HoVPI?t=1418)）：你希望模型像人類開發者那樣寫程式，還是希望它解決問題？講者認為這沒有唯一正確的答案。講者舉的例子是大約一年前對 Claude Code 的一項抱怨：它加了太多 try/except 敘述；講者轉述的假說是，在強化學習情境下的後訓練獎勵了「不讓錯誤浮現」，這會壓下錯誤，卻沒有解決問題。講者把這描述為一個在「為人類的程式風格與可讀性最佳化」和「為解決問題最佳化」之間擺盪的鐘擺，兩邊都有好的論點。

**HumanEval** 把這個想法套用到 164 個獨立的 Python 任務上。模型根據一個包含 docstring 的提示詞補完一個函式，再由一套測試執行產生的程式碼。通過的解法滿足了被測試的案例。測試套件的涵蓋範圍，決定了我們還能對實作推論出多少。[PDF 第 30–32 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=30) · [HumanEval 論文](https://arxiv.org/abs/2107.03374)

**口頭說明：Codex 在成為執行框架之前是一個模型。** 講者指出這篇論文是 2021 年由 OpenAI 的作者發表的（[錄影，25:24](https://youtu.be/kx6314HoVPI?t=1524)），並提到 Codex 現在指的是一個程式開發執行框架，但在 2021 年指的是一個程式開發模型，而 HumanEval 是隨它一起發布的基準測試。這些題目看起來像 LeetCode，相當簡單，數量也不多。依照講者的說法，最大的轉折是改用在輸入／輸出配對上執行來評分，而不是 BLEU 式的相似度。

模型可以對同一個提示詞產生不同的候選解法。[PDF 第 33 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=33)為這種情境介紹 `pass@k`。它問的是在 `k` 個取樣的候選解法中，至少有一個通過的機率有多高。在這個協定中，每一次取樣都是一個全新的候選解法。下一節則改變這個設定，讓之後的行動可以使用先前的回饋。估計量請見[第 15 講](15-llm-as-judge-and-evaluation-infrastructure.md#passk-count-groups-with-at-least-one-success)。

**口頭說明：為什麼要取樣不只一次。** 講者說，作業中讓模型對一個題目執行好幾次，原因不在於它是代理人（[錄影，26:29](https://youtu.be/kx6314HoVPI?t=1589)）；這個做法來自語言建模。神經網路方法每次執行的結果都不同，而符號方法則接近確定性，所以單一個生成的解法變異太大。作者為每個題目生成許多解法，而 pass@k 的計算方式讓取樣的順序不影響結果：用講者的描述來說，這是一個與順序無關的指標，衡量模型在 k 次推演（rollout）內解出任務的可能性有多高。

<a id="observation-2-let-the-model-use-feedback-while-it-works"></a>

### 觀察 2：讓模型在工作時使用回饋

[PDF 第 34–39 頁的對照](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=34)從為一份最終提交評分，轉向評估「撰寫、執行、修改」的迴圈。**InterCode** 把程式碼視為一個行動，把執行它的結果視為一個觀察。在 SQL 範例中，單輪模型只提交一條指令。互動式模型則可以在回合預算之內，利用一條指令的回傳結果決定下一條要嘗試的指令。

[![InterCode 比較 Single Turn、Try Again、ReAct 與 Plan and Solve，它們使用執行回饋與停止的方式各不相同](../resources/lecture-18/intercode-prompting-strategies.png)](../resources/lecture-18/intercode-prompting-strategies.png)

*John Yang et al.，[InterCode，圖 2，PDF 第 6 頁](https://arxiv.org/pdf/2306.14898v3#page=6)。Single Turn 與 ReAct 小圖出現在第 18 講 PDF 第 38–39 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

**口頭說明：InterCode 必須建構什麼。** InterCode 採用既有的靜態、單輪基準測試，給模型一個終端機，並在上面執行 ReAct 迴圈（[錄影，29:16](https://youtu.be/kx6314HoVPI?t=1756)）。講者以親身經驗表示，困難的部分在於串接：當時要把模型呼叫接到終端機並不簡單，雖然現在像 Harbor 這樣以 Docker 為基礎的設定讓它看起來理所當然。在那裡引入的基本元件包括 ReAct 迴圈、定義環境的 Dockerfile，以及作為該環境啟動的容器。

**課堂問答：如何為多輪互動設計獎勵？** 講者把答案框定為過程獎勵與結果獎勵的對比（[錄影，31:03](https://youtu.be/kx6314HoVPI?t=1863)）。結果獎勵只檢查最終解法是否良好；過程獎勵還會要求它以正確的方式達成，例如為軌跡評分。在程式開發中，到目前為止結果獎勵較為普遍，講者的解釋是：在足夠的強化學習壓力下，過程獎勵會引發奇怪的行為：如果依行數獎勵文件，模型就會寫一整段話來拿分。講者仍然認為，對於希望模型的程式碼可讀且像人寫的人來說，過程獎勵是個誘人的想法，但總結說現在主要還是結果獎勵。

**課堂問答：關於設計獎勵的追問。** 在回應一個字幕中沒有記下措辭的追問時，講者指出 τ-bench 是適合探討這個問題的情境（[錄影，33:04](https://youtu.be/kx6314HoVPI?t=1984)），並說它仍然使用結果獎勵：透過查看代理人所操作的資料庫來檢查請求是否被滿足，例如顧客想取消一筆訂單，那麼該訂單的狀態就應該是已取消，這可以用單元測試來表達。[τ-bench 論文（§3）](https://arxiv.org/html/2406.12045#S3)把獎勵定義為兩項都必須通過的檢查：對話結束時的資料庫必須符合標註的目標狀態，而當任務要求代理人提供使用者資訊時，代理人的回應必須包含這些資訊。兩項檢查都是對結果評分。依照講者的說法，τ-bench 沒有加上「在十個回合內完成」或「對顧客友善」之類的要求。講者沒有在較受歡迎的基準測試中看過這類要求，並認為人們不喜歡一個對如何完成任務規定得太死的基準測試。

[PDF 第 40–41 頁的結果](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=40)使用 InterCode 的 **Try Again** 設定，給模型執行回饋與最多十個回合。GPT-4 在 Bash 上的整體成功率從單輪設定的 34.0% 提升到 Try Again 的 48.5%。圖表顯示，提升幅度隨模型、任務與回合預算而異。InterCode 另外評估了 ReAct 提示。這裡呈現的比較，測試的是一個既有回饋、也有更多行動機會的互動式協定。[InterCode 論文，§5](https://arxiv.org/html/2306.14898#S5)

**口頭補充：為什麼這個設定叫做 Try Again。** 講者事後認為，Try Again 是 ReAct 情境一個取名不佳的版本（[錄影，34:39](https://youtu.be/kx6314HoVPI?t=2079)）。它之所以有不同的名字，是因為模型收到了一個提示：它被告知自己的解法不正確、應該繼續努力，但沒有被告知程式碼是怎麼失敗的。講者補充說，一位仔細的審查者會把這看成一個有點不公平的小小資訊洩漏。在 [InterCode 論文，§4](https://arxiv.org/html/2306.14898#S4) 中，一個 Try Again 回合會持續到獎勵達到 1 或回合用完為止，而在 ReAct 與 Plan & Solve 中，則由代理人自己決定何時停止，論文把它們當作不同的策略來回報。

**口頭說明：當時的模型還沒有為此受過訓練。** 由於提升是真實的但遠未完整，講者得出的一個結論是：那時的模型還沒有完全準備好面對互動式情境（[錄影，35:37](https://youtu.be/kx6314HoVPI?t=2137)）。講者回顧 SWE-bench 的客座講座時提到，建構 SWE-agent 需要大量調整提示詞與觀察，讓終端機輸出看起來更像對話，因為模型是以聊天模型的方式訓練的。依照講者的說法，這類基準測試揭露了這個落差，促使前沿實驗室針對這類情境進行訓練，之後這個問題就消失了。

**口頭說明：一張早期的測試時運算圖。** 講者把「成功率對回合數」的圖解讀為一張早期的測試時運算（test-time compute）圖（[錄影，36:32](https://youtu.be/kx6314HoVPI?t=2192)）：模型得到的回合越多，表現會好多少？較弱的模型在某個點之後就趨於平緩，而講者覺得 GPT-4 的趨勢特別令人振奮；[InterCode 論文，§5](https://arxiv.org/html/2306.14898#S5) 也描述了成功率趨於平穩的現象。講者認為，這樣的曲線是後來對這類任務使用強化學習方法產生興趣的早期靈感來源：如果一個模型在一百次推演中有幾次解出任務、其他次沒有，或許可以把它的權重往正確解法的方向推移。

<a id="observation-3-put-the-model-in-a-real-repository"></a>

### 觀察 3：把模型放進真實的儲存庫

[PDF 第 42–45 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=42)把任務從補完一個函式擴大到維護軟體。一個儲存庫可能有龐大的 API 介面、彼此相依的檔案，以及修補程式必須遵守的慣例。代理人必須先找到相關的程式碼並理解周邊的行為，才能做出編輯並加以檢查。

**口頭舉例：早期的代理人四處亂逛。** 面對整個程式碼庫而不是單一檔案時（[錄影，41:18](https://youtu.be/kx6314HoVPI?t=2478)），講者回憶，早期的模型把軌跡中的大部分時間（依講者的粗略估計是 90%）花在漫無目的地四處查看，卻找不到需要的東西。一開始就找到正確的檔案，稱為定位（localization），是一個在函式補全中不存在的子問題。

**SWE-bench** 把歷史上的 GitHub issue 以及它們已合併的 PR 轉換成評估任務。模型會得到 issue，以及修正之前的儲存庫快照。它產生一個修補程式，基準測試再對修補後的儲存庫執行測試。**Fail-to-pass** 測試檢查目標行為，**pass-to-pass** 測試則檢查選定的、原本就能運作的行為。歷史上的修正有助於建構這個基準測試，但候選解法也可以透過不同的實作滿足測試而通過。[PDF 第 46–47 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=46) · [SWE-bench 論文](https://arxiv.org/abs/2310.06770)

**口頭說明：選擇 SWE-bench 也是因為它能擴展。** 講者再次強調動機：找到一個符合情境的天然測試平台是一大優勢（[錄影，39:38](https://youtu.be/kx6314HoVPI?t=2378)）。手工撰寫任務是可行的，講者說那是 Terminal-Bench 的做法，也沒有什麼不對，但當時的基準測試如 MMLU 與 SuperGLUE 有數百到數千個任務，要手寫一千個任務會花非常久的時間。Issue 與 PR 的配對本來就自然存在，因此可以圍繞它們大規模地建構環境。講者認為，這個可擴展性的論點在今天有點被遺忘了。

[![SWE-bench 給模型一個 GitHub issue 與儲存庫快照，然後用單元測試檢查它的修補程式](../resources/lecture-13/swe-bench-overview.png)](../resources/lecture-13/swe-bench-overview.png)

*Carlos E. Jimenez et al.，[SWE-bench，圖 1，PDF 第 1 頁](https://arxiv.org/pdf/2310.06770v3#page=1)，出現在第 18 講 PDF 第 46 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

[PDF 第 47 頁的 SymPy 範例](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=47)把一項任務的各個部分並排呈現。Issue 回報了一個與單位矩陣有關的錯誤結果。測試修補程式（test patch）編碼了預期行為，而黃金修補程式（gold patch）記錄了歷史上的實作。模型的工作是從 issue 與程式碼庫推斷出修復方式，並以測試來判定它所提交的內容。

[PDF 第 48–49 頁的資料集與早期結果](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=48)說明了規模上的躍進。原始的基準測試從 12 個 Python 儲存庫取得 2,294 個任務。在第 49 頁的歷史表格中，Claude 3 Opus 產生的修補程式在 46.56% 的任務上能夠套用，但只解決了 3.79%。能夠套用的修補程式，只是在機械層面上符合儲存庫快照。「已解決」那一欄衡量的是修補後的程式碼是否通過基準測試的檢查。

**要帶走的重點：** [PDF 第 50 頁的回顧](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=50)沿著一條演進路線：從把生成的程式碼與參考程式比較，到評估在執行環境中完成的工作。HumanEval 改變了評分規則，InterCode 改變了模型在嘗試過程中能使用的回饋，SWE-bench 則改變了任務的範圍。

**學習檢核：** 一個模型能寫出正確的獨立函式。在一個儲存庫任務上，它產生了一個可以套用的修補程式，但回歸測試失敗了。每一個結果各自確立了什麼？互動式迴圈能讓模型在提交之前做什麼？

<a id="part-4-coding-agents-and-harness-design-pdf-pages-51-73"></a>

## 第 4 部分：程式開發代理人與執行框架設計（PDF 第 51–73 頁）

**口頭說明：從執行框架設計到遞迴自我改進。** 在講者的時間軸中，2024 年是程式開發代理人執行框架誕生的一年（[錄影，43:48](https://youtu.be/kx6314HoVPI?t=2628)），人們探索執行框架應該長什麼樣子、應該有哪些工具。2025 年的問題則是：如果把執行框架對準它自己會怎樣（講者提到 Darwin Gödel Machine 與 Meta-Harness），而那一年也產生了大量供模型學習的追蹤紀錄。講者把關於 RSI（recursive self-improvement，遞迴自我改進）的論點追溯到這裡：它們建立在程式開發代理人之上，一開始是遞迴地改進執行框架，也就是最接近評估的那一層，接著退回到後訓練，出現了 PostTrainBench 之類的評估，而現在則到了預訓練。在這一講的另一處，講者說這個詞歸根究柢在於模型能否完成 AI 研究任務（[錄影，1:18:41](https://youtu.be/kx6314HoVPI?t=4721)），例如正確地執行一次預訓練、做出能降低損失的演算法或資料修改，或對一個模型進行後訓練，讓它在某個基準測試上表現更好。

<a id="from-retrieving-files-to-exploring-a-repository"></a>

### 從檢索檔案到探索儲存庫

[PDF 第 51–53 頁的早期 SWE-bench 基準線](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=51)使用檢索來挑選與 issue 相關的檔案，再把這些檔案提供給模型來產生修補程式。在互動式設定中，模型可以順著一個檔案中的線索追到另一個檔案、檢視一次編輯的效果，或在決定下一步之前先執行測試。

**口頭說明：為什麼檢索基準線很弱。** 這個基準線重用了 InterCode 的基礎設施，但並不是代理式的（[錄影，46:07](https://youtu.be/kx6314HoVPI?t=2767)）。不同於同學們在作業一中建構、把索引當作工具使用的代理人，這裡的 BM25 檢索只挑出與 issue 最相關的檔案，模型再編輯它們一次來產生修補程式，沒有迭代的機會；講者事後稱它為一個非常弱的基準線。講者補充，原始設定要求模型自己生成修補程式（[錄影，1:02:22](https://youtu.be/kx6314HoVPI?t=3742)），格式是 `git diff` 印出的那種加號減號格式，這是一種很棘手的格式；而在 SWE-agent 中，模型編輯檔案，diff 則由系統替它產生。[SWE-agent 論文，§4](https://arxiv.org/html/2405.15793v3#S4) 也把這個基準線描述為先做 BM25 檢索，再要求模型直接生成一個修補檔。

[PDF 第 54–57 頁的原始終端機比較](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=54)探討：為什麼對早期以文字為基礎的代理人來說，下達 Bash 指令並回傳其輸出很困難。冗長的檔案傾印可能擠掉有用的上下文，而一條編輯指令即使成功也可能什麼都不回傳。**SWE-agent** 把第 3 部分的互動式迴圈套用到 SWE-bench 上，並為模型重新設計了指令與回饋。論文把這一層稱為**代理人—電腦介面（ACI）**。執行框架也可以管理更廣的執行迴圈，並決定哪些觀察要留在上下文中。[SWE-agent 論文](https://arxiv.org/abs/2405.15793)

**口頭舉例：沉默被解讀為沉默的使用者。** 把一個困難得多的問題（整個程式碼庫，而不是單一檔案）放進 InterCode 的情境，暴露出新的失效模式（[錄影，47:38](https://youtu.be/kx6314HoVPI?t=2858)）。像 `rm` 這樣的指令不會印出任何東西，當空白的輸出被直接傳回時，一個以聊天方式訓練的模型會把它當成一個什麼都沒說的使用者；講者回憶起一條早期的追蹤紀錄，模型在其中斷定使用者一定是生氣了，不斷嘗試刪除同一個檔案，十個回合後仍在自責。講者的一般性教訓是：一個語言模型被放到新情境中時，通常缺少正確的行動，或沒有好好吸收觀察，而執行框架是「the first level of defense」（第一道防線）（[錄影，49:04](https://youtu.be/kx6314HoVPI?t=2944)），介入措施會先套用在這裡。這裡的修正方式是明確說明沒有輸出；[SWE-agent 論文，§3](https://arxiv.org/html/2405.15793v3#S3) 給出的訊息是「Your command ran successfully and did not produce any output」。

<a id="make-edits-and-search-results-easier-to-interpret"></a>

### 讓編輯與搜尋結果更容易解讀

**[附回饋的編輯，PDF 第 58 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=58)。** 顯示編輯周圍受影響的區域。如果提議的編輯引入了語法錯誤，就說明錯誤發生在哪裡，並保留原始檔案不動，讓模型可以重試。

[![SWE-agent 比較只用 shell 編輯、專用的編輯指令，以及會拒絕語法錯誤的編輯指令](../resources/lecture-18/swe-agent-edit-interfaces.png)](../resources/lecture-18/swe-agent-edit-interfaces.png)

*John Yang et al.，[SWE-agent，圖 6，PDF 第 7 頁](https://arxiv.org/pdf/2405.15793v3#page=7)，改編於第 18 講 PDF 第 58 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

**口頭說明：為什麼編輯器需要 linter。** 沒有編輯器時，模型必須在終端機中用 `sed` 編輯檔案（[錄影，49:36](https://youtu.be/kx6314HoVPI?t=2976)），這是一個對空白與分隔符號非常挑剔的尋找與取代指令，而當時的模型既不擅長 Bash，也沒有被訓練成能在長檔案中隔離出正確的部分。一個接收起始行、結束行與替換文字的編輯指令，讓編輯成功的次數變多了，但模型會搞不清楚結束行是否包含在內，而這種混淆又引入了新的 bug。因此才有了 linter：它在編輯後的檔案上執行，擋下會引入錯誤的編輯，並告訴模型。講者也回憶起這個設計的失效模式：一條軌跡中連續出現 17 個右大括號，模型一再犯同樣的錯。

**[彙整搜尋結果，PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=59)。** 當結果數量不大時，在一次回應中回傳附檔案位置的比對結果。如果結果太多，就請模型縮小查詢範圍。相較於一筆一筆瀏覽比對結果，這樣能省下回合數。

[![SWE-agent 比較只用 shell 搜尋、逐筆翻閱個別比對結果，以及彙整後的比對結果清單](../resources/lecture-18/swe-agent-search-interfaces.png)](../resources/lecture-18/swe-agent-search-interfaces.png)

*John Yang et al.，[SWE-agent，圖 5，PDF 第 7 頁](https://arxiv.org/pdf/2405.15793v3#page=7)，改編於第 18 講 PDF 第 59 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

**[管理觀察歷史，PDF 第 60 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=60)。** 投影片顯示較舊的觀察被摺疊起來、舊的格式錯誤從模型的上下文中移除，以及當指令沒有產生輸出時會給出明確的訊息。目的是避免先前的錯誤遮蔽了下一個行動所需的證據。

**口頭說明：把錯誤留在上下文中，還是移除？** 講者提出一個關於記憶管理的設計問題（[錄影，52:49](https://youtu.be/kx6314HoVPI?t=3169)）：如果模型採取了錯誤的行動，然後又恢復過來，這個錯誤與恢復過程應該留在上下文中嗎？講者給出了兩方的論點：保留它們能讓模型回頭參照，知道自己在那裡犯過錯；移除它們則能避免模型對這個模式過度擬合，彷彿正確的做法是先犯錯再修正。講者說，模型已經進步到這不再是個問題，但這類設計選擇正是會被烘焙進執行框架的東西。

語法檢查可以防止一次無效的編輯成為下一個行動的起點。基準測試仍然需要行為測試，才能知道修復是否有效。

<a id="compare-harness-changes-and-inspect-the-traces"></a>

### 比較執行框架的變更並檢視追蹤紀錄

在 [PDF 第 61 頁的歷史 SWE-bench Lite 比較](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=61)中，GPT-4 Turbo 在檢索基準線下解決了 2.67% 的任務，在附一個示範的純 shell 代理人下解決了 11.00%，在 SWE-agent 下則解決了 18.00%。這張表比較的是完整的設定。[PDF 第 62 頁的消融實驗](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=62)一次只改變一個元件，以了解哪些介面選擇是重要的。在那個設定中，用逐筆搜尋取代彙整搜尋，會讓解決率從 18.0% 降到 12.0%；回傳整個檔案而不是 100 行的視窗，則讓它降到 12.7%。這些結果只適用於所測試的模型、基準測試與介面。

**口頭說明：完整基準測試的數字。** 講者引用的是完整基準測試而不是 Lite 子集的數字（[錄影，53:50](https://youtu.be/kx6314HoVPI?t=3230)）：同一個模型從解出 2,294 個題目中的 1.31% 提升到 12.47%，這些數字與 [SWE-agent 論文](https://arxiv.org/html/2405.15793v3)表 1 的完整 SWE-bench 欄位一致（RAG 1.31%，SWE-agent 12.47%）。那是 2024 年初，Devin 剛剛推出不久，講者把這標記為程式開發代理人真正起飛的時刻。

**口頭說明：一個不太小也不太大的視窗。** 關於檔案檢視器的消融實驗，講者說當時有一個「剛剛好」的數字（[錄影，55:05](https://youtu.be/kx6314HoVPI?t=3305)）：顯示檔案的內容太少是不夠的，但一個印出整份上千行檔案的模型會讓自己不堪負荷。講者指出，今天的模型在自己的指令中也會做出同樣的決定，先計算檔案的行數，或只用 `head` 與 `tail` 印出一部分。講者把這解讀為：一旦模型在執行框架上進行後訓練，執行框架層級的設計決策就會融入模型本身的行為中。

**課堂問答：如何正確地執行主要結果與消融實驗？** 字幕中學生的提問內容含糊不清，但講者重述了問題（[錄影，56:50](https://youtu.be/kx6314HoVPI?t=3410)）並回答：先做主要結果，而代理人實驗要執行三到五次，讓讀者看到重新執行會有多大的變異。消融實驗以有意義的方式改變主要設定，可以在部分或全部的測試集上執行。講者說，這些消融實驗使用較小的子集，單純是因為完整集合太昂貴；依照講者的記憶，它們是在約 300 個任務的子集上執行了五次，以顯示提升並非出於偶然。[SWE-agent 論文，§4](https://arxiv.org/html/2405.15793v3#S4) 寫明消融實驗與分析是在 SWE-bench Lite 上進行，它有 300 個實例。

[PDF 第 63 頁的追蹤紀錄分析](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=63)統計了成功的執行中，各指令隨時間被使用的情況。對於未解決的執行，它用一個語言模型來標記失敗類型，例如實作不正確，或在編輯後未能恢復。這些是從軌跡中得出的診斷標籤。它們有助於說明，在整體解決率之外還該往哪裡調查。

**口頭說明：第一個回合透露了什麼。** 講者推薦軌跡分析（[錄影，58:25](https://youtu.be/kx6314HoVPI?t=3505)），作為驗證一項任務是否有意義、以及模型是否在做有結構的事情而非隨機行動的方法。在這些執行中，第一個回合通常是以下兩者之一：用搜尋找出問題所在，或是 `create`，一個用來建立新檔案的簡寫指令；使用它是因為有些 issue 附有重現問題的程式碼，模型會把它放進新檔案並執行以重現問題；[SWE-agent 論文，§5.2](https://arxiv.org/html/2405.15793v3#S5) 同樣回報，軌跡的開頭不是 `create`（重現）就是 `find_file`/`search_dir`（定位）。講者也提出一個開放問題：這項分析在大約 2,000 個軌跡檔案時還處理得來，但當評估或訓練每天產生數百萬次推演時，要如何大規模地監控軌跡？這對安全性與能力都很重要。

<a id="later-systems-move-the-boundary-between-the-model-and-the-harness"></a>

### 後來的系統移動了模型與執行框架之間的界線

[PDF 第 64–73 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=64)比較了幾種做法，它們在工作流程有多少是固定的、執行時進行多少搜尋，以及有哪些工具可用等方面各不相同。

| 系統 | 它改變了什麼 |
| --- | --- |
| [AutoCodeRover，PDF 第 66 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=66) | 限制模型搜尋程式碼庫以定位 issue 的方式。 |
| [OpenHands，PDF 第 67 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=67) | 以更廣泛的工具組與更多種類任務的評估，延伸互動式程式開發。 |
| [Agentless，PDF 第 68 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=68) | 把高層次的順序固定為定位、修復、再驗證。模型仍在這些階段中發揮作用。 |
| [SWE-search，PDF 第 69 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=69) | 花費額外的運算來探索替代軌跡，並從死路中回溯。 |
| [mini-SWE-agent，PDF 第 70 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=70) | 使用一個以 Bash 為中心的小型鷹架（scaffold），測試能力強的模型在較簡單的介面下能做到多少。 |
| [live-SWE-agent，PDF 第 71 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=71) | 讓模型在任務進行中遇到需要時自行建立工具。 |

**口頭說明：計畫要規定到什麼程度。** SWE-agent 把計畫交給模型（[錄影，1:00:42](https://youtu.be/kx6314HoVPI?t=3642)）：它不會被告知要先重現或先搜尋，而是拿到一個終端機後自行決定。以工作流程為基礎的系統則會告訴模型每個階段該做什麼。緊接在 SWE-agent 之後出現的 AutoCodeRover 採取了工作流程這一邊；依照講者的總結，它的前提是模型還沒有能力決定整體計畫，但在得到正確的資訊時能夠完成特定的事情。講者說當時有一些爭論，而隨著模型進步，以代理人為基礎的系統變得普遍得多。

**口頭說明：程式開發代理人就是通用代理人。** 講者肯定 OpenHands 展示了在執行框架層可以建構多少基礎設施（[錄影，1:03:08](https://youtu.be/kx6314HoVPI?t=3788)），包括接入網頁瀏覽與影像檢視等工具的管線。給模型一個新工具，就能看出它能用這個工具做什麼，而這又促成了超出原本範圍的基準測試；講者舉的例子是 SWE-bench Multimodal，其中的 issue 是視覺性的。這暗示了程式開發代理人就是通用代理人，因為許多種基準測試都能被帶進終端機情境，講者說這個想法在過去兩年已經得到印證。

**口頭說明：講者會選讀的工作流程論文。** 如果只讀一篇關於工作流程做法的論文，講者會選 Agentless（[錄影，1:04:54](https://youtu.be/kx6314HoVPI?t=3894)），它來自 UIUC 一個由 Lingming Zhang 領導、具有程式語言研究背景的團隊；講者覺得它有趣之處在於它如何把較傳統的程式語言技術帶進流程中。講者認為 Agentless 表現非常好（[錄影，1:06:00](https://youtu.be/kx6314HoVPI?t=3960)），而且有很長一段時間，OpenAI 都是用這類限縮解題空間、以工作流程為導向的做法來執行它的推理模型，而不是用代理式執行框架。講者補充說，這種做法後來已經逐漸淡出，讓位給更放手的執行框架。

**口頭說明：在推論時使用 pass@k。** 講者把 SWE-Search 與 CodeMonkeys 連結到 pass@k（[錄影，1:06:30](https://youtu.be/kx6314HoVPI?t=3990)）：如果一個模型在許多次推演中至少有一次解出任務，那就在推論時產生許多次推演，並加上一個從中挑選的步驟。講者透過 CodeMonkeys 在 Stanford 的作者介紹它；[CodeMonkeys 論文](https://arxiv.org/abs/2501.14723)是 Stanford 與牛津大學的合作成果。挑選這一步正是這個類比需要小心的地方。pass@k 只要有任何一個候選通過，就把任務算作已解決，論文稱之為涵蓋率（coverage）。系統仍然必須在看不到基準測試判定的情況下提交一個編輯，因此 CodeMonkeys 會用模型自己寫的測試進行投票，再執行一條專門用於挑選的軌跡（[§2.3](https://arxiv.org/html/2501.14723#S2.SS3)）。論文回報在 SWE-bench Verified 上的涵蓋率為 69.8%，而它所提交的編輯解決了 57.4% 的 issue，所以挑選出的結果低於涵蓋率。依照講者的說法，這些論文顯示了在一個問題上花費越多測試時運算與 token，表現就越好，而這自然引向嘗試後訓練的想法。

**口頭說明：模型吸收了執行框架。** 講者描述過去一兩年出現了回歸簡單的趨勢（[錄影，1:07:51](https://youtu.be/kx6314HoVPI?t=4071)）。過去的一個擔憂是，一個配有特定工具與提示詞組合的執行框架，可能只對某一個模型家族過度擬合。講者認為，前沿實驗室內部實際發生的是：他們想要一個能與任何人的執行框架搭配良好的模型，所以模型被後訓練成能透過許多不同的執行框架解決相同的問題。講者認為，其效果是模型逐漸吸收了執行框架：執行框架是對模型做不好的事情的權宜之計，一旦足夠的後訓練消除了這個弱點，執行框架就可以變得更簡單。講者說，對程式開發代理人而言，一個會寫 Bash 並能連上網路的模型，已經擁有它所需要的大部分東西（[錄影，1:11:24](https://youtu.be/kx6314HoVPI?t=4284)）。

**口頭說明：兩個小型執行框架呈現了什麼。** 講者把 SWE-agent 的直系後代 mini-SWE-agent 介紹為一個證明：執行框架可以只有大約 100 行，簡單且可自訂（[錄影，1:11:40](https://youtu.be/kx6314HoVPI?t=4300)），並提到現在許多基準測試都使用它。Live-SWE-agent 執行 mini-SWE-agent 時加上一條額外的指示：如果模型發現某個工具會對它有幫助，例如因為它不斷重複某些行動，它就應該寫一個腳本，把好幾個回合的工作一次完成。[Live-SWE-agent 論文](https://arxiv.org/abs/2511.13646)把這描述為修改初始提示詞，並在每次環境回饋之後附加一則反思（reflection）訊息，而不改變代理式迴圈。講者回報它的表現優於 mini-SWE-agent，並把這解讀為建構工具或許不需要人類的歸納偏置（inductive bias）的跡象。

**要帶走的重點：** [PDF 第 72–73 頁的回顧](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=72)描述模型與鷹架一同進步。介面設計可以幫助模型完成過去難以完成的任務。隨著模型進步，它們或許能處理過去需要專門介面的工作。在你在意的任務上比較不同的模型與執行框架組合。

**學習檢核：** 一個代理人花了好幾個回合翻閱搜尋結果，然後提交了一個含有語法錯誤的編輯。SWE-agent 的哪兩項設計選擇能處理這些問題？在固定模型與任務的前提下，你會如何測試每一項變更的效果？

<a id="part-5-evaluation-ii---what-newer-benchmarks-measure-pdf-pages-74-82"></a>

## 第 5 部分：評估 II——較新的基準測試衡量什麼（PDF 第 74–82 頁）

<a id="better-evaluations-expose-new-gaps"></a>

### 更好的評估揭露新的落差

[PDF 第 74–75 頁的循環](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=74)從找出目前代理人表現吃力的真實任務開始。研究者大規模建立類似的環境與任務，並用它們進行後訓練。隨著代理人進步，新的評估會去尋找先前評估遺漏的能力。訓練任務在所需技能上可以與某個評估相似，同時評估的實例仍保持為保留集（held out）。見[第 13 講：讓測試回饋與最佳化分開](13-evaluation-fundamentals-and-benchmark-design.md#honest-keep-testing-distinct-from-optimization)。

[PDF 第 76 頁的時間軸](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=76)把 HumanEval、SWE-bench 的各種變體與 Terminal-Bench 的各個版本，與各代模型並列。請把它當作一部「哪些評估曾被使用」的歷史來讀。各列代表不同的任務與協定，所以它們並不構成一條連續的表現量尺。

**口頭說明：程式開發評估還有發展空間嗎？** 講者稱基本的 GitHub issue 任務情境「borderline solved」（幾乎已被解決）（[錄影，1:13:45](https://youtu.be/kx6314HoVPI?t=4425)），並問程式開發評估是否還有發展空間（[錄影，1:14:08](https://youtu.be/kx6314HoVPI?t=4448)）。講者的回答是有，不過現在要想出好的題目難得多，因為模型在許多方面已經超越人類。講者把這條時間軸解讀為呈現各個評估何時出現在模型卡上，並從中得出建議：對想在前沿附近工作的人來說，打造一個好的評估是很好的起點。

<a id="compare-benchmarks-by-the-work-they-ask-agents-to-do"></a>

### 依照基準測試要求代理人做的工作來比較它們

**[更廣泛的儲存庫修復，PDF 第 77 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=77)。** SWE-bench Verified 使用一個經人工驗證的子集，而其他後續工作則擴大涵蓋的語言、儲存庫或 issue 種類。投影片也提到蒐集全新任務的相關工作。

**[終端機工作，PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=78)。** Terminal-Bench 涵蓋一系列精選的命令列任務，範圍超出編輯儲存庫。代理人在一個準備好的環境中工作，再由針對任務的測試檢查它的結果。見[第 10 講：Terminal-Bench 與 Harbor](10-evaluating-agents-terminal-bench-and-harbor.md)。

[![Terminal-Bench 給代理人指令與一個容器，然後對產出的工作執行針對任務的測試](../resources/lecture-13/terminal-bench-overview.png)](../resources/lecture-13/terminal-bench-overview.png)

*Mike A. Merrill et al.，[Terminal-Bench，圖 2，PDF 第 3 頁](https://arxiv.org/pdf/2601.11868v1#page=3)，出現在第 18 講 PDF 第 78 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

**口頭說明：Terminal-Bench 的任務如何改變。** 講者肯定 Terminal-Bench 引入了版本管理（[錄影，1:15:29](https://youtu.be/kx6314HoVPI?t=4529)），也就是「基準測試是活的，需要補上漏洞」這個想法，例如獎勵駭客（reward hacking）或任務本身的問題。它是人工精選的；講者認為手寫題目在多大程度上仍是未來的方向還有爭議，並說就連 Terminal-Bench 現在也更著重於與 AI 共同設計任務。講者鼓勵大家比較第一版與後來的版本（提到第 2 版與第 4 版），並回憶第一篇論文中有一張表顯示多數是軟體工程題目，而後來的版本則較少是「software for the sake of better software」（為了更好的軟體而做的軟體）（[錄影，1:16:49](https://youtu.be/kx6314HoVPI?t=4609)），更多是關於模型能否處理大型產出物。講者提出的論點是：任何以數位形式存在、且能透過程式碼觸及的產出物，都是潛在的評估，而程式碼就是行動空間；講者舉的例子是用 Blender 製作的電影、一幅畫，以及從零開始建構的 Mac 應用程式。

**[機器學習工程與研究，PDF 第 79 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=79)。** MLE-bench 為離線 Kaggle 任務的提交評分，PaperBench 評估重現研究的嘗試，PostTrainBench 則給代理人一個基礎模型，衡量它在運算預算內透過後訓練能達成什麼。

**[建構一個程式，PDF 第 80 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=80)。** Commit0 提供一個起始儲存庫，並檢查完成後的函式庫是否通過它的測試。NL2Repo 評估儲存庫的生成。ProgramBench 提供一個執行檔與文件，然後檢查代理人重新實作後的行為。

[![ProgramBench 給代理人一個程式與它的文件，然後比較原始程式的行為與代理人的實作](../resources/lecture-18/programbench-overview.png)](../resources/lecture-18/programbench-overview.png)

*John Yang et al.，[ProgramBench，圖 1，PDF 第 1 頁](https://arxiv.org/pdf/2605.03546v1#page=1)，出現在第 18 講 PDF 第 80 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

**口頭說明：從為氛圍程式設計建立基準，到大型產出物。** 講者個人很喜歡從零開始寫程式這一系列的研究（2024 年的 Commit0、2025 年的 NL2Repo、2026 年的 ProgramBench）（[錄影，1:19:09](https://youtu.be/kx6314HoVPI?t=4749)），它們以逐步提高的難度探問模型能否從零開始寫出一個程式碼庫。原本的動機是想知道氛圍程式設計（vibe coding）能否被基準化。講者現在把 ProgramBench 解讀為一個暗示：只要能用程式碼表示，模型或許就能創造出一般性的大型產出物。

**[安全性評估，PDF 第 81 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=81)。** CyBench 與 CyberGym 在基準測試環境中衡量資安任務上的能力。它們的分數回答的問題，與一般儲存庫修復的分數不同。

**口頭說明：為什麼資安適合競爭式評估。** 講者喜歡資安的地方，在於它的競爭成分（[錄影，1:20:04](https://youtu.be/kx6314HoVPI?t=4804)）：評估可以不用單元測試指標，而是讓模型彼此對抗，一個維護網站、另一個攻擊它。如同幾週前課堂上討論過的，競爭式評估飽和得慢得多，而講者認為資安具有一些這樣的特質。

**[發現與修復 bug，PDF 第 82 頁](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=82)。** SWE-sweep 與 SWEeper-Bench 把具體的 bug 留給代理人自己去發現。圖中比較了主動尋找問題，與從某人已經回報的 issue 開始這兩種方式。

[![SWE-sweep 給代理人一個儲存庫去探索，並要求它為發現的任何 bug 提交修補程式](../resources/lecture-18/swe-sweep-overview.png)](../resources/lecture-18/swe-sweep-overview.png)

*Kilian Lieret et al.，[SWE-sweep，圖 1，PDF 第 2 頁](https://arxiv.org/pdf/2611.35250v1#page=2)，出現在第 18 講 PDF 第 82 頁。依 [CC BY 4.0][cc-by-4] 授權重新使用。從原始論文裁切並轉為點陣圖。*

**口頭說明：主動性作為任務的一部分。** 講者把 SWE-sweep（一位同事的論文）描述為一個 SWE-bench 風格的基準測試，其題目經過審核，使得可以合理地期待模型在沒有問題描述的情況下找出問題（[錄影，1:20:50](https://youtu.be/kx6314HoVPI?t=4850)），因此它必須在程式碼庫中自行尋找。[SWE-sweep 論文](https://arxiv.org/html/2611.35250v1)建立了自己的資料集：它從 22 種語言的 100 個儲存庫蒐集 issue 與 PR 的配對，讓每項任務從同時存在最多 bug 的那個 commit 開始，並且不告訴代理人任何 bug 的位置、描述或測試。講者對目前實務的描繪是：一匹工作馬，人們用一個接一個的提示詞不斷推著它前進。講者提出的開放問題是：如何建構有充分動機的主動式評估，讓「決定要修什麼」成為問題的一部分。

這些任務的差別在於代理人一開始拿到什麼，以及驗證器能觀察到什麼。在 SWE-bench 中，issue 已經描述了一個症狀。在 SWE-sweep 中，發現問題本身就是任務的一部分。在 ProgramBench 中，執行檔提供了代理人必須重現的行為範例。當被測試的行為與你打算委派的工作相符時，基準測試分數最有用。

<a id="lecture-recap"></a>

### 課堂回顧

[PDF 第 83–84 頁的結語摘要](https://web.stanford.edu/class/cs329z/slides/lecture18.pdf#page=83)串起了三項改變。測試讓程式行為成為評估的核心。互動式環境讓模型能在提交前使用回饋。儲存庫與終端機任務擴大了可用來評估代理人的工作範圍。執行框架與模型一同進步，而基準測試也隨著較早的測試提供的資訊變少而擴展。

**要帶走的重點：** 閱讀一項程式開發代理人的結果時，要問：代理人拿到了什麼、它能如何行動與修改，以及什麼樣的證據被算作完成。這些細節決定了分數能支持什麼結論。

**學習檢核：** 一個團隊希望代理人檢查一個陌生的程式碼庫，並修復尚未有人回報的問題。哪一類基準測試最接近這項工作？如果代理人還應該根據文件建構新的命令列工具，你需要另外衡量什麼？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些貢獻者案例把這一講關於執行框架設計與驗證的問題，應用到程式開發的工作流程上。

| 課程概念 | 案例與證據 | 帶回你自己系統的問題 |
| --- | --- | --- |
| 把實作嘗試與它的驗收檢查分開。 | [程式開發代理人的驗證關卡](../field-notes/agent-pipeline-verification-gates.md)：親身經營一條分階段開發流程、並進行獨立重新驗證的經驗。這篇筆記回報了事件與設計選擇，但沒有對這些關卡進行對照比較。 | 當撰寫程式的代理人說修補程式已經準備好時，執行框架或另一個獨立的驗證器應該直接檢查什麼？ |
| 用已知的結果來評估執行框架的變更。 | [用預先埋入的缺陷測試程式碼審查規則](../field-notes/code-review-rules-planted-defects.md)：一個小型測試案例用七個已知問題比較了一條審查規則的不同版本。它呈現了發現事項在分派與重複方式上的變化，但關於召回率的證據有限。 | 哪些結果能區分「更好的缺陷偵測」與「對同樣的缺陷有更好的回報」？ |
| 用觀察到的行為作為改寫的參照。 | [黑箱合約測試](../field-notes/black-box-contract-tests-as-an-oracle.md)描述了一次親身經歷的服務改寫。團隊對舊服務與改寫後的服務執行同一套合約測試。這套測試涵蓋選定的行為，而底層的紀錄並未公開。 | 在代理人開始實作替代服務之前，你會從原始服務擷取哪些回應與副作用？ |

接著閱讀[檢查一項改進](../STUDY_GUIDE.md#checking-an-improvement)，做一個相關的評估練習。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture18.pdf
[lecture-video]: https://www.youtube.com/watch?v=kx6314HoVPI
[cc-by-4]: https://creativecommons.org/licenses/by/4.0/
