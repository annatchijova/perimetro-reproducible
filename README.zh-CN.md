# 在布宜诺斯艾利斯市地图上绘制并打印指定半径的范围

[Español](README.md) · [打开在线地图](https://perimetro-reproducible.vercel.app/)

输入布宜诺斯艾利斯自治市（CABA）的街道名称、门牌号和半径，即可查看街道底图上的圆形范围，并将地图打印或保存为 A4 PDF。整个过程只需浏览器。

## 使用地址绘图

1. 打开在线地图，在 **Calle o avenida y altura**（街道或大道名称及门牌号）中输入地址，例如 **Av. Corrientes 1234**。省略楼层、房号和城市名称。
2. 点击 **Buscar dirección**（查找地址）。程序会核对街名以及街道两侧登记的门牌号范围，并将圆心放在相应路段的中点。这个位置是估算值，无法据此确认某个门牌或建筑入口的实际位置。
3. 在 **Radio (m)**（半径，单位为米）中输入距离。地图上的十字标记是圆心，圆周表示距圆心指定距离的位置。如果你已有可靠来源提供的 WGS84 坐标，也可以直接填写 **Latitud**（纬度）和 **Longitud**（经度），使用十进制度数。
4. 点击 **Imprimir / guardar PDF**（打印或保存 PDF），在浏览器的打印窗口中选择打印机或 **Guardar como PDF**（保存为 PDF）。纸张选 A4 纵向，关闭浏览器页眉和页脚。

**只能查询街道数据库中实际收录的街道和大道。** 如果输入的街名不存在、门牌号超出登记范围，或者地址对应多个路段，页面会自动打开打印窗口，显示一页带有原始输入、具体原因和西班牙语调侃提示的错误单。取消打印即可修改地址并重新查询。

## 离线使用

在 GitHub 仓库页面选择 **Code → Download ZIP**，完整解压后，用浏览器打开 **index.html**。街道检索、绘图和打印都可离线使用。页面上的可选 YouTube 播放器需要联网。也可以直接查看[以 500 米为半径的 PDF 示例](ejemplo-caba.pdf)。

## 距离的含义

程序用球面模型估算从圆心到目标点的直线距离。步行、驾车或公交线路的实际里程可能不同。地图是辅助图示；司法措施的适用范围以相关机关的正式文件为准。如需复现图形，请保留相同的仓库版本、圆心坐标和半径。不同浏览器生成的 PDF 文件可能有所不同。

## 可选的 Python 工具

仓库还提供一个独立脚本，可根据 JSON 输入生成 PDF 附件和 JSON 报告。在仓库根目录下运行：

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python perimetro.py demo.json --pdf demostracion-sintetica.pdf --json demo-resultado.json
.venv/bin/python -m unittest -v
```

`demo.json` 使用虚构坐标。使用 `pedido.json` 时，由于没有坐标，脚本会列出尚需明确的信息。报告中的 **ABSTAIN** 表示未作判断。请将真实案件的输入文件和结果保存在本地私有目录中。

## 数据和许可

MIT 是一种自由软件许可证。你可以使用、复制、修改和分发代码，包括用于商业目的。代码的副本或实质性部分须保留版权声明和许可声明。软件按原样提供，不附带担保。[MIT 许可证全文](LICENSE)。

如果不喜欢地图的配色，你可以修改自己的副本，也可以请 AI 帮忙。用取色器选好颜色，复制准确的 HEX 色值，再用它替换下面示例中的色值。[HTML 取色器（西班牙语）](https://htmlcolorcodes.com/es/)。

> 请把我的地图副本中圆形边界的颜色改为 `#CC5500`。

街道数据来自布宜诺斯艾利斯自治市政府的 [Buenos Aires Data 街道数据集](https://data.buenosaires.gob.ar/dataset/calles)，采用 [CC BY 2.5 Argentina 许可证](https://creativecommons.org/licenses/by/2.5/ar/)。
