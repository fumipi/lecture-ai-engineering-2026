# 第6回：MCPで自作・外部ツールにつなぐ

[成長一覧へ](../README.md) · [第5回へ](../lec05/README.md)

第3回では、エージェントがPython関数を直接ツールとして登録しました。
この版は **MCPサーバーが公開するツール一覧を受け取り、MCP経由で呼び出す** 形です。

1. [mcp_servers.json](mcp_servers.json)：接続先の一覧。
2. [mcp_agent.py](mcp_agent.py)：接続し、ツールをモデルに渡すクライアント。
3. [mcp_server.py](mcp_server.py)：第3回の用語集・要約・クイズを公開するサーバー。

```bash
# リポジトリ直下で実行。キー不要だが外部サーバー接続のため通信が必要
uv run python -m app.lec06.mcp_agent --list-tools
# 以下はGEMINI_API_KEYが必要
uv run python -m app.lec06.mcp_agent --trace "第2回のクイズを作って"
uv run python -m app.lec06.mcp_agent --trace "第99回のクイズを作って"
```

| 接続先 | 実行場所 | 役割 |
|---|---|---|
| glossary | 自分の環境（このフォルダのサーバー） | 用語集・講義要約・クイズ |
| fetch | 自分の環境（公開パッケージを取得） | Web本文を取得 |
| AWS Knowledge | AWSが提供するサーバー | 公開ドキュメントを検索 |

ツールの実処理は [第3回のtools.py](../lec03/tools.py) を再利用しています。
第5回の `search_materials` はこのMCPサーバーでは公開していません。
この回は接続方法を学ぶための版で、全過去機能を統合した完成アプリではありません。

このフォルダの `mcp_servers.json` は、教材互換用の `app/mcp_servers.json` とは別の設定です。
回別版で試す場合はこちらを編集します。`command` で起動する自作サーバーの指定も `app.lec06.mcp_server` です。

[第6回解答・実測ログの説明](../../lectures/06/answer.md)

過去の実測ログは従来の `app.mcp_agent` で記録したものです。この回別版の実モデルでの再実行記録ではありません。
