<!-- translated-from: examples/react-trace/README.md @ b1ab526caf32025fce174114ffc4febe6f2bab81 -->
<a id="scripted-react-illustration"></a>

# 腳本化的 ReAct 示範

**腳本化示範，沒有呼叫 LLM。** 段落與決策都是固定的 Python 規則。本頁不會呼叫語言模型，也不是課程實驗。它依循 [第 1 講投影片第 35–37 頁](../../lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)中 Apple Remote 例子的形式。簡短的執行軌跡（trace）放在該講的那個段落裡。本頁則保留同一批執行的目的、預期、程序與結論。

這個問題並未出現在史丹佛的投影片中。

你不需要知道模型如何訓練，也不需要執行推論（inference）或呼叫 API。這些選擇都是 `react_trace.py` 中一般的 Python 規則。本頁並不是重播 [the agent book](https://github.com/bojieli/ai-agent-book) 中儲存的執行軌跡。

本頁有兩種使用方式。

- **閱讀它。** 先讀目的與預期，再看圖片與記錄下來的輸出，最後讀結論。
- **用程式開發代理人修改它。** 把文末的提示詞貼到 Claude Code、Codex 或 Cursor 中。代理人會在改掉一個字之後重做這個程序。

<a id="purpose"></a>

## 目的

第 1 講說，代理人迴圈（agent loop）不同於只根據既有信念來回答。[投影片第 35–36 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=35)透過 Apple Remote 的執行軌跡展示了一次這個差異：推理（reasoning）可能保留錯誤的信念，而搜尋結果可以決定下一次搜尋。[投影片第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)呈現了 ReAct 與思維鏈（chain-of-thought）的結果，以及包含幻覺在內的錯誤分析。投影片提供了故事與最終答案「keyboard function keys」（鍵盤功能鍵）。它們沒有把只依信念的答案和搜尋得到的答案並列，也沒有展示同一個問題在段落不相關、段落只是看起來像答案，或缺少轉向句時的情況。最後這些比較，包括 brightness 與證據不足的對比，都是為本頁撰寫的延伸。

這些筆記是為了在不訓練模型、不執行推論的情況下閱讀那個迴圈。這個實驗的設計，是讓讀者能看到每個答案的成因。一個問題和一個初始信念保持固定。只有段落與閱讀規則會改變。決策是以程式碼寫成的，所以每一行印出的內容都能追溯到一條規則，而不是一個被取樣的模型。問題、段落，以及 `volume`、`F14` 和 `brightness` 這些詞，都是為本頁撰寫的，好讓執行結果不依賴投影片的原始措辭。

<a id="expectation"></a>

## 預期

只依信念的答案與會改變下一次查詢的搜尋，其預期來源是課程中的 Apple Remote 問題。在[投影片第 35 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=35)中，沒有新觀察（observation）的推理可能保留錯誤的事實。在[投影片第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=36)中，一條 ReAct 執行軌跡進行搜尋，而一個結果決定了下一次搜尋；投影片的答案是 **keyboard function keys**。[投影片第 37 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=37)呈現了結果與包含幻覺在內的錯誤分析。第 5 和第 6 次執行延伸了這個腳本化例子：同一個句子由兩種規則來讀。

本頁保留了那個形式，並使用一個為這些筆記撰寫的問題。在看印出結果之前，預期七次執行會如下表所示。

| 執行 | 預期（在閱讀輸出之前寫下） |
| --- | --- |
| 1 | 段落可用，但沒有進行搜尋。答案維持初始信念 `volume`。 |
| 2 | 第一個結果說這個遙控器是為某個鍵盤製作的。下一次查詢包含 `keyboard`，這個字不在問題中。答案是 `F14`，取自第二個結果。 |
| 3 | 第一個段落就已經說了綠色按鈕送出什麼。這次執行在一次搜尋後停止，回答 `F14`。 |
| 4 | 開啟的段落沒有回答問題。下一次搜尋什麼也沒找到，並記錄 `no matching passage`。答案是 `insufficient evidence`，且不會重新使用信念 `volume`。 |
| 5 | 段落說遙控器調整亮度，而閱讀規則接受第一個看起來像事實的句子。答案是 `brightness`。這條閱讀規則是腳本化例子的延伸。 |
| 6 | 同一個段落用較嚴格的規則來讀：句子必須提到綠色按鈕。進一步的搜尋什麼也沒找到，並記錄 `no matching passage`。答案是 `insufficient evidence`。 |
| 7 | 會讓搜尋轉向的那個句子不存在。這次執行記錄了一次針對原始問題的搜尋，以及觀察 `no matching passage`。它不會憑空編造一個鍵盤查詢，答案是 `insufficient evidence`。 |

每次執行都使用相同的問題與相同的初始信念：「What does the green button on the Northwind desk remote do?」（Northwind 桌上型遙控器上的綠色按鈕有什麼作用？）信念是 `volume`。會改變的是段落與閱讀規則。

<a id="procedure"></a>

## 程序

固定不變的：問題、信念 `volume`，以及 `react_trace.py` 中的三條決策規則。每次執行之間改變的：有哪些段落可用，以及閱讀規則是嚴格的還是急躁的。

這個程序不會呼叫模型。它做的是：

1. **只依信念**，用於第 1 次執行。不搜尋。回答 `volume`。一旦開始搜尋，執行就不會再回到 `volume`。
2. **選擇段落。** 查詢的焦點是它最後一個實義詞，去掉「what」和「do」之類的字之後得到。問題的焦點是 `remote`。只有包含該焦點的段落才能被開啟。在這些段落中，程序會挑出與查詢共同字數最多的段落。
3. **決定是否停止。** 嚴格規則用於第 2、3、4、6、7 次執行，只從「green button sends X」形式的句子中作答。急躁規則用於第 5 次執行，也接受「adjusts X」或「means X」。如果兩者都不符合，而句子說「originally made for the Y」，下一次查詢就是 Y。如果一次搜尋沒有開啟任何段落，該查詢仍會被記錄，觀察為 `no matching passage`，答案為 `insufficient evidence`。第 1 次執行從未到達這一步：它根本不搜尋。

七個段落就是下方紀錄中印出的那些。第 1 和第 2 次執行共用兩個段落的組合。第 5 和第 6 次執行共用 brightness 句子，只差在閱讀規則。第 7 次執行保留 `F14` 句子，移除了轉向句。

<a id="what-the-run-printed"></a>

### 執行印出了什麼

這些圖片就是觀察，用的是程式印出的同樣文字。第一張圖是第 1–3 次執行。第二張圖是第 5 和第 6 次執行。

![不搜尋時回答 volume。第一次搜尋說遙控器是為某個鍵盤製作的。第二次搜尋回答 F14。](images/two-hop.png)

![句子說遙控器調整亮度。其中一種停止規則回答 brightness，另一種回答證據不足。](images/trap.png)

下面的區塊是 `python3 examples/react-trace/main.py` 的輸出，複製到本頁中。測試會把它與一次新的執行比對，所以修改程式時，必須在同一個 commit 中更新這份副本。

<!-- actual-output:start -->
```text
Scripted illustration, no LLM call
Question: What does the green button on the Northwind desk remote do?
Initial belief: volume

--- 1. Answer from the initial belief ---
Passages:
  - The Northwind desk remote was originally made for the Northwind keyboard.
  - On the Northwind keyboard, the green button sends F14.
Searches: none
Answer: volume
Stop: prior

--- 2. Search, then follow the first result ---
Passages:
  - The Northwind desk remote was originally made for the Northwind keyboard.
  - On the Northwind keyboard, the green button sends F14.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote was originally made for the Northwind keyboard.
Search 2
  query: Northwind keyboard
  saw: On the Northwind keyboard, the green button sends F14.
Answer: F14
Stop: answered

--- 3. The first passage already answers ---
Passages:
  - On the Northwind desk remote, the green button sends F14.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: On the Northwind desk remote, the green button sends F14.
Answer: F14
Stop: answered

--- 4. No passage answers ---
Passages:
  - The Northwind desk remote ships with a cloth pouch.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote ships with a cloth pouch.
Search 2
  query: What does the green button on the Northwind desk remote do?
  saw: no matching passage
Answer: insufficient evidence
Stop: abstained

--- 5. Trap: stop on the first fact-like sentence ---
Passages:
  - The Northwind desk remote adjusts brightness.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote adjusts brightness.
Answer: brightness
Stop: answered

--- 6. Trap: stop only when the sentence names the green button ---
Passages:
  - The Northwind desk remote adjusts brightness.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: The Northwind desk remote adjusts brightness.
Search 2
  query: What does the green button on the Northwind desk remote do?
  saw: no matching passage
Answer: insufficient evidence
Stop: abstained

--- 7. The redirect passage is missing ---
Passages:
  - On the Northwind keyboard, the green button sends F14.
Search 1
  query: What does the green button on the Northwind desk remote do?
  saw: no matching passage
Answer: insufficient evidence
Stop: abstained
```
<!-- actual-output:end -->

要再次印出，從 repository 根目錄執行：

```bash
python3 examples/react-trace/main.py
python3 examples/react-trace/test_react_trace.py
```

第二個指令會檢查七個決策，並確認複製的輸出仍與新的執行相符。出現 `Ran 8 tests` 接著 `OK`，代表這些檢查通過了。它不是另一個答案。圖片只是示意；當它們改變時請看一下。測試不會比對像素。

| 執行 | 程序如何產生印出的行 |
| --- | --- |
| 1 | 只依信念。兩個段落被顯示出來，但被忽略。 |
| 2 | 第一個段落包含 `remote`，並說遙控器是為 Northwind 鍵盤製作的。嚴格規則沒有看到「green button sends」，所以下一次查詢變成 `Northwind keyboard`。該查詢的焦點是 `keyboard`。第二個段落包含它，並說綠色按鈕送出 `F14`。 |
| 3 | 唯一的段落包含 `remote`，而且已經說綠色按鈕送出 `F14`。 |
| 4 | 收納袋的句子包含 `remote`。它不符合任何一種閱讀規則，也沒有轉向。下一次搜尋什麼都沒開啟，被記錄為 `no matching passage`。 |
| 5 | 急躁規則符合「adjusts brightness」，於是停止。 |
| 6 | 同一個句子不符合「green button sends」，也沒有轉向。下一次搜尋什麼都沒開啟，被記錄為 `no matching passage`。 |
| 7 | `F14` 句子不包含 `remote`。針對原始問題的搜尋被記錄為 `no matching passage`。少了「originally made for」句子，程序就永遠不會形成鍵盤查詢。 |

<a id="conclusion"></a>

## 結論

記錄下來的輸出符合七項預期。

| 執行 | 記錄的答案 | 與預期是否一致 |
| --- | --- | --- |
| 1 | `volume`，沒有搜尋 | 什麼都沒檢索到時，保留初始信念，如同投影片第 35 頁。 |
| 2 | 第二次查詢 `Northwind keyboard`，答案 `F14` | 一個觀察改變了下一次查詢，如同投影片第 36 頁。投影片自己的答案仍是「keyboard function keys」；`F14` 是為本頁撰寫的替代。 |
| 3 | 一次搜尋後得到 `F14` | 當第一個觀察已經回答問題時，迴圈就停止。 |
| 4 | `insufficient evidence`，接著 `no matching passage` | 關於收納袋的段落不會讓信念 `volume` 回來。失敗的後續搜尋是看得見的。 |
| 5 | `brightness` | 對急躁規則來說，一個看起來像事實的句子就足夠了。這條規則是腳本化例子的延伸。 |
| 6 | `insufficient evidence`，接著 `no matching passage` | 同一個句子對嚴格規則來說並不足夠。第 5 和第 6 次執行是本頁的延伸：兩種閱讀規則，一個句子。 |
| 7 | 一次搜尋，觀察 `no matching passage`，答案 `insufficient evidence` | 移除轉向句，就移除了鍵盤查詢。這次嘗試過的搜尋與完全不搜尋的第 1 次執行不同。 |

這次執行支持的結論很窄。固定的規則在這些段落上執行了投影片第 35–36 頁的迴圈：一個觀察可以提供下一次查詢。另外，本頁的延伸顯示，當閱讀規則改變時，同一個觀察可以產生兩種答案。一致性是透過比對印出結果與上方的預期來檢查的。

課程的下一張投影片談的是自我一致性（self-consistency），它在沒有新觀察的情況下結合多條推理路徑。這個程序沒有這樣做。這些規則是為這個迴圈撰寫的，所以兩者相符並不代表語言模型會選擇同樣的搜尋。編輯上下文、為段落排序與檢查工具參數，是另外的練習。

<a id="repeat-the-procedure-with-one-change"></a>

## 改變一處，重做這個程序

在 Claude Code、Codex 或 Cursor 中開啟這個 repository，然後貼上：

> I am learning the agent loop from this repository. I do not need an explanation of model training or inference. Read `examples/react-trace/README.md` and `examples/react-trace/react_trace.py`. From the repository root, run `python3 examples/react-trace/main.py`. Compare that output with the expectation and the recorded output in the README. In everyday language, tell me which word from the first search result shows up in the second query, and why block 5 and block 6 disagree. Then change the trap passage's word `brightness` to `warmth` in `react_trace.py`, run the program again, and show me only the lines that changed. Restore the file after I have seen the result, unless I say to keep the edit. Do not add an API key, download a model, or start a training run.

（這段提示詞請代理人閱讀本頁與程式、執行它、解釋第 5 和第 6 塊為何不同，再把 `brightness` 改成 `warmth` 重新執行。）

你應該會從代理人那裡看到：

1. 指令的輸出，以及與預期的簡短比較。第 2 次執行的第二次查詢應該包含 `keyboard`。
2. 修改之後，第 5 次執行回答 `warmth`。第 6 次執行仍然回答 `insufficient evidence`。
3. 除非你要求保留修改，否則段落會被還原成 `brightness`。

代理人會執行這個程序，並和你一起做那個小修改。上方的預期、紀錄與結論，仍然是未經修改之練習的紀錄。
