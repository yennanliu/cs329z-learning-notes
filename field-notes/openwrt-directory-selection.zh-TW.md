<!-- translated-from: field-notes/openwrt-directory-selection.md @ a6d577159a0fbacf23e4c40be464a4bb32d5b290 -->
<a id="choosing-which-directories-a-coding-assistant-reads-in-an-openwrt-based-sdk"></a>

# 在以 OpenWrt 為基礎的 SDK 中，選擇程式開發助理要讀哪些目錄

**貢獻者：** [@owenlili](https://github.com/owenlili)

**來源類型：** 個人經驗

**證據基礎：** 貢獻者在 Copilot 輔助下所做的調查、裝置日誌，以及修正後的驗證。範例使用 OpenWrt 的公開目錄結構，而不是廠商的 SDK；沒有報告對照比較。

**課程連結：** [代理人的上下文工程](../concepts/context-engineering.md)；[第 2 講：上下文工程](../lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees)

<a id="case-and-context"></a>

## 案例與背景

<a id="the-practice"></a>

### 做法

我的工作是開發以一個基於 OpenWrt 的廠商 SDK 所建置的韌體。為了能公開分享，下面的範例使用 OpenWrt 的公開目錄結構，而不是廠商的。

<a id="approach-and-evidence"></a>

## 做法與證據

當我使用 AI 程式開發助理（GitHub Copilot）找出問題的原因時，我會事先把上下文（context）準備成指示檔，由 Copilot 自動附加（[我是怎麼設定的](#how-i-set-this-up)）：

- **要讀什麼、要略過什麼。** 這個做法來自一位隊友：寫下助理應該讀哪些目錄、應該略過哪些目錄。照這位隊友的說法，讓助理讀每一個目錄會花很長的時間，也會用掉大量 token。例如，`build_dir` 存放的是建置過程中產生的檔案，所以助理應該略過它。存放套件 Makefile 的目錄，以及另外存放原始碼的目錄，才是它應該查看的地方。
- **部分目錄的摘要。** 這部分是我自己加的。我事先讓助理跑過一次，摘要某些目錄包含了哪些功能，並把這些摘要和其他指示檔放在一起。

這兩個部分以不同的方式讓助理的上下文保持精簡。「要讀什麼、要略過什麼」的清單限制了它會讀哪些目錄，而摘要則給它某些目錄的簡短描述，取代完整的內容。因為這些上下文已經準備好了，每次調查只需要再多一個步驟：描述問題，並把助理指向一個相關的函式或目錄。

<a id="how-i-set-this-up"></a>

### 我是怎麼設定的

我在 VS Code 中以 Agent 模式使用 Copilot Chat。我描述了指示檔應該包含什麼內容，請 Copilot 產生它們，而 Copilot 會自動把它們附加到請求上。指示檔分成兩種，差別在於何時被附加：

- `.github/copilot-instructions.md` 會附加到每一個 Chat 請求。我的這個檔案設定了整體範圍：要分析哪一份 SDK、要讀哪些建置檔、分析的優先順序，以及回覆的格式。
- `.github/instructions/` 中的 `*.instructions.md` 檔案，會在 Copilot 正在處理的檔案符合其 frontmatter 中 `applyTo` glob 時被附加。要略過的目錄清單，以及一個描述建置流程的檔案，使用的是 `applyTo: "**"`，所以會符合任何檔案。每個目錄摘要則使用指向自己目錄的 glob，所以只有在 Copilot 處理那個目錄中的檔案時才會套用。

設定細節請參考 [VS Code 關於自訂指示的文件](https://code.visualstudio.com/docs/agent-customization/custom-instructions)。

<a id="one-example"></a>

### 一個例子

無線基地台（AP）會把本次開機的日誌與上一次開機的日誌合併成一份日誌，並上傳到雲端平台。有些條目不見了，但總是來自同一小群：每次上傳缺少的條目都不同，而其他所有條目從未受到影響。這讓原因很難找，我也不知道是哪個檔案造成的。指示檔中已經包含了相關套件目錄的摘要。我請助理幫我了解這個流程實際上是怎麼運作的，它列出了這個流程用到的檔案。從這些檔案中，我找到了造成問題的那一個。

我在那個檔案中加入日誌輸出、重新建置，並在裝置上執行新的建置。輸出顯示，本次開機的日誌與上一次開機的日誌各自從 1 開始為條目編號，而不是共用同一個計數器。上一次開機的日誌是第二個被加入的，所以它的條目覆寫了本次開機中編號相同的條目。那一小群條目，正是通常拿到 ID 1 和 2 的那些。我把兩份日誌改成共用同一個計數器之後，上一次開機的條目就完整地出現在本次開機的條目之後，沒有任何東西被覆寫。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

<a id="what-i-learned"></a>

### 我學到了什麼

找出根本原因的第一步，是知道該去看哪個檔案，而助理在這一步幫了我很多。利用我事先準備好的指示檔，它解釋了流程並列出它用到的檔案，把搜尋範圍從整個 SDK 縮小到幾個檔案。我可以馬上開始除錯，而不必到處找對的檔案。

<a id="course-connections"></a>

## 課程連結

第 2 講解釋了為什麼不要把所有東西都放進上下文：隨著輸入變長，模型越來越難找到並使用相關的細節，投影片稱之為上下文腐化（context rot）（[投影片第 163–164 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=163)）。在這個意義上，我的指示檔的兩個部分都讓上下文保持精簡。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

<a id="open-question"></a>

### 開放問題

不過，我目前對每個問題都使用同一份「要讀什麼、要略過什麼」的清單。這份清單是否應該依問題的類型而定？對某一類問題來說是雜訊的目錄，可能正好存放著另一類問題的證據。如果是這樣，在我知道原因之前，應該如何為一個問題分類？
