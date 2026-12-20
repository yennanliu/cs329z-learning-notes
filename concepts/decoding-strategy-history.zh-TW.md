<!-- translated-from: concepts/decoding-strategy-history.md @ 66807e340e108406b34fd5c3185dd2c8f8ac9867 -->
<a id="decoding-strategy-history-from-beam-search-to-nucleus-sampling"></a>

# 解碼策略的歷史：從束搜尋到 nucleus 取樣

**課程來源：** [第 2 講：解碼是一種設計選擇](../lectures/02-llms-for-builders.md#decoding-is-a-design-choice)

貪婪解碼（greedy decoding）與束搜尋（beam search）比神經語言模型早得多，但下面要處理的問題——束搜尋產生重複、空泛的文字——直到 **2016 年**開放式生成（寫故事、對話）成為常見應用後，才開始得到持續的研究關注。對於翻譯這類輸出範圍受輸入嚴格限制的定向生成任務，這個問題遠沒有那麼明顯，這很可能就是它這麼晚才浮現的原因。以下大部分內容是外部研究，不是課程資料；全文都附有引用。

<a id="2016--vijayakumar-et-al-diverse-beam-search-1"></a>

## 2016 — Vijayakumar 等人，*Diverse Beam Search* [1]
1. **先前的做法：** 束搜尋——貪婪地保留機率最高的前 B 個候選序列。
2. **問題：** 保留下來的候選彼此幾乎相同，浪費了計算，也無法捕捉任務本身的多樣性。
3. **提出的解法：** 在目標函數中加入促進多樣性的項，迫使各候選彼此不同。
4. **為什麼有效：** 明確獎勵與其他候選的差異，迫使搜尋去探索不同的可能性，而不是聚集在同一個局部最佳解附近。
5. **仍存在的限制：** 這仍然是在束搜尋框架內打的補丁，而不是一種不同的 token 選擇邏輯。

<a id="2017--shao-et-al-generating-high-quality-and-informative-conversation-responses-with-sequence-to-sequence-models-2"></a>

## 2017 — Shao 等人，*Generating High-Quality and Informative Conversation Responses with Sequence-to-Sequence Models* [2]
1. **先前的做法：** 搭配 MAP 解碼的束搜尋。
2. **問題：** 在對話生成上，這會產生簡短、空泛的回應——不連貫（"The sun is in the center of the sun"）、重複（"i like cake and cake"）或自相矛盾（"I don't own a gun, but I do own a gun"）；即使使用很多束，束搜尋產生的各束多樣性仍然很低。
3. **提出的解法：** (1) 逐段重新排序，以更早注入多樣性；(2) 以**取樣**取代確定性的 MAP 解碼。
4. **為什麼有效：** 如果模型真的學到了回應的分布，取樣——而不是總是選擇機率最高的那一個——就會產生更多樣的回應。
5. **仍存在的限制：** 這個取樣方案仍然搭配一個複雜的逐段重新排序流程，而不是一條簡單的規則。

<a id="2018--fan-lewis--dauphin-hierarchical-neural-story-generation-top-k-3"></a>

## 2018 — Fan、Lewis 與 Dauphin，*Hierarchical Neural Story Generation*（top-k）[3]
1. **先前的做法：** 束搜尋（即使加上多樣性懲罰，仍然是「保留最好的候選」的邏輯）。
2. **問題：** 容易產生訓練集中常見的詞組與重複的文字。
3. **提出的解法：** **top-k 取樣**——只從機率最高的 k 個候選中隨機取樣。
4. **為什麼有效：** 取樣引入了隨機性，打破了總是選擇「最保險」選項所造成的重複迴圈。
5. **仍存在的限制：** k 是固定的，不會隨機率分布的形狀調整。

<a id="2019--holtzman-et-al-the-curious-case-of-neural-text-degeneration-top-p-4"></a>

## 2019 — Holtzman 等人，*The Curious Case of Neural Text Degeneration*（top-p）[4]
1. **先前的做法：** top-k 取樣，總是從固定大小的候選集合中抽取。
2. **問題：** 當分布平坦時，小的 k 會丟掉合理的選項；當分布尖峭時，大的 k 會納入不合理的選項。
3. **提出的解法：** **nucleus（top-p）取樣**——使用累積機率門檻 p 來動態決定候選集合的大小。
4. **為什麼有效：** 候選集合的大小會自動適應分布的形狀。
5. **仍存在的限制：** 這純粹是推論時的修正；它沒有處理模型為什麼一開始就偏向產生重複文字——作者指出，未來的工作應該結合訓練時與推論時的解法，並以 Welleck 等人（2020）作為早期的例子。

<a id="not-yet-covered-known-to-exist-not-verified-for-this-page"></a>

## 尚未涵蓋（已知存在，但本頁尚未查證）

- Welleck 等人 2020——一種訓練時的修正（unlikelihood loss），Holtzman 等人 2019 直接點名了它
- Contrastive search（約 2022 年）、typical sampling（約 2022 年）
- 正式環境中常用的實務技巧（重複／頻率懲罰、較新的 min-p 取樣等）

<a id="check-your-understanding"></a>

## 檢查你的理解

一個代理人生成一段簡短的事實性答案，相對於生成一篇開放式的故事。你會預期 top-p 取樣對兩者同樣重要嗎？為什麼？

<a id="references"></a>

## 參考文獻

1. Vijayakumar, A. K., et al. (2016). Diverse Beam Search: Decoding Diverse Solutions from Neural Sequence Models. arXiv:1610.02424.
2. Shao, L., et al. (2017). Generating High-Quality and Informative Conversation Responses with Sequence-to-Sequence Models. EMNLP 2017. arXiv:1701.03185.
3. Fan, A., Lewis, M., & Dauphin, Y. (2018). Hierarchical Neural Story Generation. arXiv:1805.04833.
4. Holtzman, A., Buys, J., Du, L., Forbes, M., & Choi, Y. (2020). The Curious Case of Neural Text Degeneration. ICLR 2020. arXiv:1904.09751.
