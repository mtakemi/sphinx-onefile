# 設計

## シーケンス

```{uml}
@startuml
actor 利用者
participant "Web フロント" as web
participant "API サーバー" as api
database DB
利用者 -> web : 画面操作
web -> api : REST 呼び出し
api -> DB : SQL
DB --> api : 結果
api --> web : JSON
web --> 利用者 : 表示
@enduml
```

## 状態遷移

```{uml}
@startuml
[*] --> 受付
受付 --> 処理中 : 開始
処理中 --> 完了 : 成功
処理中 --> エラー : 失敗
エラー --> 処理中 : 再実行
完了 --> [*]
@enduml
```

## 概要

アイコン付きの説明 {fa}`cog` 設定、{fa}`warning` 注意。
