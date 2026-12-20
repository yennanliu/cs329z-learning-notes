<!-- translated-from: lectures/01a-history-of-agents.md @ 45ca952a616c48fa48d3eb1b84f010982bbaee2a -->
<a id="history-of-agents-negotiation-minds-and-definitions"></a>

# 代理人的歷史：協商、心智與定義

**課程連結：** [第 1 講，投影片第 20–21 頁][lecture-slides]，「History of Agents」；[第 1 講：從代理人到 LLM 代理人](01-introduction-to-agentic-systems.md#from-agents-to-llm-agents)。

以下的投影片引用都使用 PDF 頁碼。

**閱讀時間：** 約 5 分鐘。

<a id="in-brief"></a>

## 概要

這幾頁歷史投影片把 LLM 代理人（agent）放進一條更長的脈絡裡。1980 年代的研究問的是代理人如何分工（Contract Net Protocol），以及心智是由什麼構成的（Society of Mind）。1990 年代的研究則定義並設計代理人：Maes 談如何建構自主代理人，Wooldridge 與 Jennings 談什麼才算是智慧，Russell 與 Norvig 則把代理人當成整個 AI 的組織概念。

投影片對每個項目大約只給一行。下面的延伸內容是課程以外的資料，並依照[課堂筆記指南](README.md)標示為**實務延伸**。

<a id="before-1990-splitting-tasks-societies-of-mind"></a>

## 1990 年以前：分派任務與心智社會

[投影片第 20 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=20)在 1990 年以前的時間軸上加入兩個項目。（前一頁[投影片第 19 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=19)把「agent」追溯到拉丁文 *agens*，意思是「行動的人」，並把 AI 領域中第一筆被索引的用法，定在 Hewitt、Bishop 與 Steiger 的 Actor 形式體系，IJCAI 1973。）

- **Contract Net Protocol（1980）。** 投影片上的那一行是「代理人協商任務」（"agents negotiating tasks."）。
- **Marvin Minsky，the Society of Mind（1986）。**

<a id="practical-extension-what-each-contributed"></a>

### 實務延伸：各自的貢獻

| 項目 | 貢獻 | 為什麼至今仍重要 |
| --- | --- | --- |
| Smith，〈The Contract Net Protocol〉（1980） | 一個去中心化任務分配的協定：管理者公告一項任務，候選的承包者對它投標，管理者決定把合約給誰，得標者執行並回報。 | 是多代理人（multi-agent）系統中拍賣式分配與「委派給子代理人」模式的前身：由誰來做事是協商出來的，而不是事先固定的。 |
| Minsky，*The Society of Mind*（1986） | 一套關於智慧的理論：心智是由許多簡單、沒有心智的「代理人」組成的社會，每個代理人做一件小事，記憶、學習與思考都從它們的互動中浮現，而不是來自單一個中央推理者。 | 是模組化、複合式代理人觀點的前身：能力來自各部分如何互動，而不是來自單一個龐大的元件。 |

<a id="the-1990s-defining-and-designing-agents"></a>

## 1990 年代：定義與設計代理人

[投影片第 21 頁](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=21)列出三個里程碑，讓「代理人」從一個研究構想變成教科書內容。

- **Pattie Maes，*Designing Autonomous Agents*（1994）。**
- **Wooldridge 與 Jennings（1995）：** 以*自主性、社交能力、反應性與主動性*來定義代理人。
- **Russell 與 Norvig 的教科書（1995）：** 把代理人定義為*任何透過感測器感知、透過致動器行動的東西*。

<a id="practical-extension-what-each-contributed_1"></a>

### 實務延伸：各自的貢獻

| 項目 | 貢獻 |
| --- | --- |
| Maes（編），*Designing Autonomous Agents*（1991；投影片寫 1994） | 一本副標題為「from Biology to Engineering and back」的編著。它的主題是由下而上地建構代理人：受生物啟發、處於環境之中、具身且以行為為基礎的代理人，其複雜行為來自簡單模組之間的互動，而不是由上而下的符號規劃。年份說明：MIT Press 的目錄把這本書列為 1991 年，而投影片第 21 頁寫的是 1994 年；在描述投影片的地方保留投影片上的年份。 |
| Wooldridge 與 Jennings，〈Intelligent agents: theory and practice〉（1995） | 一篇把這個領域形式化的綜述。自主性指在沒有直接干預的情況下運作；社交能力指與其他代理人溝通與協商；反應性指感知環境並及時回應；主動性指朝目標採取主動，而不只是被動反應。這篇論文把領域分為代理人理論、架構（審慎式、反應式、混合式、BDI）與語言。 |
| Russell 與 Norvig，*Artificial Intelligence: A Modern Approach*（1995） | 讓代理人成為整個 AI 的組織概念。這個定義刻意很寬，恆溫器、人類、機器人與軟體代理人都符合；焦點轉移到把感知序列對應到行動的代理人函數，並以理性為目標。書中提出了簡單反射型、基於模型、基於目標、基於效用與學習型代理人的分類。 |

<a id="practical-extension-how-to-read-these-today"></a>

## 實務延伸：今天該怎麼讀這些

每個項目都對應到第 1 講的一個設計問題：

- **Contract Net → 委派。** 當任務被分給多個代理人時，哪些部分在程式碼中固定，哪些在執行時協商？請比較[由誰選擇步驟](../concepts/workflows-vs-agents.md)。
- **Society of Mind → 複合系統。** 第 1 講把代理人描述為模型加上記憶、工具與控制（[複合系統](01-introduction-to-agentic-systems.md#compound-systems-and-control)）。Minsky 的觀點預示了這個框架：智慧存在於各部分的互動之中。
- **Wooldridge 與 Jennings → 自主性是一種設計選擇。** 他們的四種特性是可以分開調整的旋鈕，而不是單一個標籤；這也正是課堂上關於「模型要負責決定下一步做什麼的程度」所提出的觀點。
- **Russell 與 Norvig → 代理人迴圈。** 他們「感知並行動」的定義，就是這門課所依據的迴圈：[觀察 → 決定 → 行動 → 再觀察](01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)。

<a id="sources"></a>

## 來源

- [第 1 講投影片][lecture-slides]，PDF 第 19–21 頁。
- Smith, R. G., "The Contract Net Protocol: High-Level Communication and Control in a Distributed Problem Solver," *IEEE Transactions on Computers*, 1980.
- Minsky, M., *The Society of Mind*, Simon and Schuster, 1986.
- Maes, P. (ed.), *Designing Autonomous Agents: Theory and Practice from Biology to Engineering and Back*, MIT Press, 1991.
- Wooldridge, M., and Jennings, N. R., "Intelligent agents: theory and practice," *The Knowledge Engineering Review*, 1995.
- Russell, S., and Norvig, P., *Artificial Intelligence: A Modern Approach*, Prentice Hall, 1995.

[lecture-slides]: https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=20
