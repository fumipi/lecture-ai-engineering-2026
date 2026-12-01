# 第7回 解答

## 実施状況（2026-11-30）

**演習・宿題の基礎・実装まで実施。発展1・2は未実施です。**
公式コミット `5600938` の教材・Simple Chat・開発環境を取り込み、講座用 AWS の `us-east-1` に配置しました。本人の「終わったらすぐに閉じたい」という希望に合わせ、動作・変更・復元の記録を保存し、AWSの片付けまで完了しました。

## 演習

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の `aws_lambda_function.chat` のブロック（実際の plan から取得。アカウント ID を伏せています）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

出典：[初回 plan](reference/initial_plan.txt)

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`EFNP3RTLJCXBQ`
- STEP 5 のログイン前の API の結果：`HTTP/2 401`
- STEP 5 の Lambda のログ：画面から「桃太郎の話を3行で教えてください。」を送ったときの記録。取得時に時間が経っていたため、教材の `aws logs tail` の対象を `--since 2h` に広げ、同じフィルターで抽出しました。

```text
2026-11-30T12:57:59.379000+00:00 2026/11/30/[$LATEST]0c3d583eff7145a0b651909a9569bb65 Using model: us.amazon.nova-lite-v1:0
2026-11-30T12:58:00.489000+00:00 2026/11/30/[$LATEST]0c3d583eff7145a0b651909a9569bb65 Bedrock response: {"output": {"message": {"content": [{"text": "桃太郎は、村人に頼まれ鬼退治に向かいます。途中で犬、猿、雉が仲間につき、協力して鬼退治に成功します。帰郷後、鬼から奪った宝を村人たちと分け合い、平和が訪れます。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 105, "outputTokens": 67, "totalTokens": 172, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-11-30T12:58:00.491000+00:00 2026/11/30/[$LATEST]0c3d583eff7145a0b651909a9569bb65 REPORT RequestId: edb7b542-fa77-4e19-b80f-2a191890b681	Duration: 1111.41 ms	Billed Duration: 1112 ms	Memory Size: 128 MB	Max Memory Used: 90 MB
```

[初回 apply](reference/initial_apply.txt) / [未認証 API](reference/unauthenticated_api.txt) / [CloudWatch の実測ログ](reference/cloudwatch.txt)

- 気づき：画面が表示されることと、APIを使えることは別です。未ログインの POST は API Gateway で401になり、ログイン後は Lambda と Bedrock を通って回答が返りました。Terraform は単なるコードのアップロードだけでなく、認証・配信・権限もまとめて管理していました。

## 宿題

- どこまで進んだか：**基礎・実装**。
- やったこと：公式アプリを配置し、本人の初回ログイン後に画面からの回答と会話の継続を確認。Lambda の出力上限1か所を変更し、同一質問で比較した後、元に戻して再確認しました。
- AI ツールを使った箇所：Codex が教材の取り込み、ビルド、Terraform の差分確認・実行、画面操作、ログ集計、解答の整理を補助しました。
- 本人が行った範囲：AWS ポータルの初回ログイン、SSO 認証の承認、Cognito の初回パスワード設定とログイン、作成と片付けの方針の承認。ターミナルのデプロイ操作や比較測定は Codex が実施しました。

### 基礎の記録

**動作**：2026-11-30 21:57:59〜21:58:00 JST（ログは UTC）に、画面からの質問に Nova Lite `us.amazon.nova-lite-v1:0` が回答しました。入力105・出力67トークン、Lambda Duration 1111.41 ms、使用メモリ90 MBです。続けて「今の話で仲間になった動物を、もう一度挙げてください。」と質問すると、犬・猿・雉が返りました。この追加質問は入力193・出力57トークン、745.92 msでした。

会話履歴を含めるため入力トークン数は増えます。「3行」という指定は明示的な3行の改行にはなりませんでした。[画面での確認記録](reference/browser_checks.json) に、質問と回答を残しました。

