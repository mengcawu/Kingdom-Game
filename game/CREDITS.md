# 第三方素材與授權

遊戲上架時，標示「需署名」的項目必須列在遊戲內的製作名單。

| 素材 | 作者 | 授權 | 來源 | 修改 |
|---|---|---|---|---|
| Slates v.2 [32x32px orthogonal tileset]（`assets/tiles/slates/`） | Ivan Voirol | CC-BY 4.0（**需署名**） | https://opengameart.org/content/slates-32x32px-orthogonal-tileset-by-ivan-voirol | `slates_v2_toned.png` 為調色版：降低草、水、木的飽和度，草偏橄欖色 |
| Backgrounds（`assets/battle_bg/source/`，battleback1～10） | Nidhoggn | CC0 | https://opengameart.org/content/backgrounds-3 | 遊戲中會裁切、降色、像素化 |
| GNU Unifont 15.1（`assets/fonts/unifont.otf`） | Roman Czyborra、Paul Hardy、Qianqian Fang 等 | GPL v2+（附字型嵌入例外）／SIL OFL 1.1 雙授權 | https://unifoundry.com/unifont/ | 未修改 |
| 俐方體 11 號 Cubic 11（`assets/fonts/`） | ACh-K | SIL OFL 1.1 | https://github.com/ACh-K/Cubic-11 | 未修改 |
| 標題字（`assets/ui/logo.png` 等） | Noto Serif CJK TC Black，Google／Adobe | SIL OFL 1.1 | https://github.com/notofonts/noto-cjk | 轉成點陣圖後上色 |
| 回合文字（`assets/ui/ph_*.png`） | Cinzel Black，Natanael Gama | SIL OFL 1.1 | https://github.com/NDISCOVER/Cinzel | 轉成點陣圖後上色 |
| 指令圖示的徽記（`assets/icons/m_*.png`） | Lorc、Delapouite、DarkZaitzev（game-icons.net） | CC-BY 3.0（**需署名**） | https://game-icons.net | 剪影做成浮雕金、加方形金框 |
| 裝備道具圖示（`assets/icons/ic_*.png`） | Ravenmore，ravenmore.itch.io | CC-BY 3.0（**需署名並附連結**） | https://opengameart.org/content/fantasy-icon-pack-by-ravenmore-0 | 改比例、換色、加菱形框 |
| Godot Engine 4.4.1 | Juan Linietsky、Ariel Manzur 與貢獻者 | MIT（遊戲內須附授權文字） | https://godotengine.org/license | — |

注意：CC-BY 3.0／4.0 不允許用技術手段（DRM）限制他人使用該素材。上 Steam 時不要對含此素材的檔案加 DRM 外殼；若要加，先取得作者另外同意。

- 雜兵小人物（bandit、archer、bowman、guard、knight、merc、heavy、mage、monk、friar）：以本專案自有角色為底，用 PixelLab 產生後再加工。
- 音效與配樂（assets/audio）：本專案程式合成，無外部素材。

## 片頭

- 片頭與選單影片（`assets/video/`）：作者以自己的角色三視圖用 Google FLOW 生成，剪輯與符紋發光由 `tools/intro_edit.py` 製作。
- 片頭音樂：作者以 SUNO 生成。上架前確認生成當時是付費方案（免費方案沒有商用權）。
