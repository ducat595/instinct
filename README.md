# OpenInstinct APAC v0.7 — host integration CI

日本版 Garmin Instinct 006-B3273-00 / 19.01 向けの移植研究。**実機にインストールできるファームウェアではありません。**

日本語と純正機能を維持し、Connect IQを使わないこと、追加費用0円を要件とします。

このリポジトリはホスト側の IFC1 検証・描画統合試験用です。Garminの純正ファームウェア、シリアル番号、デバイスXML、認証情報、言語ファイルは登録しません。

## テスト
- Linux: `sh test_host.sh`
- Rust / C / Python 統合: `python3 test_upstream.py`
- GitHub Actions: IFC1 host integration → Run workflow（手動のみ）。非公開リポジトリのため無料利用枠と課金設定を確認してから実行すること。

上流の固定コミット: https://github.com/mil-orb/OpenInstinct/tree/2739d44349abfc0db0647628b46128b7d550dcec

Cのホスト試験と実機での安全性は別です。Rust描画エンジンの21条件の比較は未実行。実機書き込み・復旧検証も未実施。
