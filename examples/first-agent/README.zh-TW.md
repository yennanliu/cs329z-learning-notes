<!-- translated-from: examples/first-agent/README.md @ 8faa38009fa32219b5d62a446673bdc24e7a0511 -->
<a id="your-first-agent-loop"></a>

# 你的第一個代理人迴圈

**這是實務延伸，不是課程實驗。** 這是為這份筆記撰寫的一個小程式。一個本機語言模型提出工具呼叫（tool call），由程式檢查並執行。它就是[第 1 講：代理人迴圈](../../lectures/01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)與[第 4 講：一次工具呼叫中發生了什麼？](../../lectures/04-tool-use.md#what-happens-in-a-tool-call)裡的那個迴圈，做成了可以執行的版本。

和[腳本化的 ReAct 示意](../react-trace/README.md)不同，這裡的決定來自真正的模型，所以一次執行可能會讓你意外。

<a id="what-the-program-does"></a>

## 這個程式做什麼

模型會拿到一個問題和兩個工具：

- **`lookup_term`** 從這份 wiki 的[詞彙表](../../GLOSSARY.md)讀取一個定義。
- **`calculator`** 計算像 `0.9 ** 3` 這樣的算式。它只接受數字與 `+ - * / **`，所以模型提出的呼叫無法執行其他程式碼。

每一回合，程式都會把對話送給模型。如果回覆提出了工具呼叫，程式會逐一檢查（工具是否真的存在、引數是否為字串）、執行它，並把結果附加到對話中。錯誤的呼叫不會被執行；錯誤訊息會作為結果送回給模型。當模型的回覆不含工具呼叫時，那個回覆就是答案。如果過了六個回合仍沒有答案，程式也會停止。

預設的問題需要用到兩個工具：一個用來查 `pass^k` 是什麼意思，另一個用來做算術。

> Look up pass^k in the glossary. If an agent succeeds on a task 90% of the time and its trials are independent, what is its pass^3?

（在詞彙表中查 pass^k。如果一個代理人在某個任務上有 90% 的機率成功，且各次嘗試彼此獨立，它的 pass^3 是多少？）

![代理人迴圈：模型做決定，工具採取行動，程式再把每個結果送回去。](../../resources/agent-loop.svg)

<a id="run-it"></a>

## 執行它

你需要 Python 3.9 或更新版本。不需要安裝任何 Python 套件。

1. 安裝 [Ollama](https://ollama.com)，它可以在你自己的電腦上執行模型。
2. 下載模型，大約 2 GB：

   ```sh
   ollama pull qwen2.5:3b
   ```

3. 在儲存庫根目錄執行代理人：

   ```sh
   python3 examples/first-agent/agent.py
   python3 examples/first-agent/agent.py "What does ReAct stand for?"
   ```

沒有 Ollama？改為印出下面這次錄下來的執行：

```sh
python3 examples/first-agent/agent.py --replay
```

<a id="a-recorded-run"></a>

## 一次錄下來的執行

<!-- recorded-run:start -->
```text
Question: Look up pass^k in the glossary. If an agent succeeds on a task 90% of the time and its trials are independent, what is its pass^3?
Model:    qwen2.5:3b (Ollama, temperature 0)

Turn 1  model proposes  lookup_term({"term": "pass^k"})
        program runs    lookup_term -> pass^k: A repeated-trial metric that asks whether all k trials of the same task succeeded, rewa…
Turn 1  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 2  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 3  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 4  model proposes  calculator({"expression": "calculator.Evaluate('0.9 ** 3')"})
        program runs    calculator -> error: only numbers and + - * / ** ( ) are allowed
Turn 5  model proposes  calculator({"expression": "0.9 ** 3"})
        program runs    calculator -> 0.729
Turn 6  model answers   The calculation of 0.9 raised to the power of 3, which is the value of pass^3, results in 0.729. This represents the probability of success in three out of three trials.
Stopped: the model answered instead of proposing another tool call.
```
<!-- recorded-run:end -->

逐回合來看發生了什麼：

- **第 1 回合。** 模型一次提出了兩個呼叫：查詢詞彙表，以及一個計算。它在讀到定義之前就寫好了計算，所以它是猜測 pass^3 代表 0.9 × 0.9 × 0.9。猜對了，但這個猜測並不是根據查詢結果。
- **錯誤的算式沒有被執行。** 模型把算術包進了程式碼裡：`calculator.Evaluate('0.9 ** 3')`。計算機只接受數字與運算子，所以呼叫失敗，錯誤訊息被送回給模型。
- **第 2 到第 4 回合。** 模型又送出同樣的錯誤呼叫三次。錯誤訊息告訴它什麼是被允許的，卻沒有指出哪裡錯了，而模型也沒有改變做法。
- **第 5 回合。** 模型送出單純的算式 `0.9 ** 3`，得到 0.729。
- **第 6 回合。** 模型給出答案。這是上限允許的最後一個回合；只要再多一次失敗的呼叫，這次執行就會在沒有答案的情況下結束。

最終答案是正確的：在各次嘗試彼此獨立的情況下，pass^3 = 0.9³ = 0.729。得到答案的過程說明了為什麼程式要檢查呼叫，而不是直接信任它們，也說明了當回饋沒有幫助時，小模型可能會一再重複同樣的錯誤。

這次執行在一台 M2 Pro Mac 上大約花了 15 秒。在同一台機器上執行三次，得到的輸出都相同。

<a id="things-to-try"></a>

## 可以試試看的事

- **問一個不需要工具的問題**，例如「What is 2 + 2?」或「Say hello.」。模型還會呼叫工具嗎？
- **查一個不在詞彙表裡的詞。** 模型會怎麼處理 `No glossary entry`？
- **用 `--max-turns 5` 降低回合上限。** 如果你的執行和錄下來的那次一樣，這個上限會讓它在給出答案的前一回合就結束。這種情況發生時，代理人應該回報什麼？
- **改善錯誤訊息。** 在 `calculator()` 中，讓錯誤訊息引用被拒絕的算式，並給一個範例，例如 `0.9 ** 3`。模型會更快恢復嗎？為模型撰寫的回饋也是工具設計的一部分。
- **用 `--model` 試試更小的模型**，例如 `qwen2.5:0.5b`。注意它是否會呼叫不存在的工具、漏掉引數，或沒有查任何東西就給出答案。

<a id="how-the-code-maps-to-the-loop"></a>

## 程式碼如何對應到迴圈

全部都在 [`agent.py`](agent.py) 裡，大約 230 行。

| 迴圈步驟 | 程式碼 |
| --- | --- |
| 模型做決定 | `run()` 把對話送給 `chat()`，後者帶著 `TOOLS` 中的工具定義呼叫 Ollama 的 `/api/chat`。 |
| 程式檢查呼叫 | `run_tool()` 在執行任何東西之前，拒絕未知的工具與錯誤的引數。 |
| 工具採取行動 | `lookup_term()` 與 `calculator()`。 |
| 結果送回來 | 結果被附加為一則 `tool` 訊息，讓模型在下一回合看到它。 |
| 迴圈停止 | 當回覆中沒有工具呼叫時，或達到 `MAX_TURNS` 之後。 |

`test_agent.py` 用一個替身模型來檢查工具、各項檢查與迴圈，所以不需要 Ollama 也能執行：

```sh
python3 examples/first-agent/test_agent.py
```

<a id="limits"></a>

## 限制

- 3B 模型很小。它可能呼叫錯誤的工具、傳入錯誤的引數，或沒有查證就回答。程式能攔下錯誤的呼叫，卻無法判斷最終答案是否正確。
- 執行時使用溫度 0 與固定的種子，但輸出仍可能因機器與 Ollama 版本不同而有差異。
- 錄下來的執行只是一台機器上的一次執行，不是對模型成功頻率的量測。
