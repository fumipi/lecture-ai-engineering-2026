# Lesson App Versions Implementation Plan

> **For agentic workers:** Use superpowers:executing-plans to implement this plan inline, with one final independent review.

**Goal:** 各回の機能を分けて読める実行可能な完成版を app/lec01〜lec06 に置く。
**Architecture:** 各回の主要コードを独立させる。設定と教材データ、および第4・6回が使う第3回の用語集機能は共有する。既存の教材コマンドは維持する。
**Tech Stack:** 既存のPython・uv・Pydantic AI・MCP。追加依存なし。
**Spec:** docs/superpowers/specs/2026-11-30-lesson-app-versions-design.md

## Global Constraints

- 第3回の版にRAG・MCPを含めない。第5回の版にMCPを含めない。
- app/config.pyとdata/は共通。履歴の完全復元とは記載しない。
- 既存教材コマンド・提出解答・実測記録・依存関係は維持する。
- 作業ブランチ lesson-app-versions で実装する。APIキー不要の検証を用いる。

## Review Focus

- 階層が深くなったことによる教材パス・MCP設定パスの誤り：CLIとデータ読み取りで確認。
- 第3回版へ最新のRAGが混ざる誤り：実際にモデルへ渡るツールと戻り値を確認。
- 第4回が最新の第5回エージェントを採点する誤り：第3回モデル置換で回答生成を実行。
- 第6回が旧サーバーを起動する誤り：第6回設定で実サーバーを起動してクイズを取得。
- 複製後の第5回の前後ページ機能が旧モジュールへ接続する誤り：新モジュールで取得と重複除外を検証。

### Task 1: レッスン別完成版と学習導線

**Files:** app/lec01〜lec06、app/README.md、README.md、tests/test_lesson_versions.py。
**Interfaces:** consumes 既存config・data・完成版コード。produces python -m app.lecNN.<module>。

- [x] 新しい回別モジュールのCLI、ツールの分離、データ参照、評価対象、MCPクイズ、前後ページ追加の回帰テストを書く。
- [x] uv run --frozen pytest -q tests/test_lesson_versions.py を実行。Expected: 新規モジュールがないため失敗。
- [x] 仕様のファイルを作成。主要コードを各回に置き、importとROOTを正す。第3回・第5回のMCP部分を除く。
- [x] 回別READMEと成長一覧、比較コマンドを追加する。
- [x] uv run --frozen pytest -q を実行。Expected: 既存・新規テストがすべて成功。
- [x] READMEのリンク、git diff --check、従来ファイルの保持を確認。Expected: 問題なし。
- [x] 変更をコミットし、独立レビューを行う。

提出先：fumipi/lecture-ai-engineering-2026 の main。
検証結果：55テスト成功、58個のドキュメント内リンク確認、第4回版のAPI不要CLI採点10件完了。独立レビューで修正指摘なし。
