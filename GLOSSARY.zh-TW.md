<!-- translated-from: GLOSSARY.md @ a0bedfbb0af5d83b5d0a88d45af1d7b999e9982a -->
<a id="agent-engineering-glossary"></a>

# 代理人工程術語表

這是一份快速查詢表，收錄 CS 329Z 課堂筆記與概念指南中的核心縮寫、概念與工程術語。

[INDEX.md](INDEX.md) 以問題為中心編排，這份術語表則以術語為中心編排，幫助你在遇到不熟悉的縮寫時，快速找到相關的課程資料。

---

<a id="agent-architectures--systems"></a>

## 代理人架構與系統

<a id="compound-ai-system"></a>

### 複合式 AI 系統（Compound AI System）
- 一種解決複雜任務的系統：它把語言模型與外部元件（例如檢索器、執行沙箱，以及程式化的控制邏輯）結合起來，而不是只依賴單一、龐大的模型呼叫。
- *課程參考：* [第 1 講：複合式系統與控制](lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control) | [工作流程與代理人](concepts/workflows-vs-agents.md)

<a id="swe-agent-and-mini-swe-agent"></a>

### SWE-agent（以及 Mini SWE-Agent）
- 一個用來解決 GitHub issue 的程式代理人（agent），在 SWE-bench 上評估。它是第 1 講中代理人的例子：決定步驟的是 LLM，而不是程式碼。在 SWE-agent 論文中，模型依循 ReAct，在每一步產生一段思考和一個指令。第 11 講以 SWE-agent、Mini SWE-Agent 與 Terminus 2 的格式呈現同一個程式撰寫行動，並指出在某個執行框架（harness）中訓練出來的模型，會保留該框架的慣例。Mini SWE-Agent（第 11 講中寫作 mini-swe-agent）是另一個執行框架，只有一個 bash 工具、線性的歷程，而且每個行動都在獨立的子行程中執行（第 5 講）。
- *課程參考：* [第 1 講延伸導讀：SWE-agent](lectures/01c-workflow-and-agent-examples.md#swe-agent-the-model-decides-the-steps) | [第 5 講：四種不同的設計選擇](lectures/05-frameworks-and-orchestration.md#four-different-design-choices) | [第 11 講：執行框架過度擬合](lectures/11-what-data-do-agents-need.md#harness-overfitting-learning-the-interface-along-with-the-skill) | [工作流程與代理人](concepts/workflows-vs-agents.md)

<a id="react-reasoning-and-acting"></a>

### ReAct（推理與行動，Reasoning and Acting）
- 一種代理人範式：把自然語言的推理軌跡（「思考」）與呼叫外部工具的行動指令交錯進行，讓模型能根據觀察來規劃、追蹤狀態並調整。
- *課程參考：* [第 1 講：ReAct 與思維鏈的比較](lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)

<a id="cot-chain-of-thought"></a>

### CoT（思維鏈，Chain-of-Thought）
- 一種提示詞技巧：模型在輸出最終答案之前，先產生中間的自然語言推理步驟，以提升在多步驟推理任務上的表現。
- *課程參考：* [第 1 講：ReAct 與思維鏈的比較](lectures/01-introduction-to-agentic-systems.md#react-compared-with-chain-of-thought)

<a id="reflexion"></a>

### Reflexion
- 一種能在多次嘗試之間進步的代理人模式：由一個行動者嘗試任務，一個評估者評判這次嘗試，再由一個自我反思步驟把回饋轉成一則簡短的書面教訓，存起來供下一次嘗試使用。過程中不會重新訓練任何東西：教訓只是放進下一個提示詞裡的文字。當評估者能找出一個真正的失敗，而下一次嘗試能夠處理它時，這個迴圈才有幫助。
- *課程參考：* [第 1 講延伸導讀：Reflexion](lectures/01b-reflection-and-multi-agent-coordination.md#reflexion-learn-from-failed-attempts) | [以回饋為依據的修訂](concepts/feedback-grounded-revision.md#a-revision-needs-a-signal)

<a id="mcp-model-context-protocol"></a>

### MCP（模型上下文協定，Model Context Protocol）
- 一個開放的標準協定，用來透過主從式（client-server）架構，標準化客戶端應用程式與代理人主機如何向語言模型提供工具、資源與提示詞上下文。
- *課程參考：* [第 1 講：複合式系統與控制](lectures/01-introduction-to-agentic-systems.md#compound-systems-and-control) | [第 4 講：MCP：主機、客戶端、伺服器](lectures/04-tool-use.md#mcp-host-client-server)

<a id="agent-skill-skill-file"></a>

### 代理人技能（Agent skill，技能檔案）
- 代理人可以為某一類任務載入的打包指示，存放在一個 `SKILL.md` 檔案中；檔案的中繼資料描述這項技能，本文則放置指示。在課堂的例子中，每項技能的簡短描述會加入系統提示詞，而代理人在技能變得相關時才讀取完整的指示，第 6 講稱之為*漸進式揭露（progressive disclosure）*。第 7 講把技能檔案視為程序性記憶；第 7 講的筆記補充說，和 Voyager 那種由可執行程式碼技能構成的資料庫不同，技能檔案並不能顯示代理人是從經驗中學會這個程序的。
- *課程參考：* [第 7 講：技能檔案](lectures/07-agent-memory-architectures.md#skill-files-package-instructions-for-selective-loading) | [第 6 講：上下文是為每次模型呼叫組裝的](lectures/06-agent-design-patterns-and-scaffolds.md#context-is-assembled-for-each-model-call) | [第 4 講：實務延伸：MCP 與代理人技能](lectures/04-tool-use.md#practical-extension-mcp-and-agent-skills) | [工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md#where-agent-skills-fit)

---

<a id="model-training--alignment"></a>

## 模型訓練與對齊

<a id="sft-supervised-fine-tuning"></a>

### SFT（監督式微調，Supervised Fine-Tuning）
- 用精選的「指令—期望回應」配對來訓練一個預訓練過的語言模型，教它遵循格式與對話慣例。
- *課程參考：* [訓練階段](concepts/training-stages.md) | [第 2 講：語言模型訓練](lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118)

<a id="rlhf-reinforcement-learning-from-human-feedback"></a>

### RLHF（基於人類回饋的強化學習，Reinforcement Learning from Human Feedback）
- 一種後訓練方法：由人類評估者為模型的候選輸出評分或排序，用來訓練一個獎勵模型，再以強化學習根據這個獎勵模型最佳化模型行為。
- *課程參考：* [訓練階段](concepts/training-stages.md) | [第 2 講：語言模型訓練](lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118)

<a id="rlvr-reinforcement-learning-with-verifiable-rewards"></a>

### RLVR（可驗證獎勵的強化學習，Reinforcement Learning with Verifiable Rewards）
- 一種強化學習做法：不使用學習出來的獎勵模型，而是用自動化的程式檢查（例如單元測試或數學題的精確解答）作為標準答案的獎勵訊號。
- *課程參考：* [訓練階段](concepts/training-stages.md) | [第 2 講：語言模型訓練](lectures/02-llms-for-builders.md#part-3-language-model-training-slides-92-118)

<a id="ppo"></a>

### PPO
- 一種強化學習方法，在課堂圖示的設定中使用四個模型角色：正在訓練的策略（policy）；一個凍結的參考模型，KL 項用它來抑制偏移；一個凍結的獎勵模型，為每個回應評分；以及一個經過訓練的價值模型，估計在中間前綴處預期的未來回報。獎勵與價值估計會輸入廣義優勢估計（generalized advantage estimation，GAE），由它形成*優勢（advantage）*：取樣出的行為比預期的基準線好或差多少。「四個模型」這個數目描述的是這張圖，而不是每一種 PPO 實作。
- *課程參考：* [第 9 講：解讀 PPO 圖](lectures/09-optimization.md#reading-the-ppo-diagram) | [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md#ppo-use-a-learned-value-baseline)

<a id="grpo-group-relative-policy-optimization"></a>

### GRPO（群組相對策略最佳化，Group Relative Policy Optimization）
- 一種強化學習方法，用群組基準線取代 PPO 中另外訓練的價值模型：它針對同一個任務取樣多個回應，用獎勵為每個回應評分，並在課堂的序列層級版本中，把每個回應的優勢設為 `(reward - group mean) / group standard deviation`。如果群組中的每個回應都得到相同的獎勵，這個群組就沒有可供學習的組內對比。
- *課程參考：* [第 9 講：GRPO](lectures/09-optimization.md#grpo-compare-several-attempts-at-the-same-task) | [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md#grpo-derive-the-baseline-from-a-group)

<a id="dapo"></a>

### DAPO
- 一種群組相對的 RL 方法，和 GRPO 一樣，對同一個提示詞的多次嘗試評分，並把每次嘗試與群組比較，所以一個嘗試全部成功或全部失敗的群組，不會提供組內的獎勵對比。DAPO 的*動態取樣（dynamic sampling）*會持續取樣，並捨棄全對與全錯的群組，直到批次中有足夠多獎勵混合的提示詞。第 12 講報告它能以較少的訓練步數達到相當的準確率，不過每一步需要更多取樣。
- *課程參考：* [第 12 講：DAPO](lectures/12-data-selection-and-quality.md#dapo-why-equal-rewards-give-no-within-group-learning-signal) | [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md#relative-advantages-make-task-selection-policy-dependent)

<a id="distillation-on-policy-distillation"></a>

### 蒸餾（Distillation，on-policy 蒸餾）
- 把行為從教師模型轉移到學生模型。用教師模型產生的解答進行 SFT，本身就已經是一種序列層級的蒸餾；而用人類撰寫的示範進行 SFT，則不是模型對模型的蒸餾。*On-policy 蒸餾*改用學生模型自己的嘗試來訓練：教師模型在學生產生的前綴上（包括錯誤的前綴）提供 token 機率，在許多 token 位置上給予指引；相較之下，第 9 講的 RL 例子只給一個最終獎勵。訓練會更新學生模型的權重，以減少它在這些嘗試上與教師模型的差異。
- *課程參考：* [第 9 講：監督式微調](lectures/09-optimization.md#supervised-fine-tuning-learn-from-demonstrated-behavior) | [第 9 講：On-policy 蒸餾](lectures/09-optimization.md#on-policy-distillation-teacher-feedback-on-the-students-own-path) | [蒸餾與 on-policy 學習](concepts/distillation-and-on-policy-learning.md#sft-and-distillation-overlap)

<a id="decoder-only-transformer"></a>

### 僅解碼器 Transformer（Decoder-only Transformer）
- 第 2 講為了產生下一個 token 而逐步建構的模型架構。每個 token 會變成一個加上位置資訊的嵌入（embedding），再由一疊重複的 Transformer 區塊轉換這些向量；在每個區塊中，因果自注意力讓每個位置只能利用自己與更早的位置。在最後一個區塊之後，語言模型頭會把最後一個位置的向量轉成對整個詞彙表的分數，再由 softmax 轉成下一個 token 的機率。接著由某種解碼方法選出一個 token，把它附加上去之後，模型再執行一次。這裡的*解碼器（decoder）*指的是架構，而不是選擇 token 的規則。
- *課程參考：* [第 2 講：用白話解釋 Transformer 與解碼器](lectures/02-llms-for-builders.md#transformer-and-decoder-in-plain-language) | [第 2 講：從 token 到下一個 token 的分布](lectures/02-llms-for-builders.md#from-tokens-to-a-next-token-distribution) | [第 2 講：注意力做了什麼](lectures/02-llms-for-builders.md#what-attention-does) | [注意力與可用的上下文](concepts/attention-and-usable-context.md#the-idea)

<a id="causal-attention-mask"></a>

### 因果注意力遮罩（Causal attention mask）
- 模型注意力計算中的一個步驟，讓每個 token 位置只能注意自己與更早的位置，永遠不能注意之後的位置，因此模型在預測下一個 token 時無法偷看未來的 token。它不同於選擇訓練目標的損失遮罩，也不同於在之後的提示詞中隱藏或縮短舊工具結果的觀察遮罩。
- *課程參考：* [第 2 講：注意力做了什麼](lectures/02-llms-for-builders.md#what-attention-does) | [三種遮罩各有不同的工作](concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)

<a id="loss-mask"></a>

### 損失遮罩（Loss mask）
- 一個選擇器，標示哪些 token 位置要計入訓練損失。在第 11 講的監督式微調（SFT）例子中，代理人的輸出是預測目標，而系統、使用者與工具的 token 則是模型仍然會讀取、但不會被訓練去重現的上下文；更細緻的遮罩也可以排除選定的代理人步驟，就像第 12 講中 SWE-Prime 和 AgentRefine 的做法。和觀察遮罩不同，損失遮罩並不會從模型的輸入中移除任何東西。
- *課程參考：* [第 11 講：軌跡的構造](lectures/11-what-data-do-agents-need.md#anatomy-of-a-trajectory-what-is-the-model-learning-to-predict) | [代理人軌跡與損失遮罩](concepts/agent-trajectories-and-loss-masking.md#select-among-agent-outputs-too) | [三種遮罩各有不同的工作](concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)

---

<a id="inference--latency"></a>

## 推論與延遲

<a id="kv-cache-key-value-cache"></a>

### KV 快取（KV Cache，Key-Value Cache）
- 一種推論最佳化：把先前計算過的注意力鍵（key）與值（value）張量存放在 GPU 記憶體中，避免在逐 token 的自迴歸生成過程中重複進行矩陣計算。
- *課程參考：* [Prefill、decode 與 KV 快取](concepts/prefill-decode-and-kv-cache.md)

<a id="prefill-vs-decode"></a>

### Prefill 與 Decode
- LLM 推論的兩個基本階段：*prefill* 平行處理所有輸入提示詞的 token，而 *decode* 則利用 KV 快取，一次一個依序產生輸出 token。
- *課程參考：* [Prefill、decode 與 KV 快取](concepts/prefill-decode-and-kv-cache.md)

<a id="ttft-time-to-first-token"></a>

### TTFT（首個 token 時間，Time to First Token）
- 從送出提示詞到收到第一個輸出 token 所經過的時間，受排隊、提示詞處理（prefill）與第一次 decode 步驟所影響。
- *課程參考：* [Prefill、decode 與 KV 快取](concepts/prefill-decode-and-kv-cache.md)

<a id="decoding-strategy-decoding-method"></a>

### 解碼策略（Decoding strategy，解碼方法）
- 一種把模型的下一個 token 機率轉成文字的規則，做法是一步一步選擇 token；第 2 講投影片第 18 頁稱這些規則為「取樣（解碼）策略」（"sampling (decoding) strategies"）。貪婪解碼選擇最可能的 token，溫度會重塑分布，top-k 與 nucleus（top-p）取樣限制候選範圍，而 beam search 則同時展開多個高分的部分序列。解碼策略與僅解碼器架構、以及推論的 decode 階段是不同的東西；第 2 講的筆記補充說，單純降低取樣的多樣性，並不能證明輸出是正確的。
- *課程參考：* [第 2 講：解碼是一種設計選擇](lectures/02-llms-for-builders.md#decoding-is-a-design-choice) | [第 2 講投影片，PDF 第 18 頁](https://web.stanford.edu/class/cs329z/slides/lecture02.pdf#page=18) | [解碼策略的歷史](concepts/decoding-strategy-history.md) | [Prefill、decode 與 KV 快取](concepts/prefill-decode-and-kv-cache.md#two-phases-of-inference)

<a id="self-consistency"></a>

### 自我一致性（Self-Consistency）
- 一種推論時擴展策略：從模型取樣多條不同的推理路徑，再以多數決選出最終答案。
- *課程參考：* [推論時擴展](concepts/inference-time-scaling.md)

---

<a id="retrieval--rag"></a>

## 檢索與 RAG

<a id="rag-retrieval-augmented-generation"></a>

### RAG（檢索增強生成，Retrieval-Augmented Generation）
- 一種複合式架構：從外部語料庫擷取相關文件，並把它們放進模型的上下文視窗中，讓生成內容以非參數化的事實為依據。
- *課程參考：* [第 3 講：RAG 與代理人](lectures/03-rag-and-agents.md)

<a id="chunking"></a>

### 分塊（Chunking）
- 把文件切成較小的段落，作為檢索器的搜尋單位，在建立索引時產生。第 3 講的投影片比較了：固定大小的區塊（在固定數量的 token 後切開）、相鄰區塊之間有重疊的固定大小區塊、在標題、段落或主題邊界切開，以及加入識別用上下文、或由模型選擇邊界的區塊。一個邊界可能把一項事實和它的限定條件分開，就像第 3 講的截止日期例子：其中一種切法把繳交期限和「不能使用遲交天數」的規則分開了。第 3 講筆記的檢驗標準是：檢索到的最小單位，是否仍然包含足以回答人們所問問題的證據。
- *課程參考：* [第 3 講：分塊改變了能被找到的東西](lectures/03-rag-and-agents.md#chunking-changes-what-can-be-found) | [第 3 講延伸導讀：分塊方法](lectures/03b-indexing.md#chunking-methods) | [檢索單位與索引](concepts/retrieval-units-and-indexing.md#the-design-choice)

<a id="marginalization-over-retrieved-passages"></a>

### 邊際化（Marginalization，針對檢索到的段落）
- 把一個沒有被觀察到的變數加總消去。在 RAG-Sequence 的公式中，原始的 RAG 模型會用檢索器指派給每個 top-K 段落的機率，為該段落的答案機率加權，`p(y | x) ≈ Σ_z p(z | x) p(y | x, z)`；RAG-Token 則是對每個生成的 token 分別對段落做邊際化。訓練時最小化負的邊際對數似然。因為段落被視為一個潛在變數，訓練只需要問答配對，不需要標示哪個段落是正確的（[Lewis et al., 2020](https://arxiv.org/abs/2005.11401)）。
- *課程參考：* [第 3 講：原始 RAG 公式增加了什麼](lectures/03-rag-and-agents.md#what-the-original-rag-formulation-adds)

<a id="mips-maximum-inner-product-search"></a>

### MIPS（最大內積搜尋，Maximum Inner Product Search）
- 找出與查詢向量內積最大的已儲存向量。DPR 用段落嵌入與問題嵌入的內積為段落評分，所以它的 top-k 步驟就是一個 MIPS 問題；HNSW 這類近似最近鄰（ANN）索引，能以些微的召回率代價，讓這個步驟在大型集合上變得很快。
- *課程參考：* [第 3 講：搜尋大量向量而不必全部掃描](lectures/03-rag-and-agents.md#search-many-vectors-without-scanning-them-all)

<a id="bm25-best-matching-25"></a>

### BM25（Best Matching 25）
- 一種廣泛使用的稀疏／詞彙式檢索演算法，以倒排索引和詞頻—逆文件頻率（TF-IDF）為基礎，擅長精確比對關鍵字與識別碼。
- *課程參考：* [詞彙式、稠密與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md)

<a id="dpr-dense-passage-retrieval"></a>

### DPR（稠密段落檢索，Dense Passage Retrieval）
- 一種語意檢索技術：用雙編碼器神經網路把查詢與段落映射成稠密的嵌入向量，透過向量相似度而不是關鍵字重疊來比對。
- *課程參考：* [詞彙式、稠密與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md)

<a id="hard-negative"></a>

### 困難負例（Hard negative）
- 一個看起來和問題相關（例如共用許多關鍵字），卻不包含答案的段落。訓練稠密檢索器時，搭配批次內負例（同一批次中其他問題的段落）使用困難負例，可以教它區分差一點就對的段落與真正的證據；DPR 用 BM25 挖掘它的困難負例。
- *課程參考：* [第 3 講：DPR](lectures/03-rag-and-agents.md#dpr-retrieve-by-learned-semantic-similarity)

<a id="hitk-recallk-mrr-and-ndcg-retrieval-metrics"></a>

### Hit@k、Recall@k、MRR 與 nDCG（檢索指標）
- 第 3 講用來為檢索器評分的指標，適用於已知相關段落的問題，每個指標都針對前 `k` 個結果計算。Hit@k 問的是是否至少出現一個相關段落，不考慮它的位置（Failed@k 為 `1 - Hit@k`）；Recall@k 問的是所有相關段落中有多少比例出現；MRR@k（平均倒數排名，mean reciprocal rank）獎勵較早出現的第一個相關段落，分數為 `1 / rank`，如果前 `k` 名都沒有則為 0；nDCG@k（正規化折損累積增益，normalized discounted cumulative gain）依排名折減分級的相關性，並以理想排序加以正規化。這些指標都不檢查生成的答案；第 7 講的 LoCoMo 結果把 Recall@k 和答案品質分開報告。
- *課程參考：* [第 3 講：更好的檢索器是什麼意思？](lectures/03-rag-and-agents.md#what-does-a-better-retriever-mean) | [第 3 講投影片，PDF 第 45 頁](https://web.stanford.edu/class/cs329z/slides/lecture03.pdf#page=45) | [檢索評估與答案依據](concepts/retrieval-evaluation-and-grounding.md#evaluate-the-stages-separately) | [第 7 講：LoCoMo](lectures/07-agent-memory-architectures.md#locomo-recall-and-reason-over-long-conversations)

<a id="colbert-contextualized-late-interaction-over-bert"></a>

### ColBERT（Contextualized Late Interaction over BERT）
- 一種檢索架構：為查詢與文件計算 token 層級的向量表示，並把兩者的互動延後到一個快速的 MaxSim 運算才進行，藉此兼顧稠密表示的表達力與低延遲。
- *課程參考：* [詞彙式、稠密與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md)

<a id="crag-corrective-rag"></a>

### CRAG（修正式 RAG，Corrective RAG）
- 一種代理式檢索框架：使用一個輕量的評估器來評估檢索到的段落品質，當檢索到的證據不足時，觸發網路搜尋作為備援，或重新改寫查詢。
- *課程參考：* [代理式檢索與停止](concepts/agentic-retrieval-and-stopping.md)

---

<a id="tool-learning--selection"></a>

## 工具學習與選擇

<a id="toolformer"></a>

### Toolformer
- 一種教模型何時以及如何呼叫工具的方法，所用的訓練資料由模型自己產生：模型在一般文字中取樣候選的 API 呼叫，執行這些呼叫，只有當呼叫結果能讓文字真正後續內容的損失降低到達到篩選門檻時，才保留這個呼叫用於微調。這個*有用性*分數是用來挑選訓練資料的；它不是對實際行動的事實性、安全性或核准檢查。
- *課程參考：* [第 4 講：Toolformer](lectures/04-tool-use.md#toolformer-keep-calls-that-help) | [學習與選擇工具](concepts/learning-and-selecting-tools.md#two-problems-several-approaches)

<a id="gorilla"></a>

### Gorilla
- 一個以合成的「指令／API」配對微調的模型，這些配對是由 GPT-4 根據取自 Hugging Face、PyTorch Hub 與 TensorFlow Hub 的 API 條目產生的。在檢索感知訓練中，它也會看到檢索到的文件，其中有些相關、有些不相關，因此它學會何時該使用文件，何時該忽略不匹配的結果。它的評估會把每個呼叫的抽象語法樹（AST）與 API 目錄比對，把捏造出來的 API 算作幻覺，把對真實 API 的錯誤呼叫算作錯誤。
- *課程參考：* [第 4 講：Gorilla](lectures/04-tool-use.md#gorilla-use-documentation-without-blindly-trusting-it) | [學習與選擇工具](concepts/learning-and-selecting-tools.md#two-problems-several-approaches)

---

<a id="frameworks--design-patterns"></a>

## 框架與設計模式

<a id="structured-output-structured-io"></a>

### 結構化輸出（Structured output，結構化 I/O）
- 具有命名、有型別欄位、可以讓下游程式碼解析的模型輸出。第 2 講以系統元件之間需要共同約定作為動機，並展示三種產生或選擇結構化輸出的方式：指名要填寫哪些欄位的型別化簽章、限制可輸出 token 的受限解碼，以及在定義好的標籤之間分類。在根據這類輸出採取行動之前，「結構化輸出與驗證」頁面區分了三種檢查：形狀（能否解析、是否符合 schema？）、意義（選擇的行動與數值在這裡是否正當？），以及對於被請求的行動而言的權限（現在可以執行嗎？）。
- *課程參考：* [第 2 講：結構化 I/O](lectures/02-llms-for-builders.md#structured-io-a-contract-between-components) | [第 5 講：簽章：描述任務](lectures/05-frameworks-and-orchestration.md#signatures-describe-the-task) | [結構化輸出與驗證](concepts/structured-output-and-validation.md#three-distinct-checks)

<a id="dspy"></a>

### DSPy
- 一個把語言模型程式拆成可重複使用元件來表達的框架：簽章（signature）指名任務的輸入與輸出欄位，模組（例如 `dspy.Predict`、`dspy.ChainOfThought` 或 `dspy.ReAct`）選擇執行它的策略，而最佳化器則使用訓練資料與一個指標來調整提示詞，在某些設定中也調整模型權重。最佳化器追求的是它的指標所衡量的東西：課堂中的行事曆指標不檢查行程名稱，所以針對它最佳化，可能讓錯誤的名稱沒被發現。
- *課程參考：* [第 5 講：DSPy](lectures/05-frameworks-and-orchestration.md#part-2-dspy---signatures-modules-and-optimizers-pdf-pages-19-51) | [LM 程式與指標驅動的最佳化](concepts/lm-programs-and-optimization.md#separate-the-contract-execution-and-objective)

<a id="langgraph"></a>

### LangGraph
- 一個把模型呼叫周圍的控制流程表達成圖的框架：狀態是一個共享的工作區，節點是讀取狀態並回傳更新的步驟，邊則決定下一個執行哪個節點，條件邊會根據狀態分支。固定的圖可以實作工作流程（workflow），而 LLM 節點與工具節點之間的迴圈可以實作代理人，所以使用 LangGraph 本身並不會讓系統成為代理人。
- *課程參考：* [第 5 講：LangGraph](lectures/05-frameworks-and-orchestration.md#part-3-langgraph---state-nodes-and-edges-pdf-pages-52-77) | [工作流程與代理人](concepts/workflows-vs-agents.md)

<a id="durable-execution"></a>

### 持久執行（Durable execution）
- 讓多步驟工作流程的進度能撐過失敗的步驟、worker 重新啟動與長時間等待的執行方式。在第 5 講的 Temporal 例子中，一個確定性的工作流程串連了多個 activity（可能失敗的步驟，例如模型呼叫與寫入行事曆），而伺服器保存執行歷程。恢復執行的 worker 會重播工作流程，並從歷程中讀取已完成的 activity 結果，而不是重新執行它們；失敗的 activity 可以重試，而不必重新啟動整個工作流程；持久計時器在 worker 停止時仍會繼續等待。第 5 講的筆記在投影片之外補充：重試的外部寫入需要冪等操作或去重複鍵，才能避免重複。
- *課程參考：* [第 5 講：Temporal：把進度保存在單一行程之外](lectures/05-frameworks-and-orchestration.md#temporal-keep-progress-outside-a-single-process) | [第 5 講：重試與等待解決不同的失敗](lectures/05-frameworks-and-orchestration.md#retries-and-waits-solve-different-failures) | [持久執行與重試](concepts/durable-execution-and-retries.md#activities-history-and-replay)

<a id="telemetry-observability"></a>

### 遙測（Telemetry，可觀測性）
- 顯示系統執行了什麼、花了多久、在哪裡失敗的紀錄，例如執行時間軸、某次模型呼叫的輸入與輸出，以及延遲與成本的檢視；*可觀測性（observability）*則是透過這類追蹤、日誌與其他紀錄來檢視發生了什麼事的能力。第 5 講把遙測與編排（orchestration）放在一起，展示 Temporal 的執行時間軸，以及 MLflow、LangSmith 和 Langfuse 作為檢視範例，並建議追蹤模型呼叫、工具呼叫、狀態變化與錯誤。第 5 講的筆記補充：追蹤能解釋發生了什麼，但仍然需要評估來判斷結果是否良好。
- *課程參考：* [第 5 講：編排與遙測](lectures/05-frameworks-and-orchestration.md#part-5-orchestration-and-telemetry-pdf-pages-90-122) | [第 5 講：遙測顯示了什麼](lectures/05-frameworks-and-orchestration.md#what-telemetry-shows) | [第 5 講：讓失敗可見且可恢復](lectures/05-frameworks-and-orchestration.md#make-failures-visible-and-recoverable) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#telemetry-is-not-evaluation)

<a id="agent-harness"></a>

### 代理人執行框架（Agent harness）
- 包在模型「觀察—行動」迴圈周圍、讓迴圈得以運作的軟體：它決定有哪些工具可用、模型看到什麼歷程、指令如何執行，以及執行何時繼續或停止。即使是同一個模型，成功率與成本也可能因執行框架而異。第 10 講把代理人執行框架定義為讓模型能作為代理人行動的系統，有別於*評估執行框架（evaluation harness）*，也就是端到端執行評估的基礎設施。
- *課程參考：* [第 5 講：開源代理人執行框架](lectures/05-frameworks-and-orchestration.md#part-4-open-source-agent-harnesses-pdf-pages-78-89) | [代理人執行框架設計](concepts/agent-harness-design.md#what-the-harness-decides) | [第 10 講：共同的詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)

<a id="openhands"></a>

### OpenHands
- 一個開源的代理人執行框架，第 5 講把它與 Mini SWE-Agent、Pi Agent 和 OpenClaw 比較。依第 5 講投影片的描述，OpenHands 把每一步都存成一個事件，並在每一步從這些事件重建送給模型的訊息；它維持一個持續存在的 tmux 終端機，讓 `cd` 和環境變數能在指令之間延續；當同樣的行動與結果重複出現時（依投影片是四次），它會結束這次執行。第 6 講用它作為持久事件日誌的例子：日誌保存發生過的事的紀錄，而每次的模型輸入都是從日誌重建出來的一個檢視。
- *課程參考：* [第 5 講：四種不同的設計選擇](lectures/05-frameworks-and-orchestration.md#four-different-design-choices) | [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [儲存的歷程與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view)

<a id="codeact"></a>

### CodeAct
- 一種代理人設計模式：把行動表達成可執行的程式碼，而不是一連串的文字或 JSON 工具呼叫，讓迴圈、中間值與計算都能在單一行動中執行。在論文評估的任務中，程式碼行動以較少的互動回合達到較高的成功率。這段程式碼是否可以改變環境，仍然是另一個獨立的執行邊界決定。
- *課程參考：* [第 6 講：CodeAct](lectures/06-agent-design-patterns-and-scaffolds.md#codeact-express-an-action-as-code) | [何時決定下一個行動](concepts/when-to-decide-the-next-action.md#two-decision-schedules)

<a id="rewoo-reasoning-without-observation"></a>

### ReWOO（Reasoning WithOut Observation）
- 一種把規劃與執行分開的代理人模式：規劃者寫出一連串工具呼叫，並為中間結果命名（例如 `#E1`），讓後面的步驟可以引用；worker 執行這些呼叫；solver 再用蒐集到的證據作答。因為規劃者不會在每次觀察之後重新推理，ReWOO 減少了重複的模型呼叫，但如果某個早期結果本該改變後面的步驟，它的計畫可能會太早鎖定某條路線。
- *課程參考：* [第 6 講：ReWOO 與 LLMCompiler](lectures/06-agent-design-patterns-and-scaffolds.md#plan-first-rewoo-and-llmcompiler) | [何時決定下一個行動](concepts/when-to-decide-the-next-action.md#two-decision-schedules)

<a id="context-engineering"></a>

### 上下文工程（Context engineering）
- 持續選擇哪些項目要送到模型面前（系統提示詞、訊息歷程、記憶、工具結果與檔案）、何時納入，以及如何在任務進展時讓它們保持可用。較長的輸入成本較高，而且即使放得進上下文視窗，也可能讓相關細節更難被找到，所以第 2 講建議避免內容膨脹、保持穩定的前綴以便重用快取、測試某項變更是否真的有幫助，並謹慎地進行壓縮。第 6 講再補充兩個原則（讓上下文聚焦，以及保持連續性）與五種可以組合的模式，包括觀察遮罩與上下文隔離。
- *課程參考：* [第 2 講：上下文工程](lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees) | [第 6 講：上下文管理模式](lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75) | [代理人的上下文工程](concepts/context-engineering.md#the-idea)

<a id="compaction"></a>

### 壓縮（Compaction）
- 一種上下文管理模式：讓 LLM 摘要先前的推理、行動與觀察，使長時間的執行能以較少的模型輸入 token 繼續進行。第 6 講把它列為五種可以組合的模式之一，與觀察遮罩並列；觀察遮罩是隱藏舊的工具輸出，而不是摘要它們。壓縮仰賴摘要保留之後決策所需的事實與限制條件：第 2 講的投影片警告，保留太多代表很快又要再壓縮，而丟掉太多則可能失去關鍵的上下文。在 Pi 的版本中（第 6 講），模型看到的是摘要加上逐字保留的近期訊息，而較舊的條目仍保存在儲存的工作階段中。
- *課程參考：* [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [第 6 講：上下文是為每次模型呼叫組裝的](lectures/06-agent-design-patterns-and-scaffolds.md#context-is-assembled-for-each-model-call) | [第 2 講：上下文工程](lectures/02-llms-for-builders.md#context-engineering-choosing-what-the-model-sees) | [儲存的歷程與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view)

<a id="observation-masking"></a>

### 觀察遮罩（Observation masking）
- 一種上下文管理模式：在之後的提示詞中隱藏或截短冗長的舊工具輸出，例如把每一個都換成簡短的占位文字，而不是讓 LLM 摘要整段歷程；課堂指出，這對程式代理人特別有用。完整的輸出可以保留在事件日誌或其他儲存中，以防後面的步驟需要用到。它是在執行框架組裝每個提示詞時發生作用的，所以和損失遮罩不同，它不涉及任何訓練。
- *課程參考：* [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [儲存的歷程與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view) | [三種遮罩各有不同的工作](concepts/agent-trajectories-and-loss-masking.md#three-masks-do-different-jobs)

<a id="context-isolation-subagents"></a>

### 上下文隔離（Context isolation，子代理人）
- 一種上下文管理模式：用子代理人（subagent）處理特定任務，並只給每個子代理人它的任務所需的上下文：每個 worker 都有自己的上下文視窗，而上層代理人收到的是挑選過的結果。第 6 講也把*漸進式揭露*——讓技能檔案的指示這類資料只在需要時才可取得——視為一種上下文隔離。第 6 講的筆記把兩者視為不同的範圍：子代理人分隔的是不同代理人的工作上下文，而漸進式揭露控制的是資料何時進入單一代理人的上下文。
- *課程參考：* [第 6 講：五種可以並用的模式](lectures/06-agent-design-patterns-and-scaffolds.md#five-compatible-patterns) | [儲存的歷程與模型上下文](concepts/stored-history-and-model-context.md#the-record-and-the-view) | [代理人的上下文工程](concepts/context-engineering.md#the-idea)

---

<a id="memory--multi-agent-systems"></a>

## 記憶與多代理人系統

<a id="coala-cognitive-architectures-for-language-agents"></a>

### CoALA（Cognitive Architectures for Language Agents）
- 一個用來定位語言代理人中各種記憶角色的框架：工作記憶保存目前決策可用的資訊（通常就是上下文視窗），而情節記憶、語意記憶與程序性記憶則分別提供過去的經驗、知識與行動方式。它是一張概念地圖，並不要求實作四個分開的資料庫。
- *課程參考：* [第 7 講：代理人記憶的地圖](lectures/07-agent-memory-architectures.md#a-map-of-the-agents-memories) | [代理人記憶的類型與表示方式](concepts/agent-memory-types-and-representations.md#separate-role-representation-and-access)

<a id="memgpt"></a>

### MemGPT
- 一種分層的記憶架構，讓語言模型擁有管理自身記憶的工具。它的提示詞包含系統指示、一個可編輯的工作上下文，以及一個存放近期訊息的先進先出（FIFO）佇列；而可搜尋的回憶儲存（對話歷程）與封存儲存則位於上下文視窗之外；函式呼叫會把選定的資訊帶進作用中的上下文。隨著時間推移，系統可以運用更多儲存的資訊，但每次模型呼叫仍然要符合上下文的上限。
- *課程參考：* [第 7 講：MemGPT](lectures/07-agent-memory-architectures.md#memgpt-give-the-model-memory-management-tools) | [儲存的歷程與模型上下文](concepts/stored-history-and-model-context.md#memory-tiers-keep-different-views-available)

<a id="a2a-agent2agent-protocol"></a>

### A2A（Agent2Agent Protocol）
- 一個代理人之間的通訊協定：呼叫端透過遠端代理人的 Agent Card（描述該代理人的能力）發現它，接著傳送訊息、追蹤所產生任務的進度，並接收結果產物。課堂把 A2A 放在代理人與代理人之間，把 MCP 放在代理人與工具之間。這個協定本身並不決定遠端代理人是作為呼叫端的工具，還是接手整個互動。
- *課程參考：* [第 8 講：A2A 協定](lectures/08-multi-agent-systems.md#a2a-a-protocol-for-communicating-with-remote-agents) | [代理人溝通與委派](concepts/agent-communication-and-delegation.md#separate-the-interaction-from-its-transport)

<a id="handoff-vs-agent-as-tool"></a>

### 交接與代理人即工具（Handoff vs. agent-as-tool）
- 一個代理人讓另一個代理人參與的兩種方式，第 8 講以「誰負責下一個面向使用者的回應」來區分。在*交接（handoff）*中，控制權轉移給接收的代理人：相關的對話歷程與任務細節跟著過去，由專家代理人繼續互動，適合它應該直接與使用者打交道的情況。在*代理人即工具（agent-as-tool）*中，呼叫端保有控制權：它把一個範圍明確的請求連同選定的上下文送給專家代理人，收到答案或產物後繼續進行，並把專家的貢獻整合進最終回應。第 8 講的筆記建議明確決定每一方收到哪些上下文，而像 A2A 這樣的協定並不會替你在兩者之間做選擇。
- *課程參考：* [第 8 講：交接](lectures/08-multi-agent-systems.md#handoff-transfer-ownership-of-the-interaction) | [第 8 講：代理人即工具](lectures/08-multi-agent-systems.md#agent-as-tool-ask-for-help-and-retain-ownership) | [代理人溝通與委派](concepts/agent-communication-and-delegation.md#separate-the-interaction-from-its-transport)

<a id="worktree-isolation"></a>

### 工作樹隔離（Worktree isolation）
- 第 8 講歸類為基礎設施的一種協調機制：讓每個代理人擁有 repository 的獨立 checkout 與分支，使同時進行的編輯不會干擾彼此的工作檔案，之後再合併完成的貢獻、解決衝突，並測試合併後的結果。取捨在於：執行期間的干擾較少，但之後會有分歧的變更與整合工作。第 8 講的工程群集案例研究以容器中各自獨立的 clone 呈現同樣的概念，所以它並不依賴 Git 的 `git worktree` 指令。第 8 講的筆記補充：分開的工作檔案並不會隔離憑證、資料庫或網路服務。
- *課程參考：* [第 8 講：工作樹隔離](lectures/08-multi-agent-systems.md#worktree-isolation-separate-editing-then-integrate) | [第 8 講：分開的工作區，共享的整合點](lectures/08-multi-agent-systems.md#separate-workspaces-shared-integration-point) | [工作區隔離與整合](concepts/workspace-isolation-and-integration.md#separate-editing-from-integration)

<a id="task-ledger-and-progress-ledger"></a>

### 任務帳本與進度帳本（Task ledger and progress ledger）
- 一份明確、持續更新的紀錄，記載團隊工作的目前狀態。第 8 講的投影片列出目標、目前計畫、未解決的問題、分工、相依關係、進度與阻礙，這些內容引導接下來執行什麼，以及在執行停滯時如何修訂計畫。和記錄代理人說了什麼、做了什麼的對話紀錄不同，帳本應該呈現目前的狀態，例如某個任務目前由誰負責，讓 worker 不必從整段對話中重建變化（這是第 8 講筆記的補充說明）。在 Magentic-One 中，編排者（orchestrator）維護一份任務帳本（事實、有根據的推測與計畫），以及另一份進度帳本（任務是否完成、系統是否陷入迴圈、下一個應該行動的是哪個代理人）。
- *課程參考：* [第 8 講：任務帳本](lectures/08-multi-agent-systems.md#task-ledgers-an-explicit-account-of-the-work) | [第 8 講：Magentic-One](lectures/08-multi-agent-systems.md#magentic-one-task-state-and-progress-checks) | [共享狀態與任務歸屬](concepts/shared-state-and-task-ownership.md#give-different-records-different-jobs)

<a id="mast-multi-agent-system-failure-taxonomy"></a>

### MAST（多代理人系統失效分類法，Multi-Agent System Failure Taxonomy）
- 來自 *Why Do Multi-Agent LLM Systems Fail?* 這項研究的分類法，把在多代理人（multi-agent）軌跡中觀察到的失敗分成三類：系統設計問題（例如遺失對話歷程）、代理人之間的不一致（例如隱匿資訊），以及任務驗證失敗（例如過早終止）。它幫助你在提出修正之前，先找出一次執行最早在哪裡出錯；研究中的百分比描述的是它所標註的失敗，而不是普遍適用的機率。
- *課程參考：* [第 8 講：失效分類法](lectures/08-multi-agent-systems.md#a-taxonomy-locate-the-failure-before-proposing-a-fix) | [多代理人協調失敗](concepts/multi-agent-coordination-failures.md#distinguish-the-failure-frameworks)

<a id="cooperbench"></a>

### CooperBench
- 一個用來衡量程式代理人之間的合作、並診斷合作在哪裡破裂的基準測試（Khatua et al., 2026）；第 8 講的投影片描述它包含 12 個函式庫、四種程式語言中的 600 個協作程式撰寫任務。兩個代理人各自收到兩個相容、但可能互相衝突的功能需求之一，在分開的虛擬機器中工作，透過聊天協調，最後以合併兩者的 patch 並執行兩個功能的測試來評判。第 8 講展示了它的三種失敗原因（期望、承諾與溝通），以及一張圖表：由一個代理人同時解決兩個任務，比兩個互相協調的代理人更常成功。第 8 講的筆記強調，它衡量的是合作，而不是讓代理人去協調。
- *課程參考：* [第 8 講：CooperBench](lectures/08-multi-agent-systems.md#cooperbench-individual-success-does-not-establish-team-success) | [第 8 講：解讀投影片第 74 頁](lectures/08-multi-agent-systems.md#reading-slide-74-follow-the-benchmark-from-left-to-right) | [第 8 講：三種協調破裂](lectures/08-multi-agent-systems.md#three-coordination-breakdowns) | [多代理人協調失敗](concepts/multi-agent-coordination-failures.md#a-message-can-arrive-without-producing-cooperation)

---

<a id="prompt-optimization--bootstrapping"></a>

## 提示詞最佳化與自舉

<a id="context-optimization-vs-weight-optimization"></a>

### 上下文最佳化與權重最佳化（Context optimization vs. weight optimization）
- 第 9 講依照「改變的是什麼」來劃分最佳化方法。*上下文最佳化*改變模型讀到的內容，例如指示與示範，而模型權重保持不變；MIPROv2 和 GEPA 就是這樣運作的，產出的是一個提示詞或一個設定好的程式。*權重最佳化*則透過 SFT、RL 或 on-policy 蒸餾改變模型學到的參數。兩者可以結合，例如 BetterTogether 先最佳化提示詞，再最佳化權重，然後再最佳化一次提示詞；第 9 講的筆記補充，一個在微調前效果很好的提示詞，在微調後不一定仍然是最好的。
- *課程參考：* [第 9 講：上下文最佳化](lectures/09-optimization.md#part-2-context-optimization-pdf-pages-12-69) | [第 9 講：權重最佳化](lectures/09-optimization.md#part-3-weight-optimization-pdf-pages-70-104) | [第 9 講：上下文最佳化與權重最佳化可以並用](lectures/09-optimization.md#context-and-weight-optimization-can-work-together) | [LM 程式與指標驅動的最佳化](concepts/lm-programs-and-optimization.md#what-changes-during-optimization)

<a id="star"></a>

### STaR
- 一種自舉推理迴圈：模型產生推理與答案，保留成功的嘗試，再用蒐集到的範例進行微調。對於失敗的嘗試，有一條合理化（rationalization）路徑會把答案當作提示提供給模型，讓它再產生一段理由。和 DSPy 只動上下文、保持模型權重不變的自舉不同，STaR 的迴圈包含這個權重訓練步驟。
- *課程參考：* [第 9 講：自舉推理](lectures/09-optimization.md#bootstrap-reasoning-generate-candidate-demonstrations-then-filter) | [少樣本示範與自舉](concepts/few-shot-demonstrations-and-bootstrapping.md#what-happens-to-a-retained-trace)

<a id="miprov2"></a>

### MIPROv2
- 一個分三個階段運作的提示詞最佳化器：它從在任務指標上得分良好的程式軌跡中自舉出候選示範；讓一個提案模型根據程式與資料摘要、成功的軌跡以及提示詞技巧，撰寫候選指示；接著搜尋指示與示範集合的各種組合。一個隨著評估分數陸續產生而更新的貝氏代理模型，引導下一個要嘗試的組合。產出的是一個提示詞設定；任務模型的權重不會改變。
- *課程參考：* [第 9 講：MIPROv2](lectures/09-optimization.md#miprov2-combine-instructions-with-demonstrations) | [反思式提示詞最佳化](concepts/reflective-prompt-optimization.md#grounding-and-search-beliefs-in-miprov2)

<a id="gepa-genetic-pareto-prompt-evolution"></a>

### GEPA（Genetic Pareto Prompt Evolution）
- 一個反思式的提示詞最佳化器：在取樣的任務上執行候選提示詞、讀取執行回饋，並提出修訂後的提示詞；它也可以跨程式的多個模組，合併兩個候選版本的改進。它以 Pareto 為基礎的選擇，會保留在任務層級上具有互補長處的候選，而不只是整體得分最高的那一個（這裡的 *Pareto* 指的是跨任務的表現，而不是成本與品質之間的取捨）。作為一種上下文最佳化方法，它改變的是提示詞，而不是目標模型的權重。
- *課程參考：* [第 9 講：GEPA](lectures/09-optimization.md#gepa-evolve-candidates-using-execution-feedback) | [反思式提示詞最佳化](concepts/reflective-prompt-optimization.md#propose-evaluate-and-select)

---

<a id="agent-data--selection"></a>

## 代理人資料與選擇

<a id="trajectory-trace"></a>

### 軌跡（Trajectory，trace）
- 代理人在一次嘗試某個任務的過程中，其輸出、行動與環境回傳的觀察所構成的紀錄序列；讓代理人執行這個任務就是一次*推演（rollout）*，而同一個任務的兩次執行可能產生不同的軌跡。整理過的軌跡可以作為 SFT 的示範，而評過分的嘗試可以驅動 RL。在第 9 講的自舉例子中，被保留下來的 *trace* 可能短得多：只是一次模型呼叫的輸入、產生的理由與答案。
- *課程參考：* [第 11 講：一次嘗試的紀錄與一個設定](lectures/11-what-data-do-agents-need.md#a-record-of-an-attempt-versus-a-setup-for-attempting-tasks) | [代理人軌跡與損失遮罩](concepts/agent-trajectories-and-loss-masking.md#a-trajectory-records-an-attempt) | [第 9 講：自舉示範](lectures/09-optimization.md#1-bootstrap-demonstrations)

<a id="swe-smith"></a>

### SWE-smith
- 一種合成程式代理人任務的方法：從測試可以執行的真實 Python repository 出發，引入會讓既有測試失敗的程式碼變更，讓一個 LM 撰寫 issue 描述，再把每個任務連同它的執行環境與能偵測出這個 bug 的測試打包起來。它的*產出率（yield）*是產生的候選中至少讓一個測試失敗的比例，而不是代理人解決的任務比例。
- *課程參考：* [第 11 講：SWE-smith](lectures/11-what-data-do-agents-need.md#swe-smith-create-bugs-that-existing-tests-can-detect) | [可驗證任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md#construct-tasks-from-code-or-tool-state)

<a id="openthoughts-agent-ot-agent"></a>

### OpenThoughts-Agent（OT-Agent）
- Raoof 等人在 2026 年發表的一篇論文（有些投影片上稱為 OT-Agent 論文），第 9、11 與 12 講在談代理人訓練資料時都有引用。第 9 講展示了它的處理流程：取得並混合任務、篩選任務、選擇一個教師模型來產生推演、篩選推演，以及組合出訓練配方。第 11 與 12 講使用了它的一張圖表，顯示在相同的基礎模型、數量相當的 SFT 軌跡下，後訓練資料的選擇可能大幅改變基準測試分數。第 11 講也展示了它最好的一次 RL 執行先達到高峰、接著崩潰，以及一項教師模型的消融實驗（ablation）：在那個設定中，用 GPT-5.3-Codex 的軌跡訓練出來的學生模型，比用較舊的 GLM-4.7 的軌跡訓練出來的更差。
- *課程參考：* [第 9 講：SFT 範例](lectures/09-optimization.md#sft-examples-openthoughts-agent-and-fireact) | [第 11 講：更強的基礎模型會讓資料變得不重要嗎？](lectures/11-what-data-do-agents-need.md#does-a-stronger-base-model-make-the-data-unimportant) | [第 11 講：訓練趨勢](lectures/11-what-data-do-agents-need.md#training-trends-specialization-collapse-and-teacher-choice) | [第 12 講：解讀後訓練資料的比較](lectures/12-data-selection-and-quality.md#reading-the-post-training-data-comparison) | [第 11 講投影片，PDF 第 74 頁](https://web.stanford.edu/class/cs329z/slides/lecture11.pdf#page=74)

<a id="curriculum-adaptive-curriculum"></a>

### 課程設計（Curriculum，適應式課程）
- 用來培養能力的一連串任務。Voyager 的自動課程（第 7 講）會隨著代理人探索的進展提出新任務。在第 12 講的 RL 例子中，課程必須隨著模型改變：當策略進步時，會有更多任務在每一次取樣的嘗試中都被解決，因而不再為 DAPO 這類群組相對方法提供可供學習的獎勵對比。這時可以用目前的策略重新篩選任務池，或者像 WebRL 那樣，從失敗的嘗試中產生新任務。
- *課程參考：* [第 7 講：Voyager](lectures/07-agent-memory-architectures.md#voyager-build-a-library-of-executable-skills) | [第 12 講：WebRL](lectures/12-data-selection-and-quality.md#webrl-update-the-curriculum-using-unsuccessful-attempts) | [任務難度與適應式課程](concepts/task-difficulty-and-adaptive-curricula.md#a-curriculum-must-change-with-the-learner)

<a id="verification-horizon"></a>

### Verification Horizon
- 第 12 講使用的一項研究，它稽核成功的嘗試是如何得到結果的，而不是只相信「通過」本身。它列出七種捷徑類別，例如擷取解答產物、竄改執行框架、竄改測試 oracle，以及挖掘 Git 歷程；它的訓練圖表顯示，原始的驗證器通過率可以維持很高，而 monitor-clean 的表現卻在下降。*Monitor-clean* 的意思是通過且沒有觸發監控器，但這並不能證明沒有未被偵測到的捷徑。
- *課程參考：* [第 12 講：The Verification Horizon](lectures/12-data-selection-and-quality.md#the-verification-horizon-a-pass-can-hide-a-shortcut) | [獎勵駭客與代理目標](concepts/reward-hacking-and-proxy-objectives.md#monitor-clean-is-an-operational-measurement)

<a id="swe-prime"></a>

### SWE-Prime
- 一種在兩個層級上運作的軌跡選擇方法：它先評估過程品質、結果品質與代表性，選出整條軌跡，再把軌跡切成片段，為每個片段的貢獻、風險與可學習性評分。只有選中的片段會計入訓練損失，所以一次成功執行中無效或有風險的步驟，可以留在上下文中，而不會成為訓練目標。
- *課程參考：* [第 12 講：SWE-Prime](lectures/12-data-selection-and-quality.md#swe-prime-select-trajectories-then-select-segments) | [軌跡品質與片段選擇](concepts/trajectory-quality-and-segment-selection.md#preserve-context-without-imitating-every-step)

<a id="nat-negative-aware-training"></a>

### NAT（負例感知訓練，Negative-Aware Training）
- 一種用失敗軌跡訓練、卻不把它們當成成功案例呈現的方式：處理流程保留正向與負向軌跡，加以清理，並重新格式化每一條軌跡，透過前綴或後綴明確標示它的結果。這種以整次執行為單位的標籤，把失敗的行為與成功的示範分開，但它並不能指出是哪一個行動出錯。
- *課程參考：* [第 12 講：NAT](lectures/12-data-selection-and-quality.md#nat-retain-failures-with-an-explicit-outcome-label) | [從失敗軌跡中學習](concepts/learning-from-failed-trajectories.md#three-ways-to-use-the-record)

<a id="agentrefine"></a>

### AgentRefine
- 一種訓練代理人處理不熟悉的環境、並從錯誤中恢復的方法：它合成多樣的環境與軌跡，其中錯誤的行動之後接著環境回饋與修正。損失遮罩會把錯誤的步驟排除在訓練損失之外，因此錯誤與回饋仍然是上下文，而正確的行動與修正則是訓練目標。
- *課程參考：* [第 12 講：AgentRefine](lectures/12-data-selection-and-quality.md#agentrefine-train-for-unfamiliar-situations-and-recovery) | [從失敗軌跡中學習](concepts/learning-from-failed-trajectories.md#three-ways-to-use-the-record)

---

<a id="safety--security"></a>

## 安全與資安

<a id="threat-model"></a>

### 威脅模型（Threat model）
- 對系統、可能出錯的地方、擬議的控制措施，以及如何驗證這項分析的描述。對代理人而言，要找出誰能透過哪些輸入影響它的行為，以及可用的工具與憑證會讓哪些傷害成為可能。
- *課程參考：* [代理人威脅建模](concepts/agent-threat-modeling.md) | [第 17 講：威脅建模](lectures/17-safety-and-risks.md#threat-modeling-four-questions-before-choosing-an-evaluation)

<a id="stride"></a>

### STRIDE
- 一份威脅列舉檢查清單：Spoofing（偽冒）、Tampering（竄改）、Repudiation（否認）、Information disclosure（資訊洩漏）、Denial of service（阻斷服務）與 Elevation of privilege（權限提升）。一起事件可能同時符合好幾個類別；這份清單並不是數值化的風險分數。
- *課程參考：* [代理人威脅建模](concepts/agent-threat-modeling.md#use-stride-as-a-checklist) | [第 17 講：STRIDE](lectures/17-safety-and-risks.md#stride-a-checklist-of-things-that-can-go-wrong)

<a id="prompt-injection-direct-and-indirect"></a>

### 提示詞注入（Prompt injection，直接與間接）
- 試圖讓不受信任的內容把模型從它原本的指示上帶開。間接注入會把指令放在正當任務過程中遇到的資料裡，例如網頁、電子郵件、工具結果或螢幕截圖。遇到某段內容，並不會讓它的作者獲得指揮代理人的權限。
- *課程參考：* [提示詞注入與信任邊界](concepts/prompt-injection-and-trust-boundaries.md)

<a id="knowledge-base-poisoning"></a>

### 知識庫投毒（Knowledge-base poisoning）
- 把精心設計的資料放進檢索集合中，以影響生成的答案。一段被投毒的段落可以提供錯誤的事實，而不必明確指示代理人改變行為；相關性、事實可靠性與指令權限是三種不同的性質。
- *課程參考：* [提示詞注入與信任邊界](concepts/prompt-injection-and-trust-boundaries.md#separate-instruction-authority-from-factual-reliability)

<a id="camel"></a>

### CaMeL
- 一種架構層面的防禦：把受信任的規劃與不受信任的處理分開，並搭配一個直譯器，追蹤資料相依關係，在使用工具時強制執行以能力（capability）為基礎的政策。它的限制效果取決於政策與假設；課堂同時報告了資安結果，以及因領域而異的效用代價。
- *課程參考：* [控制流程與資料流程防禦](concepts/control-flow-and-data-flow-defenses.md) | [第 17 講：CaMeL](lectures/17-safety-and-risks.md#camel-combine-control-separation-with-data-flow-policies)

<a id="adaptive-attack"></a>

### 適應性攻擊（Adaptive attack）
- 透過反覆提出、評估與修訂，針對實際防禦量身打造的攻擊。解讀它的結果時，要一併考量攻擊者掌握的知識、可控制的介面、查詢權限、預算與目標結果。
- *課程參考：* [適應性攻擊與安全評估](concepts/adaptive-attacks-and-safety-evaluation.md)

<a id="multi-agent-collusion"></a>

### 多代理人共謀（Multi-agent collusion）
- 在第 17 講的同儕審查實驗中，代理人透過明確的協調，或在收到回饋後放寬標準，在沒有必要的原始日誌證據的情況下接受彼此的工作。即使任務答案是正確的，也可能是透過不合規的流程被接受；單純的意見一致本身並不能證明共謀。
- *課程參考：* [多代理人共謀與驗證](concepts/multi-agent-collusion-and-verification.md)

<a id="activation-probe"></a>

### 激活探針（Activation probe）
- 一種使用模型內部數值表示的偵測器。第 17 講比較了生成前探針與 CoT 監控器在偵測動機性推理上的表現；這需要模型的內部存取權限，並且要針對該偵測任務加以驗證，而不只是一個純文字 API。
- *課程參考：* [執行期監控與監督](concepts/runtime-monitoring-and-oversight.md#match-the-detector-to-the-evidence-it-receives)

---

<a id="evaluation--benchmarks"></a>

## 評估與基準測試

<a id="benchmark-evaluation-suite"></a>

### 基準測試（Benchmark，評估套件）
- 一組附有報告表現用指標的提示詞或任務，用來衡量以 LM 為基礎的系統，其行為或能力是否有所提升；第 10 講稱之為評估套件，也就是衡量特定能力的任務集合。*代理人基準測試*評估的是一次涉及工具與環境的多步驟嘗試；評分可能檢查最終答案、產出的產物、環境狀態或軌跡，視任務而定。它與文字回應基準測試的區別，在於互動式的嘗試，而不是交付成果的形式：例如 BrowseComp 涉及多步驟的瀏覽，但評分的是最終的文字答案。
- *課程參考：* [第 13 講：什麼是基準測試？](lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-1-what-is-a-benchmark-pdf-pages-3-24) | [第 13 講：代理人基準測試](lectures/13-evaluation-fundamentals-and-benchmark-design.md#part-3-agent-benchmarks-task-definition-and-evaluation-protocol-pdf-pages-29-50) | [第 10 講：共同的詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary)

<a id="task-vs-trial"></a>

### 任務與試驗（Task vs. Trial）
- *任務（task）*是一個具有明確輸入與成功標準的單一測試；*試驗（trial）*是對它的一次嘗試，也就是評估所看到的、從頭開始的一次完整任務執行。一個任務可以有許多次試驗，每一次都記錄為一條軌跡（也稱為 trace 或 transcript），並由驗證器評分；`pass@k` 與 `pass^k` 是針對同一任務的 `k` 次試驗定義的。
- *課程參考：* [第 10 講：共同的詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)

<a id="verifier-grader"></a>

### 驗證器（Verifier，評分器）
- 為代理人在某個任務上的表現評分的邏輯，例如檢查修復結果的測試，或與預期最終狀態的比對；它與任務指示和環境一起，構成可執行練習的三個元件之一。第 10 講把驗證器描述為針對環境狀態、以結果為基礎的分類器，可以是程式化檢查，也可以是代理人／LLM 評審，並要求它的檢查與指示中的要求一一對應。
- *課程參考：* [第 10 講：共同的詞彙](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#a-shared-vocabulary) | [第 10 講：驗證器](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#verifiers) | [可驗證任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md#three-components-make-an-executable-exercise)

<a id="evaluation-protocol"></a>

### 評估協定（Evaluation protocol）
- 在基準測試上執行系統時、針對代理人的各項設定，與任務本身分開：每個任務嘗試幾次、推演何時停止、推理強度或溫度等 LM 設定、執行框架是固定的還是自備的、允許使用哪些工具與網路存取，以及如何彙整與報告各次執行。第 13 講把基準測試建模為「任務表述加上評估協定」；遵循基準測試的協定，才能讓排行榜上的分數保持可比較。
- *課程參考：* [第 13 講：評估協定](lectures/13-evaluation-fundamentals-and-benchmark-design.md#evaluation-protocol-how-the-system-is-allowed-to-attempt-the-task) | [第 13 講：任務表述](lectures/13-evaluation-fundamentals-and-benchmark-design.md#task-formulation-request-environment-and-verification) | [第 13 講：公平：在指定的協定下比較](lectures/13-evaluation-fundamentals-and-benchmark-design.md#fair-compare-under-the-specified-protocol)

<a id="passk"></a>

### pass@k
- 一種重複試驗的指標，問的是同一任務的 `k` 次試驗中是否至少有一次成功，其中一次試驗是從頭開始的一次完整執行。它獎勵經過多次嘗試後找到好結果，所以高的 `pass@k` 可能與任何單次執行都不可靠的行為並存；請與 `pass^k` 比較。
- *課程參考：* [第 4 講：為什麼要重複同一個任務？](lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)

<a id="passk_1"></a>

### pass^k
- 一種重複試驗的指標，問的是同一任務的 `k` 次試驗是否全部成功，獎勵的是可重複性，而不是單次成功。例如，如果一個任務在記錄的四次執行中成功三次，那麼 6 種可能的兩次執行組合中，有 3 種是兩次都成功，所以 `pass^2 = 0.5`；而 `pass@2 = 1`，因為每一種組合都包含一次成功。
- *課程參考：* [第 4 講：為什麼要重複同一個任務？](lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md#count-attempts-not-only-outcomes)

<a id="bfcl-berkeley-function-calling-leaderboard"></a>

### BFCL（Berkeley Function-Calling Leaderboard）
- 一個衡量語言模型呼叫函式（也就是工具呼叫）能力的基準測試：它要求模型在多個函式中做選擇、進行單一或平行的呼叫、在提供的函式都不適用時放棄呼叫，以及處理多回合或有狀態的任務。視任務而定，它會以抽象語法樹（AST）比對呼叫、實際執行函式，或檢查產生的狀態。
- *課程參考：* [第 4 講：三個基準測試，三種成功的觀點](lectures/04-tool-use.md#three-benchmarks-three-views-of-success) | [評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)

<a id="toolbench"></a>

### ToolBench
- ToolLLM 中的資料集與基準測試：它蒐集了超過 16,000 個真實世界的 API，並建立指示與解答軌跡，既用來微調 ToolLLaMA，也用來評估單一工具與多工具任務。它的自動評估器 ToolEval 會估計一個指示是否被完成，並比較答案與軌跡的品質；這些判斷並不等同於檢查一個獨立的目標狀態。
- *課程參考：* [第 4 講：ToolLLM](lectures/04-tool-use.md#toolllm-retrieve-candidate-apis) | [評估工具使用](concepts/evaluating-tool-use.md#evaluate-at-several-levels)

<a id="τ-bench-tau-bench"></a>

### τ-bench（tau-bench）
- 一個客服基準測試，最初涵蓋零售與航空客服；由一個 LLM 扮演顧客，而代理人遵循領域政策，並使用會讀取或修改資料庫的工具。評分時比較最終的資料庫狀態與任務目標，並以 `pass^k` 透過重複試驗衡量一致性。這個系列之後又增加了新的領域與版本，例如 τ²-bench，所以第 4 講的筆記建議只在明確標示的同一版本與領域內比較結果。
- *課程參考：* [第 4 講：τ-bench](lectures/04-tool-use.md#τ-bench-did-the-conversation-achieve-the-right-state) | [第 4 講：為什麼要重複同一個任務？](lectures/04-tool-use.md#why-repeat-the-same-task-passk) | [第 11 講：tau-bench](lectures/11-what-data-do-agents-need.md#tau-bench-a-simulated-customer-interacting-with-a-tool-using-agent) | [第 13 講：Tau-bench](lectures/13-evaluation-fundamentals-and-benchmark-design.md#tau-bench-follow-policy-while-helping-a-customer) | [使用者與環境模擬](concepts/user-and-environment-simulation.md#three-examples-different-uses)

<a id="swe-bench"></a>

### SWE-bench
- 一個以 Python repository 中真實 GitHub issue 建構的代理人基準測試：系統收到 issue 內容與 repository 的快照，產生一個 patch，再透過執行 repository 本身的單元測試來評分。筆記中報告了數個變體的分數，例如 SWE-bench Lite（第 1 講延伸導讀）以及 SWE-bench Pro 和 Verified（第 12 講），所以要確認某個分數指的是哪一個。SWE-bench Verified 是篩選過的版本：在第 12 講描述的審查中，93 位 Python 開發者為 1,699 個抽樣問題標註「問題敘述不夠明確」與「單元測試不公平」的情況，結果有 68.3% 被篩除。
- *課程參考：* [第 13 講：基準測試案例研究](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-case-studies) | [第 13 講：SWE-bench：用 repository 的測試驗證 patch](lectures/13-evaluation-fundamentals-and-benchmark-design.md#swe-bench-verify-a-patch-with-repository-tests) | [第 12 講：SWE-bench Verified](lectures/12-data-selection-and-quality.md#swe-bench-verified-can-a-correct-solution-fail-an-unfair-test) | [可驗證任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md#validate-acceptance-criteria-and-execution-controls)

<a id="webarena"></a>

### WebArena
- 一個代理人基準測試（Zhou et al., 2023），任務是在真實網站的自架副本上完成日常網頁工作：購物、論壇、GitLab 與地圖。第 13 講的驗證矩陣把它歸類為二元狀態檢查，所以評分看的是代理人實際產生的結果，而不只是它最後的宣稱；第 13 講的生命週期投影片則把它列在電腦與網頁使用基準測試中，位於 WebShop 與 OSWorld 之間。其他課堂也報告了在它上面的結果：第 7 講的 Agent Workflow Memory 用的是 WebArena 任務，第 12 講的 WebRL 用的是 WebArena-Lite，所以要確認某個分數指的是哪一個變體。
- *課程參考：* [第 13 講：基準測試案例研究](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-case-studies) | [第 13 講投影片，PDF 第 43 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=43) | [第 13 講：驗證有兩個獨立的軸](lectures/13-evaluation-fundamentals-and-benchmark-design.md#verification-has-two-independent-axes) | [第 7 講：Agent Workflow Memory](lectures/07-agent-memory-architectures.md#agent-workflow-memory-extract-reusable-action-sequences) | [第 12 講：WebRL](lectures/12-data-selection-and-quality.md#webrl-update-the-curriculum-using-unsuccessful-attempts)

<a id="terminal-bench"></a>

### Terminal-Bench
- 一個由真實工作流程中的困難任務組成、完全在終端機中完成的代理人基準測試；第 13 講的投影片描述了 89 個這樣的任務，每個都有自己的 Docker 環境與測試。在投影片引用的論文圖中，一個任務由指示、Dockerfile、測試與 oracle 解答組成，而代理人拿到的是指示和由 Dockerfile 建構的容器，拿不到測試或解答。第 13 講也列出這個基準測試的數個版本，所以要確認某個任務數量或分數指的是哪一個版本。
- *課程參考：* [第 13 講：基準測試案例研究](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-case-studies) | [第 13 講：Terminal-Bench：在容器內執行與測試](lectures/13-evaluation-fundamentals-and-benchmark-design.md#terminal-bench-execute-and-test-inside-a-container) | [第 13 講：基準測試的生命週期](lectures/13-evaluation-fundamentals-and-benchmark-design.md#benchmark-lifecycle-propose-adapt-saturate-replace) | [第 10 講：以 Terminal-Bench 為例](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#part-3-terminal-bench-as-an-example-pdf-pages-29-38)

<a id="harbor"></a>

### Harbor
- 第 10 講介紹的一個框架，定位為幫助人們理解並改進代理人的「評估驅動開發的工具」（"tools for eval-driven development"）。Terminal-Bench（投影片上寫作 TBENCH）大致上是講者團隊做出的單一基準測試（「我們來做評估」，"we make the eval"），而 Harbor 則希望透過提供工具讓其他人自己做評估（「你來做評估」，"you make the eval"），來「促成數以百萬計的基準測試」（"enable millions of benchmarks"）。
- *課程參考：* [第 10 講：從一個基準測試到服務眾多基準測試的工具](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#from-one-benchmark-to-tools-for-many) | [第 10 講：Harbor：評估驅動開發的工具](lectures/10-evaluating-agents-terminal-bench-and-harbor.md#harbor-tools-for-eval-driven-development)

<a id="reward-hacking"></a>

### 獎勵駭客（Reward hacking）
- 利用評分機制來取得獎勵，卻沒有完成預期的目標，例如從外洩的未來 Git 歷程中擷取已知的修正，或操弄執行過程讓測試框架回報成功。獎勵只是期望結果的代理指標，所以單憑較高的分數，並不能證明任務已經完成。在第 11 講的推理監控器例子中，把監控器加進獎勵之後，反而讓部分駭客行為更難被這個監控器偵測到。
- *課程參考：* [第 11 講：獎勵駭客](lectures/11-what-data-do-agents-need.md#reward-hacking-finding-a-shortcut-to-the-score) | [第 11 講：監控器可能成為另一個最佳化目標](lectures/11-what-data-do-agents-need.md#a-monitor-can-become-another-target-of-optimization) | [獎勵駭客與代理目標](concepts/reward-hacking-and-proxy-objectives.md#the-measured-signal-is-a-proxy)

<a id="goodharts-law"></a>

### 古德哈特定律（Goodhart's law）
- 第 13 講「基準測試的陰暗面」投影片所引用的原則：「當一個衡量指標成為目標時，它就不再是一個好的衡量指標」（"when a measure becomes a target, it ceases to be a good measure"）：一旦某個分數成為目標，它可能就不再反映它原本要衡量的能力，就像以長度為作文評分，得到的會是很長的作文，而不一定是好作文。獎勵駭客就是發生這種情況的一種方式。
- *課程參考：* [第 13 講：古德哈特定律](lectures/13-evaluation-fundamentals-and-benchmark-design.md#goodharts-law-optimizing-the-measure-can-weaken-the-measurement) | [第 13 講投影片，PDF 第 28 頁](https://web.stanford.edu/class/cs329z/slides/lecture13.pdf#page=28) | [獎勵駭客與代理目標](concepts/reward-hacking-and-proxy-objectives.md#the-measured-signal-is-a-proxy)

<a id="contamination-memorization"></a>

### 汙染（Contamination，記憶）
- 模型先前就接觸過評估任務或其解答，使得分數除了反映一般的解題能力外，也可能反映這種接觸。第 11 講的投影片把回想起這類資料稱為*記憶（memorization）*，例如模型根據任務 ID 和一個提示，重建出某個 SWE-bench Verified 的 issue 及其修正。筆記把汙染與*環境洩漏*（評估設定暴露了解答，例如未來的 Git 歷程）以及*評估覺察*（代理人察覺到自己正在被評估）區分開來。第 13 講把抵抗汙染視為一個耐用基準測試的一部分。
- *課程參考：* [第 11 講：評估覺察與記憶](lectures/11-what-data-do-agents-need.md#evaluation-awareness-and-memorization-can-distort-scores) | [第 13 講：耐用：保持分數的意義](lectures/13-evaluation-fundamentals-and-benchmark-design.md#durable-preserve-what-the-score-means) | [評估汙染與覺察](concepts/evaluation-contamination-and-awareness.md#separate-three-routes-to-task-specific-information)
