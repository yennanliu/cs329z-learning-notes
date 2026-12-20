<!-- translated-from: CONTRIBUTING.md @ b5192e5aadfee09aefc9fb8921fbc9eef9882047 -->
<a id="contributing"></a>

# 貢獻指南

感謝你幫助其他學習者。你不需要修過 CS 329Z，也不需要做出完整的系統才能貢獻。部分的成果、失敗的做法或一個開放問題，都可能和成功的經驗一樣有用。

<a id="ways-to-contribute"></a>

## 貢獻的方式

- **修正問題。** 回報或修正事實錯誤、失效的連結，或與課程內容不再相符的段落。使用 [issue 表單](https://github.com/bohr109/cs329z-learning-notes/issues/new/choose)，或直接開一個 PR。
- **分享經驗。** 撰寫一篇[實務筆記](field-notes/README.md)，記錄你建構或研究過的系統中的一個決策、失敗、調查或開放問題。
- **把概念解釋得更好。** 改善一篇課堂導讀、加入更清楚的例子，或撰寫一篇串連各講概念的[概念頁面](concepts/README.md)。
- **改善閱讀路線。** 為[學習指南](STUDY_GUIDE.md#maintaining-this-guide)中的某條路線建議更好的順序或更有用的案例。

如果內容比小修正更大，可以考慮先開一個 issue，讓我們先就它該放在哪裡達成共識。

<a id="where-things-go"></a>

## 內容放在哪裡

| 你手上有… | 放在 | 指南 |
| --- | --- | --- |
| 一講的摘要，或與某一講相關的深入探討 | `lectures/` | [課堂筆記](lectures/README.md) |
| 一個跨講次、可重複使用之概念的說明 | `concepts/` | [概念](concepts/README.md) |
| 一個真實案例：個人經驗、實作研究或實驗 | `field-notes/` | [實務筆記](field-notes/README.md) |
| 一張圖 | `resources/` | 請見[圖表與示意圖](#figures-and-diagrams) |

每一個新頁面都要從 [INDEX.md](INDEX.md) 加上連結。如果新筆記沒有出現在索引中，PR 的檢查就會失敗。

<a id="writing-rules"></a>

## 寫作規則

- **把來源分開。** 區分課程說了什麼、論文或文章說了什麼、你觀察到什麼，以及你提議什麼。在課堂導讀中，把你自己的例子與外部資料標示為**實務延伸**（Practical extension）。
- **精確引用課程。** 連結到投影片並附上 PDF 頁碼，例如 `lecture07.pdf#page=16`，或連結到錄影並附上時間戳記。
- **把但書放在主張旁邊。** 說明你的證據顯示了什麼、沒有顯示什麼。不要為了填滿一個段落而捏造測量數據。
- **移除敏感細節。** 省略私有程式碼、憑證、顧客資料，以及任何你的雇主或客戶不希望公開的內容。必要時進行匿名化，並標示虛構的例子。
- **不提供作業解答。** 不要張貼 CS 329Z 作業或專題的解答或實作。課程的榮譽規章適用於修課學生，而這個 wiki 不應幫助任何人違反它。

<a id="figures-and-diagrams"></a>

## 圖表與示意圖

- **以 SVG 檔案自行繪製示意圖**，放在 `resources/` 中對應講次或主題的資料夾。它們應該在淺色與深色模式下都能正常顯示，並包含供螢幕閱讀器使用的 `<title>` 與 `<desc>`。
- **不要複製課程投影片中的圖片。** 改為連結到該投影片，或用你自己的圖重新繪製這個概念，並說明它是根據什麼重新繪製的。
- **來自論文或其他來源的圖片**，只有在授權允許時才能使用，例如 CC BY、CC BY-SA、CC0、MIT 或 Apache 2.0。要在來源本身確認授權，例如論文的 arXiv 頁面。圖說必須註明來源、作者、授權，以及任何修改（例如裁切）。
- 為每張圖片加上描述其內容的替代文字（alt text）。

<a id="before-opening-a-pull-request"></a>

## 開 PR 之前

執行與 CI 相同的檢查：

```bash
node --test scripts/check-index.test.mjs
node scripts/check-index.mjs "$(git merge-base HEAD origin/main)"
node --test scripts/check-field-notes.test.mjs
node scripts/check-field-notes.mjs
python3 examples/react-trace/test_react_trace.py
python3 examples/first-agent/test_agent.py
```

如果你改動了網站（`site/`、`mkdocs.yml`），CI 也會建置網站並在瀏覽器裡測試，包括淺色與深色模式下的無障礙檢查。要在本機執行這些測試：

```bash
pip install -r site/requirements.txt && site/build.sh
SITE_DIR=_site python3 -m unittest discover -s site/tests
cd site/e2e && npm ci && npx playwright install chromium && npm test
```

接著填寫 PR 範本。範本會詢問改了什麼、與哪一講或哪個概念相關，以及有哪些證據與檢查支持它。PR 需要一個核准的審查才能合併。

如果你修改了 `README.md`，請同步更新 [`README.zh-TW.md`](README.zh-TW.md)，或在 PR 中說明翻譯需要更新。

<a id="your-name-and-email-in-commits"></a>

## 提交紀錄中的姓名與電子郵件

Git 會在每次提交中記錄作者姓名與電子郵件，而它們在歷史紀錄中是公開的。如果你不想顯示電子郵件，請在提交之前把提交用的電子郵件設定為 GitHub 的 `noreply` 地址。請見 [GitHub 的說明](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address)。

<a id="license"></a>

## 授權

貢獻即表示你同意，你的貢獻中文字與示意圖部分以 [CC BY 4.0](LICENSE) 授權，`scripts/` 與 `examples/` 中的程式碼則以 [MIT License](LICENSE-CODE) 授權。來自其他地方的資料保留其原本的授權，如其圖說或授權檔案中所註明。

<a id="code-of-conduct"></a>

## 行為準則

所有參與本專案的人都應遵守[行為準則](CODE_OF_CONDUCT.md)。
