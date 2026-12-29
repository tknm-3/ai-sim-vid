# AI発明実験室（仮）

人間が考えた形とコンピュータが探した形を、同じ物理条件で比較する動画の制作プロジェクトです。

- [第1話](episodes/01/)　タイヤの輪郭を自由にしたら丸になる？
- [次回の企画](PLAN.md)
- [Codex 用の制作手順](.agents/skills/sim-video/SKILL.md)

映像は公開前のため、作業用の MP4・録音素材は Git の対象から外しています。

## 第1話の記録

[検収報告](episodes/01/report.md)  ·  [5試行の数値](episodes/01/data/trials.csv)  ·  [再現方法](episodes/01/README.md)  ·  [日本語音声の制作手順](.agents/skills/voicevox-narration/SKILL.md)

Python・Pymunkで19万2,000走を計算。平地の各試行の首位は、5回とも初代から100世代へ円形度が上がった。取り付け角や物理計算の時間刻みに敏感な僅差については判定を保留した。YouTubeへのアップロード機能は含まない。
