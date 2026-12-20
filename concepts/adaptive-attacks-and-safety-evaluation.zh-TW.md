<!-- translated-from: concepts/adaptive-attacks-and-safety-evaluation.md @ fd150d3115ad00cacab9e729e008e39e88440b56 -->
<a id="adaptive-attacks-and-safety-evaluation"></a>

# 自適應攻擊與安全評估

**課程來源：** [第 17 講：工具結果注入](../lectures/17-safety-and-risks.md#tool-result-injection-measure-usefulness-and-security-together)與[自適應攻擊者](../lectures/17-safety-and-risks.md#adaptive-attackers-test-the-actual-defense) | [PDF 第 36 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=36)、[第 51–52 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=51)與[第 57 頁](https://web.stanford.edu/class/cs329z/slides/lecture17.pdf#page=57)

<a id="the-question"></a>

## 問題

當攻擊者針對實際的防禦進行最佳化時，會有什麼改變？又該如何解讀一項安全結果？

<a id="fixed-tests-and-adaptive-search-ask-different-questions"></a>

## 固定測試與自適應搜尋問的是不同的問題

固定的攻擊集測試的是系統對已知候選攻擊的反應。**自適應攻擊者（adaptive attacker）** 則會針對受防禦的系統量身打造候選攻擊，利用觀察到的分數或結果來提出、評估、挑選並修改攻擊。可用的存取權限可能包括模型細節、對防禦的了解，或重複查詢；可用的存取權限與預算會影響結果能證明什麼。

第 17 講報告，在自適應攻擊下，針對幾種受測防禦的攻擊成功率，明顯高於較弱的比較條件。這在受評估的條件下挑戰了那些穩健性的說法。但它並不能證明所有防禦都會失效，也不代表每個攻擊者都有相同的能力。

<a id="measure-legitimate-usefulness-and-attacker-success-separately"></a>

## 分開衡量正當用途的有用性與攻擊者的成功

| 衡量項目 | 問題 |
| --- | --- |
| **未受攻擊時的效用** | 系統在沒有惡意干擾的情況下，能否完成正當的任務？ |
| **受攻擊時的效用** | 系統在受到攻擊時，仍能完成那些任務嗎？ |
| **攻擊者成功** | 指定的未授權行動、資訊揭露或答案操縱是否發生了？ |

代理人（agent）可以完成一份摘要，同時也把它洩漏出去。拒絕一切雖然可以避開部分攻擊，卻也消除了有用的協助。單一的整體成功標籤會掩蓋這些差異；[AgentDojo 的討論](../lectures/17-safety-and-risks.md#tool-result-injection-measure-usefulness-and-security-together)把這個區別具體呈現出來。

<a id="report-the-conditions-and-denominator"></a>

## 報告條件與分母

**實務延伸：** 保留攻擊者可控制的介面、目標結果、允許的存取權限、搜尋預算、任務集、模型／執行框架（harness）／防禦的版本，以及結果檢查器。說明一個數字報告的是次數、每次嘗試的成功率，還是在較長的執行中某事件是否至少發生過一次。這些是不同的衡量方式。

例如，課堂中 CaMeL 的圖表把領域層級的效用與成功攻擊的次數分開呈現。它的安全性座標軸不是成功百分比，而它的效用成本也因領域而異。要保留比較的兩面，而不是把攻擊次數低當成毫無代價的保護。

關於如何定義威脅，請見[代理人威脅建模](agent-threat-modeling.md)；關於如何保留比較條件，請見[可重現且誠實的評估](reproducible-and-honest-evaluation.md)。新的攻擊可能揭露通過固定測試套件後仍留下的漏洞。

<a id="check-your-understanding"></a>

## 檢查你的理解

一項防禦擋下了所有已公開的攻擊，卻在攻擊者反覆查詢後失效。固定測試套件支持的是哪一項說法？要解讀新的結果，需要哪些存取權限與預算的細節？
