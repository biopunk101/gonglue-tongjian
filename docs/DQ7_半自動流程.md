# DQ7 Reimagined：半自動地圖標號流程

以《勇者鬥惡龍 VII Reimagined》為例，說明 `pipeline/dq7/` 的工具怎麼用。其他 Game8 有標註地圖的遊戲，可以照同樣的流程做。

## 概念

Game8 的地圖底圖上有日文道具標籤，標籤有引線指到實際位置。流程是：

1. **OCR**：用 macOS Vision 讀出地圖上的日文標籤和位置。
2. **追引線**：從標籤沿著同顏色的引線找到終點，就是道具的位置。
3. **分組、編號**：距離很近的終點合成一個標號，從最下面開始依最近距離排順序。
4. **翻譯**：用對照表把日文道具名換成繁體中文。
5. **人工確認**：看預覽圖，刪掉舊版（3DS）地圖和雜訊，補上漏掉的標號。
6. **寫原稿、組書**：每章一個 Markdown，組成上／中／下集。

標籤顏色代表鑰匙（Game8 的圖例）：橘色＝一般、紅／粉紅＝盜賊的鑰匙、藍＝魔法的鑰匙、綠＝最後的鑰匙。

## 檔案

| 路徑 | 用途 |
|---|---|
| `mac_tools/g8.py` | 抓 Game8 頁面（fetch｜links｜parse） |
| `mac_tools/batch_maps.py`、`collect_maps.py`、`get_imgs.py` | 抓各章的地圖圖片（只留高度 ≥ 700 的） |
| `mac_tools/ocr.swift` | macOS Vision OCR，輸出 `file x y w h text` |
| `tools/automark.py` | 追引線，找道具位置 |
| `tools/group.py` | 分組、依標籤顏色判斷鑰匙 |
| `tools/addmark.sh` | 對還沒處理的圖片跑 automark＋group |
| `tools/gen.py` | 讀 `specs/cNN.json`，產生標號 CSV 和原稿草稿 |
| `tools/preview.sh` | 畫出標號，做 2 欄預覽圖 |
| `tools/digest.py`、`shops.py` | 章節攻略摘要、商店商品表 |
| `src/assemble.py` | 原稿 → 各集的 book.md（回訪表、跨集連結） |
| `src/tools/mark_map.py`、`build_maps.sh` | 在地圖上畫編號圓圈 |
| `build.sh` | 全部建置＋檢查（日文殘留、斷掉的連結、缺圖、TODO） |

## 每章的做法

1. 讀章節摘要（`digest.py`）。
2. 寫 `specs/cNN.json`：
   ```json
   {"ch": 16, "owned": ["thief", "magic"],
    "scenes": [["c16-valley", "158a7715", "16-1　聖風之谷（過去）", "past"]],
    "extra": {"c16-valley": [[922, 565, "item", "やみのころも"]]},
    "drop": {"c16-valley": [2]}}
   ```
   - `owned`：這時已經有的鑰匙，道具說明會加「（盜賊的鑰匙）」等。
   - `extra`：自動沒抓到的標號，座標以 1100 寬原圖為準。
   - `drop`：要刪掉的雜訊標號（自動編號）。
3. `python3 tools/gen.py specs/cNN.json` → `sh tools/preview.sh cNN` → 看預覽圖。
4. 對照表缺的詞加進 `glossary.tsv`。
5. 寫 `src/cNN.md`（流程表、頭目表、場景四段）。標號寫 `@@ N 名稱`，回訪道具寫 `- ↩ 最後的鑰匙：道具`。
6. `sh build.sh`，檢查結果全部是 0 才算完成。

## 注意

- 雲端環境連不到 Game8 時，下載和 OCR 都在 Mac 做，再把結果搬過去。
- 正文不放日文（包含「・」，改用「‧」或「、」）。
- 本 repo 不放地圖圖片、Game8 原始資料和 EPUB 成品。
