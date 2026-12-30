# WolfDiff

AI 改完网页，怎么告诉它「标题用新版，目录还是原来的好」？

[试试山野手记的两版设计](https://wolfly.online/projects/wolfdiff/) · [作品页](https://wolfly.online/projects/#wolfdiff) · [Skill 说明](site-ab-review/SKILL.md)

![WolfDiff 选择标题、阅读入口和目录，逐项保留不同版本](demo.gif)

打开「改了哪里」，点一处变化。桌面端两个页面一起定位，手机端切换 A 和 B 看同一处。遇到折叠内容会自动展开。按「记下取舍」分别选择原版、新版或待定，最后复制反馈给开发者或 AI。

## 给编程助手用

把整个 [site-ab-review](site-ab-review) 文件夹放入助手的技能目录，例如 Codex 的 `~/.codex/skills/`。也可以让能读写本地文件的助手先阅读其中的 SKILL.md。

> 用 $site-ab-review 对照 before 和 after 两份静态导出。按实际差异整理改动，标题和目录分开列。不要覆盖原件，给我一个可离线打开的入口，验证每个定位点。

## 直接运行

在仓库根目录使用 Python 3.10+ 生成示例。构建只依赖标准库。

```sh
python site-ab-review/scripts/build.py site-ab-review/example/review.json review
```

打开 `review/index.html`。输出目录必须是新目录。换成自己的页面时，复制 [review.json](site-ab-review/example/review.json)，把 roots 改成两份干净的静态导出目录。页面路径从各自站点根目录算。相同位置填 target，不同位置用 targets.A 和 targets.B。只在一版存在的页面可省略另一侧路径。保留稳定的项目和改动 ID，浏览器可继续读取本地取舍。

### 可选的浏览器验收

在装有 Node.js 的开发环境中执行以下命令。已有 Playwright 和 Chromium 时直接运行最后一行。若使用已安装的 Chrome，设置环境变量 `CHROME_CHANNEL=chrome`。

```sh
npm install --no-save playwright
npx playwright install chromium
node site-ab-review/scripts/check.mjs review
```

脚本在桌面和手机宽度检查改动定位、取舍、刷新保存及页面宽度。路由同步和项目自身的交互仍需走查。

## 适用范围

- 只处理可信页面。生成器完整复制两份输入目录并在登记的 HTML 副本中插入通信脚本。先移除私有文件与真实提交逻辑，使用相对资源路径和带有结束 body 标签的 UTF-8 页面。
- 改动描述和选择器由人或助手核对填写。工具按配置定位，输出取舍清单，不自动改动源代码。
- 动态路由需要按应用接入。跨域、禁止嵌入的页面可改用独立链接。取舍只存于当前浏览器，离线存储受浏览器策略影响，重要反馈请复制保存。

The included example is fictional. WolfDiff compares two trusted static site exports locally. It does not route production traffic or measure conversion rates.
