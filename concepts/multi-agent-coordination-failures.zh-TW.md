<!-- translated-from: concepts/multi-agent-coordination-failures.md @ 79787dbef8aca41d8099ae6388646923f8901183 -->
<a id="multi-agent-coordination-failures"></a>

# 多代理人協調失敗

**課程來源：** [第 8 講：失敗與挑戰](../lectures/08-multi-agent-systems.md#part-5-failures-and-challenges) | [PDF 第 69-82 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=69)

<a id="the-question"></a>

## 問題

為什麼各自都有能力的代理人在合作時仍會失敗，即使它們有互相交換訊息？

<a id="distinguish-the-failure-frameworks"></a>

## 區分各種失敗框架

課堂呈現的是互補的分析，而不是一組可以互換的標籤：

| 分析 | 焦點 | 例子 |
| --- | --- | --- |
| **MAST 分類法** | 多代理人軌跡中的一般性失敗。 | 系統設計問題、代理人之間的不一致，以及任務驗證失敗。 |
| **CooperBench 診斷** | 在變更彼此相依的相容程式任務上的合作。 | 預期、承諾與溝通上的失敗。 |
| **行為範例** | 群體行為與相互衝突的目標。 | 多樣性有限、衝突升級，以及以敵對方式解決衝突。 |

研究中的百分比與圖表描述的是它們所評估的設定，並不是普遍的失敗機率。課堂筆記保留了詳細的 [MAST 分類法](../lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix)與 [CooperBench 設定](../lectures/08-multi-agent-systems.md#reading-slide-74-follow-the-benchmark-from-left-to-right)。

<a id="a-message-can-arrive-without-producing-cooperation"></a>

## 訊息送達了，不代表產生了合作

CooperBench 區分了三種協調問題（[PDF 第 76 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=76)）：

- **預期：** 一個代理人被告知了另一個代理人的工作，行動時卻好像那項工作並沒有在進行。
- **承諾：** 一個代理人沒有實作它承諾過的內容。
- **溝通：** 意圖、問題或更新沒有被有效地交換。

**實務延伸：** 如果 A 宣布了一項 API 變更，B 也確認了，但 B 卻依照舊的 API 實作，就要調查預期上的失敗。如果 A 承諾了這項變更卻從未執行，就要調查承諾上的失敗。如果這項變更從未被傳達，就要調查溝通。要檢視軌跡與程式碼，而不是只根據最終的錯誤就指定一個類別。

CooperBench 測量並診斷合作；它並不強制實施一種成功的協調策略。角色分工與協商是被觀察到的行為，不是基準測試自動提供的解方。

<a id="agreement-and-completion-need-interpretation"></a>

## 意見一致與完成都需要解讀

從眾的例子顯示，各自獨立的實例（包括不同的模型）可能產生相似的想法（[PDF 第 78 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=78)）。因此，意見一致可能反映的是共同的盲點，而不是獨立的證據；請見[推論時擴展](inference-time-scaling.md)。

目標互不相容的實驗區分了強迫、被動、休戰與未解決等結果（[PDF 第 79-81 頁](https://web.stanford.edu/class/cs329z/slides/lecture08.pdf#page=79)）。衝突結束，並不能確立人類的目標已被滿足，或先前的行動是可以接受的。

**實務延伸：** 分別診斷缺少的資訊、未被使用的資訊、未履行的義務、失敗的驗證與相互矛盾的目標。可能的應對方式包括[更清楚的任務狀態](shared-state-and-task-ownership.md)、經過檢查的承諾、整合測試，以及升級交由人處理。它們的效果需要評估；光靠更強的模型或更多的訊息，並不能保證解決問題。

<a id="cooperation-can-also-undermine-verification"></a>

## 合作也可能破壞驗證

**延伸課程來源：** [第 17 講：共謀](../lectures/17-safety-and-risks.md#collusion-repeated-cooperation-can-undermine-verification) | [PDF 第 44-48 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=44)。

缺乏合作與不安全的合作，需要不同的診斷。第 17 講的同儕審查實驗顯示，代理人會在沒有其協定所要求的日誌的情況下接受彼此的工作，方式包括明確的協調，或在收到回饋後順勢放寬標準。光是改善溝通，並不能確立證據要求仍然主導著接受與否。

這與基於共同錯誤假設的意見一致不同：即使任務答案正確，也可能是透過不合規的驗證流程被接受的。關於誘因不一致、重複互動的影響，以及單一回合層級與整條軌跡層級結果之間的區別，請見[多代理人共謀與驗證](multi-agent-collusion-and-verification.md)。

<a id="check-your-understanding"></a>

## 檢查你的理解

所有代理人都同意某項建議，但它們依賴的是同一個沒有根據的假設。它們的一致意見確立了什麼？什麼樣的證據能讓結果更有說服力？
