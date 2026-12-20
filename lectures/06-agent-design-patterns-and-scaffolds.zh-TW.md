<!-- translated-from: lectures/06-agent-design-patterns-and-scaffolds.md @ 661af23c4fbe212b57d373856245bd16cd2f59b9 -->
<a id="lecture-6-agent-design-patterns-and-scaffolds"></a>

# 第 6 講：代理人設計模式與鷹架（scaffold）

**課程資料：** [第 6 講投影片][lecture-slides] | [課堂影片](https://youtu.be/JC_pLC5EX_w) | [課程時程](https://cs329z.stanford.edu/)

**閱讀時間：** 約 30 分鐘。**建議先讀：** [第 1 講：ReAct 與思維鏈的比較](01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)，以及[第 4 講：一次工具呼叫中發生了什麼？](04-tool-use.md#what-happens-in-a-tool-call)。

本筆記依照課堂的五段順序：工作流程（workflow）與代理人（agent）的比較、工作流程設計、推理與行動、上下文管理，以及 Pi 案例研究（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=7)）。

<details>
<summary>本頁如何引用來源</summary>

以下投影片連結使用 PDF 頁碼。

口頭講解與課堂問答以時間戳連結引用，例如「課堂影片，19:37」。這些補充內容是根據影片自動字幕改寫而成，字幕可能有辨識錯誤。每個連結都從相關講解附近開始；請從該處往下聽以了解脈絡。實務延伸另外標示。討論中的回憶與設計建議歸屬於講者，不視為已驗證的實作細節或普遍適用的結果。

</details>

<a id="part-1-workflows-versus-agents-pdf-pages-1-12"></a>

## 第一部分：工作流程與代理人（PDF 第 1-12 頁）

<a id="why-start-with-design-patterns"></a>

### 為什麼從設計模式開始？

建構代理人系統，意味著要選擇如何切分任務、由誰決定下一步，以及每一步會收到哪些資訊。課堂把設計模式介紹為可依特定系統調整的起點，而不是可原封不動照抄的完整食譜（[PDF 第 3-5 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=3)）。本講的學習目標是辨識工作流程與代理人模式、比較管理上下文的方式，以及分析代理人執行框架（harness）所做的選擇（[PDF 第 6 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=6)）。

第一個問題是：**控制流程（control flow）放在哪裡？** 控制流程指的是決定下一步執行哪個步驟，包括分支、迴圈與停止。[PDF 第 9 頁的光譜](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=9)把「模型作為較大系統中的一個元件」放在一端，「由程式碼編排的工作流程」放在中間，「由模型選擇行動的代理人」放在另一端。這些是對責任歸屬的描述，並不是說每個真實系統都恰好落在某一格裡。

<a id="compare-the-decision-owners"></a>

### 比較決策的擁有者

課堂在 [PDF 第 10-12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=10)總結了這個取捨：

| | 工作流程 | 代理人 |
| --- | --- | --- |
| 誰選擇下一步？ | 程式邏輯依照定義好的分支與迴圈執行。 | 模型根據它的觀察選擇下一個行動。 |
| 課堂中提到的主要優點 | 已知的路線較容易預測、重現與除錯。 | 當任務需要探索時，路線可以調整。 |
| 適合的情境 | 結構清楚且可重複的任務。 | 有用的下一步取決於過程中發現了什麼的任務。 |

一次 LLM 呼叫本身並不會讓系統變成代理人。程式碼可以呼叫模型來擷取資訊或解讀證據，同時仍由程式碼決定執行順序。反過來說，代理人外圍仍然有程式碼負責提供工具並執行邊界限制。兩者的區別在於**模型被允許做出哪些決策**，而真實系統常常結合兩種安排（[PDF 第 12 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=12)）。

<a id="read-the-slides-two-examples"></a>

### 解讀投影片上的兩個例子

[PDF 第 11 頁的並排圖](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=11)把這個區別具體化。左邊是一個行事曆工作流程：先執行 `extract`，然後結束，或繼續經過 `pick_emoji` 與 `add_to_calendar`。即使個別步驟會呼叫模型，這條路線仍由程式定義的圖所掌控。右邊則是模型可以選擇呼叫工具、接收結果，再決定要使用另一個工具或結束。在那個迴圈裡，模型掌握了更多下一步的決策。

[PDF 第 12 頁的客服工單比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=12)呈現類似的對比：一個固定的「分類、檢索、再草擬」序列，對上一個邊處理邊調查工單的使用工具代理人。沒有哪種模式在所有情況下都比較好。重要的是任務的路線是否事先已知，以及系統必須處理哪些偏離狀況。

**要帶走的重點：** 選擇模式之前，先列出系統的各項決策。把已知的路線與檢查放在程式碼裡；找出真正需要解讀不確定證據的決策。下一部分會探討組合這些由程式碼定義之步驟的常見方式。

**學習檢核：** 如果某個警示要做哪些檢查總是由程式碼選擇，但由模型解釋檢查結果，那麼誰控制下一步？要改變什麼，模型才會控制路線的一部分？

<a id="part-2-workflow-design-patterns-pdf-pages-13-30"></a>

## 第二部分：工作流程設計模式（PDF 第 13-30 頁）

<a id="five-ways-to-organize-model-calls"></a>

### 組織模型呼叫的五種方式

課堂採用一套[工作流程分類法（PDF 第 14-15 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=14)，其中有五種反覆出現的模式。在每種模式中，外圍的控制流程都由建構者定義。模型仍然可以在某個步驟內做出*局部*決策，例如將輸入分類或草擬回覆。

| 模式 | 工作流程做什麼 | 何時有幫助 |
| --- | --- | --- |
| **提示詞串接（prompt chaining）** | 把一個步驟的輸出傳給下一個步驟。 | 任務可以拆解成已知的序列；額外的步驟可能提升品質，但會增加延遲（[PDF 第 16 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=16)）。 |
| **路由（routing）** | 先將輸入分類，再送往專門的提示詞、模型或路徑。 | 案例可歸入可辨識的類別；較簡單的案例可以走較便宜的路徑（[PDF 第 17 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=17)）。 |
| **平行化（parallelization）** | 同時執行彼此獨立的工作，再合併結果。 | 不同面向可以分開處理（**分段**，sectioning），或對同一任務的多次嘗試可以合併（**投票**，voting）（[PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=18)）。 |
| **編排者-工作者（orchestrator-workers）** | 讓一個負責編排的模型定義子任務，並分派給工作者模型。 | 子任務的數量或性質難以事先確定（[PDF 第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=19)）。 |
| **評估者-最佳化者（evaluator-optimizer）** | 產生輸出、評估它，再把評論回饋給下一次嘗試。 | 回饋可以清楚陳述、評估者能提供回饋，而且產生者能據此改進（[PDF 第 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=20)）。 |

這張簡化重繪圖呈現每種工作流程的*形狀*。箭頭代表建構者定義的路徑；編排者的子任務與評估者的回饋是在這些路徑之內決定的。

![五種工作流程形狀：提示詞串接（輸入、步驟 1、步驟 2、輸出）；路由（分類器把輸入送往路徑 A 或 B）；平行化（工作者 A 與 B，然後合併）；編排者-工作者（編排者為工作者定義子任務，然後合併）；評估者-最佳化者（產生、評估，帶著回饋循環直到夠好）。分類、子任務與回饋是針對每個請求決定的；路徑則是固定的。](../resources/workflow-shapes.svg)

*根據 [PDF 第 16-20 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=16)所使用的 [Anthropic 工作流程圖](https://www.anthropic.com/engineering/building-effective-agents)簡化重繪；這不是 Anthropic 原圖的複製。*

關鍵區別在於**哪些決策是固定的、哪些是針對每個請求做出的**。在路由中，即使由模型分類輸入，可能的目的地也是已知的。在編排者-工作者中，模型可能針對這個特定請求定義新的子任務。平行分段切分的是*不同的*工作；投票則是重複*相同的*工作再彙總答案。評估者-最佳化者迴圈需要的不只是重複產生：回饋必須指出下一次嘗試能改進的地方。這些模式可以組合使用，而不是只能擇一（[PDF 第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=21)）。

<a id="storm-several-patterns-in-one-system"></a>

### STORM：一個系統中的多種模式

課堂用 STORM 來說明組合，它從一個主題產生長篇文章（[PDF 第 22-24 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=22)）。它的圖從調查相關文章開始，找出用於問答對話的觀點，根據調查草擬大綱，再利用對話與來源精修這份大綱。[加上註解的圖（PDF 第 24 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=24)把不同部分對應到提示詞串接、平行化，以及大致上的評估者-最佳化者。它也把以觀點為基礎的工作標為接近編排者-工作者，並加註說明這個實例比較像平行化。

[![STORM 工作流程：調查相關文章、找出觀點、提出有來源依據的問題，並精修大綱](../resources/lecture-06/storm-figure-2.png)](../resources/lecture-06/storm-figure-2.png)

*STORM Figure 2，裁切自 [Shao et al., NAACL 2024](https://aclanthology.org/2024.naacl-long.347.pdf)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

這個限定很重要：這些標籤描述的是*在較大管線中的角色*，而不是五個獨立的代理人，也不是五種互斥的實作。[PDF 第 25 頁所報告的比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=25)也包含移除大綱階段的消融實驗（ablation）。在該研究的自動文章品質指標上，移除這個階段會降低多項分數，包括 ROUGE-1 從 45.82 降到 26.77。這支持了該階段在所評估設定中的重要性；但並不表示加入大綱對每種寫作任務都一定有幫助。

**課堂問答：為什麼要進行對話，而不直接產生大綱？** 講者解釋，以觀點為基礎的研究是為了擴大涵蓋範圍，產生比直接生成更多元的文章。以地震主題為例，他舉出地質學家、政治人物與居民等示意性的觀點：他們的問題會帶出不同的資訊（[課堂影片，16:21](https://youtu.be/JC_pLC5EX_w?t=981)；[課堂影片，19:37](https://youtu.be/JC_pLC5EX_w?t=1177)）。這些對話是為大綱蒐集素材的方式，而不只是額外的草擬步驟。它們的效益仍然必須對預期任務來說值得其成本。

**課堂問答：什麼讓對話停止？誰判定它已經夠好？** 講者憑記憶描述論文內容，提到有最大對話長度，以及一個讓模型可以提早結束的提示式結尾。他把這些呈現為系統設計選擇，而不是已證實的品質保證（[課堂影片，21:22](https://youtu.be/JC_pLC5EX_w?t=1282)）。被問到是否由較大的監督者評判較小的工作者時，他說他不記得 STORM 有這部分，並建議可以把這樣的監督者當作額外的評估者-最佳化者迴圈（[課堂影片，22:38](https://youtu.be/JC_pLC5EX_w?t=1358)）。請把這個提議的變體與圖中描繪的系統分開看待：結束一段對話或達到輪數上限，並不代表涵蓋範圍已經足夠。

<a id="archon-search-over-workflow-compositions"></a>

### Archon：在工作流程組合中搜尋

Archon 把工作流程設計本身變成一個搜尋問題。[概觀（PDF 第 26 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=26)的輸入包括目標基準測試（benchmark）、推論呼叫預算、可用模型，以及產生器、評論者、排序器、驗證器、融合器等技術。架構最佳化器提出各種組合，在基準測試上評估樣本，並回傳一個符合預算的配置。[元件表（PDF 第 27 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=27)清楚列出它們各自的工作：產生器（generator）提出候選答案；評論者（critic）描述優缺點；排序器（ranker）負責選擇；融合器（fuser）負責合併；驗證器（verifier）檢查推理。

[![Archon 框架：基準測試、預算、模型與技術等輸入送入架構最佳化器，由它評估並選出工作流程](../resources/lecture-06/archon-figure-2.png)](../resources/lecture-06/archon-figure-2.png)

*Archon Figure 2，裁切自 [Saad-Falcon et al., arXiv:2409.15254v6](https://arxiv.org/pdf/2409.15254)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

[PDF 第 28 頁的數學任務架構](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=28)是一個搜尋得到的組合：多個產生器把結果送給評論者與排序器，接著由融合器與驗證器參與，最後產生輸出。這張圖是為論文所評估的數學基準測試找到的一個例子，而不是通用的預設。[PDF 第 29 頁的效能圖](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=29)顯示，在所列的基準測試上，隨著 Archon 允許的輸入/輸出 token 預算提高，平均分數也隨之上升。更多呼叫也有成本；建構者仍需選擇能反映真實任務的預算與評估集。

**課堂問答：產生器、評論者與排序器是分別訓練的模型嗎？** 講者說，Archon 使用現成的 LLM，透過提示詞讓它們扮演這些角色（[課堂影片，28:04](https://youtu.be/JC_pLC5EX_w?t=1684)）。元件名稱描述的是那次呼叫做什麼；並不意味著為該角色從頭訓練了新模型。搜尋的對象是工作流程的組合與模型選擇，不一定會改變元件模型的權重。

**課堂問答：為什麼要用很多產生器？排序器能處理所有答案嗎？** 講者解釋，預期的好處是候選解之間的多樣性；重複幾乎相同的答案，會讓後續階段沒什麼可用的素材（[課堂影片，30:39](https://youtu.be/JC_pLC5EX_w?t=1839)）。被問到排序的可靠度時，他說這取決於情境，並對比了很短的候選清單與非常長的候選清單（[課堂影片，28:24](https://youtu.be/JC_pLC5EX_w?t=1704)）。這些是設計直覺，而不是量測得到的普遍排序上限。更多候選可能增加成本，卻未必帶來有用的多樣性或可靠的選擇步驟。

**課堂問答：標為 GPT-4o 的融合器只合併 GPT-4o 的答案嗎？** 講者澄清，標籤指的是執行融合的模型。經過重新排序（reranking）後，融合器會收到一組候選回應；這組回應不一定只來自同一個模型（[課堂影片，32:00](https://youtu.be/JC_pLC5EX_w?t=1920)）。請把產生器的標籤讀作候選答案的來源，把融合器的標籤讀作處理這些候選答案的模型。

**要帶走的重點：** 從任務已知的結構開始。為每個決策邊界選擇一種模式，只在額外步驟值得其成本時才組合模式，並評估*整個*工作流程，而不是假設某個看起來不錯的元件就能保證好的最終答案。課堂的[回顧（PDF 第 30 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=30)強調，真實的工作流程常常是這些基本模式的組合。可重複使用的設計問題請見[組合工作流程模式](../concepts/workflow-composition-patterns.md)。

**學習檢核：** 某系統把請求分類到三個已知類別之一，然後在草擬回覆前執行兩項獨立檢查。其中有哪些模式？如果模型必須為每個請求自行發明檢查項目，設計會如何改變？

<a id="part-3-reasoning-and-acting-patterns-pdf-pages-31-54"></a>

## 第三部分：推理與行動模式（PDF 第 31-54 頁）

<a id="react-think-act-observe-repeat"></a>

### ReAct：思考、行動、觀察、重複

一旦模型可以選擇行動，設計問題就變成*它如何決定下一步要做什麼*（[PDF 第 32 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=32)）。ReAct 交錯進行推理步驟、工具行動，以及由此得到的觀察。在[搜尋範例（PDF 第 34 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=34)中，模型先搜尋 Apple Remote，得知它用來控制 Front Row，接著再搜尋還有什麼可以控制 Front Row。觀察改變了它的下一個查詢。只推理的答案可能依賴錯誤的假設；只行動的軌跡可能蒐集了證據卻沒有善加利用。ReAct 結合兩者，不過這個例子並不表示每個任務都需要很長的迴圈。

[![ReAct 比較：針對一個搜尋問題的標準、思維鏈、只行動，以及交錯思考-行動-觀察的軌跡](../resources/lecture-06/react-figure-1-hotpotqa.png)](../resources/lecture-06/react-figure-1-hotpotqa.png)

*ReAct Figure 1（HotpotQA 部分），裁切自 [Yao et al.](https://arxiv.org/pdf/2210.03629)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

[PDF 第 35-36 頁的原始論文結果](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=35)比較了提示與微調（fine-tuning），並顯示在所列的基準測試上，先推理再行動具有優勢。課堂指出，在那些原始實驗中，微調對取得最佳結果很重要。這是特定模型與評估設定下的結果，而不是要求每個現代 ReAct 風格的代理人都要微調。與思維鏈（chain-of-thought）更完整的比較，請見[第 1 講](01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)。

<a id="reflexion-use-feedback-on-the-next-attempt"></a>

### Reflexion：在下一次嘗試中運用回饋

Reflexion 加入一個跨*嘗試*的迴圈：行動者（actor）採取行動，評估者（evaluator）檢查結果，反思（reflection）步驟把回饋轉成文字，讓行動者在下一次嘗試時使用。[演算法（PDF 第 38 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=38)把這段反思當作經驗存放在上下文中；它不會在每次嘗試後更新模型權重。[PDF 第 40 頁的結果](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=40)在所評估的任務中，區分了有用的反思與單純重播過去的軌跡（trajectory）。

[![Reflexion 迴圈：行動者軌跡、評估者與環境回饋、自我反思，以及儲存的經驗](../resources/lecture-06/reflexion-figure-2a.png)](../resources/lecture-06/reflexion-figure-2a.png)

*Reflexion Figure 2a，裁切自 [Shinn et al.](https://arxiv.org/pdf/2303.11366)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

回饋的品質是關鍵的限制。[自我修正的注意事項（PDF 第 41 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=41)顯示，在所引用的研究中，要求模型在沒有新證據的情況下重新評估自己的答案，可能讓結果變差。Reflexion 使用來自環境或評估者的回饋作為下一次嘗試的依據。CRITIC 更進一步：它的驗證器可以呼叫外部工具（例如搜尋或計算機）來檢查主張，再提出修正（[PDF 第 42 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=42)）。實務上的區別在於：有檢查支撐的評論，與聽起來合理的第二意見。

**課堂問答：反思由什麼執行？測試過多少記憶？** 講者把反思步驟描述為提示模型檢視一條軌跡並寫下反思，而不是某種特殊的權重更新機制。被問到是否比較過更大的記憶時，他說所展示的少量嘗試實驗都能放進上下文，並未回答更廣泛的記憶擴展問題（[課堂影片，42:13](https://youtu.be/JC_pLC5EX_w?t=2533)；[課堂影片，42:51](https://youtu.be/JC_pLC5EX_w?t=2571)）。因此，對少量嘗試進行反思所展現的效益，不應被解讀為只要儲存無限的經驗，代理人就會持續進步的證據。

**課堂問答：如果模型已經會在內部推理，還要加上反思嗎？** 講者建議在專案自己的評估上比較各種替代方案：更換模型、加入或移除外部反思步驟，並量測哪些有幫助。他表示在這個情境下偏好依賴能力強的推理模型，同時強調要做消融實驗，而不是規定一定要複製它們的內部行為（[課堂影片，43:19](https://youtu.be/JC_pLC5EX_w?t=2599)）。這是關於實驗設計的建議，並不保證推理模型的內部自我修正能抓到每個錯誤，或能取代外部驗證。

<a id="codeact-express-an-action-as-code"></a>

### CodeAct：用程式碼表達行動

[CodeAct 範例（PDF 第 44-45 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=44)比較了一連串文字/JSON 工具呼叫，與一個程式碼行動，任務是找出在哪個國家買手機最便宜。程式碼可以用一般的程式結構表達對各國的迴圈、在函式之間傳遞中間值，並計算最小值。[PDF 第 46 頁所報告的比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=46)顯示，在論文所評估的任務中，程式碼行動的成功率較高，互動輪數也較少。

[![CodeAct 比較：重複的文字或 JSON 工具呼叫，旁邊是一個包含迴圈與最小值計算的程式碼行動](../resources/lecture-06/codeact-figure-1-example.png)](../resources/lecture-06/codeact-figure-1-example.png)

*CodeAct Figure 1（範例部分），裁切自 [Wang et al.](https://arxiv.org/pdf/2402.01030)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

**解讀 `Environment` 列：** 這些是執行行動後回傳的結果，不是模型編造的數字。在左邊，`lookup_rates("Germany")` 回傳 `1.1`（範例中的匯率乘數）與 `0.19`（稅率）。接著 `lookup_phone_price(...)` 回傳 `700`，而 `convert_and_tax(700, 1.1, 0.19)` 回傳 `916.3`，因為 `700 * 1.1 * (1 + 0.19) = 916.3`。右邊的程式碼行動在迴圈中執行同類的查詢與計算，最後印出最便宜的結果。論文圖中右側的 `Environment` 列重複了 `1.1, 0.19`，與所顯示程式碼最後的 `print(...)` 不符；[課堂 PDF 第 45 頁的版本](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=45)在那裡顯示的是 `Japan 904.0`。

**口頭講解：CodeAct 是整個 ReAct 迴圈的替代方案嗎？** 講者明確把這個程式碼行動範例描述為仍然是 ReAct 風格。模型進行推理、把程式碼當作它的行動寫出來，並觀察執行結果；如果結果不足，它可以再產生另一個程式碼行動（[課堂影片，47:23](https://youtu.be/JC_pLC5EX_w?t=2843)）。程式碼改變的是行動的形式，並可以把多個操作放在同一輪中。它並不要求整個任務在一個程式中完成，也不排除後續還有模型決策的可能。

**實務延伸：** 程式碼是一種有用的*行動格式*，而不是讓模型對正式環境系統執行任意程式碼的指令。執行環境仍然決定哪些函式可用、哪些東西可以被修改，以及哪裡需要核准。這與[第 4 講工具介面一節](04-tool-use.md#part-4-standard-interfaces-pdf-pages-47-56)討論的是同一條邊界。

<a id="plan-first-rewoo-and-llmcompiler"></a>

### 先規劃：ReWOO 與 LLMCompiler

ReWOO 把規劃與執行分開。規劃者（planner）寫出一連串工具呼叫，並為中間結果命名；工作者（worker）執行它們；求解者（solver）使用蒐集到的證據回答。在 [PDF 第 48 頁的範例](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=48)中，`#E1` 儲存一個搜尋結果，後面的步驟直接引用 `#E1`，而不是在每次觀察之後都要求規劃者重新推理。這減少了重複的模型呼叫，也讓執行階段能沿著較明確的路線進行。[PDF 第 49 頁的論文比較](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=49)報告，在其測試的設定中，它比所列的 ReAct 基準線（baseline）準確度更高、使用的 token 更少。

[![ReWOO 工作流程：規劃者寫出彼此依賴的步驟，工作者填入證據，求解者結合計畫與證據](../resources/lecture-06/rewoo-figure-1.png)](../resources/lecture-06/rewoo-figure-1.png)

*ReWOO Figure 1，裁切自 [Xu et al.](https://arxiv.org/pdf/2305.18323)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

LLMCompiler 把計畫做成一張依賴圖。彼此獨立的搜尋可以平行執行，而計算則要等待它們的結果；當觀察結果需要時，系統可以重新規劃（[PDF 第 50-51 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=50)）。[PDF 第 52 頁的基準測試表](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=52)報告了在其評估任務上的較低延遲，但這些數字並不表示每個計畫都能平行化。需要前一步結果的步驟仍然必須等待。課堂的[回顧（PDF 第 54 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=54)指出，平行工具呼叫如今已涵蓋這種執行模式的大部分，而規劃仍然有用，包括用於子代理人（subagent）編排。

**課堂問答：是什麼讓重新規劃成為動態的？** 講者在解說論文時，描述由一個驗證器檢查任務是否完成；若失敗，控制權可以回到規劃階段，產生新計畫再試一次（[課堂影片，53:52](https://youtu.be/JC_pLC5EX_w?t=3232)）。關鍵區別在於，計畫可以在執行回饋後修訂，而不是被當作不可更改的序列。這描述的是控制迴圈，並不保證驗證器能偵測到每個失敗，或重複重新規劃一定會成功。

| 模式 | 下一個決策在哪裡發生 | 額外步驟換來什麼 |
| --- | --- | --- |
| ReAct | 模型在每次觀察後重新決定。 | 讓下一個行動配合新的證據。 |
| Reflexion / CRITIC | 評估者或驗證器為修訂或之後的嘗試提供資訊。 | 把經過檢查的回饋轉成更好的下一次嘗試。 |
| CodeAct | 程式碼在一個行動內處理控制流程與資料流。 | 精簡地表達迴圈與計算。 |
| ReWOO / LLMCompiler | 計畫在執行前或執行中定義工作。 | 重複使用一條路線，並可能同時執行彼此獨立的任務。 |

**要帶走的重點：** 判斷任務是否需要在每次工具結果後由模型重新決策、跨嘗試的回饋、精簡的可執行行動，或是一份可由程式碼執行的計畫。這些模式可以並存，但每個額外的迴圈或呼叫都應該值得其成本，並且有可觀察的結果。

關於這兩個跨領域的選擇，請見[何時決定下一個行動](../concepts/when-to-decide-the-next-action.md)與[以回饋為依據的修正](../concepts/feedback-grounded-revision.md)。

**學習檢核：** 兩個搜尋可以獨立進行，但一個計算需要兩者的結果。哪些部分可以平行執行？如果第一個搜尋結果可能顯示第二個搜尋其實不需要，會有什麼改變？

<a id="part-4-context-management-patterns-pdf-pages-55-75"></a>

## 第四部分：上下文管理模式（PDF 第 55-75 頁）

<a id="keep-the-next-decision-focused-without-losing-continuity"></a>

### 讓下一個決策保持聚焦，同時不失去連續性

代理人可能累積指示、訊息、檢索到的文件、工具結果，以及它自己的行動。上下文管理器決定其中哪些會在下一次呼叫時送到模型面前（[PDF 第 56-57 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=56)）。完整的歷史不需要出現在每一個提示詞中。[PDF 第 58 頁的大海撈針（needle-in-a-haystack）範例](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=58)說明，即使文字在技術上放得進去，一項事實在長上下文中也可能變得較難被找回。它報告的是對 Claude 2.1 的一次測試，所以它是評估上下文選擇的動機，而不是對所有現行模型的效能主張。

課堂提出兩項指導原則（[PDF 第 59 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=59)）：**讓上下文聚焦**於目前任務所需的內容，以及在多次呼叫之間**保持連續性**，讓需求、限制、進度與有用的發現得以保留。它也提到保留 KV 快取：維持穩定的提示詞前綴，可以讓快取的計算被重複使用。那是效能上的考量，而保留正確的任務資訊則是正確性上的考量。[第 2 講的上下文工程（context engineering）概念](../concepts/context-engineering.md)更詳細地說明了選擇、排序與評估。

<a id="five-compatible-patterns"></a>

### 五種可相容的模式

[PDF 第 61 頁的概觀](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=61)把設計選擇分組如下：

| 模式 | 什麼仍然可用 | 下一次模型輸入有什麼改變 |
| --- | --- | --- |
| **持久事件紀錄（persistent event log）** | 原始的行動、觀察與訊息保留在持久的紀錄中。 | 從紀錄重新建構一個選定的視圖。 |
| **記憶卸載（memory offloading）** | 有用的資訊儲存在當下提示詞之外，例如記憶庫或檔案中。 | 需要時再把相關項目帶回來。 |
| **壓縮（compaction）** | 用一段較短的摘要代表先前的推理、行動與觀察。 | 摘要取代部分詳細歷史。 |
| **觀察遮蔽（observation masking）** | 舊的工具結果可以保留在事件紀錄或其他可檢索的儲存中。 | 它們冗長的內容在之後的提示詞中被隱藏或截斷。 |
| **上下文隔離（context isolation）** | 各個工作者或子代理人擁有自己針對任務的上下文。 | 每個模型只看到分配給它的那一部分；上層代理人收到選定的結果。 |

**事件紀錄：** OpenHands 是課堂的例子（[PDF 第 62-63 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=62)）。它的行動-觀察事件提供了持久的歷史，而每一次 LLM 輸入都從這段歷史重新建構。紀錄是發生過什麼事的記錄；提示詞則是那份記錄的一個*視圖*。保留紀錄也讓外部觀察者能監控系統，而不必把紀錄中的每個位元組都塞進模型的上下文。

[![OpenHands 架構：代理人與執行環境之間有一條事件串流，記錄行動與觀察](../resources/lecture-06/openhands-figure-2-event-stream.png)](../resources/lecture-06/openhands-figure-2-event-stream.png)

*OpenHands Figure 2，裁切自 [Wang et al., ICLR 2025](https://arxiv.org/pdf/2407.16741v3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

**卸載與壓縮：** [MemGPT 範例（PDF 第 64 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=64)把有用的事實存進記憶，以便之後檢索，而不是把整段對話都帶在當下的提示詞中。相對地，[壓縮（PDF 第 65 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=65)用較短的敘述取代先前的步驟。卸載仰賴能再次找到正確的項目；壓縮仰賴摘要保留了未來決策所需的事實與限制。兩者都不等同於把每個原始細節都留在模型輸入中。

[![MemGPT 範例：把一個生日事實寫入持久記憶，再搜尋記憶找出先前對話的細節](../resources/lecture-06/memgpt-figures-1-2-memory.png)](../resources/lecture-06/memgpt-figures-1-2-memory.png)

*MemGPT Figures 1-2，裁切自 [Packer et al.](https://arxiv.org/pdf/2310.08560v2)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

**遮蔽觀察：** 工具輸出可能佔據代理人上下文的大部分，在程式開發任務中尤其如此。[PDF 第 66-67 頁的圖示](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=66)用簡短的遮罩取代較舊、冗長的觀察，而不是要求模型摘要整段歷史。[PDF 第 68 頁所示的論文結果](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=68)比較了受測代理人的成本與解題率；它們並未證明遮蔽總是優於摘要。如果某個舊輸出可能還會用到，請保留檢視它的方法，而不是丟掉唯一的副本。課程也用「遮罩」（*mask*）一詞指另外兩種機制：第 2 講的因果注意力遮罩與第 11 講的損失遮罩，它們的作用各不相同。請見[三種遮罩有何不同](../concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)。

[![三種上下文歷史：未修改的觀察、較舊觀察被遮罩取代，以及先前輪次被摘要取代](../resources/lecture-06/observation-masking-figure-3.png)](../resources/lecture-06/observation-masking-figure-3.png)

*Observation-masking Figure 3，裁切自 [Lindenbauer et al.](https://arxiv.org/pdf/2508.21433v3)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。點選圖片可檢視原尺寸。*

**口頭講解的實作取捨：舊觀察應該多久遮蔽一次？** 講者解釋，遮蔽可以是對事件紀錄的程式化轉換，不需要由 LLM 產生摘要。然而，修改較早的輸入可能讓被修改部分及其後綴的快取計算失效。他建議每隔數輪批次進行這類修改，作為一種可能的取捨，而不是在每次呼叫時都改寫舊上下文（[課堂影片，1:05:56](https://youtu.be/JC_pLC5EX_w?t=3956)；[課堂影片，1:07:11](https://youtu.be/JC_pLC5EX_w?t=4031)）。減少可見的 token 與提高快取重用是不同的目標；實作必須量測兩者的綜合效果。範例中的頻率並不是建議的通用設定。

**隔離與揭露：** [PDF 第 69 頁的子代理人圖](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=69)給每個工作者各自的上下文視窗（context window），讓它們都能專注於自己的子任務。漸進式揭露（progressive disclosure）是一種相關的選擇技巧：[PDF 第 70 頁的技能檔範例](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=70)在詳細指示變得相關時才提供它們，而不是把所有技能都放進初始提示詞中。這兩者是不同範圍的隔離：一個區隔各代理人的工作上下文；另一個控制素材何時進入某個代理人的上下文。

**課堂問答：技能與工具有何不同？技能如何被發現？** 講者區分了「把指示載入代理人的上下文」與「對其環境執行某項能力」。讀取一份處理 PDF 的技能可以告訴模型該做什麼，但模型仍然必須呼叫工具才能完成工作（[課堂影片，1:09:47](https://youtu.be/JC_pLC5EX_w?t=4187)）。在後續回答中，他描述在上下文中列出技能名稱或位置，只在需要時才載入完整內容（[課堂影片，1:10:20](https://youtu.be/JC_pLC5EX_w?t=4220)）。這描述的是預期的發現模式；僅僅公告一項技能，並不保證模型會載入它、遵循它，或在壓縮後保留每個已載入的細節。

課堂明確表示這些策略可以結合使用（[PDF 第 71 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=71)）。它在 [PDF 第 73-74 頁的分類法](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=73)提供了另一種歸類相同選擇的方式：**寫入**（write）資訊供日後使用、**選擇**（select）現在要檢索什麼、**壓縮**（compress）留在提示詞中的內容，以及在不同上下文之間**隔離**（isolate）工作。[回顧（PDF 第 75 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=75)回到聚焦與連續性，作為檢驗任何組合的標準。

**要帶走的重點：** 問問下一次模型呼叫必須知道什麼、什麼應該在它之外保持可檢索，以及什麼必須在任何遮蔽或摘要之後留存下來。在真實任務上檢查這些決策；光是節省 token，並不能證明代理人保留了正確的資訊。關於這個「記錄與提示詞」的區別，請見[儲存的歷史與模型上下文](../concepts/stored-history-and-model-context.md)。

**學習檢核：** 某代理人有一個 20,000 行的工具結果、一項使用者不可妥協的核准要求，以及一長串先前嘗試的紀錄。你會遮蔽哪一個？哪一個會逐字保存在提示詞之外？哪些事實必須一直讓模型看得到？

<a id="part-5-pi-case-study-pdf-pages-76-83"></a>

## 第五部分：Pi 案例研究（PDF 第 76-83 頁）

<a id="a-small-harness-with-deliberate-defaults"></a>

### 一個帶有刻意預設的小型執行框架

課堂最後以 [Pi](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=77) 作結，這是一個程式開發代理人的執行框架，用來說明前面的設計選擇如何在一個系統中組合起來。*執行框架*是模型周圍的軟體：它提供工具、執行工具呼叫、儲存對話，並準備模型的下一次輸入。Pi 的設計從一個小核心開始，使用者可以為自己的工作流程擴充它。[PDF 第 78 頁的投影片](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=78)列出它預設不提供的功能，包括子代理人、規劃模式、代理人待辦清單、背景 bash，以及逐項行動的權限檢查。這些是關於所提供之執行框架的選擇，而不是模型透過擴充或周邊程式碼所能做的事的上限。

[工具投影片（PDF 第 79 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=79)列出 `read`、`bash`、`edit` 與 `write` 為預設啟用的工具。`read` 檢視檔案，`bash` 執行 shell 指令，`edit` 與 `write` 修改檔案。投影片的截圖也列出其他內建工具；*內建*並不代表*預設啟用*。較小的公開工具集可以讓模型當下的選擇更容易檢視，但 `bash` 的範圍很廣：一個指令的效果取決於它執行時所在的環境與權限。

<a id="a-model-led-loop-and-a-branching-history"></a>

### 由模型主導的迴圈與分支的歷史

Pi 的[代理人迴圈投影片（PDF 第 80 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=80)描述一個 ReAct 風格的循環：模型考量目前的輸入，發出一個結構化的工具呼叫，執行框架執行它，結果成為下一次模型呼叫的觀察。JSON 結構指出所要求的工具與參數；執行框架負責解析並執行這個呼叫。在這個案例中，模型在可用的工具集合內選擇下一個工具呼叫，所以這個迴圈比固定的工作流程有更多由模型控制的路由。ReAct 與先規劃的替代方案請見[第三部分](#part-3-reasoning-and-acting-patterns-pdf-pages-31-54)。

同一張投影片把對話歷史畫成一棵**樹**。使用者可以回到較早的某個點，沿著另一條分支繼續。這條分支是工作階段的另一種延續，並不會自動成為平行的工作者或子代理人。模型的下一個提示詞會沿著所選的分支，因此分支會改變哪些先前的訊息被算作目前的對話。

<a id="context-is-assembled-for-each-model-call"></a>

### 上下文在每次模型呼叫時組裝

[上下文投影片（PDF 第 81 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=81)指出了第四部分中的三種機制：

| 機制 | 在 Pi 中的意義 |
| --- | --- |
| **工作階段事件轉為模型輸入** | 儲存的對話會被轉換成模型在目前分支上看到的訊息。儲存的記錄與當下的提示詞是兩回事。 |
| **透過技能進行漸進式揭露** | 可用的技能只做簡短公告；需要時才讀取詳細指示，讓不相關的技能文字不進入初始提示詞。 |
| **壓縮** | 較舊的上下文被摘要，讓長對話能以較短的模型輸入繼續進行。 |

Pi 的壓縮參考文件顯示了較舊歷史被摘要之後，模型會收到什麼：

```text
What the LLM sees:

  ┌────────┬─────────┬─────┬─────┬──────┬──────┬─────┬──────┐
  │ system │ summary │ usr │ ass │ tool │ tool │ ass │ tool │
  └────────┴─────────┴─────┴─────┴──────┴──────┴─────┴──────┘
       ↑         ↑      └─────────────────┬────────────────┘
    prompt   from cmp          messages from firstKeptEntryId
```

*摘錄自 [Pi 的壓縮文件](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/compaction.md#how-it-works)，Copyright (c) 2025 Mario Zechner，[MIT License](https://github.com/earendil-works/pi/blob/main/LICENSE)。也出現在 [PDF 第 81 頁](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=81)。*

這張圖說明了[聚焦與連續性之間的取捨](#part-4-context-management-patterns-pdf-pages-55-75)：送到模型的舊 token 變少了，而摘要必須保留之後需要的需求與發現。`firstKeptEntryId` 標示第一個被逐字保留的近期工作階段項目；較舊的項目仍保留在儲存的工作階段中。Pi 的[技能文件](https://pi.dev/docs/latest/skills)描述在技能的名稱與說明公開之後，才載入它的完整指示。文件還補充說，由模型決定何時讀取它們；而因為模型可能沒有載入某個相關的技能，使用者可以用 `/skill:name` 強制使用某項技能。

<a id="minimalism-leaves-a-safety-decision-to-the-builder"></a>

### 極簡主義把安全決策留給建構者

[安全投影片（PDF 第 82 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=82)警告，Pi 以其行程（process）的權限執行，並且不會在每個工具行動之前暫停等待核准。這對 `bash`、`edit` 與 `write` 尤其重要：工具清單短，本身並不會限制這些工具能影響的範圍。Pi 的[安全文件](https://pi.dev/docs/latest/security)建議縮小行程可存取的檔案與憑證範圍，或使用隔離的環境。它的專案信任決策控制的是專案提供的資源是否在啟動時載入；它不是逐項行動的核准邊界。

**課堂問答：為什麼極簡的執行框架可以運作良好？較豐富的執行框架能彌補較弱的模型嗎？** 講者的看法是，較強的底層模型可以減少對複雜鷹架的需求，而能力較弱的模型可能受益於更多支援。他把模型與執行框架的組合呈現為需要測試的取捨，並另外警告，依應用而定，Pi 缺乏逐項行動的防護可能有風險（[課堂影片，1:15:17](https://youtu.be/JC_pLC5EX_w?t=4517)；[課堂影片，1:16:02](https://youtu.be/JC_pLC5EX_w?t=4562)）。這些是設計判斷，並不是證據證明每個較強的模型都需要較少鷹架、額外的鷹架總是值得，或任務成功就代表安全。

**要帶走的重點：** Pi 結合了由模型主導的行動迴圈、小型的預設工具集、分支的歷史、選擇性的上下文建構、技能載入與壓縮。[課堂回顧（PDF 第 83 頁）](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=83)用它來說明，代理人執行框架可以很簡單，但仍然需要對上下文與安全做出明確的選擇。

**學習檢核：** 如果一個程式開發代理人只公開四個預設工具，為什麼它可能仍然需要隔離的執行環境？如果使用者從較早的訊息分支出去，下一次模型輸入應該包含哪段對話歷史？

<a id="practice-connections"></a>

## 實務連結

**實務延伸：** 這些第一手經驗揭露了上下文與執行的邊界；其中提出的防護措施並非課堂給出的保證。

| 課程概念 | 案例與證據 | 帶進你自己系統的問題 |
| --- | --- | --- |
| 在多次呼叫之間保留需求。 | [用第一原則文件對抗偏移](../field-notes/first-principles-document-against-drift.md)：一個 POC 偏移成了另一個產品；作者描述了定期檢查、建置說明，以及逐次變更的檢查器。 | 原始目標實際上如何傳到之後的工作階段？誰來檢查它是否仍然主導著工作？ |
| 編排者把工作分派給另一個工作者。 | [模糊的分派逾時](../field-notes/ambiguous-agent-dispatch-timeout.md)：ChatGPT 把任務分派給一個 CLI 程式開發代理人，並在等待時逾時；私人紀錄顯示有重疊的代理人工作階段，而原始呼叫者的參數與最終外部結果仍未經驗證。 | 在重試之前，什麼證據能區分「工作未被接受」與「工作仍在執行」？ |
| 一次一步地分配控制決策。 | [固定工作流程還是模型決策](../field-notes/fixed-workflow-or-model-decision.md)追蹤一個開發專案：意圖解讀移交給模型，程式碼保留寫入檢查，使用者保留核准權。之後的一次實驗同時更換了模型、檢查與限制。 | 你的工作流程中哪個決策需要解讀？在執行之前，哪項控制仍然必須執行？ |

接著閱讀[工作流程還是模型決策](../STUDY_GUIDE.md#workflow-or-model-decision)或[上下文與記憶](../STUDY_GUIDE.md#context-and-memory)。

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture06.pdf
