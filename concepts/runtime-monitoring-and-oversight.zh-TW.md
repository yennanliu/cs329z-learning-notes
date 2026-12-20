<!-- translated-from: concepts/runtime-monitoring-and-oversight.md @ f05d874faa611d2f4e409cc52ada3ac38892152f -->
<a id="runtime-monitoring-and-oversight"></a>

# 執行期監控與監督

**課程來源：**[第 17 講：部署期間的監控](../lectures/17-safety-and-risks.md#monitor-during-deployment-what-signal-is-available)與[可擴展監督](../lectures/17-safety-and-risks.md#scalable-oversight-does-a-reviewer-have-enough-evidence-to-decide) | [PDF 第 60-62 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=60)與[第 64 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=64)

<a id="the-question"></a>

## 核心問題

監控器（monitor）能偵測到什麼？這個訊號要能支撐有意義的監督（oversight），還需要具備哪些條件？

<a id="match-the-detector-to-the-evidence-it-receives"></a>

## 讓偵測器與它接收的證據相匹配

| 訊號 | 監控器檢查的內容 | 重要限制 |
| --- | --- | --- |
| **行動與互動軌跡** | 提議中或已記錄的呼叫，以及其周圍的上下文。 | 某些動機或缺失的上下文可能看不出來。 |
| **思維鏈（chain of thought，CoT）** | 在受評估的設定中可取得的、由模型產生的推理軌跡。 | 軌跡可能遺漏相關的影響因素；針對監控器進行最佳化可能會助長混淆（obfuscation）。 |
| **激活探針（activation probes）** | 從可存取的模型層取得的內部數值表徵。 | 需要內部存取權限，並須針對特定偵測任務進行驗證。 |

一般面向使用者的解釋，不會自動等同於論文所研究的 CoT 軌跡。純文字 API 也不一定會公開激活值。第 17 講的激活探針範例討論的是動機性推理（motivated reasoning），而不是普遍性地偵測有害意圖。其 AUC 衡量的是跨閾值的排序能力，而不是被阻止的不安全行動比例。

R-Judge 評估的是在代理人互動中辨識安全風險的能力。風險意識基準測試本身並不是執行關卡。同樣地，CoT 監控器偵測到更多案例，並不代表已部署的系統阻止了那些行動。

<a id="separate-detection-intervention-and-oversight"></a>

## 區分偵測、介入與監督

**偵測**產生訊號。**介入**則是阻擋、暫停、升級處理或以其他方式回應。**監督**需要一位獲得授權的審查者，具備足夠的證據，並對具有重大後果的行為擁有實際控制權。

在不可逆的行動發生後才出現警告，可以支援事後調查，但無法阻止該行動。如果審查者只看到一段語氣篤定的摘要，或沒有時間仔細檢查，人工核准按鈕就可能淪為橡皮圖章。

**實務延伸：** 明確規定訊號的閾值、誤報與漏報之間的取捨、由誰接收訊號、執行何時暫停，以及誰可以恢復執行。向審查者呈現確切的操作、受影響的資源、證據，以及尚未解決的不確定性。評估這樣做是否提升了審查品質；單純增加介面細節並不能證明監督有效。

<a id="monitor-outputs-need-independent-validation"></a>

## 監控器的輸出需要獨立驗證

最佳化監控器的分數，可能會減少可見的偵測次數，卻沒有減少底層的失效；參見[獎勵駭客與代理目標](reward-hacking-and-proxy-objectives.md)。請將監控與回應一起測試，包括證據無法取得時會發生什麼事。[架構層面的限制](control-flow-and-data-flow-defenses.md)則處理不同的層次，透過限制哪些行動或資料流可以發生來防範風險。

<a id="check-your-understanding"></a>

## 檢查你的理解

某個監控器能在不安全的轉帳完成後可靠地標記出來，而一個人根據一段簡短摘要核准未來的轉帳。這裡存在哪些偵測證據？又有哪些關於預防與監督的問題仍未解決？
