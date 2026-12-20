<!-- translated-from: LEARN_WITH_AGENT.md @ 80c285af33336dc83d23c730a12b467ef197ebe4 -->
<a id="learn-with-an-ai-assistant"></a>

# 和 AI 助理一起學習

你可以把這些筆記交給一個能讀取本機 checkout 檔案的助理使用，或把相關的 Markdown 檔案上傳到聊天助理。只有在助理能抓取網頁時，給它 repository 的連結才有用；在依賴它的回答之前，先確認它真的讀了那些檔案。如果你的助理會建議你的下一句提示詞，學習時可以考慮關掉這個功能，讓你在步驟 3 寫的回答是你自己的；在 Claude Code 中，可以在 `/config` 關閉 **Prompt suggestions**，或在使用者設定中設定 `"promptSuggestionEnabled": false`。

<a id="a-study-session"></a>

## 一次學習流程

[學習指南](STUDY_GUIDE.md)會建議你讀什麼。如果主題跨越多堂課，使用其中一條[閱讀路線](STUDY_GUIDE.md#learn-a-topic-in-order)，從你還說不清楚的第一步開始。如果是具體的工程問題，使用其中一條[問題路徑](STUDY_GUIDE.md#answer-a-specific-question)，它會比較幾個案例，最後附上一個練習。兩者都不需要載入每一個連結的頁面。

1. 開啟[索引](INDEX.md)和你想學的[課堂頁面](INDEX.md#lectures)，或把這些檔案交給你的助理。如果你有的是實務問題，就選一條[問題路徑](STUDY_GUIDE.md#answer-a-specific-question)。當某個問題或主題需要時，再開啟相關的概念頁與實務筆記（field note）。
2. 請助理在開場訊息中問你已經知道什麼，並提出一份暫定的學習路線圖、完成標準，以及大約需要的時間或互動次數。路線圖應包含該堂課與它開啟的相關頁面中的反思問題，並說明每一題是現在處理、延後到某個指名的後續主題，還是列為選讀。助理可以在你回答之後調整路線圖。如果你是接續先前的學習，請它先讀你的進度檔，看看你上次停在哪裡（用 `@` 附上檔案，比請它去讀檔案更可靠）。接著請它像步驟 1 那樣開啟課堂來源，並做下方起始提示詞中的投影片檢查；在第一個練習之前，先對照這些來源簡短複習已經學過的內容，並確認你還記得什麼。存下來的回顧可能過時，或記錄了錯誤的理解，所以以來源為準。
3. 請助理解釋一個觀念，然後請你把它套用到一個新的例子。先用自己的話回答，再請它給回饋。回饋之後，請助理再提供一兩個不同情境的例子，讓你看到這個觀念再次被套用，加深理解；當你的回答暴露出誤解時特別有用。
4. 請助理為每個說法引用背後的筆記；當它能存取原始的課堂 PDF 時，也引用相關的投影片。如果某張投影片擷取出的文字很少，助理應該先檢查投影片內容是否以圖片呈現；如果是，它必須把該頁算繪成圖片並親自閱讀圖片，才能斷定這張投影片沒有答案。如果因為沒有安裝 PDF 工具而無法算繪或擷取文字，那是缺少工具，而不是投影片無法取得；助理應該說出錯誤訊息所指出的工具，而不是回報來源無法存取。把實務筆記視為個人經驗，而不是課程的主張。
5. 在學習過程中持續讓路線圖保持可見，把各主題標記為已完成、進行中或即將進行。預估可能會依你的回答而改變。
6. 最後做一個簡短回顧：你理解了什麼、還有什麼不確定，以及下一步該讀哪個來源。當一堂課結尾的反思問題都回答完之後，再請助理用條列方式列出這次學習中的應用問題與答案。如果你想分享一個問題、來源或經驗，請助理幫忙起草一份小小的貢獻，並建議它適合放在哪裡。如果你會在另一次學習中繼續，請助理維護一個進度檔，在每完成一個主題後以及結束時更新它：路線圖狀態、每個已完成主題的幾行摘要、需要再回頭看的誤解，以及下次從哪裡開始。每完成一個主題就更新，代表學習中斷時最多只會損失一個主題。把檔案放在 Git 會忽略的 `local-notes/`；如果你的助理無法在 checkout 裡寫入，或你希望檔案在重新 clone 之後仍然保留，就放在 repo 以外的資料夾。用課堂與主題的名稱來指稱，而不要依賴檔案路徑，因為路徑可能在兩次學習之間改變。

<a id="start-studying"></a>

### 開始學習

> Help me study a CS 329Z lecture from this repo. Ask which lecture if I haven't chosen one. If I have a progress file from an earlier session, read it first to see where I left off. Then read INDEX.md and that lecture note; open related concept or field-note pages only when they help answer a question or develop the current topic. Before teaching, confirm you can open the lecture's slide PDF by reporting its page count and the title of one slide the note cites, without summarizing its content; if you cannot, tell me what you observed: no slide PDF listed on the course page, a download that failed, or a downloaded PDF you could not read or render. Name the missing tool when the error identifies it. Then ask what I already know and give me a short roadmap. If I am continuing from a progress file, briefly review the topics it lists as covered against the note and slides before the first exercise, and point out anything in the file they do not support. Teach one concept at a time and check my understanding with examples. Cite the notes and slides when accessible, distinguish course material from field notes, and say when a source is unavailable. If a slide's text extraction is sparse, first check whether the slide's content is presented as an image; if so, render the page as an image and read it before concluding it has no answer. End with a brief recap and what to read next. If I keep a progress file, update it after each topic and with the recap. Once the lecture's closing reflection questions are answered, then list the session's questions, my answers, and the feedback given.

（這段提示詞請直接複製貼上；也可以請助理用中文和你對話。）

<a id="learn-from-a-field-note"></a>

### 從一篇實務筆記學習

從某堂課的 **Practice connections（實務連結）** 開始，或在[學習指南](STUDY_GUIDE.md#answer-a-specific-question)中選一個問題。告訴助理你是想理解一個概念、做出一個設計決策，還是除錯一個失敗。你不需要有自己已部署的系統；一個假設的例子就夠了。

1. 先用連結的課堂或概念頁解釋相關的課程觀念。
2. 讀一個案例。找出作者的處境、決策、證據與限制。區分觀察到的行為、原始碼中的發現、示意說明，以及提出的改進；不要把一個小實驗變成一般性的建議。
3. 用自己的話回答案例的問題，再為你自己的情況提出一個決策或檢查。問問看：什麼證據會支持或改變這個決策。
4. 有幫助時，再比較第二個有不同失敗或限制的案例。最後說明什麼可以遷移、什麼不行，以及什麼仍未驗證。把尚未解決的問題加到學習回顧中，而不是要求把每條路徑都走完。

> Help me explore [my question] using the question paths in STUDY_GUIDE.md. Ask about my goal and situation, explain one relevant concept, then read one field note with me. Distinguish observations from proposals and explain what the evidence supports. Ask me to apply the idea before giving feedback or introducing a contrasting case. Cite the pages you actually read.

<a id="turn-a-discussion-into-a-contribution"></a>

### 把討論變成一份貢獻

> I have a question, source, or experience to add to these notes. Ask one clarifying question at a time, help me connect it to the existing material, and draft a small contribution in my words. Suggest where it belongs, or an issue if the placement is unclear. Do not invent evidence or submit anything before I review it.

這些筆記是[原始課程教材](https://cs329z.stanford.edu/)的輔助資料，你可以在閱讀助理解說的同時開啟原始教材。

<a id="a-scripted-trace-you-can-read-or-change"></a>

## 一份你可以閱讀或修改的腳本化軌跡

[第 1 講](lectures/01-introduction-to-agentic-systems.md#scripted-illustration-no-llm-call)中 CoT 與 ReAct 的比較附有一段簡短的腳本化軌跡（trace）。[可執行的副本](examples/react-trace/README.md)會標明自己是腳本化示範，不會呼叫語言模型。如果你想修改其中一段，那一頁有給 Claude Code、Codex 或 Cursor 使用的提示詞。
