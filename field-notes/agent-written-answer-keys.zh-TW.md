<!-- translated-from: field-notes/agent-written-answer-keys.md @ e08490eec245105ff1e5614ae20425781e457108 -->
<a id="an-agent-wrote-655-exercises-which-answers-could-its-own-tests-confirm"></a>

# 一個代理人寫了 655 道練習題：它自己的測試能確認哪些答案？

**貢獻者：** [@onedaydayy](https://github.com/onedaydayy)

**來源類型：** 個人經驗；實驗或比較。

**證據基礎：** 我自己的專案 PyFlow，一個互動式 Python 家教，由 Claude Code 在 2026-10-27 依照我寫的規格建構而成。專案只存在本機，沒有公開。數量來自 2026-11-08 當時的內容檔與測試程式碼；引文來自建構過程的對話紀錄（transcript），以及代理人為其輔助代理人撰寫的任務說明（brief）。2026-11-08 的檢查有 AI 協助：對全部 37 道「找出錯誤」（find-the-bug）與 13 道「修改」（modify）練習做腳本檢查；隨機抽取 50 筆儲存的答案與解說，由兩個 Claude 稽核者分別評判（每個被標記的項目都再以執行程式碼的方式複查）；對兩道重構題小規模測試一個提議的修正；以及我之後在 PyFlow 做的修正。這是一個專案、一份樣本，不是錯誤率的估計。

**課程連結：** [第 8 講：失效分類](../lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix)；[第 10 講：驗證器](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers)；[第 12 講：CodeMidas](../lectures/12-data-selection-and-quality.md#codemidas-validate-generated-coding-environments-by-running-them)；[可驗證任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md#validate-acceptance-criteria-and-execution-controls)；[結構化輸出與驗證](../concepts/structured-output-and-validation.md#three-distinct-checks)；[合成示範與資料來源追溯](../concepts/synthetic-demonstrations-and-data-provenance.md#track-the-origin-of-each-field)。

<a id="case-and-context"></a>

## 案例與背景

<a id="what-the-agent-built"></a>

### 代理人建構了什麼

PyFlow 教 Python 的方式，是在瀏覽器中執行學生的程式，並一步一步重播執行過程。我寫了一份很長的規格交給 Claude Code，它在一次工作階段中建好整個應用程式，包括測試。它的報告說，引擎、介面與四個模組是它自己寫的，其他模組與詞彙表則由輔助代理人平行撰寫，「then checked by the automated content tests and a spot-check for common technical misstatements」（之後再由自動化內容測試，以及針對常見技術錯誤陳述的抽查來檢查）。當天稍晚又加入了更多課程。這個專案現在有 20 個模組、85 堂課、655 道練習題與 191 份考試參考答案。

我的規格要求程式行為必須經過驗證：「Use actual Python execution traces or deterministic traces verified against Python」（使用實際的 Python 執行追蹤，或經 Python 驗證的確定性追蹤），以及「Verify all important scenarios against actual Python 3 behavior」（所有重要情境都要對照實際的 Python 3 行為驗證）。它也要求「focused validation of the execution engine and essential user workflows」（針對執行引擎與主要使用者工作流程的重點驗證），以及「test results, and clearly identified limitations」（測試結果，以及清楚指出的限制）。它沒有說明練習題的答案應該如何檢查。

<a id="how-the-agent-divided-the-work"></a>

### 代理人如何分工

代理人為五個平行工作的輔助代理人寫了一份共用的任務說明：兩個寫詞彙表條目，三個寫模組。三個之中有一個把自己的三個模組再交給更多平行的副本，並在自己的報告中說它「spot-checked their levels and callouts for accuracy」（抽查了它們的難度與提示框是否正確）。這份任務說明以不同方式處理三種要求：

- **格式由測試強制執行。** 每個輔助代理人都必須執行內容測試，任務說明把它描述為「structure + exercises checked against real traces」（結構＋對照真實追蹤檢查練習題），並回覆「the exact test command output summary」（測試指令輸出摘要的原文）。測試通過，就是輔助代理人證明自己完成工作的方式。
- **可檢查的答案是設計上的要求。** 「At least 3 must be trace-derived types」（至少 3 題必須是由追蹤推導的題型）：每一課至少需要三道練習題，其答案由應用程式從執行結果計算出來。
- **正確性只用文字要求。** 「Be technically exact. Things that must never be misstated:」（技術上要精確。絕不能說錯的事情：）後面接著一串規則，例如「`range` stop is exclusive」（`range` 的終止值不包含在內）與「assignment binds names (never copies)」（賦值是綁定名稱（從不複製））。針對這份清單唯一的自動化檢查出現在最後：下文描述的正規表示式搜尋。

任務說明對測試的描述，對計算型練習題而言是正確的。但對儲存的答案，同一個測試只檢查格式，所以輔助代理人可以完全遵守任務說明、通過每一項測試，卻仍然儲存一個錯誤答案。

<a id="what-the-agent-reported"></a>

### 代理人報告了什麼

最終報告的開頭是：「Every test passes, including a full run in headless Chrome over all 82 lessons and all their exercises.」（每項測試都通過，包括在無頭 Chrome 中完整跑過全部 82 堂課及其所有練習題。）它也點出了哪些答案不依賴任何人撰寫：

> **Answers you can trust:** for output, condition, next-line, iteration-count, trace-table and type exercises, the answer is computed from the real run, not written by hand.

（可以信任的答案：輸出、條件、下一行、迭代次數、追蹤表與型別練習題的答案，是從真實執行計算出來的，不是手寫的。）

它列出的限制涵蓋沙箱、步驟粒度、物件生命週期、離線使用與進度儲存，但沒有說明其他題型的答案是如何檢查的。報告中的每一句話都是正確的。這篇筆記要問的是：這些陳述合在一起，對學生會看到的答案究竟確立了什麼。

<a id="approach-and-evidence"></a>

## 做法與證據

<a id="two-ways-an-answer-is-produced"></a>

### 答案產生的兩種方式

我和 Claude Code 一起閱讀了應用程式的評分程式碼與內容測試（是下文所述修正之前的版本），然後依題型計算練習題數量。

| 正確答案如何產生 | 練習題型 | 數量 | 內容測試檢查什麼 |
| --- | --- | --- | --- |
| 學生檢查答案時，從程式的實際執行計算出來 | 預測輸出（198）、預測下一行（79）、預測條件（48）、預測型別（39）、計算迭代次數（38）、追蹤表（19） | 421 | 所參照的行、條件、迴圈或變數在程式執行時確實出現。 |
| 儲存的，與內容一起撰寫 | 選擇題（73）、是非題（56）、找出錯誤（37）、辨認術語（29）、解釋原因（26）、修改（13） | 234 | 儲存的答案形狀正確。 |
| 儲存的參考答案 | 考試題目 | 191 | 題目與答案不是空的。 |

同一課的兩道練習題可以看出差別。兩題都在問型別：

```json
{"id": "type-total", "type": "predict-type", "example": "m02/numbers.py", "var": "total", "line": 3,
 "explain": ["`apples` is an int and `price` is a float. ..."]}

{"id": "mcq-div", "type": "mcq", "prompt": "What is `type(8 / 4)`?",
 "options": ["`int`", "`float`", "`bool`", "`complex`"], "answer": 1,
 "explain": ["`/` is true division and always returns a float: ..."]}
```

*PyFlow 課程檔中的兩筆紀錄，解說已縮短。*

第一題沒有答案欄位。學生作答時，應用程式會執行 `m02/numbers.py`，讀取 `total` 在第 3 行之後實際的型別。第二題把答案存成數字 1，也就是選項的索引，而內容測試只檢查 1 是否指向一個存在的選項。它的解說是下文抽查發現不精確的三則之一。

計算型題目沒有可能出錯的儲存答案：應用程式拿學生的答案與追蹤紀錄比較。儲存型題目的內容測試則只檢查形狀。選擇題的答案只要索引指向存在的選項就通過，是非題只要是布林值就通過，找出錯誤題只要行號落在檔案範圍內就通過；而在下文的修正之前，修改題只要有預期輸出就通過。解釋原因題是自評的：學生拿自己的答案與儲存的參考答案比較。

```python
elif t == "mcq":
    self.assertTrue(0 <= ex["answer"] < len(ex["options"]), "%s: answer index" % where)
elif t == "true-false":
    self.assertIsInstance(ex["answer"], bool, where)
elif t == "find-bug":
    self.assertTrue(1 <= ex["bugLine"] <= n, "%s: bugLine out of range" % where)
```

*內容測試的節錄（已縮短）。*

還有一層完全沒有檢查。655 道練習題每一道都附有手寫的解說，在學生作答後顯示，包括答案是計算出來的那 421 道。計算出來的答案旁邊，可能出現一段沒有任何東西拿來和執行結果比對過的解說。

<a id="what-the-other-checks-covered"></a>

### 其他檢查涵蓋了什麼

- 無頭瀏覽器檢查會開啟每一堂課、渲染每一道練習題。遇到 JavaScript 錯誤，或計算型練習題指向從未執行到的內容時，它會失敗。它不會作答任何練習題。
- 「spot-check for common technical misstatements」（針對常見技術錯誤陳述的抽查）其實是用 10 個正規表示式搜尋常見的錯誤觀念，其中七個來自任務說明的清單，例如把 `range` 描述成包含終止值。對話紀錄列出了它的 16 個命中：這些地方是在陳述規則（有時是簡化版）、把該錯誤觀念描述為錯誤，或在選擇題中把它當作錯誤選項。這個工作階段的下一步就是最終報告。

所以，「every test passes」確立的是 421 道計算型練習題的答案正確，以及其餘練習題的格式有效。

<a id="my-spot-check"></a>

### 我的抽查

2026-11-08，我檢查了儲存的答案，用 Claude Code 撰寫並執行檢查。

**對每一道找出錯誤題與修改題的腳本檢查：**

- **找出錯誤（37）：** 全部 37 題中，有錯誤的程式與修正後的程式在 CPython 中行為都不同。其中 34 題，儲存的錯誤行是修正有改動的那一行。另外 3 題的修正是插入一個缺少的陳述式，題目要學生點選該陳述式應在位置的前一行；儲存的行號與此相符。
- **修改（13）：** 沒有任何一題儲存參考解答，所以預期輸出從來不是靠執行可運作的程式碼產生的。針對每題目標寫出的解答重現了全部 13 個預期輸出。有 2 道重構題，未修改的起始程式碼就已經印出預期輸出，所以學生還沒改任何東西，檢查就通過了。它們的目標是：「Rewrite the loop as a `for` loop (no index variable) that prints the same total for `size = 8`.」（把迴圈改寫成 `for` 迴圈（不用索引變數），在 `size = 8` 時印出相同的總和。）以及「Replace the whole `if`/`elif`/`else` ladder with a dictionary and one `.get()` call, keeping the output the same for `day = "sun"`.」（把整串 `if`/`elif`/`else` 換成一個字典和一次 `.get()` 呼叫，在 `day = "sun"` 時輸出保持不變。）

**對 50 筆儲存答案與解說的評判樣本。** 我用固定的亂數種子（329）隨機抽樣：12 題選擇題、10 題是非題、5 題辨認術語、5 題解釋原因與 10 份考試答案，再加上 8 道計算型練習題的解說。每個項目都附上它的程式以及該程式的真實輸出。兩個 Claude 稽核者分別評判每個項目，並執行 Python 來測試每一項關於程式行為的主張。

| 結果 | 項目數 |
| --- | --- |
| 儲存的答案錯誤 | 0 |
| 答案正確，但解說不精確或言過其實 | 3 |
| 正確 | 47 |

這三則解說是：

- 「`/` is true division and always returns a float.」（`/` 是真除法，一定回傳浮點數。）這對整數與浮點數成立，但 `(3+4j) / 2` 是複數，而同一課也有教複數。
- 一個多型範例說矩形、正方形與三角形各自「with its own implementation」（用自己的實作）回應，但 `Square` 並沒有定義 `area` 方法，而是繼承 `Rectangle` 的。
- 一則是非題解說說方法呼叫「involves an extra attribute lookup, so it is, if anything, very slightly slower」（多了一次屬性查找，所以如果有差別的話，會稍微慢一點點）。位元組碼顯示，方法查找是取代了函式的名稱查找，而不是額外增加一次；在 Python 3.15.2 上的小規模計時中，一個存款方法花了 53 ns，而對字典操作的相同函式花了 74 ns。答案本身，也就是用類別改寫程式並不會讓它變快，是正確的。

兩個稽核者對每一個答案鍵的判斷都一致。兩者都標記了多型的解說；另外兩則各由其中一個稽核者標記，另一個則把它記為小問題。

腳本檢查大約花 4 秒執行完畢。每個稽核者處理 50 個項目約花 11 分鐘，以及 140,000 到 160,000 個 token。

<a id="testing-one-proposed-fix"></a>

### 測試一個提議的修正

當時，PyFlow 檢查修改題的方式是執行學生的程式碼一次，再把輸出與儲存的輸出比較。針對那兩道重構題，我把這個檢查與另外兩種檢查做了比較：

- **結構檢查**會剖析程式碼。迴圈題要求一個 `for` 迴圈，既不迭代 `range()` 也不對串列做索引，而且不能有 `while` 迴圈。字典題要求一個字典、恰好一次 `.get()` 呼叫，而且不能有 `if`。
- **更多輸入：** 程式碼會用其他起始值再執行（`size` 為 1、5、8 與 10；`day` 的五個值），並把每次輸出與參考解答的輸出比較。

我把每種檢查套用在起始程式碼、一個正確的重構，以及為了試探這些檢查而寫的錯誤重構上。

| 任務 | 提交內容 | 現行輸出檢查 | 結構檢查 | 更多輸入 |
| --- | --- | --- | --- | --- |
| 迴圈 | 起始程式碼（帶索引的 `while` 迴圈） | 通過 | 拒絕 | 通過 |
| 迴圈 | 正確的重構 | 通過 | 通過 | 通過 |
| 迴圈 | 帶索引的 `for i in range(len(numbers))` | 通過 | 拒絕 | 通過 |
| 迴圈 | 沒有迴圈的 `sum(numbers)` | 通過 | 拒絕 | 通過 |
| 迴圈 | 一個空的 `for` 迴圈，接著 `print(36)` | 通過 | 通過 | 拒絕 |
| 字典 | 起始程式碼（`if`/`elif` 串） | 通過 | 拒絕 | 通過 |
| 字典 | 正確的重構 | 通過 | 通過 | 通過 |
| 字典 | `table[day] if day in table else 0` | 通過 | 拒絕 | 通過 |
| 字典 | 只含被測試那一天的字典 | 通過 | 通過 | 拒絕 |

七份錯誤的提交中，現行檢查一份也沒拒絕，結構檢查拒絕了五份，額外輸入拒絕了兩份。合起來它們拒絕了全部七份，而兩個正確的重構都通過了每一項檢查。兩種新檢查單獨使用都不夠：額外輸入看不到結構，結構檢查看不到結果。

<a id="fixing-pyflow-afterwards"></a>

### 之後修正 PyFlow

同一天稍晚，我在備份專案後，同樣用 Claude Code 修正了檢查發現的問題：

- **那三則解說**現在只說執行結果能支持的內容，例如「with int or float operands it always returns a float」（運算元是 int 或 float 時，一定回傳 float）。
- **每道修改題都有參考解答：** 新增 12 個檔案，加上堆疊那一課原本就有的一個。PyFlow 的內容測試現在對每道練習題執行兩個對照：解答必須通過每一項檢查，而未修改的起始程式碼必須至少有一項檢查不通過。如果把兩道重構題的新檢查拿掉，第二個對照在兩題上都會失敗，所以原本的問題現在會讓測試套件停下來。
- **那兩道重構題**宣告了結構規則與額外輸入（`size` 為 1、5 與 10；`day` 的另外四個值）。瀏覽器中的評分器用 Python 的語法樹檢查結構，用每個輸入重新執行程式碼並與參考解答比較，然後告訴學生是哪一項檢查失敗。
- **README** 現在說明哪些答案是手寫的、只檢查格式。

PyFlow 的 41 個單元與內容測試都通過，其中 5 個是把上述實驗寫成程式的新測試。無頭瀏覽器檢查也通過，而它新增的步驟會在真實應用程式中，對每道重構題提交三個版本。未修改的程式碼因結構被拒絕（「It should use a `for` loop.」），取巧的寫法因結果被拒絕（「with size = 1 your program prints 36 where a reference solution prints 1」），正確的重構則被接受。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="a-pass-means-different-things-for-different-answers"></a>

### 「通過」對不同答案代表不同的意思

那份報告是正確的，甚至點名了答案是計算出來的六種題型。「every test passes」沒有讓我看出的是：對其他 234 道練習題與 191 份參考答案來說，通過只代表格式有效。現在對每一個生成的產出物，我都會問：它的正確性是從執行中計算出來的、對照參考答案檢查的，還是只檢查了形狀？如果測試報告照這個方式分組，不必另外做稽核就能看出這個缺口。

<a id="the-test-became-the-helpers-definition-of-done"></a>

### 測試成了輔助代理人對「完成」的定義

任務說明把通過內容測試當作輔助代理人的終點線。測試檢查到的東西，每個輔助代理人都必須做對；測試沒檢查到的，就取決於任務說明的措辭與每個輔助代理人的細心程度，而最終報告仍然可以說每項測試都通過了。在我的樣本中，這份細心是撐住了，因為沒有任何儲存答案是錯的；但流程中沒有任何東西能擋下一個錯誤答案。當一個代理人撰寫測試，並指揮其他代理人產出能通過測試的內容時，我會把測試當作任務說明的一部分來審查，和審查指示一樣仔細。

<a id="computing-answers-from-the-run-is-the-design-worth-keeping"></a>

### 從執行結果計算答案，是值得保留的設計

421 個計算出來的答案不會和它們的程式脫節，即使課程的程式碼改變也一樣。在樣本中，儲存的答案都是對的，所以這個案例不是在講代理人寫出糟糕的答案鍵。重點是，如果有糟糕的答案鍵，沒有任何東西會抓到它。儲存的答案只和寫它的人一樣可靠，而且程式改變時它不會跟著改變。

能執行的答案也是檢查成本最低的。對 50 道找出錯誤題與修改題的腳本檢查只花了幾秒，而評判另外 50 個儲存項目，每個稽核者都花了大約 11 分鐘。

<a id="an-output-check-cannot-see-the-change-it-asks-for"></a>

### 輸出檢查看不到它所要求的改變

那兩道重構題要求的是結構不同、輸出相同。輸出檢查會讓起始程式碼、正確的重構，以及任何印出正確結果的其他程式都通過。真正重要的要求，也就是結構，沒有任何檢查。在這兩道題上，結構檢查加上幾組額外輸入補上了這個缺口，PyFlow 現在兩者都用。

<a id="what-i-changed-and-what-is-still-open"></a>

### 我改了什麼，還有什麼尚未解決

- **已完成：** 每道修改題都有參考解答，內容測試中也有兩個對照。
- **已完成：** 兩道重構題有結構規則與額外輸入。
- **尚未解決：** 當選擇題或是非題問的是程式行為時，從執行結果計算它的答案鍵，就像六種計算型題型已經做的那樣。
- **尚未解決：** 從追蹤紀錄產生解說中屬於事實的部分，手寫部分只保留推理。
- **尚未解決：** 依照每個答案的正確性如何確立，把測試結果分組回報。README 現在描述了這些分組；測試輸出還沒有顯示它們。

<a id="course-connections"></a>

## 課程連結

- [第 8 講的失效分類](../lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix)來自 Cemri 等人對多代理人執行軌跡的研究，把「No or Incomplete Verification」（沒有驗證或驗證不完整）列為任務驗證失效之一（[PDF 第 72 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=72)）。PyFlow 的建構過程在儲存答案這部分符合這一列：主代理人根據一個只檢查格式的測試，就接受了輔助代理人的成果。
- [第 10 講的驗證器投影片](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers)要求「1-1 MAPPING TO REQUIREMENTS IN THE INSTRUCTION」（與指示中的要求一對一對應）（[PDF 第 49 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=49)）。在其[實務延伸](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#practical-extension-verifier-errors-as-a-confusion-matrix)中，第 10 講的筆記把沒有檢查的要求解讀為會讓「incomplete work pass, a false positive」（未完成的工作通過，也就是偽陽性）。這兩道重構題符合這個解讀：「使用字典」這項要求沒有檢查，所以未修改的程式也能通過。[解答投影片](../lectures/10-evaluating-agents-terminal-bench-and-harbor.md#solution)把任務解答的用途定為「DEBUGGING YOUR VERIFIER AND ENVIRONMENT」（為你的驗證器與環境除錯）（[PDF 第 53 頁](https://web.stanford.edu/class/cs329z/slides/lecture10.pdf#page=53)）。在我補上之前，PyFlow 的修改題沒有解答可以扮演這個角色；在重構題中，參考解答正是讓額外輸入能抓到錯誤結果的關鍵。
- [第 12 講的 CodeMidas](../lectures/12-data-selection-and-quality.md#codemidas-validate-generated-coding-environments-by-running-them) 只保留起始程式碼失敗兩次、參考解答通過四次的生成任務（[PDF 第 22 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=22)）。我的修改題檢查各執行一次類似的一對對照，而抓到那兩道重構題的正是起始程式碼的對照。PyFlow 的內容測試現在對每道修改題都執行這兩個對照。[APIGen](../lectures/12-data-selection-and-quality.md#apigen-automate-several-different-checks) 對生成的呼叫依序檢查格式、執行，以及結果是否符合請求（[PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=19)）。對大多數儲存答案，PyFlow 的內容測試仍停在第一項；對修改題，它現在也會執行參考解答。[可驗證任務與環境合成](../concepts/verifiable-tasks-and-environment-synthesis.md#validate-acceptance-criteria-and-execution-controls)彙整了這些檢查。
- [結構化輸出與驗證](../concepts/structured-output-and-validation.md#three-distinct-checks)把形狀檢查（程式能否剖析它、它是否符合 schema？）與意義檢查分開，並指出「A numeric field can have the right type but the wrong value.」（數值欄位可能型別正確、數值錯誤。）儲存的選擇題答案就是這樣的欄位：內容測試檢查它的形狀，只有意義檢查（例如我的抽查）才能判斷 1 是不是正確選項。
- [合成示範與資料來源追溯](../concepts/synthetic-demonstrations-and-data-provenance.md#track-the-origin-of-each-field)中的表格，把「generated during execution」（執行期間產生）的內容與「synthesized offline」（離線合成）的內容分開，並把後者描述為「a generated candidate demonstration, not proof of live success」（一個生成的候選示範，不是實際成功的證明）。一道 PyFlow 練習題可以同時包含兩者：從執行結果計算出的答案，以及完全沒有執行任何東西就寫出的解說。

這些連結是我自己的解讀。這些課堂討論的是訓練資料、基準測試任務與多代理人軌跡，不是教材。

<a id="related-field-notes"></a>

### 相關實務筆記

- [防止程式開發代理人自己評分自己作品的關卡](agent-pipeline-verification-gates.md)在一串程式開發代理人中探討「how to stop an agent from being the judge of its own output」（如何阻止代理人當自己產出的評審）。在 PyFlow 中，撰寫測試的代理人也為那些由它評判成果的輔助代理人撰寫任務說明，所以問題也包括那個測試涵蓋了什麼。
- [當代理人驗證了計畫，但媒體產出物是錯的](agent-video-artifact-validation.md)發現它的檢查「were answering narrower questions than the task required」（回答的問題比任務要求的更窄）。PyFlow 的內容測試對儲存答案也是如此，而任務說明把這個較窄的測試變成了輔助代理人對「完成」的定義。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

- 這是在一次工作階段中建構的一個專案。我引用的報告早於後來的新增內容：它計算的是 82 堂課與 622 道練習題，現在則是 85 堂與 655 道。
- 任務說明與對話紀錄顯示的是輔助代理人被告知了什麼、回報了什麼，而不是它們採取的每一個步驟。
- 評判樣本是 796 個項目中的 50 個：這 796 個項目包括四種沒有腳本檢查的題型的 184 個儲存答案、191 份考試答案，以及 421 道計算型練習題的解說。在樣本中沒有發現錯誤的答案鍵，不代表不存在。
- 兩個稽核者，以及執行我腳本檢查的 Claude Code 工作階段，都和撰寫內容的代理人來自同一個模型家族，所以它們的一致並不是獨立的證據。[推論時擴展](../concepts/inference-time-scaling.md#more-agents-and-correlated-answers)頁面指出「Several matching answers can share one unsupported assumption.」（幾個一致的答案可能共用同一個沒有根據的假設。）關於程式行為的主張也透過執行 Python 測試過，而這一點沒有同樣的弱點。
- 對提議修正的測試只涵蓋兩道題，以及我為了試探檢查而寫的九份提交，不是真實的學生作業。結構檢查只測試它所指定的結構。
- 這些修正是由 PyFlow 自己的測試與瀏覽器檢查測試的，而它們也是用 Claude Code 寫的。還沒有學生用過新的評分器。
- 檢查是在 CPython 3.15.2 上執行的，部分在 3.11.9；應用程式在瀏覽器中執行的是 CPython 3.14。計時比較在那裡可能不同。
- 對於無法計算的答案，例如哪個術語指稱某個語法結構，最便宜又可靠的檢查是什麼？第二個模型、讓學生回報錯誤答案的按鈕，以及由人審查一小份樣本，各自會抓到不同的錯誤。
