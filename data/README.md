# 三个目录的字段约定

三个 JSON 文件都采用 `{"schema_version": 1, "entries": []}`。以下仅为格式示例，不是已入库内容。

## 部件：components/index.json

```json
{
  "id": "cmp-0001",
  "name": "ム·独体",
  "source": "Source Han Sans Japanese / Regular / ム U+30E0 / 完整轮廓",
  "outline": "components/svg/cmp-0001.svg"
}
```

名称和来源是必填属性。来源应写明地区版、字重、源字符或字体内部字形名，以及完整提取还是局部截取。后续可以增加具体源字体路径、字形名、位置变体、修改记录等字段。

## 字形：glyphs/index.json

```json
{
  "id": "glyph-0001",
  "original": "能",
  "outline": "glyphs/svg/glyph-0001.svg",
  "component_ids": ["cmp-0001"]
}
```

原字为必填属性。`component_ids` 可省略或填空列表；填入时必须引用已有部件。`outline` 指向确认用于展示的字形图，不能指向 AI 文件、手稿照片或源字体。

## 字典：data/dictionary.json

```json
{
  "id": "entry-0001",
  "original": "能",
  "method": "意字",
  "idea": "此处填写经确认的造字思路。",
  "glyph_id": "glyph-0001"
}
```

原字、造字法、造字思路均必填。`glyph_id` 必须关联同一原字的已有字形。可为同一原字保留多条独立方案，不用原字本身作为唯一编号。

## 定稿与坐标

正式字形还包含以下信息，字段示例只展示了基础关联。

- `approved_source` 指向 `glyphs/versions/` 下的确认稿。`outline` 指向 `glyphs/svg/` 下与其内容一致的预览副本。
- 字典和字形记录的 `revision`、`status`、`approved_svg_sha256` 应一致。确认状态为「用户确认」，校验值取自完整 SVG 文件。
- 全部路径相对项目根目录。可复用部件在 `components/svg/`，历史编辑工程在 `design/editing/`。
- 使用 1000 单位字身与 `viewBox="0 0 1000 1000"`，字形组变换为 `translate(0 880) scale(1 -1)`。组内采用闭合填充路径，路径本身不另加变换。

用户确认后同步保存定稿、部件、展示轮廓及各索引，按[构建说明](../font_tools/README.md)检查并刷新字典。
