<!-- translated-from: concepts/task-difficulty-and-adaptive-curricula.md @ c5f5144839c0fff0aa8447fcd9a858e2f689529b -->
<a id="task-difficulty-and-adaptive-curricula"></a>

# 任務難度與自適應課程

**課程來源：** [第 12 講：哪些任務值得拿來訓練？](../lectures/12-data-selection-and-quality.md#part-2-which-tasks-are-worth-training-on-pdf-pages-13-34) | [PDF 第 25–34 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)

<a id="the-question"></a>

## 問題

哪些任務能為目前的模型提供有用的學習訊號？又該在什麼時候更新它的練習內容？

<a id="validity-and-difficulty-are-separate-checks"></a>

## 有效性與難度是兩項不同的檢查

一個有效的任務具備連貫的指示、可執行的環境，以及值得信賴的成功檢查。即便如此，在特定的訓練方法下，它仍可能太簡單或太難，而無法提供有用的回饋。在解讀任務的解題率之前，先驗證任務本身；壞掉的檢查器可能讓任務因為錯誤的原因而顯得困難。請見[可驗證的任務與環境合成](verifiable-tasks-and-environment-synthesis.md)。

難度是相對於目前的**策略（policy）** 而言，也就是模型選擇行動的行為方式，同時也相對於可用的工具與環境。四次嘗試中零次成功只是一項篩選時的觀察，並不能證明任務不可能完成。

<a id="why-mixed-outcomes-matter-in-group-relative-rl"></a>

## 為什麼混合結果在群組相對 RL 中很重要

DAPO 的例子會針對同一個提示詞取樣多次嘗試，並從它們的獎勵推導出優勢值（advantage）（[PDF 第 25–27 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=25)）。當所有獎勵都相同時，群組內就沒有獎勵上的對比。全部成功與全部失敗的群組都有這個問題。獎勵變異數為零時，正規化優勢值公式也需要做數值上的處理；請見[獎勵與相對優勢](rewards-and-relative-advantages.md)。

DAPO 會持續取樣，直到湊滿一個批次所需的混合獎勵群組。更多的取樣可能減少所需的訓練更新次數，但更新次數變少本身並不能證明總運算成本更低。這個理由適用於圖中所示的群組相對目標函數，而不是每一種學習方法。

LEGO-RL 採用了相關的篩選方式：保留四次嘗試中解出一到三次的任務（[PDF 第 28–30 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=28)）。這是在有效性檢查之後，挑選出具資訊量的練習。觀察到的通過區間是特定方法的標準，而不是通用的目標難度。

<a id="a-curriculum-must-change-with-the-learner"></a>

## 課程必須隨學習者改變

**課程（curriculum）** 是指在訓練過程中對練習內容的挑選或安排。隨著模型進步，任務可能變成每次都成功，使原本具資訊量的任務池失去有用的對比（[PDF 第 31 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=31)）。

有兩種回應方式，作用在不同層次：

- **重新篩選現有任務池：** 用目前的策略重新計算結果，並改變哪些任務進入訓練。
- **產生新的練習：** WebRL 利用失敗的嘗試產生新任務，作為自我演化課程的一部分（[PDF 第 32–34 頁](https://web.stanford.edu/class/cs329z/slides/lecture12.pdf#page=32)）。它的獎勵模型與經驗重播（experience replay）是額外的元件，因此它的整體提升並不能單獨作為課程生成效果的證據。

這裡討論的是挑選練習的場合。[軌跡品質與片段選擇](trajectory-quality-and-segment-selection.md)討論的則是事後哪些記錄下來的行為會成為示範。

<a id="check-your-understanding"></a>

## 檢查你的理解

一個有效的任務在經過幾輪訓練後，每次取樣的嘗試都能解出。為什麼它可能不再為群組相對 RL 提供有用的對比？什麼樣的證據足以支持更新課程？為什麼新任務仍然需要經過有效性檢查？
