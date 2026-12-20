<!-- translated-from: field-notes/assistant-advice-user-commitment.md @ 5c8f78469190e6a0ceaf2fe75ae7542bf8c80f24 -->
<a id="the-advice-was-grounded-the-commitment-was-not"></a>

# 建議有根據，承諾卻沒有

**貢獻者：** [@guoyutw](https://github.com/guoyutw)

**來源類型：** 個人經驗／開源實作研究。

**證據基礎：** 在 GBrain v0.60.737.0 上回報的重現結果、合成範例、對驗證器原始碼的檢視，以及上游專案機器人在 [GBrain #5425](https://github.com/garrytan/gbrain/issues/5425#issuecomment-6971074850) 中的確認回覆。撰寫時使用了 AI 輔助。

**課程連結：** [第 7 講：反思式記憶整合](../lectures/07-agent-memory-architectures.md#pattern-3-reflective-memory-consolidation-pdf-pages-50-56)；[觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)；[記憶更新與遺忘](../concepts/memory-updates-and-forgetting.md)。

<a id="case-and-context"></a>

## 案例與背景

我使用一個長期記憶（memory）系統，在不同的對話與 AI 代理人（agent）之間維持連續性。

隨著對話歷史越來越多，我遇到了一個問題，它不只是「記住了錯誤的資訊」那麼簡單。系統可能記住了某件確實討論過的事，卻錯誤地把那個決定歸給我。助理的一項建議，可能變成我的承諾，即使我從未接受過它。

<a id="approach-and-evidence"></a>

## 做法與證據

看看這段簡化的合成對話，改編自我公開的後續回覆：

- **使用者：** 你會建議我怎麼安排這一週？
- **助理：** 你可以每週五檢視未完成的任務，並封存不相關的項目。
- **使用者：** 謝謝，這很有幫助。

一則錯誤合成出來的記憶會是：

> 往後每一週，我都會在週五檢視我的未完成任務。（In future weeks I will review my open tasks every Friday.）

這項建議在對話中有根據。這個承諾卻沒有。這個範例說明的是這一類失敗，而不是重現一段從正式環境擷取的對話。

我在 [GBrain #5425](https://github.com/garrytan/gbrain/issues/5425#issuecomment-6971074850) 中回報了這個仍然存在的失敗類別，該 issue 最初由 [@clatyceo](https://github.com/clatyceo) 開啟。我的回報描述了在 v0.60.737.0 上、設定 `dream.synthesize.attribution_rules=true` 時的重現，以及對驗證器的檢視。

決策歸屬檢查要求先明確解析出說話者，才會檢查數字或日期證據。一個沒有明確說話者標籤、生成出來的第一人稱承諾，可能繞過這項檢查；引文不符檢查也沒有涵蓋沒有加引號的敘述文字。一般的接地（grounding）仍然可以辨認出建議的內容，卻無法確立是誰接受了它。

一個[上游專案機器人確認了這個機制](https://github.com/garrytan/gbrain/issues/5425#issuecomment-7074826482)，並表示已規劃回歸測試與修正。這是一則確認，不是修正已經發布的證據。

<a id="lessons-and-trade-offs"></a>

## 教訓與取捨

我偏好的解法，不是丟掉每一則未經確認的記憶，也不是要求每一次記憶寫入都經過人工核准。隨著記憶庫變大，審查所有東西會變得不切實際。

相反地，我會區分三個階段：

| 階段 | 設計偏好 |
| --- | --- |
| 記憶寫入 | 保留有用的資訊，連同它的來源與接受狀態。 |
| 記憶讀取 | 允許代理人主動提出相關的過往建議。 |
| 代理人行動 | 不把回想起的建議當成授權。只在先前核准仍然有效的範圍內，並依照適用的授權規則，才重複使用那些核准。 |

助理的建議可以保持有用，而不必變成使用者的決定。以這個範例來說，合理的紀錄會是：「助理建議每週五檢視未完成的任務；使用者尚未承諾這麼做。」

目標是減輕使用者的認知負擔，而不是用一個越來越長的記憶審查佇列取代它。

<a id="course-connections"></a>

## 課程連結

[第 7 講](../lectures/07-agent-memory-architectures.md#pattern-3-reflective-memory-consolidation-pdf-pages-50-56)與[觀察與推論出的記憶](../concepts/observations-and-inferred-memories.md)描述了反思式的抽象化如何可能引入沒有根據的結論。這個案例延伸了那個疑慮：一項建議的內容可能有來源支持，但承諾它的人是誰卻沒有。

它與[核准一項記憶更正，並沒有驗證那個主張](inferred-attribution-in-durable-memory.md)互相補充。那個案例關心的是被錯誤推論出的行為者，並區分了「授權修訂」與「驗證主張」；這個案例關心的則是在記憶整合過程中，被錯誤推論出的承諾歸屬。

[記憶更新與遺忘](../concepts/memory-updates-and-forgetting.md)也有助於區分歷史上的陳述與目前仍然有效的決定。這些是我對本 wiki 課程筆記的應用，不是關於課堂上某個經過測試之解法的主張。

<a id="limits-and-open-questions"></a>

## 限制與開放問題

生成層級的失敗取決於模型。一個確定性的驗證器回歸測試，會讓這個特定失敗更容易重現。我公開的後續回覆提議了一些案例，涵蓋僅由助理提出的建議、明確的接受、使用者直接的承諾、助理的第一人稱陳述，以及中性的歸屬；這些是提議中的測試，不是已完成的基準測試（benchmark）。

上面關於記憶與授權的原則是設計偏好，不是經過實驗驗證的解法。

截至 2026 年 11 月 30 日，上游的 issue 仍然開啟中。我沒有獨立驗證已完成的修正，也沒有量測它的長期效果。

記憶系統要如何保留有用的建議、更正與授權邊界，同時不讓人工審查的成本高到無法負擔？
