<!-- translated-from: concepts/retrieval-evaluation-and-grounding.md @ 9d8d2341a3eb13d530ec9aeba22fa8552f465fd1 -->
<a id="retrieval-evaluation-and-answer-grounding"></a>

# 檢索評估與答案依據

**課程來源：** [第 3 講：檢索與測量](../lectures/03-rag-and-agents.md#part-3-retrieval-ranking-and-measurement-pdf-pages-40-54) | [PDF 第 45-46 頁與第 63 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=45)

<a id="the-question"></a>

## 問題

正確的證據有沒有送到模型手上？這些證據是否真的支持它的答案？

<a id="evaluate-the-stages-separately"></a>

## 分開評估各個階段

從標註了預期來源與預期行為的測試問題開始：預期行為可以是回答、承認證據不足，或升級處理。題目要涵蓋精確用語、換句話說的說法、答案分散在多個段落的情況、近期更新，以及資料集合以外的問題。

| 檢查 | 它告訴你什麼 |
| --- | --- |
| **Hit@k / Failed@k** | 至少有一個所需段落出現在前 `k` 名之中，或一個都沒有。 |
| **Recall@k** | 所有所需段落中有多少比例進入前 `k` 名；當答案需要多個來源時很重要。 |
| **MRR 或 nDCG** | 相關段落是否出現得夠前面、足以被使用；nDCG 可以考慮分級的相關程度。 |
| **答案與引用審查** | 最終的主張是否正確、完整，並受到所引用段落的支持。 |

這些檢查回答的是不同的問題。正確的段落可能出現在前幾名結果中，卻沒有被使用。答案可能引用了該段落，卻提出該段落並不支持的主張。當資料集合**根本沒有答案**時，檢索器也還是會回傳排名最高的可用段落。排名是相對於其他候選項目而言，並不能證明問題可以回答。要測試無法回答的案例，並定義退路，而不是硬擠出一個看似合理的答案。

[第 4 講開場的實驗](../lectures/04-tool-use.md#what-rag-still-cannot-guarantee)中有兩個說明了為什麼這些檢查必須分開。隨著檢索的段落越來越多，檢索器的召回率持續上升，答案準確率卻在大約 10-20 個段落之後趨於平緩（[PDF 第 7 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=7)）。在引用研究中，YouChat 在感知實用性與流暢度上得到最高評分，但它生成的句子中只有 11.1% 完全受到其引用的支持（[PDF 第 8-9 頁](https://web.stanford.edu/class/cs329z/slides/lecture04.pdf#page=8)）。

要在相同的來源文件、問題與答案要求上比較變更。在追蹤紀錄中保留前幾名結果、來源識別碼、提示詞上下文與最終引用；否則一個錯誤答案很難歸因於檢索、上下文組裝還是生成。對於使用固定工具查詢而非文件搜尋的工作流程，類似的評估要檢查必要的證據、查詢參數、最終分析，以及證據缺失時的行為。

<a id="memory-adds-retention-and-downstream-action"></a>

## 記憶加入了保留與後續行動

第 7 講的[記憶評估](../lectures/07-agent-memory-architectures.md#part-4-evaluating-agent-memory-pdf-pages-67-94)把這些問題延伸到跨工作階段。LoCoMo 把檢索召回率與答案品質分開（[PDF 第 73 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=73)）；MemoryArena 評估任務完成度，同時提醒最終的失敗可能發生在記憶之外（[PDF 第 88-92 頁](https://web.stanford.edu/class/cs329z/slides/lecture07.pdf#page=88)）。

**實務延伸：** 用四個階段診斷一項改變了的使用者偏好：系統是否保留或更新了它、它是否進入提示詞、模型是否正確解讀它，以及最終的行動是否滿足任務？成功的檢索並不能確立後面這些階段。記錄相關的中間證據，並在相同的模型與任務設定下比較不同組態。保留階段請見[記憶更新與遺忘](memory-updates-and-forgetting.md)，事實正確性以外的相關性與揭露檢查請見[適當使用個人記憶](appropriate-use-of-personal-memory.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

正確的政策段落出現在第 2 名，但答案引用了第 1 名的運送段落，並給出錯誤的退款時間。哪個檢索指標可能看起來仍然不錯？哪一項額外的檢查能揭露這個失敗？