**公開範囲**：CloudFront のログイン画面は URL を知る人が開けます。S3 は直接公開せず、CloudFront の署名付きアクセスを許可する構成です。チャット POST は Cognito の認証が必要です。自己サインアップは無効で、今回招待した1名が利用できます。未ログインの API 呼び出しは401でした。

**構成**：[実際の `terraform state list`](reference/resource_list.txt) には管理対象36件と参照用 data 8件がありました。代表的な対応は次のとおりです。

| 役割 | サービス・Terraform のリソース |
|---|---|
| 画面の配信 | CloudFront：`aws_cloudfront_distribution.website` |
| 画面ファイルの保存 | S3：`aws_s3_bucket.website`、`aws_s3_object.frontend`、`index_html`、`config_js` |
| 利用者の認証 | Cognito：`aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]` |
| API の入口・認証 | API Gateway：`aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_method.chat_post` |
| アプリの処理 | Lambda：`aws_lambda_function.chat`、実行権限：`aws_iam_role.chat_lambda` |
| 回答の生成 | Bedrock の Nova Lite を Lambda から呼び出す。モデル自体を Terraform で作成するわけではない |
| ログ | CloudWatch Logs：`aws_cloudwatch_log_group.chat_lambda` |
| Terraform の記録 | 別途、公式スクリプトで作成した state 用 S3 バケット（36件の外） |

**月額試算（推論のみ）**：利用者100人 × 1日10回 × 20日 = 月20,000回と仮定します。画面での実測105入力・67出力トークンを毎回使うと仮定しました。

