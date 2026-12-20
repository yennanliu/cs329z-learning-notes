<!-- translated-from: examples/queue-risky-step/README.md @ 44326dd31ad7288087c88700ae9cbbfce160d849 -->
<a id="queue-the-risky-step-a-small-model-of-one-guard-rule"></a>

# 把有風險的步驟排入佇列：一條防護規則的小型模型

這是實務筆記[把有風險的步驟排入佇列，而不是整次執行](../../field-notes/queue-the-risky-step-not-the-run.md)的可執行示例。它模擬了貢獻者為一個程式開發代理人撰寫的外掛中的一條規則。這條規則決定哪個步驟執行、哪個步驟詢問使用者，以及哪個步驟在佇列中等待。它是為這個 wiki 簡化的模型，不是該外掛的程式碼。

<a id="what-it-does"></a>

## 它做什麼

有兩項設定決定每個指令的處理方式。程式碼使用程式碼字型中的名稱：

- 由誰回答（`answer`）：`me`（由人回答代理人的問題）或 `llm`（人不在時由代理人自行決定）。
- 遠端步驟（`remote_update`）：`allow`（可見的步驟會執行）或 `guarded`（可見的步驟會被擋下）。在 `answer: llm` 下，被擋下的步驟會在佇列中等待。在 `answer: me` 下，有兩種可見步驟會執行：對 `main` 以外的具名分支進行一般的 push，以及 `gh pr` 或 `gh issue` 的建立、留言或編輯（還有 `gh pr review`）。其他所有可見步驟都會先詢問。這包括 push 到 `main`、強制 push、刪除分支、合併，以及任何刪除操作。

當其他人可以看到一個指令的結果時，這個指令就是「可見的」：例如 `git push`，或不在讀取清單中的 `gh` 指令（`gh pr view` 這類就是清單中的讀取）。模型會讀取一行串接指令中的每個指令，例如 `pytest -q && git push`。它也會找出前綴之後的 `git` 或 `gh`，例如 `sudo` 或 `GIT_TRACE=1`。如果模型無法讀懂一個指令，就會把它算作可見的。例如 `bash -c '...'`、`$(...)`、`$G`，以及一行裡面含有兩行的情況。所以有疑慮時，規則會擋下該步驟。

這個模型詢問的步驟比實務筆記的表格所列的更多，因為它只讓一般形式的指令執行。真正的防護機制還涵蓋工單寫入、映像檔 push 與部署。這個模型省略了這些。

`run_task` 以 `answer: llm` 與 `remote_update: guarded` 執行一個包含七個步驟的任務，有兩種方式：

- `wait`：第一個可見步驟會讓執行停下，就像權限提示一樣。
- `queue`：可見步驟會進入佇列，執行繼續進行。需要某個已排入佇列步驟的步驟，會和它一起在佇列中等待。在示範中，`gh pr checks` 需要那個 pull request，所以雖然它是讀取操作，仍會等待。

<a id="run-it"></a>

## 執行它

需要 Python 3.9 或更新版本，且只用到標準函式庫。

```sh
python3 queue_rule.py demo      # the settings table and the two runs
python3 queue_rule.py selftest  # assert-based checks
```

<a id="output"></a>

## 輸出

```text
Settings table for three commands:
  answer=me  remote_update=allow   'pytest -q' -> run, 'git push origin feat/retry' -> run, 'git push origin main' -> run
  answer=me  remote_update=guarded 'pytest -q' -> run, 'git push origin feat/retry' -> run, 'git push origin main' -> ask
  answer=llm remote_update=allow   'pytest -q' -> run, 'git push origin feat/retry' -> run, 'git push origin main' -> run
  answer=llm remote_update=guarded 'pytest -q' -> run, 'git push origin feat/retry' -> queue, 'git push origin main' -> queue

One task with answer=llm, remote_update=guarded:
  wait : 2 of 7 steps done, queued for the person: []
  queue: 4 of 7 steps done, queued for the person: ['git push origin feat/retry', 'gh pr create --fill', 'gh pr checks']

With 'queue', the person returns to one question: Ship the queued steps? (Ship or Wait)
```

<a id="limits"></a>

## 限制

這七個步驟是為了示範而編造的。這些計數顯示的是規則對某一個序列的作用，而不是真實任務遇到可見步驟的頻率。這個模型不會把佇列存到磁碟、不會執行指令、不會記錄步驟或決定，也不會顯示人的回答。

這個模型的其他限制：

- 不在讀取清單中的 `gh` 指令會被算作寫入，例如 `gh auth status`。這會擋下比需要更多的步驟，但不會讓新的寫入通過。
- 模型只讀取指令列。如果是由腳本或其他直譯器執行 `git push`，例如 `./deploy.sh` 或 `python3 -c '...'`，模型就看不到。
- 一個詞中只要有任何 `$`，整行就會變得無法讀懂，例如 `echo $HOME`。這會擋下比需要更多的步驟。
- 不在本地清單中的 `git` 子指令會被算作可見的，例如 `git send-pack`。這同樣會擋下比需要更多的步驟。
- 不在清單中的前綴會隱藏其後的指令，例如 `timeout 5 git push`。清單中有 `sudo`、`env`、`xargs`、`nice`、`time`、`command` 與 `nohup`。
- 只有當步驟本身表明時，模型才知道某個步驟需要另一個步驟。真正的防護機制並不追蹤這一點：在那裡，即使 pull request 仍在佇列中，`gh pr checks` 也會執行。
