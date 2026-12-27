# 字体构建与验证

在项目根目录运行命令。字典查询和目录检查只用 Python 标准库。构建需要 fontTools，扩展打包还需要 Pillow。已验证的环境为 Python 3.13、fontTools 4.61.0 和 Pillow 12.0.0。

## 日常检查

```text
python -B -m unittest discover -s tests
python -B -m font_tools.verify
python -B -m font_tools.verify --rebuild
```

第二条检查字典、部件、字形、修订号、确认状态、SVG 内容与校验值，并核对编辑工程路径。第三条在 `build/` 的临时目录中重建 OTF 和 WOFF，与现有发行文件按字节比对，同时比对审计数据。检查结束会清理本次临时目录，不覆盖发行文件。

## 已获确认的版本如何发布

只有用户确认且定稿已经入库，才执行下面两条会写入发行目录的命令。

```text
python -B -m font_tools.build_approved
python -B -m font_tools.build_web_extension
```

1. [桌面字体](build_approved.py)从原版思源黑体简中 Regular 载入全部已确认轮廓，检查码位、字宽、排版表和改动范围。通过后写入 `releases/ZaiJianSans-Regular.otf` 和 `releases/approved-font-audit.json`。
2. [扩展](build_web_extension.py)核对 OTF 的审计值，按字典码位生成 `browser-extension/zaijian.woff`、图标、许可证副本，并将 ZIP 放入 `build/packages/`。

桌面字体版本由构建脚本中的 `revision` 指定，扩展版本取自 `browser-extension/manifest.json`。发布前核对版本号，发布后执行上面的重建比对。不要将单字试验脚本用于发行。
