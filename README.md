# 攻略通鑑

把網路上的遊戲攻略（日文、英文、中文）整理成繁體中文 EPUB 的方法和工具。

- **手冊格式**：照場景走。每個場景都有場景卡、標號地圖、標號說明和離開前檢查，不會漏東西。
- **半自動地圖標號**：OCR 讀地圖上的道具標籤，追引線找到位置，再自動編號、翻譯。
- **版次管理**：作者固定「攻略手冊」，版次放在書名、檔名和版本紀錄。

> 本 repo 只放製作方法、規格和工具。EPUB 成品、地圖圖片和攻略網站的原始資料屬於原網站，不放在這裡。

## 內容

| 路徑 | 內容 |
|---|---|
| `docs/手冊格式.md` | 編排規格（版面、標號顏色、版次、樣式） |
| `docs/DQ7_半自動流程.md` | 半自動地圖標號流程的說明 |
| `docs/專案指示.md` | 給 AI 助理的專案指示範本 |
| `skills/gonglue-tongjian/SKILL.md` | 製作流程寫成的 skill |
| `pipeline/dq7/` | DQ7 Reimagined 的完整建置工具（雲端和 Mac 兩邊） |
| `tools/publish_epub.py` | 發行：書名和檔名加版次、作者改成「攻略手冊」、修正壞掉的書名 |
| `tools/repack_books.sh` | 把 Apple Books 資料庫裡展開的 EPUB 資料夾重新打包成 .epub |
| `tools/set_author.py` | 把資料夾裡所有 EPUB 的作者改成固定值 |
| `glossary/` | 日文 → 繁體中文專有名詞對照表 |

## 書目（攻略通鑑）

| 遊戲 | 書 | 版次 |
|---|---|---|
| 勇者鬥惡龍 I HD-2D | 地圖攻略、完整攻略 | v1.0 |
| 勇者鬥惡龍 II HD-2D | 完整攻略 | v1.0 |
| 勇者鬥惡龍 VII Reimagined | 攻略（上集、中集、下集） | v1.0 |
| 核心危機 -最終幻想VII- 重聚 | 攻略 | v1.0 |
| 惡魔城 被奪走的刻印 | 路線攻略 | v1.0 |
| 殺戮尖塔 | 攻略 | v1.0 |
| 薩爾達傳說 時之笛（Switch 2 重製版） | 攻略 | v1.0 |
| 黑暗靈魂 重製版 | 流程攻略（第 16～22 期 完結篇） | v1.0 |
| 戰場女武神4 | S 評價攻略重點（序章～第 5 章） | v1.0 |

## 需要的軟體

- Python 3、pandoc
- 雲端端：OpenCV（`opencv-python-headless`）、Pillow
- Mac 端：Swift（編譯 `ocr.swift`，用 macOS Vision）

## 建置（以 DQ7 為例）

```sh
cd pipeline/dq7
swiftc mac_tools/ocr.swift -o mac_tools/ocr   # Mac
python3 tools/gen.py specs/c16.json           # 產生標號
sh tools/preview.sh c16                       # 預覽
sh build.sh                                   # 組書、轉 EPUB、檢查
python3 ../../tools/publish_epub.py build/DQ7R_攻略_上集_v1.0.epub 攻略通鑑/DQ7R DQ7R_攻略_上集 v1.0
```
