# 第7回：チャットアプリを AWS に配置する

第7回は、ブラウザでログインして使う **Simple Chat** を動かし、クラウドへの配置・変更・運用を学びます。
公式の実装は [`simplechat/`](../../simplechat/) にあります。このフォルダは、各回の成長一覧から第7回へ進むための入口です。

## 第6回から何が変わるか

第6回は MCP によるツールの接続を学びました。第7回では React の画面、Cognito のログイン、API Gateway と Lambda の API、Bedrock のモデルを組み合わせます。
第6回の MCP や第5回の RAG が、自動でこのチャットに統合されるわけではありません。

## 読む順番

1. [`simplechat/README.md`](../../simplechat/README.md)：全体の構成
2. [`frontend/src/App.jsx`](../../simplechat/frontend/src/App.jsx)：画面と API 呼び出し
3. [`lambda/index.py`](../../simplechat/lambda/index.py)：会話を Bedrock に送り、回答を返す処理
4. [`terraform/`](../../simplechat/terraform/)：AWS の構成とアクセス権
5. [第7回の課題](../../lectures/07/problem.md)と[解答・実施状況](../../lectures/07/answer.md)

## 動かし方

画面だけをビルドする場合：

```bash
cd simplechat/frontend
npm ci
npm run build
```

AWS で動かすには、[課題の手順](../../lectures/07/problem.md)に従って SSO 認証・Terraform の設定・デプロイを行います。
ビルドに成功しただけでは AWS への配置は完了していません。実施状況は解答を参照してください。

編集するのは **`simplechat/` の実ファイル**です。Terraform の state と配置先が分かれないよう、このフォルダへのコードのコピーは作っていません。

## 今回の実験

AWSに配置して認証と会話を確認した後、Lambda の `maxTokens` を512から128へ下げて、同じ質問の回答を比較しました。128では回答が途中で切れたため、512に復元しています。
[変更コミット](https://github.com/fumipi/lecture-ai-engineering-2026/commit/4dbaa52)と[実測・考察](../../lectures/07/answer.md#実装の記録)から、変更前後を比較できます。

実測後のAWSリソースは削除済みです。再実行する場合は、課題のstate保存先作成から行ってください。
