# 设计依据

[造字法](methods.json)包括**意字、简字、拼字、俗字、借字**，供字典筛选和入库校验使用。各条解释是工作释义，具体造字思路以字典记录为准。

- [sketches/](sketches/) 收录手写参考图。本目录下的单字说明记录早期结构、取形和调整经过。
- [inventories/](inventories/) 保存选字表、排除清单与部件研究记录。候选字可能未被采用。
- [editing/](editing/) 按字形编号存放首批十字的 AI、SFD 和配方，另保留当时的工具环境记录。早期工程可能落后于后续修订，当前定稿由[字形索引](../glyphs/index.json)中的 `approved_source` 指定。

新字沿用思源黑体的笔画和排版风格。以简中 Regular 为底板，从简中或日文 Regular 提取部件，按手稿调整笔画、比例和间距。新草稿放在 [glyphs/ai/drafts/](../glyphs/ai/drafts/)。
