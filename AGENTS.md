# Repository Guidelines

## Project Structure & Module Organization
- `bot.py`: Discord bot本体。画像添付メッセージを受け取り、Geminiで解析してSpreadsheetへ記録します。
- `sheets.py`: Google Sheets書き込みのユーティリティ。
- `main.py`: 最小のエントリーポイント（動作確認用）。
- `pyproject.toml`: 依存関係・Python要件の定義。
- `uv.lock`: `uv`向けのロックファイル。
- `Dockerfile`: コンテナ実行用。

## Build, Test, and Development Commands
- 依存関係の取得（`uv`想定）  
  `uv sync`
- ローカル実行（Discord Bot）  
  `python bot.py`
- 動作確認用の簡易実行  
  `python main.py`

必要な環境変数（例）: `DISCORD_TOKEN`, `GEMINI_API_KEY`, `GOOGLE_SPREADSHEET_ID`, `GOOGLE_SERVICE_ACCOUNT_JSON`。

## Coding Style & Naming Conventions
- Python: 4スペースインデント、PEP 8準拠を推奨。
- 命名: 関数/変数は`snake_case`、クラスは`CapWords`。
- フォーマッタ/リンタ: 現状設定なし。導入する場合は`pyproject.toml`に明記。

## Testing Guidelines
- 自動テストの基盤は未整備。必要に応じて`pytest`などの導入を検討。
- 手動確認: `python bot.py`で接続確認、`sheets.py`の`__main__`で書き込み確認。

## Commit & Pull Request Guidelines
- 直近の履歴は短い命令形メッセージ（例: `remove deadcode`）。
- 変更内容が分かる簡潔な英語メッセージを推奨。
- PR作成時: 目的・変更点・動作確認手順を記載（スクリーンショットは必要時のみ）。

## Security & Configuration Tips
- サービスアカウントJSONは`GOOGLE_SERVICE_ACCOUNT_JSON`にbase64で格納。
- トークン類は`.env`等で管理し、リポジトリにコミットしないこと。
