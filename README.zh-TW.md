<!-- translated-from: README.md @ 8d2f268f9c97e665f14d54f1c0b58f1c2b5c59f7 -->
<a id="cs-329z-learning-wiki"></a>

# CS 329Z 學習 Wiki

[English](README.md) · **繁體中文** · [網站版](https://yennanliu.github.io/cs329z-learning-notes/)

[![內容授權：CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](LICENSE) [![程式碼授權：MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE-CODE)

這是史丹佛大學 CS 329Z（一門關於 AI 代理人的課程）的非官方社群 wiki。內容包含 **17 份課堂導讀**與 **60 篇以上的實務筆記（field notes）**，介紹如何建構、測試與除錯 AI 代理人。

> **語言說明：** 整份 wiki 現在都有繁體中文版。在網站上，每一頁都有語言切換，可以在英文與繁體中文之間切換。

**第一次接觸 AI 代理人？** 你不需要修過這門課，也不需要做過代理人。知道什麼是 API 會有幫助。選一列最符合你的情況：

| 你是… | 從這裡開始 |
| --- | --- |
| 剛接觸代理人 | 先看[從一個代理人迴圈開始](#start-with-one-agent-loop)，再走[第一條閱讀路線](STUDY_GUIDE.md#understand-how-agents-work) |
| 正在建構或除錯代理人 | 找最接近你問題的[問題路徑](STUDY_GUIDE.md#answer-a-specific-question)，例如[什麼時候該停止](STUDY_GUIDE.md#stopping-and-completion) |
| 正在跟著課程進度 | [依課程順序排列的所有課堂導讀](INDEX.md#lectures) |

想要有人帶著學？可以用這份 wiki 裡的提示詞[和 AI 助理一起學習](#use-ai-to-study-this-lesson)。

![CS 329Z 一覽：基礎（1–2）、建構代理人（3–8）、資料與最佳化（9–12）、評估與安全（13、15、17），以及程式開發與主動式代理人（18–19）。數字代表課堂導讀的編號。](resources/cs329z-course-map.svg)

[依課程順序排列的所有課堂導讀](INDEX.md#lectures) · [接下來讀什麼](STUDY_GUIDE.md)

<a id="start-here"></a>
<a id="bring-your-question-to-an-agent"></a>

<a id="start-with-one-agent-loop"></a>

## 從一個代理人迴圈開始

先讀第 1 講的代理人迴圈，然後回答這個問題：**當工具回傳新資訊時，由誰決定下一步？哪些步驟可以完全交給你的程式處理？**

**[閱讀第 1 講的代理人迴圈](lectures/01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)**

接著看一次實際執行。在[你的第一個代理人迴圈](examples/first-agent/README.md)裡，一個在你自己電腦上執行的小模型會呼叫兩個工具。錄下來的執行紀錄顯示，程式連續四次拒絕同一個錯誤的呼叫，模型才終於做對。不必安裝任何東西就能閱讀這份紀錄。

<a id="use-ai-to-study-this-lesson"></a>

### 用 AI 學習這一課

用一個能讀取檔案的 AI 助理開啟這個 repo，貼上下面的提示詞：

> Read the agent loop section in lectures/01-introduction-to-agentic-systems.md with me. Ask what I already know, walk me through one example, then ask who decides the next step after a tool returns. Let me answer before giving feedback, and cite the section you read.

也可以請助理用中文和你對話。適用於任何課堂、主題或實務筆記的提示詞，請見 [AI 學習指南](LEARN_WITH_AGENT.md)。

<a id="what-a-study-conversation-can-look-like"></a>

<details>
<summary>看看一段學習對話可能長什麼樣子</summary>

![一段學習對話的範例：從「代理人什麼時候該停止」開始，讀課程中「上限」與「完成檢查」的區別，比較一個研究型代理人的案例，最後問你自己的代理人在達到上限時該回報什麼。](resources/wiki-ai-study-session.svg)

**你：** 代理人什麼時候該停止？

**助理：** 回合上限只是結束這次嘗試。完成檢查才能告訴你任務是否達到標準。在 Gemini LangGraph 研究迴圈中，程式限制迭代次數，由模型判斷證據是否足夠。上限可能在證據還不完整時就結束搜尋。[第 6 講：STORM 與對話上限](lectures/06-agent-design-patterns-and-scaffolds.md#storm-several-patterns-in-one-system) · [Gemini LangGraph 實務筆記](field-notes/gemini-langgraph-research-agent.md#what-the-code-does)

**換你試試：** 你的代理人達到搜尋上限，但有一個關鍵說法仍然找不到來源。它應該怎麼向使用者回報？

</details>

<a id="from-the-field"></a>

<a id="from-the-field-the-video-check-passed-why-did-playback-show-the-wrong-clip"></a>

## 來自實務：影片檢查通過了，為什麼播出來卻是錯的片段？

一個 AI 輔助的影片剪輯工作流程檢查了預定的剪輯點，但存檔後的專案卻指向錄影的另一段。貢獻者後來回讀存檔的時間軸、核對來源區段，並在接受成品前親自看過最終影片。

**套用到你自己的工作上：** 在你的系統裡，什麼東西扮演「存檔的時間軸」這個角色？哪一項檢查能證明使用者真的拿到想要的東西？

[閱讀這篇實務筆記](field-notes/agent-video-artifact-validation.md#the-transferable-distinction) · [更多關於檢查結果的內容](STUDY_GUIDE.md#successful-calls-and-wrong-outcomes)

<a id="choose-what-to-learn-next"></a>

## 選擇接下來要學什麼

- [代理人怎麼知道什麼時候該停止？](STUDY_GUIDE.md#stopping-and-completion)
- [哪些步驟該由程式控制，哪些該交給模型決定？](STUDY_GUIDE.md#workflow-or-model-decision)
- [我要怎麼確認代理人真的完成了？](STUDY_GUIDE.md#successful-calls-and-wrong-outcomes)

[學習指南](STUDY_GUIDE.md#answer-a-specific-question)裡的每個問題都附有一個課程概念、真實案例，以及一個可以套用到你自己工作的練習。

<a id="inside-the-notebook"></a>

<a id="how-the-wiki-fits-together"></a>

## 這份 wiki 怎麼組織

![一種可能的閱讀路徑：課堂導讀解釋課程內容，概念頁解釋可重複使用的觀念，實務筆記檢視實作上的證據，最後由你把這些問題套用到自己的專案。](resources/wiki-learning-map.svg)

瀏覽[完整索引](INDEX.md)找[概念頁](INDEX.md#concepts)與[實務筆記](INDEX.md#field-notes)，或在[詞彙表](GLOSSARY.md)查詢術語。想自己跑一個代理人，可以試試[你的第一個代理人迴圈](examples/first-agent/README.md)，不需要安裝任何 Python 套件。[腳本化的 ReAct 示範](examples/react-trace/README.md)則用固定規則取代模型，呈現同樣的步驟。

這些是非官方的社群筆記，與史丹佛大學沒有關聯。課堂導讀會連結到課程教材，凡是超出課程範圍的內容，例如實務延伸和貢獻者自己的觀察，都會另外標示。[CS 329Z 官方網站](https://cs329z.stanford.edu/)有投影片和課程時間表，Stanford Online 的 [CS 329Z 課程播放清單](https://www.youtube.com/playlist?list=PLPRcF5HR02_U)有上課錄影。

<a id="contribute-your-experience"></a>

## 分享你的經驗

分享一個來自你建構或研究過的系統的決策、失敗、調查過程或開放問題。部分結果和失敗的嘗試都很歡迎。說明發生了什麼、你觀察到什麼、和課程有什麼關聯，以及還有哪些不確定的地方。請移除敏感資訊。

可以開一個 issue 討論你的想法，或閱讀[貢獻指南](CONTRIBUTING.md)與[實務筆記指南](field-notes/README.md)後提出 PR。每篇筆記都會標註貢獻者。也歡迎修正錯誤、提供更清楚的例子，或改進閱讀路線。

各類內容的撰寫方式請見[課堂導讀](lectures/README.md)、[概念頁](concepts/README.md)與[實務筆記](field-notes/README.md)的說明。新增的頁面請從 [INDEX.md](INDEX.md) 連結。

<a id="license"></a>

## 授權

文字內容與為本 wiki 繪製的圖表採用 [CC BY 4.0](LICENSE) 授權：只要註明出處，就可以分享和改作。[`scripts/`](scripts) 與 [`examples/`](examples) 中的程式碼採用 [MIT 授權](LICENSE-CODE)。提出貢獻即表示你同意以相同方式授權你的貢獻。

有些檔案來自其他來源，保留其原本的授權：

- **從論文與其他來源轉載的圖片**保留其說明文字中標示的授權，例如 CC BY 4.0、CC BY-SA 4.0、CC0、MIT 或 Apache 2.0。如果資料夾有自己的授權檔案，例如 [`resources/privacylens/`](resources/privacylens/LICENSE)、[`resources/toolbench/`](resources/toolbench/LICENSE) 與 [`resources/lecture-19/`](resources/lecture-19/proactivebench-LICENSE)，則以該檔案為準。
- [`examples/react-trace/fonts/`](examples/react-trace/fonts/COPYRIGHT) 中的 **DejaVu 字型**保留其原本的授權。
- 筆記所連結的 **CS 329Z 課程教材**，例如投影片與錄影，屬於其擁有者，不在這些授權範圍內。