Amazon Nova Lite の単価は、入力1,000トークンあたり $0.00006、出力1,000トークンあたり $0.00024です。2026-11-30に [AWS公式料金データ（us-east-1）](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json) の2026-11-29公開版を確認しました。[Amazon Bedrock 料金ページ](https://aws.amazon.com/bedrock/pricing/) も参照します。

```text
20,000 × (105 / 1,000 × $0.00006 + 67 / 1,000 × $0.00024)
= $0.4476 / 月（推論のみ、無料枠を引く前）
```

会話が長くなれば入力が増え、長い回答なら出力が増えます。後述の比較用質問（23入力・270出力）を毎回使う場合は $1.3236/月になります。単一の短い質問から実際の全利用を予測した額ではありません。Lambda・API Gateway・CloudFront・S3・CloudWatch Logs・税は含めず、講座用アカウントのクレジット残高は未確認のため、割引を差し引いていません。[計算条件](reference/pricing.json)

**無料利用枠の条件**：2026-11-30に確認した [AWS Free Tier FAQ](https://aws.amazon.com/free/free-tier-faqs/) では、Free plan と新規クレジットは新規顧客が対象で、既存・過去の利用者は対象外です。Free plan は開設から6か月またはクレジット消費完了の早い方まで。Always Free のサービスにもそれぞれ利用量の上限があります。今回の講座用アカウントに個人の新規登録特典が適用されるとは仮定せず、上の金額は特典適用前の推論料金として示しました。

### 実装の記録

**変更したところと理由**：`simplechat/lambda/index.py` の `inferenceConfig.maxTokens` だけを **512 → 128** に変更しました。出力上限を小さくしたとき、長い回答の完結性がどう変わるか確かめるためです。変更はコミット [`4dbaa52`](https://github.com/fumipi/lecture-ai-engineering-2026/commit/4dbaa52) に残しています。

**plan と apply**：変更時・復元時とも `aws_lambda_function.chat` の `source_code_hash` が更新される in-place の変更1件で、作成・削除はありませんでした。`last_modified` は適用後に決まる値です。

```text
Plan: 0 to add, 1 to change, 0 to destroy.
Apply complete! Resources: 0 added, 1 changed, 0 destroyed.
```

[変更 plan](reference/limited_plan.txt) / [変更 apply](reference/limited_apply.txt) / [復元 plan](reference/restored_plan.txt) / [復元 apply](reference/restored_apply.txt)

**比較方法**：3条件とも、同じ Lambda に AWS CLI の `lambda invoke` で次のイベントを送りました。会話履歴を空にして、モデルとほかの生成設定を揃えています。これは Lambda とモデルの比較です。画面から API Gateway を通る認証・会話履歴は、上記の別の確認で検証しました。

```json
{"body":"{\"message\":\"桃太郎の物語を、結末まで含めて日本語で300字程度にまとめてください。\",\"conversationHistory\":[]}"}
```

| 条件 | maxTokens | 入力 | 出力 | stopReason | Lambda Duration | 観測 |
|---|---:|---:|---:|---|---:|---|
| [変更前](reference/baseline.json) | 512 | 23 | 270 | `end_turn` | 4672.86 ms | 帰郷後の結末まで回答 |
| [変更後](reference/limited.json) | 128 | 23 | 128 | `max_tokens` | 3612.40 ms | 鬼ヶ島到着後で打ち切られ、末尾に `勇��` が見られた |
| [復元後](reference/restored.json) | 512 | 23 | 200 | `end_turn` | 4051.08 ms | 結末まで生成され、上限による打ち切りは解消 |

各1回の測定で、`temperature=0.7`、`topP=0.9` です。速度の優劣を断定する比較ではありません。全条件で HTTP200・Lambda の FunctionError なしでしたが、HTTP200でも内容の途中切れは起こります。

**戻し方と結果**：同じ1行を128から512へ戻し、plan の対象が Lambda 1件であることを確認して apply しました。コードは取り込み時の公式版と一致し、復元はコミット [`6ff5fa6`](https://github.com/fumipi/lecture-ai-engineering-2026/commit/6ff5fa6) に残しました。実測ログのリクエストにも `maxTokens: 512` があり、応答は `end_turn` になりました。

**気づき**：上限を減らすと出力トークンは減りますが、要約が結末まで届かなくなりました。元に戻しても、「桃太郎が桃を食べて強くなる」という一般的な筋と異なる回答がありました。生成が正常終了することと、答えが正確なことは分けて評価する必要があります。

### 発展1・発展2

未実施です。今回は基礎・実装の後に片付ける方針としました。Gemini 接続、Secrets Manager へのキー保存、新旧バージョンのカナリア配信は行っていません。

## 検証

- 画面：`npm ci` と `npm run build` 成功。
- Terraform：`fmt -check`、`init -backend=false -lockfile=readonly`、`validate` 成功。AWS 上の plan・apply は上記の実測記録を参照。
- 既存の API 不要テスト：`uv run pytest -q`、55件成功。
- パスワード・トークン・個人のアカウントID・メールアドレス・画面URL・tfvars・state・バイナリplanは提出物に含めていません。

## 片付け

- 片付けの状況：**済**。2026-11-30 22:13 JSTに、今回作成した管理対象36件とstate用S3バケットの削除を確認しました。
- 削除計画：`Plan: 0 to add, 0 to change, 36 to destroy.`。今回作成したものと同じ36件のみを対象にしました。
- 削除の結果：`Apply complete! Resources: 0 added, 0 changed, 36 destroyed.`
- 実行方法：`terraform plan -destroy -out=destroy.tfplan` で保存した削除計画を確認してから `terraform apply -no-color destroy.tfplan` を実行したため、最後の表示は `Destroy complete!` ではなく上記の `Apply complete!` です。
- `terraform state list` が空であることを確かめてから、公式の `delete-state-bucket.sh` を実行しました。stateの空確認を省略するオプションは使っていません。
- state用バケット削除の最後の行：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`
- Codespaces：記録をGitへ保存した後に停止し、GitHub CLIで `Shutdown` を確認しました。
- 残存確認：AWS CLIで、画面用S3・state用S3の404、CloudFront・Lambda・API Gateway・Cognito・実行用IAMロールのNot Found相当の応答、対象CloudWatchロググループがないことを確認しました。コンソールでの目視確認の代わりに、各サービスのAPIで確認しています。

[削除対象一覧](reference/destroy_plan.txt) / [削除結果と残存確認](reference/cleanup.json)

アプリのURLは利用終了です。再度動かす場合は、stateバケット作成からやり直します。今回の推論や実行で既に発生した料金がなくなる、という意味ではありません。
