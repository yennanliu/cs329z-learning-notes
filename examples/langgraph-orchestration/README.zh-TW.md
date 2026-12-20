<!-- translated-from: examples/langgraph-orchestration/README.md @ b2aba8fac3f1cf469fbf070236770d235de1acbe -->
<a id="langgraph-orchestration-a-runnable-notebook"></a>

# LangGraph 編排：一份可執行的 notebook

第 5 講用 LangGraph 建了一個小型的行事曆工作流程：讀取一個請求，檢查它是否有標題、日期與時間，然後把它加入行事曆。這份 notebook 用你可以執行和修改的程式碼重建了這個工作流程。你不需要模型的 API 金鑰。課堂中呼叫模型的兩個步驟，被換成了簡單的 Python 替代品。

**這是貢獻者的範例，不是課程的實作作業。** 它是為這些筆記而寫的，依照[第 5 講第 3 部分](../../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)的內容。第 6 節中，執行會停下來等待一個人核准寫入行事曆（模擬：它只會印出事件），這部分超出了投影片的範圍。課堂是用 Temporal 而不是 LangGraph 來討論這類持久性（[第 5 部分](../../lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122)）。

部分程式碼改編自 [LangChain Academy](https://github.com/langchain-ai/langchain-academy)，採用 MIT 授權。詳情見下方的「來源與授權」。

由 [@Chu-c-git](https://github.com/Chu-c-git) 貢獻。

<a id="purpose"></a>

## 目的

這份 notebook 幫助你回答兩個問題：

- 在這個工作流程中，由誰決定下一步：Python 程式碼、一個人，還是模型？
- 一次執行要如何在寫入行事曆之前停下來、等待一個人，然後從停下的地方繼續？

<details>
<summary><strong>它展示了什麼</strong></summary>

| Notebook 章節 | 你會學到什麼 | 課堂在哪裡討論 |
| --- | --- | --- |
| 1. State（狀態）、2. Nodes（節點） | 狀態是每個步驟都能讀取的共享資料。每個步驟只回傳它改變的欄位。 | [第 3 部分](../../lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77)，[PDF 第 53-64 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=53) |
| 3. Conditional route（條件路由）、5. Run both paths（執行兩條路徑） | 由一個 Python 函式挑選下一步，所以這個圖是工作流程，不是代理人。 | [一個有條件的行事曆工作流程](../../lectures/05-frameworks-and-orchestration.md#a-conditional-calendar-workflow)，[PDF 第 66-71 頁](https://web.stanford.edu/class/cs329z/slides/lecture05.pdf#page=66) |
| 4. Visualize the graph（將圖視覺化） | 一張呈現圖所允許之每條路徑的圖片。 | [一個有條件的行事曆工作流程](../../lectures/05-frameworks-and-orchestration.md#a-conditional-calendar-workflow)中的路由圖 |
| 6. Pause for human approval（暫停等待人工核准） | 在事件被寫入之前，由一個人核准、編輯或拒絕它。 | 不在投影片中。課堂筆記提到工作流程可以「暫停等待核准」（"pause for approval"）（[回顧](../../lectures/05-frameworks-and-orchestration.md#recap-dspy-langgraph-and-langchain)），也提到預建代理人的範例並不代表模型可以在沒有檢查或核准的情況下行動（[代理人迴圈](../../lectures/05-frameworks-and-orchestration.md#an-agent-loop-uses-a-different-edge-decision)）。 |

</details>

<a id="run-it"></a>

## 執行它

你需要：

- [uv](https://docs.astral.sh/uv/)。它會讀取 `.python-version`，必要時幫你下載 Python 3.13。
- 網路連線，只有繪製圖片時才需要。

就這樣。`uv sync` 會依照 `uv.lock` 中的確切版本，安裝 `langgraph` 與 `notebook` 這兩個套件。

從 repository 根目錄執行：

```sh
cd examples/langgraph-orchestration
uv sync                              # create .venv and install the locked versions
uv run jupyter notebook langgraph_orchestration.ipynb
```

沒有 uv？使用 Python 3.12 或更新版本，以及 `requirements.txt`：

```sh
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook langgraph_orchestration.ipynb
```

於 2026-12-05 測試，使用 Python 3.13.18、langgraph 1.2.25、langchain-core 1.9.1、pydantic 2.14.4 與 notebook 7.6.6。

圖片來自 `draw_mermaid_png()`，它會把圖表送到一個線上服務。如果你沒有連網，可以改用 `print(graph.get_graph().draw_mermaid())` 把圖表以文字印出。

<details>
<summary><strong>在 VS Code 中執行</strong></summary>

如果你在 VS Code 中開啟整個 repository，核心選擇器不會顯示這個資料夾的 `.venv`。VS Code 只會在你開啟的資料夾最上層尋找它。指定一次即可：

1. 在這個資料夾中執行 `uv sync`，讓 `.venv` 存在。
2. 開啟命令選擇區（Command Palette），執行 **Python: Select Interpreter**，並選擇 **Enter interpreter path...**。
3. 在 Windows 上輸入 `examples/langgraph-orchestration/.venv/Scripts/python.exe`，在 macOS 與 Linux 上輸入 `examples/langgraph-orchestration/.venv/bin/python`。
4. 在 notebook 中開啟核心選擇器，選擇 **Select Another Kernel** → **Python Environments** → `langgraph-orchestration`。如果它沒有列出，請重新整理清單。

或者略過這些步驟：直接把 `examples/langgraph-orchestration` 本身當作 VS Code 的資料夾開啟，VS Code 就會自己找到 `.venv`。

</details>

<details>
<summary><strong>來源與授權</strong></summary>

notebook 的部分內容來自以下 [LangChain Academy](https://github.com/langchain-ai/langchain-academy) notebook，並經過改寫以配合第 5 講的行事曆工作流程。

| 來源 notebook | 用於 | 改了什麼 |
| --- | --- | --- |
| [Module 2: `state-schema.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-2/state-schema.ipynb) | 1. State、2. Nodes、3. Conditional route | 第 2 節保留了隨機的「心情」（mood）圖作為暖身，並把狀態改名為 `MoodState`。第 3 節把隨機選擇換成檢查行事曆欄位是否已填寫。 |
| [Module 3: `dynamic-breakpoints.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-3/dynamic-breakpoints.ipynb)、[`breakpoints.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-3/breakpoints.ipynb)、[`edit-state-human-feedback.ipynb`](https://github.com/langchain-ai/langchain-academy/blob/main/module-3/edit-state-human-feedback.ipynb) | 6. Human approval | 原始版本是讓一個正在呼叫工具的模型暫停。這裡的暫停點就在寫入行事曆之前，而且不需要模型 API 金鑰。 |

LangChain Academy 採用 MIT 授權。授權副本在 [LICENSE-langchain-academy](LICENSE-langchain-academy)。它涵蓋改編自 LangChain Academy 的程式碼，而不是整個資料夾。

<details>
<summary>MIT 授權全文</summary>

```text
MIT License

Copyright (c) 2026 LangChain, Inc.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>

</details>

<a id="related-notes"></a>

## 相關筆記

- [第 5 講：框架與編排](../../lectures/05-frameworks-and-orchestration.md)
- [工作流程與代理人](../../concepts/workflows-vs-agents.md)
- [持久執行與重試](../../concepts/durable-execution-and-retries.md)
- [Gemini LangGraph 研究迴圈實務筆記](../../field-notes/gemini-langgraph-research-agent.md)：一個較大型的開源 LangGraph 代理人的實作研究
