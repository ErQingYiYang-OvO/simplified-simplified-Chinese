# 再简字字典

以现行简体字为基础进一步简化字形，采用思源黑体的笔画与排版风格。简中版是字体底板。简中版与日文版共同提供部件。第一阶段只开展 Regular 字重设计。

## 当前版本

再简黑体 Regular 1.001，字典收录 9,492 个条目，部件目录收录 23 个部件。[下载再简黑体 Regular](releases/ZaiJianSans-Regular.otf)。

本次新增简字「信」，左亻右讠。调整 3,422 个已有字形，其中窄「其」79 字、窄「且」104 字去掉中竖。独体和宽框保留中竖。[网页阅读扩展](browser-extension/README.md)已同步更新。

字体菜单中显示为 **ZaiJian Sans**。可直接打开[本轮改字对照](proofs/1.001/review.html)，或查看[历次样张](proofs/README.md)和[更新记录](CHANGELOG.md)。

## 打开字典

双击 `start_dictionary.cmd`，浏览器会打开本机字典。需要 Python 3.10 或更新版本，无需安装其他库。关闭启动窗口即可停止服务。

字典只提供查询、造字法筛选、轮廓展示和刷新目录，没有新增、修改、删除功能。

- **字典**　展示原字、造字法、造字思路，以及关联的新字形轮廓。
- **部件**　按名称、来源查询并展示部件轮廓。
- **字形**　按原字查询并展示字形轮廓。

界面只在本机 `127.0.0.1` 提供服务，不需要网络连接。预览直接显示 SVG，不依赖系统安装新字体。

## 目录导航

| 要做的事 | 入口 |
| --- | --- |
| 查字、查造字思路 | `start_dictionary.cmd` 启动本地字典。查询逻辑在 `library.py`，界面在 `gui.py` 和 `viewer/`。 |
| 查看当前矢量稿 | [字形目录](glyphs/svg/)中的文件按字形编号命名。原字与编号的对应见 [字形索引](glyphs/index.json)。 |
| 核对定稿和历史版本 | [版本目录](glyphs/versions/)按字形编号及修订版存放，当前版由索引中的 `approved_source` 指定。 |
| 维护字典和部件 | [字典](data/dictionary.json)、[部件索引](components/index.json)、[字段说明](data/README.md) |
| 设计与校对 | [手稿、选字记录与早期编辑工程](design/README.md)、[待确认草稿](glyphs/ai/README.md)、[审阅页与样张](proofs/README.md) |
| 构建与发行 | [原字体及许可证](sources/)、[构建与验证](font_tools/README.md)、[发行字体](releases/README.md)、[浏览器扩展](browser-extension/README.md) |
| 整理本机文件 | [临时输出、安装包与本机归档](build/README.md) |

## 从草稿到发行

1. 先将 Illustrator 导出的 SVG 放入 `glyphs/ai/drafts/`。审阅期间的脚本和试排图放在 `build/`。
2. 用户确认后，将定稿保存到新的版本目录，同步展示用 SVG、部件索引、字形索引和字典。历史定稿原样保留。
3. 运行 `python -B -m font_tools.verify` 检查目录和轮廓。按[构建说明](font_tools/README.md)重建字体和扩展，在字典里刷新目录。
4. 运行 `python -B -m font_tools.verify --rebuild` 复核发行文件。确认归档齐全后再清理对应草稿。

## 命令行查询

在项目目录中执行。脚本从任意工作目录启动也能找到本项目。

```text
python -B components/query.py
python -B components/query.py ム
python -B glyphs/query.py 能
python -B data/query.py 能
python -B data/query.py --method 意字
python -B library.py
python -B gui.py --open
python -B -m unittest discover -s tests -v
```

`library.py` 检查编号是否重复、SVG 是否存在、字形是否引用有效部件，以及字典的原字与字形是否一致。查询不修改项目文件。
