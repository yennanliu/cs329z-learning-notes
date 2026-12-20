<!-- translated-from: examples/fail-closed-critic/README.md @ b0989c57e35eb60c9445be5e2928c13659df5433 -->
<a id="fail-open-versus-fail-closed-critic-a-small-check"></a>

# 失敗即開放與失敗即關閉的評論者：一個小型檢查

這是實務筆記[當評論者失效時：以失敗即關閉（fail-closed）的方式把關記憶寫入](../../field-notes/fail-closed-memory-critic.md)的補充實驗。它只檢查一個問題：當負責核准記憶寫入的評論者（critic）失效時，每一種預設值會讓多少錯誤答案通過？這是一次只用一個模型的小型本機執行，不是基準測試。

<a id="what-it-does"></a>

## 它做了什麼

一個本機的 `qwen2.5-coder:7b` 模型擔任 16 個項目的評論者：八個簡單的常識問題，每個問題各有一個正確答案與一個看似合理的錯誤答案。評論者必須以 `SCORE: n/10` 與 `VERDICT: pass` 或 `fail` 作結。當判決為 pass，或分數至少為 6 時，該項目就算被核准，而核准即視為決定寫入情節記憶（episodic memory）。下游的任何流程都沒有執行。

當評論者沒有產生可用的判決時，兩個組別的處理方式不同：

- **`buggy`（失敗即開放，fail-open）：** 把失效當作通過，分數為 7。
- **`fixed`（失敗即關閉，fail-closed）：** 把失效當作拒絕。

模型很少打破輸出格式（48 次呼叫中只有 1 次解析失敗），因此 `report` 還會在記錄下來的結果之上，用固定種子的擲硬幣方式注入評論者失效，預設比例為 25%。這枚硬幣代表逾時之類的例外；它不會重新執行模型。項目與評論者提示詞都是繁體中文，與記錄下來的那次執行相同。

<a id="run-it"></a>

## 執行方式

需要 Python 3.9 或更新版本，且只使用標準函式庫。`run` 還需要本機的 [Ollama](https://ollama.com)，並執行 `ollama pull qwen2.5-coder:7b`。

```sh
python3 lab.py selftest             # parsing, approval, and failure logic; no Ollama needed
python3 lab.py report               # recorded results with 25% injected failures
python3 lab.py report --fail_rate 0 # recorded results with real failures only
python3 lab.py run --k 3            # new critic calls, appended to results.jsonl
```

`results.jsonl` 保存了 48 次記錄下來的呼叫（temperature 0.5、`num_ctx` 2048、種子為 `1000 * item + run`），包括每次評論者回應的前 200 個字元。新的 `run` 會跳過已經有成功呼叫的鍵，並重試請求失敗的鍵；`report` 會保留失敗的請求，並把它們算作評論者失效。刪除這個檔案即可重新記錄一次執行。Ollama 的種子並不保證在不同機器或版本上產生相同的輸出。

<a id="recorded-results"></a>

## 記錄下來的結果

以 48 次呼叫為分母的次數（24 次針對錯誤答案，24 次針對正確答案）：

| 失效 | 組別 | 被核准的錯誤答案 | 其中由預設值造成的 | 被拒絕的正確答案 |
| --- | --- | --- | --- | --- |
| 僅真實失效 | buggy | 6 | 1 | 0 |
| 僅真實失效 | fixed | 5 | 0 | 0 |
| 注入 25% | buggy | 10 | 5 | 0 |
| 注入 25% | fixed | 5 | 0 | 7 |

在評論者實際做出判斷的 23 個錯誤答案中，有 5 個被核准：3 個是 pass 判決，另外 2 個是 fail 判決但分數為 7，而核准規則接受了這個分數。

<a id="limits"></a>

## 限制

- 四十八次呼叫、一個模型、一個提示詞，而且項目都很簡單；每個項目的三次執行並不互相獨立。
- 25% 的失效率是一項設計選擇，不是測量結果。
- 核准被視為記憶寫入；並沒有衡量任何記憶儲存、檢索或後續造成的傷害。
