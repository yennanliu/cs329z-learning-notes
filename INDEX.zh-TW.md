<!-- translated-from: INDEX.md @ f84730b541bf0f7b0398513a438bcefbbd16c911 -->
<a id="notes-index"></a>

# 筆記索引

想跟著課程進度，就從一份課堂導讀開始；想解決特定問題，就瀏覽概念與實務筆記（field notes）。需要時再打開相關頁面，不必一次載入整個合集。[CS 329Z 官方網站](https://cs329z.stanford.edu/)仍是投影片與課程時程更新的來源，而 Stanford Online 的 [CS 329Z 課堂播放清單](https://www.youtube.com/playlist?list=PLPRcF5HR02_U)收錄了課堂錄影。課堂導讀在有錄影時會附上連結。

<a id="lectures"></a>

## 課堂導讀

- [第 1 講：代理式系統導論](lectures/01-introduction-to-agentic-systems.md)（20 分鐘）- 代理人迴圈、ReAct、記憶、工具、複合系統，以及課程挑戰。
- [第 1 講延伸導讀：代理人的歷史](lectures/01a-history-of-agents.md)（5 分鐘）- 早期的代理人定義、任務協商，以及心智社會（Society of Mind）。
- [第 1 講延伸導讀：反思與多代理人協調](lectures/01b-reflection-and-multi-agent-coordination.md)（10 分鐘）- 投影片第 39-43 頁的 Reflexion、多代理人辯論與編排者。
- [第 1 講延伸導讀：工作流程與代理人範例](lectures/01c-workflow-and-agent-examples.md)（10 分鐘）- 投影片第 56 頁的 Agentless、SWE-agent 與 AlphaCode 2：由誰決定步驟，以及每篇論文報告了什麼。
- [第 1 講延伸導讀：對抗式彈出視窗與行動驗證](lectures/01d-adversarial-popups-and-action-validation.md)（10 分鐘）- 投影片第 66 頁背後論文的閱讀指南與評估概念。
- [第 1 講延伸導讀：PrivacyLens](lectures/01e-privacylens.md)（15 分鐘）- 投影片第 67 頁背後的論文：它如何建構隱私測試案例，以及為什麼被問到分享是否恰當時能正確回答的模型，在實際行動時仍會洩漏資訊。
- [第 1 講延伸導讀：The Mom Test、問題框架與 LLM 諂媚](lectures/01f-sycophancy-and-question-framing.md)（5 分鐘）- 提示範例、表達出的諂媚經量測後的減少程度，以及改變原始任務的風險。
- [第 2 講：給建構者的 LLM 入門](lectures/02-llms-for-builders.md)（30 分鐘）- 語言模型基礎、架構、訓練、解碼、推論與代理人。
- [第 2 講延伸導讀：從輸入 token 到下一個 token](lectures/02a-transformer-worked-example.md)（5 分鐘）- 嵌入、注意力、下一個 token 預測與 KV 快取重用的實作範例。
- [第 2 講延伸導讀：LLM 推論與訓練的演練](lectures/02b-inference-and-training-dry-run.md)（15 分鐘）- token 選擇、溫度、因果遮罩，以及兩輪反向傳播與權重更新的實作範例。
- [第 3 講：RAG + 代理人](lectures/03-rag-and-agents.md)（30 分鐘）- RAG 管線、索引、檢索、排序、代理式搜尋與失效模式。
- [第 3 講延伸導讀：對檢索到的段落做邊際化](lectures/03a-rag-marginalization.md)（5 分鐘）- 負邊際對數概似如何在沒有段落標籤的情況下訓練檢索器，以及單一提示詞設計放棄了什麼，見 PDF 第 16-17 頁。
- [第 3 講延伸導讀：索引](lectures/03b-indexing.md)（5 分鐘）- 區塊、情境化檢索、索引結構，以及 PDF 第 24-35 頁。
- [第 4 講：工具使用](lectures/04-tool-use.md)（30 分鐘）- 工具學習、選擇、介面、MCP 與評估。
- [第 4 講延伸導讀：τ²-Bench 與雙重控制](lectures/04a-tau2-bench-dual-control.md)（5 分鐘）- 會使用工具的使用者如何改變評估問題，以及消融實驗如何把推理與協調區分開來。
- [第 5 講：框架與編排](lectures/05-frameworks-and-orchestration.md)（30 分鐘）- DSPy、LangGraph、執行框架、持久執行、遙測與評估。
- [第 6 講：代理人設計模式與鷹架（scaffold）](lectures/06-agent-design-patterns-and-scaffolds.md)（30 分鐘）- 工作流程與代理人、推理與行動、上下文管理，以及 Pi。
- [第 7 講：代理人記憶架構](lectures/07-agent-memory-architectures.md)（65 分鐘）- 記憶的動機、類型、架構、評估，以及在保留、信任、隱私與適當使用上的挑戰。
- [第 8 講：多代理人系統](lectures/08-multi-agent-systems.md)（50 分鐘）- 架構、編排、溝通、A2A、帳本、G-Memory、工作區隔離、協調模式、失效分類，以及建構編譯器的工程群體案例研究。
- [第 9 講：最佳化](lectures/09-optimization.md)（50 分鐘）- 最佳化條件、少樣本與反思式提示詞搜尋、SFT、PPO/GRPO、同策略蒸餾、由代理人驅動的實驗，以及如何選擇或結合策略。
- [第 10 講：用 Terminal-Bench 與 Harbor 評估代理人](lectures/10-evaluating-agents-terminal-bench-and-harbor.md)（45 分鐘）- 演繹式與歸納式開發、以評估作為事實來源、一個 Terminal-Bench 任務範例、代理人評估詞彙、任務資料夾格式、撰寫指示與驗證器、環境設計、獎勵駭客防禦、推演基礎設施、任務品質保證、CI/CD、版本管理，以及每次試驗的收據。
- [第 11 講：代理人需要什麼資料？](lectures/11-what-data-do-agents-need.md)（50 分鐘）- 軌跡、示範、挖掘與合成資料、可驗證任務、使用者/環境模擬、獎勵駭客、記憶化、執行框架過擬合，以及訓練動態。
- [第 12 講：資料挑選與品質](lectures/12-data-selection-and-quality.md)（35 分鐘）- 任務有效性與難度、軌跡選擇、標記過的失敗、策展與規模、復原行為、資料多樣性，以及一份選擇檢查清單。
- [第 13 講：評估基礎與基準測試設計](lectures/13-evaluation-fundamentals-and-benchmark-design.md)（35 分鐘）- 基準測試基礎、任務/環境/驗證器設計、評估協定、案例研究、基準測試的品質與生命週期、可重現性、不確定性、成本，以及誠實的報告。
- [第 15 講：以 LLM 擔任評審與評估基礎設施](lectures/15-llm-as-judge-and-evaluation-infrastructure.md)（55 分鐘）- 驗證與評分器類型、文字/偏好/行動評審、位置與長度偏誤、AutoMetrics、以人為依據的驗證、pass@k 與 pass^k、有限樣本估計，以及以部署為導向的可靠度報告。
- [第 17 講：安全與風險](lectures/17-safety-and-risks.md)（70 分鐘）- 威脅建模、代理人事故、注入與濫用、內部威脅、共謀、適應性攻擊、架構性防禦、CaMeL、模擬、執行期監控、可擴展監督、評估缺口，以及人的能動性。
- [第 18 講：程式開發與軟體代理人](lectures/18-coding-and-software-agents.md)（45 分鐘）- 以終端機為基礎的程式開發代理人、程式合成、HumanEval、InterCode、SWE-bench、SWE-agent 的介面設計，以及針對終端機工作、程式建構與錯誤發現的較新基準測試。
- [第 19 講：主動式代理人](lectures/19-proactive-agents.md)（20 分鐘）- 混合主導的協助、持續觀察、GUM 與 GUMBO、以 NAPsack 與 LongNAP 預測下一個行動、以 ProactiveBench、ProAgentBench 與 Coco 評估介入，以及本機觀察者的隱私邊界。

<a id="concepts"></a>

## 概念

簡短、可重複使用的說明。選一個主題，再瀏覽其中的問題來找到頁面。每個概念只出現在它的主要主題下一次；其他關聯請循著頁面中的課堂與相關連結前往。

[模型基礎與推論](#model-foundations-and-inference) · [上下文與記憶](#context-and-memory) · [檢索與依據](#retrieval-and-grounding) · [工作流程與編排](#workflows-and-orchestration)

[工具與執行邊界](#tools-and-execution-boundaries) · [評估與可靠度](#evaluation-and-reliability) · [學習與最佳化](#learning-and-optimization) · [多代理人協調](#multi-agent-coordination) · [安全與資安](#safety-and-security)

<a id="models-and-context"></a>

<a id="model-foundations-and-inference"></a>

### 模型基礎與推論

- [編碼器-解碼器架構的歷史](concepts/encoder-decoder-architecture-history.md) - 為什麼編碼與解碼會發展成分開的步驟？
- [前向傳遞與反向傳遞](concepts/forward-and-backward-pass.md) - 每次傳遞中發生了什麼？模型產生文字時執行的是哪一種？
- [解碼策略的歷史](concepts/decoding-strategy-history.md) - beam search、top-k 與 top-p 如何把模型的預測轉成生成的文字？
- [預填、解碼與 KV 快取](concepts/prefill-decode-and-kv-cache.md) - 為什麼長提示詞會延遲第一個 token，而長回答之後還要花時間？
- [推論時擴展](concepts/inference-time-scaling.md) - 額外的推理、重複嘗試或驗證，什麼時候能改善答案？

<a id="context-and-memory"></a>

### 上下文與記憶

- [注意力與可用的上下文](concepts/attention-and-usable-context.md) - 為什麼模型會忽略一個放得進上下文視窗的細節？
- [上下文工程](concepts/context-engineering.md) - 下一次模型呼叫應該放進什麼？什麼應該稍後再檢索或加以壓縮？
- [儲存的歷史與模型上下文](concepts/stored-history-and-model-context.md) - 儲存了代理人的歷史，是否代表模型在下一個提示詞中看得到它？
- [代理人記憶的類型與表示方式](concepts/agent-memory-types-and-representations.md) - 代理人可以保留哪些類型的事實、經驗、程序與工作狀態？
- [記憶更新與遺忘](concepts/memory-updates-and-forgetting.md) - 記憶什麼時候應該新增、修訂、刪除或保持不變？
- [觀察與推論出的記憶](concepts/observations-and-inferred-memories.md) - 如何避免一個推論出的教訓變成不受質疑的事實？
- [適當使用個人記憶](concepts/appropriate-use-of-personal-memory.md) - 個人或旁觀者的資訊，什麼時候適合擷取、保留、使用或揭露？
- [下一個行動預測](concepts/next-action-prediction.md) - 標記過的事件與檢索到的歷史，如何幫助模型預測使用者接下來會做什麼？

<a id="retrieval-and-evidence"></a>

<a id="retrieval-and-grounding"></a>

### 檢索與依據

- [檢索單位與索引](concepts/retrieval-units-and-indexing.md) - 搜尋結果應該是檔案、章節還是區塊？又要如何保持它們是最新的？
- [詞彙、稠密與混合檢索](concepts/lexical-dense-and-hybrid-retrieval.md) - BM25、向量搜尋、融合與重新排序如何處理精確的識別碼與換句話說的表達？
- [檢索評估與答案依據](concepts/retrieval-evaluation-and-grounding.md) - 正確的證據有沒有送到模型面前？它是否支持答案？
- [代理式檢索與停止](concepts/agentic-retrieval-and-stopping.md) - 由誰決定搜尋什麼、是否再搜尋一次，以及證據何時足夠？

<a id="tools-control-flow-and-reliability"></a>

<a id="workflows-and-orchestration"></a>

### 工作流程與編排

- [工作流程與代理人](concepts/workflows-vs-agents.md) - 是程式碼還是模型選擇下一步？為什麼這個區別很重要？
- [工作流程組合模式](concepts/workflow-composition-patterns.md) - 當任務有已知結構時，該如何組合模型呼叫？
- [何時決定下一個行動](concepts/when-to-decide-the-next-action.md) - 模型應該在每次觀察後重新規劃，還是在執行前先規劃好幾個行動？
- [代理人執行框架設計](concepts/agent-harness-design.md) - 為什麼使用同一個模型的代理人，會因工具、上下文、權限與停止規則而有不同的行為？
- [持久執行與重試](concepts/durable-execution-and-retries.md) - 工作流程如何在重新啟動與等待之後存續，而不重複已完成的行動？
- [常駐式代理人架構](concepts/always-on-agent-architecture.md) - 觸發器、短時間執行與持久工作階段，如何讓代理人在模型呼叫之間保持可用？
- [混合主導互動與打斷時機](concepts/mixed-initiative-interaction-and-interruption-timing.md) - 主動式代理人什麼時候應該保持安靜、提出問題、提供協助或採取行動？

<a id="tools-and-execution-boundaries"></a>

### 工具與執行邊界

- [學習與選擇工具](concepts/learning-and-selecting-tools.md) - 模型如何學會何時呼叫工具、選擇哪一個，以及提供什麼參數？
- [工具介面與執行邊界](concepts/tool-interfaces-and-execution-boundaries.md) - REST、函式呼叫、MCP 與技能，和執行及授權之間有什麼關係？
- [工具易讀性](concepts/tool-legibility.md) - 什麼能幫助代理人發現、呼叫、解讀、修復與驗證工具呼叫？
- [程式開發用的代理人－電腦介面](concepts/agent-computer-interfaces-for-coding.md) - 終端機指令、搜尋結果、檔案檢視與編輯回饋，如何幫助程式開發代理人復原並取得進展？

<a id="evaluation-and-reliability"></a>

### 評估與可靠度

- [基準測試任務與評估協定](concepts/benchmark-tasks-and-evaluation-protocols.md) - 任務定義、預算、工具、嘗試次數與停止規則，能為一次比較確立什麼？
- [基準測試的品質與生命週期](concepts/benchmark-quality-and-lifecycle.md) - 什麼讓基準測試有用、有鑑別力且耐用？它什麼時候不再能區分系統？
- [評分器設計與證據](concepts/grader-design-and-evidence.md) - 每項需求應該由哪種程式碼、人類或模型評分器來驗證？通過的判定可能漏掉什麼？
- [以執行為基礎的程式碼評估](concepts/execution-based-evaluation-of-code.md) - 行為測試、由失敗到通過（fail-to-pass）的檢查與回歸測試，能為一個生成的函式、修補或程式確立什麼？
- [以模型進行評判](concepts/model-based-judging.md) - 逐點、成對、參考引導與以代理人擔任評審的評估，如何把證據轉成分數或獎勵？
- [評審偏差與驗證](concepts/judge-biases-and-validation.md) - 位置、冗長、自我偏好、人類校準與保留集檢查，如何影響對評估器的信任？
- [重複試驗的成功率與一致性](concepts/repeated-trial-success-and-consistency.md) - pass@k 與 pass^k 估計的是什麼？重試能力與所有嘗試皆一致有何不同？
- [可重現且誠實的評估](concepts/reproducible-and-honest-evaluation.md) - 我們應該固定並揭露什麼？在測試集上調整、挑選有利結果與發行版本不符，如何削弱一個分數？
- [評估的不確定性與成本](concepts/evaluation-uncertainty-and-cost.md) - 考慮重複執行間的變異、信賴區間與資源使用之後，較高的分數是否就代表較好的系統？
- [結構化輸出與驗證](concepts/structured-output-and-validation.md) - 有效的 JSON 是否就代表參數正確、執行安全，或已獲人類核准？
- [評估工具使用](concepts/evaluating-tool-use.md) - 除了一個看似合理的最終答案之外，如何檢查呼叫、執行紀錄、結果與可重複性？
- [評估主動式協助](concepts/evaluating-proactive-assistance.md) - 如何分別量測介入的時機、相關性、邊界與結果？
- [以回饋為依據的修正](concepts/feedback-grounded-revision.md) - 回饋什麼時候足以支持修訂一次嘗試？這個訊號有多可信？
- [評估長時間執行的代理人任務](concepts/evaluating-long-running-agents.md) - 當任務會重試、等待或執行數小時，除了最後一次嘗試是否成功之外，還應該量測什麼？
- [獎勵駭客與代理目標](concepts/reward-hacking-and-proxy-objectives.md) - 獎勵如何在任務沒有變得更正確的情況下提升？對監控器做最佳化是否會掩蓋失敗？
- [評估污染與評估覺察](concepts/evaluation-contamination-and-awareness.md) - 被記住的任務、外洩的修正與對基準測試的辨認，如何改變一個分數所能確立的事？

<a id="learning-and-optimization"></a>

### 學習與最佳化

- [訓練階段](concepts/training-stages.md) - 在預訓練、中期訓練與後訓練（包括 SFT、RL 與蒸餾）之間，有什麼改變？
- [代理人軌跡與損失遮罩](concepts/agent-trajectories-and-loss-masking.md) - 一次推演（rollout）記錄了什麼？哪些代理人、任務或工具的 token 會成為 SFT 的預測目標？
- [軌跡品質與片段選擇](concepts/trajectory-quality-and-segment-selection.md) - 為什麼一次成功的執行可能是糟糕的示範？哪些片段應該成為 SFT 目標？
- [從失敗的軌跡中學習](concepts/learning-from-failed-trajectories.md) - 結果標籤、中間狀態延續與錯誤遮罩，如何從失敗中找回有用的行為？
- [資料策劃、規模與多樣性](concepts/data-curation-scale-and-diversity.md) - 訓練變好，是因為更好的選擇、更多的範例，還是更廣的任務與環境涵蓋？
- [合成示範與資料來源](concepts/synthetic-demonstrations-and-data-provenance.md) - 哪些步驟是記錄下來的、實際執行的、透過逆向動態推論的，或透過反向任務合成產生的？
- [可驗證的任務與環境合成](concepts/verifiable-tasks-and-environment-synthesis.md) - 任務指示、可執行的環境與驗證器，如何為代理人創造練習機會？
- [使用者與環境模擬](concepts/user-and-environment-simulation.md) - 模型模擬使用者，與預測行動後果，有什麼不同？模擬器的錯誤如何影響學習？
- [LM 程式與最佳化](concepts/lm-programs-and-optimization.md) - 任務契約與指標，如何引導我們在上下文最佳化與權重最佳化之間做選擇？
- [少樣本示範與自舉](concepts/few-shot-demonstrations-and-bootstrapping.md) - 如何選擇或產生示範範例？加入範例與訓練有何不同？
- [反思式提示詞最佳化](concepts/reflective-prompt-optimization.md) - TextGrad 與 GEPA 如何利用回饋改進可重複使用的提示詞，而不是單一答案？
- [蒸餾與同策略學習](concepts/distillation-and-on-policy-learning.md) - 模仿教師的解答，與教師對學生自己的嘗試給予指引，有何不同？
- [獎勵與相對優勢](concepts/rewards-and-relative-advantages.md) - PPO 與 GRPO 如何利用基準線或群組比較，把獎勵轉成學習訊號？
- [任務難度與自適應課程](concepts/task-difficulty-and-adaptive-curricula.md) - 哪些任務能給目前的策略有資訊量的獎勵？什麼時候應該用難度篩選或產生新任務來更新練習內容？
- [學習與重複使用程序](concepts/learning-and-reusing-procedures.md) - 一次成功的執行如何變成可重複使用的技能？那項技能何時適用？
- [由代理人驅動的最佳化迴圈](concepts/agent-driven-optimization-loops.md) - 代理人如何提出並測試程式碼修改，同時讓評估權限保持獨立？
- [自我改進的系統](concepts/self-improving-systems.md) - 當一個系統被稱為自我改進或遞迴自我改進（RSI）時，它改變了什麼、什麼保持凍結，又是誰判定了改進？

<a id="multi-agent-systems-and-coordination"></a>

<a id="multi-agent-coordination"></a>

### 多代理人協調

- [多代理人編排](concepts/multi-agent-orchestration.md) - 團隊什麼時候值得它的成本？由誰分配工作？
- [代理人溝通與委派](concepts/agent-communication-and-delegation.md) - 交接、把代理人當工具、共享看板與 A2A，在由誰掌控互動上有何不同？
- [共享狀態與任務所有權](concepts/shared-state-and-task-ownership.md) - 帳本與任務認領如何告訴代理人目前的計畫，以及每項任務由誰負責？
- [工作區隔離與整合](concepts/workspace-isolation-and-integration.md) - 分開的 worktree 或複本能防止哪些衝突？還有什麼需要整合檢查？
- [多代理人協調失敗](concepts/multi-agent-coordination-failures.md) - 為什麼有能力的代理人會因從眾、目標不相容，或經 MAST 分類的失效而一起失敗？

<a id="safety-and-security"></a>

### 安全與資安

- [代理人威脅建模](concepts/agent-threat-modeling.md) - 誰能透過哪些管道影響代理人？它的存取權可能造成什麼傷害？STRIDE 如何幫助列舉風險？
- [提示詞注入與信任邊界](concepts/prompt-injection-and-trust-boundaries.md) - 直接、間接與視覺注入如何取得指示權限？知識庫投毒又如何破壞證據？
- [控制流與資料流防禦](concepts/control-flow-and-data-flow-defenses.md) - 行動選擇器、固定計畫、雙 LLM 與 CaMeL 限制了什麼？還有什麼仍需要授權？
- [多代理人共謀與驗證](concepts/multi-agent-collusion-and-verification.md) - 即使任務答案正確，反覆的合作與誘因如何削弱證據要求？
- [自適應攻擊與安全評估](concepts/adaptive-attacks-and-safety-evaluation.md) - 當攻擊者針對防禦進行最佳化時會有什麼改變？存取權、預算、效用與攻擊成功指標如何影響一項安全主張？
- [執行期監控與監督](concepts/runtime-monitoring-and-oversight.md) - 行動執行紀錄、CoT 監控器與活化探針能偵測什麼？還需要哪些介入與人工審查權限？

<a id="field-notes"></a>

## 實務筆記

真實世界的範例與實作研究。它們與課堂摘要不同。

- [用有邊界的代理人調查警報](field-notes/alert-investigation.md) - 執行手冊、固定的查詢值、人工核准與評估計畫。
- [代理人影片產出物的驗證](field-notes/agent-video-artifact-validation.md) - 逃過計畫驗證的來源時間對應與媒體檢查。
- [當分派逾時，但代理人的工作已經開始](field-notes/ambiguous-agent-dispatch-timeout.md) - 兩個重疊的 CLI 代理人工作階段、跨層的逾時證據，以及從不完整的執行紀錄推論重試的極限。
- [PDF 擷取與驗證](field-notes/pdf-document-extraction.md) - 當 OCR、縮寫、事件或影像不確定時，決定要檢查什麼。
- [RAGFlow 混合檢索](field-notes/ragflow-hybrid-retrieval.md) - 關鍵字/向量搜尋、加權評分與檢索測試。
- [Gemini LangGraph 研究代理人](field-notes/gemini-langgraph-research-agent.md) - 研究迴圈中的證據判斷、路由與停止。
- [稅務 AI：由回饋驅動的改進](field-notes/tax-ai-feedback-driven-improvement.md) - 一個公開案例研究：從業人員的修正、經審查的失效模式、經評估的程式碼修改，以及與 Meta-Harness 式最佳化的關聯。
- [稽核員事件擷取](field-notes/auditor-event-extraction.md) - 在格式不一致的上游事件中找出欄位，並評估結果。
- [OpenWrt 目錄選擇](field-notes/openwrt-directory-selection.md) - 指示程式開發助理在 SDK 中要讀什麼、略過什麼。
- [借助 AI，透過規格文件理解快速成長的程式碼庫](field-notes/code-specs-for-agent-assisted-development.md) - 使用從程式碼推導出的規格來理解架構、重複使用驗證，並把既有介面提供給程式開發代理人。
- [測試與觀察一個非確定性的代理人](field-notes/testing-non-deterministic-agents.md) - 正式環境維運代理人的 CI/CD：評分器、LLM 評審、通過率門檻，以及呼叫/執行紀錄/結果/可重複性四個層次。
- [評審從未評估某個項目，工單卻通過了](field-notes/missing-judge-verdict.md) - 多回合的 QA 關卡如何區分缺少的評審判定，與從前一回合合法沿用的項目？
- [檢查模型評分器給的分數](field-notes/model-grader-verification.md) - 評分器如何給出正確的總分，卻把兩個評分準則項目判錯？
- [讓程式開發代理人不能為自己的工作打分數的關卡](field-notes/agent-pipeline-verification-gates.md) - 在 PM/SA/PG/QA 管線中的寫入白名單、紅燈與變異測試關卡、三態報告，以及會重新驗證的編排者。
- [一個獨立的驗證者代理人拒絕了什麼、又漏掉了什麼](field-notes/verifier-agent-rejections-and-misses.md) - 對一個人的代理人工作所做的 368 次驗證檢查：它的拒絕最後如何收場、一個修正花了多少回合，以及一個已確認卻仍然是錯的教訓。
- [一個獨立的計畫審查者在任何程式碼寫出之前要求我改什麼](field-notes/plan-reviewer-before-implementation.md) - 對一個人的代理人工作所做的 94 次計畫審查：審查者提出的六種阻擋問題，以及一份計畫花了多少回合。
- [審查與修正迴圈何時該停？從回合上限到一次審查加一次已驗證的修正](field-notes/review-fix-loop-stop-condition.md) - 一個人的代理人審查中五個月來的停止規則：一個仍然失敗的六回合迴圈、不斷移動的上限、一條要求阻擋性發現必須減少的規則、一次審查加一次經驗證的修正，以及經驗證的修正仍留下了什麼。
- [技能分層：從一個工作流程檔案到分開的階段與技能](field-notes/skill-layering.md) - 分開工作流程入口、階段文件與可重複使用的技能，以管理成長並減少重複的實作規則。
- [個人代理人作業系統的記憶：設計了什麼，實際讀了什麼](field-notes/personal-agent-os-memory.md) - 一條整合管線、一個錯誤的自動載入假設、區分檔案被提及與被讀取的工作階段紀錄證據，以及實務上使用的各專案交接檔。
- [核准一項記憶更正，並沒有驗證那個主張](field-notes/inferred-attribution-in-durable-memory.md)：當代理人把推論出的行為者從一個組織改成另一個，而作者指出那其實是一個聯合團隊時，發生了什麼事？
- [當評論者失敗時：以失敗即關閉的方式把關記憶寫入](field-notes/fail-closed-memory-critic.md) - 一次失敗的評論者呼叫應該允許什麼，在一個小型 7B 實驗中以失敗即開放與失敗即關閉兩種預設量測。
- [用預先埋入的缺陷測試程式碼審查規則](field-notes/code-review-rules-planted-defects.md) - 一個答案已知的測試夾具，用來檢查新的審查規則是否會轉送既有問題並停止重複的發現，以及在報告中要求一行閱讀範圍，與把同一規則作為工作流程步驟相比如何。
- [一個 app 的 `claude --print` 呼叫繼承了我個人的 Claude Code 設定](field-notes/cli-calls-inherit-user-config.md) - 對互動式 CLI 的子行程呼叫，每次都載入了約 74,000 個 token 的使用者層級設定；它如何浮現、只改一個旗標的修正，以及 A/B 量測了什麼。
- [一次讀完所有東西比較便宜嗎？一個無效的初次比較，以及一個雜訊很大的修正版比較](field-notes/context-read-comparison-validity.md) - 一個被截斷的工具結果讓兩種閱讀策略無法比較，接著修正後的執行中，把讀取分組省下了一次往返，而 token 使用量與報告的成本在所測試的設定之間有所差異。
- [從觀察到規則：一條帶有獨立評估階段的晉升管線](field-notes/observation-to-rule-promotion.md) - 提升門檻、依記憶角色路由、像技能一樣載入的規則、與提升作業輸入隔開的評估階段，以及缺少的淘汰步驟。
- [由多個代理人共享的一份編譯式 wiki](field-notes/shared-compiled-wiki-citation-recheck.md) - 當共享 wiki 的來源改變時會發生什麼：過時的頁面、詞彙式引用檢查、被捨棄的替換內容，以及針對手動編輯頁面的自動更新所用的修訂卡。
- [我修正了一句話，但它在別處的副本還在](field-notes/correction-copies-and-lexical-search.md)：當 AI 已在許多筆記中改寫、翻譯並縮短了一項事實，文字搜尋能找到其中多少副本？
- [評估執行框架中的假綠燈](field-notes/eval-harness-false-greens.md) - 為什麼一個客服代理人的回歸測試套件通過了，上線時卻仍浮現錯誤：執行框架注入的訊號、錯誤的判定來源、過時的 LLM 評審、代理斷言、依在地知識設定的期望值，以及記錄送出內容而非聽到內容的語音逐字稿。
- [正式上線旅遊代理人中的兩階段意圖路由與動態工具閘控](field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md) - 先用正規表示式規則，未命中時再用一個逾時一秒的 31B 分類器，決定旗艦模型每一輪看到哪些工具 schema；延遲與 token 的節省、維護成本，以及為什麼這些量測不是對照的 A/B 試驗。
- [在正式環境的客服系統中，選擇固定工作流程而非先規劃的代理人](field-notes/choosing-fixed-workflow-over-plan-first-agent.md) - 一個正式環境的旅遊客服系統在同一套內部回歸測試上比較了 ReAct 基準線與由程式碼定義的工作流程；為什麼考慮過但沒有建構能感知依賴關係的規劃者、哪些決策仍歸模型掌控，以及為什麼延遲的變化不能單獨歸因於編排。
- [固定工作流程還是模型決策？雙向移動步驟](field-notes/fixed-workflow-or-model-decision.md) - 代理人產品的哪些步驟應該是固定的程式碼、哪些應該由模型決定，附上從固定順序工作流程改為模型加工具迴圈前後的步驟表、來自一個程式開發代理人設定的證據，以及一個無法判斷差異來自較少的檢查、提高的上限還是更大模型的後續實驗。
- [代理人決定怎麼做，程式碼決定接下來發生什麼](field-notes/agent-owns-one-step-parser-pipeline.md) - 哪些決策從代理人移到了程式碼或交給人，以及更換代理人執行框架與模型後，在周邊管線中暴露了什麼。
- [先用便宜模型，檢查失敗時再用較強的模型：以配對的真實 API 執行選擇收據翻譯設計](field-notes/cheap-model-first-escalation.md) - 一個幾乎沒保留任何翻譯的平行設計、一個沒有勝過純文字的數字保護想法，以及在共享時間預算下先用小模型再升級的做法，附上通過率、成本，以及在 8 份辨識文字輸入上 112 次執行的限制。
- [錯誤修復代理人：用外部證據驗證每個階段](field-notes/bug-fixing-agent.md) - 搭配即時部署檢查的分級信心、作為受限指示的技能檔，以及由執行框架層級驗證抓到的三種失效模式。
- [當修錯代理人管線無聲地失敗](field-notes/silent-failures-in-a-bug-fixing-pipeline.md) - 一個程式開發代理人一直收到空的上下文，因為日誌查詢回傳成功卻沒有任何內容；針對該步驟結果的警示如何揭露了它、三個都能解釋空結果的錯誤猜測，以及一條會回報錯誤的查詢路徑。
- [沒有逐欄位信心分數的 OCR：哪些檢查會擋下 ERP 入帳，哪些只留下一行日誌](field-notes/ocr-to-erp-validation-gates.md) - 在沒有逐欄位信心值的情況下從程式碼推導出的一致性檢查、阻擋/替代/記錄的決策，以及 206 筆批次資料列與 19 個日誌檔顯示了什麼。
- [調查一個被雙路徑流水線遮住的必要地址](field-notes/redaction-rules-and-downstream-extraction.md)：在部分改善之後，偵測器輸出與渲染出的遮罩如何幫助區分政策錯誤與遮罩位置錯誤？
- [較近的儲存處勝出：被讀取的是較舊的記憶筆記，而不是剛驗證過的 wiki 頁面](field-notes/nearer-store-wins.md) - 讓代理人指向最新紀錄的七種方式，各 50 次執行：簡報措辭、舊筆記中的指標，以及總是載入的 `MEMORY.md` 中的指標，再加上兩個記憶儲存之間的衝突，以及為什麼已在上下文中的指示仍然輸了。
- [Hook 是防護機制，skill 是建議：決定一條規則該放在哪裡](field-notes/hooks-as-guardrails-skills-as-advice.md) - 在一個給非程式設計師使用的程式開發代理人外掛中，由主機執行的 hook 與由模型選擇的技能：阻擋、詢問與告知的強度、一個無聲地載入失敗的技能，以及一個無法詢問使用者的主機。
- [以我的身分執行的程式開發代理人的最小權限](field-notes/least-privilege-for-a-coding-agent.md) - 當程式開發代理人持有使用者的完整身分時，哪些限制不依賴代理人也能成立？比較三起事件中的指示、執行框架權限檢查與較窄的憑證。
- [把有風險的步驟排入佇列，而不是整個執行](field-notes/queue-the-risky-step-not-the-run.md) - 當沒有人在場核准有風險的步驟時，什麼要等待、什麼繼續執行？一個只把別人看得到的步驟排入佇列的程式開發代理人外掛、來自 13 項任務的 44 筆決策紀錄，以及它自身自主設定中的缺陷。
- [在代理人動手建構之前先對問題達成共識：用第一原理文件對抗偏移](field-notes/first-principles-document-against-drift.md)：一個人如何防止由代理人建構的概念驗證偏移成另一個產品？又由誰決定什麼是 MUST？
- [交付前的人為引導：抓住意圖漂移](field-notes/human-steering-during-agent-execution.md) - 面向使用者的進度訊息如何揭露了實驗性限制正變成產品範圍、使用者介入後有什麼改變，以及如何在不持續監督的情況下評估導引是否及時。
- [兩人團隊：從截圖規格到 UAT 瓶頸](field-notes/visual-contracts-for-a-two-person-agent-build.md) - 一位業務使用者與一位工程師如何用視覺契約與一次性交接快速建構使用者旅程，以及當使用者驗收測試成為瓶頸時有什麼改變。

- [參考答案從哪裡來？](field-notes/extraction-scores-and-changing-ground-truth.md)：被省略的標籤、業務填寫規則與後台資料，如何要求對擷取評估做不同的修復？
- [當使用者故事的邊界與工程變更的邊界不一致時](field-notes/user-story-and-engineering-change-boundaries.md) - 當可見的驗收區域共用同一條規則時，助理應該收到哪些共享的業務規則與實作依賴脈絡，以及哪些工單或 PR 邊界應由人確認。
- [一個代理人寫了 655 道練習題：它自己的測試能確認哪些答案？](field-notes/agent-written-answer-keys.md) - 從程式實際執行計算出的答案，對比測試只檢查格式的儲存答案，並抽查一個由代理人建構的 Python 家教程式。
- [語音代理人的一秒預算：用哪個時鐘計時？LLM 變快之後還剩下什麼？](field-notes/voice-agent-latency-budget.md) - 在一個自架的華語電話代理人上，每輪兩個延遲時鐘（從 VAD 判定起算，以及從來電者最後一個字起算）、讓 LLM 只佔小成本的前綴快取與關閉思考、更快的硬體也動不了的 600 ms 結尾靜音，以及在這些設定下觀察到的通過率，但沒有開啟思考的基準線，無法稱之為成本。

- [Worktree 隔離了程式碼，卻沒有隔離測試資料庫](field-notes/worktree-test-database-isolation.md) - 一次共享資料庫的重建讓另一個程式開發代理人的測試基準線失效；以任務為範圍的資料庫、遷移輸入、清理責任，以及驗證的限制。
- [代理人的記憶該比對什麼？一個求職代理人因為比對職稱，悄悄丟掉了新的職缺](field-notes/job-search-dedup-key.md) - 去重鍵應該儲存什麼、兩個各自維護同一條身分規則一半的代理人如何逐漸分歧並無聲地擋掉不同的職缺，以及一週的檢查：當規則只存在於提示詞中時，模型遵守了哪些。
- [qmd：追蹤一條本機混合搜尋管線，直到交給代理人為止](field-notes/qmd-local-hybrid-search-for-agents.md) - 一個本機 Markdown 搜尋工具負責哪些 RAG 階段、又把什麼留給代理人；有評分的區塊邊界、課堂的 RRF 公式加上清單權重與頂端名次加分、讓重新排序不會擠掉融合後第一名的名次混合，以及 README 與程式碼不一致之處。
- [依模型分派程式開發代理人的工作：估計成本與 token 用量](field-notes/model-routing-token-spend.md) - 一個人在 Codex 上的前後比較：引入路由後每個 token 的估計成本較低，每個工作階段的 token 數沒有明顯減少，而 10 月的總估計成本較高。
- [當 LLM 寫的 SQL 幾乎總是正確時，成本防護機制擋下了什麼](field-notes/sql-cost-guardrail-what-it-blocks.md) - 一個在 BigQuery 上預先登錄的 810 次呼叫實驗：當生成的 SQL 有 98.9% 正確時，執行前的位元組與 `SELECT *` 防護機制擋下了什麼、被擋下的查詢有多常其實是正確的，以及提示詞中的成本說明改變了什麼？
- [解析一次，按章節閱讀：讓課程 PDF 不進入代理人的上下文](field-notes/course-pdfs-parsed-once-for-agents.md) - 哪些 PDF 工作應該離開閱讀代理人的上下文：一次性轉換、透過兩個指令按章節閱讀、頁面渲染的視覺標記、保留在工具說明與錯誤訊息中的指示，以及由代理人規劃、經使用者核准的教科書拆分。
- [當代理人在沒有原始碼的情況下重寫服務時，以黑箱契約測試作為神諭](field-notes/black-box-contract-tests-as-an-oracle.md) - 當一個服務的原始碼 repository 遺失、只剩下編譯好的容器映像時，如何合成一個受控的容器測試環境，並在讓程式開發代理人重寫服務之前，針對舊版二進位檔凍結一個黑箱契約驗證器。
- [跨 repository 累積程式碼審查知識並界定其適用範圍](field-notes/accumulating-and-scoping-code-review-knowledge.md) - 由討論串觸發的 `learn:` 規則擷取並合併到受保護分支、以路徑界定範圍並附有下游說明與誤報清單的技術堆疊模組，以及仍未解決的驗證與偏移缺口。
- [在判定「代理人沒有遵守」之前：這些指示能同時被滿足嗎？](field-notes/instruction-conflict-in-evaluation.md) - 一個提示詞與規則互相矛盾的委派測試，以及在把結果稱為不遵守之前，如何區分指示衝突、規則漏洞與工具失敗。

- [建議有根據，承諾卻沒有](field-notes/assistant-advice-user-commitment.md) - 一個被報告的 GBrain 綜整失敗：有來源支持的助理建議變成了沒有根據的使用者承諾，以及記憶與授權之間的區別。
- [哪些檢查該寫成程式碼，哪些需要模型？一個來自 HTML 投影片的案例](field-notes/html-slide-layout-checks.md) - 一張投影片的驗收需求被拆成程式碼中的版面檢查，與由模型檢視渲染後的投影片：超出邊界作為通過或失敗的規則、重疊作為視覺審查的證據，以及何時版面檢查不值得保留。
- [每一層只以自己的身分簽署：在代理人工作階段的層級結構中，決定誰擁有哪一項核准](field-notes/approval-ownership-in-agent-hierarchies.md) - 當一個負責監督的代理人工作階段往下傳遞「請求者已核准」時，誰可以記錄那項核准、以誰的名義，以及一張列出各層擁有哪些核准的表。
- [代理人寫的程式碼要花多少錢？一個多代理人執行框架的個人案例研究](field-notes/agent-built-code-cost-case-study.md) - 在一個以 Claude Code 外掛形式執行的「建構者加檢查者」工作流程中，來自 332 個已合併變更的成本表：中位數 $22 並有長尾、依複雜度區間的成本、監督工作階段佔最大份額，以及計量器誤報的兩種方式。
- [每個人各自帶著自己的代理人時，什麼會跨越角色邊界？軟體開發生命週期中的產出物與交接紀錄](field-notes/artifact-handoffs-between-human-roles.md) - 當開發團隊中的各個角色是不同的人、各自帶著自己的代理人時，他們之間傳遞的是什麼：對話，還是帶有交接紀錄的型別化文件；工具檢查什麼（文件是否存在及其狀態欄位），又把什麼留給人（內容，以及由誰核准）。
- [寫下的規則，又被打破了：一份五個月的事件帳本能、與不能說明規則在哪裡失效](field-notes/written-rules-broken-again.md) - 170 筆記錄的事件中有 62 筆被標記為先前事件的重複：由兩位獨立讀者所做的粗略原因標註、兩條從文字到守衛再到腳本被追蹤的規則，以及大多以更多規則文字回應事件，如何讓規則集持續增長。
- [當常駐代理人團隊等待核准時：卡住的是編排者還是子代理人，差別很大](field-notes/always-on-team-approval-wait.md) - 一個權限提示（因為指令檢查無法解析某個 shell 指令而跳出）讓編排者停擺了約五個半小時，而子代理人的提示只延誤了它自己的工作流程，因為編排者仍保持回應，且剛好沒有排定的腳本通知；shlex 的根本原因，以及一份供你檢查自己設定的清單。

- [與代理人協作：在設計與驗證之前先定義原則](field-notes/principle-driven-change.md) - 一個決策模組案例：在設計之前核准書面原則、從原則推導驗證目標，並把流程記錄在一個技能中。
- [針對記錄下來的訪客對話輪次調整聊天機器人的檢索](field-notes/retrieval-changes-measured-on-logged-turns.md) - 出於成本考量而縮減 top-K，如何在排序清單沒有重疊時，讓只能由向量搜尋找到的頁面在 RRF 下差一個名次；一個從日誌推導出的代理指標支持了哪些修改、否定了哪些常見想法，以及一個在程式碼審查後縮小的增益。

<a id="study-and-reference"></a>

## 學習與參考資料

- [學習指南](STUDY_GUIDE.md) - 接下來讀什麼。涵蓋代理人基礎、可靠度，以及代理人知道什麼的[閱讀路線](STUDY_GUIDE.md#learn-a-topic-in-order)，還有關於停止、核准、復原、交接給人、控制流程、技能、結果、缺少的證據、上下文選擇與改進的[問題路徑](STUDY_GUIDE.md#answer-a-specific-question)，每條都附有實務筆記案例與練習。
- [和 AI 助理一起學習](LEARN_WITH_AGENT.md) - 學習時段的提示詞與貢獻工作流程。
- [術語表](GLOSSARY.md) - 縮寫與技術術語的快速定義。
- [你的第一個代理人迴圈](examples/first-agent/README.md) - 一個可執行的迴圈，由本機 3B 模型呼叫術語查詢與計算機；只用標準函式庫。
- [腳本化的 ReAct 示範](examples/react-trace/README.md) - 一條依固定規則產生、沒有呼叫語言模型的執行紀錄。
- [失敗即開放與失敗即關閉的評論者](examples/fail-closed-critic/README.md) - 一個小型本機 7B 實驗及其原始結果，作為失敗即關閉那篇實務筆記的佐證。
- [把有風險的步驟排入佇列](examples/queue-risky-step/README.md) - 一條守衛規則的標準函式庫模型：哪個步驟執行、哪個詢問、哪個在佇列中等待，作為「把有風險的步驟排入佇列」那篇實務筆記的佐證。
- [LangGraph 編排筆記本](examples/langgraph-orchestration/README.md) - 一個可執行的 LangGraph 範例，示範第 5 講的狀態、節點、邊與路由，並在模擬的行事曆寫入之前暫停等待人工核准。不需要模型 API 金鑰。
- [代理人指引](AGENTS.md) - 給助理的 repository 指示。

<a id="contributing"></a>

## 貢獻

各資料夾的指南說明了什麼內容屬於[課堂筆記](lectures/README.md)、[概念](concepts/README.md)與[實務筆記](field-notes/README.md)。請把每個新的 Markdown 頁面連結到這份索引。想找可以幫忙的地方，請見列出待修正、待改善與待新增項目的[路線圖](ROADMAP.md)。
