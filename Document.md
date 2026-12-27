
## 概要図

```mermaid
flowchart TD
    User["ユーザー"] --> App["Streamlit アプリ"]
    App --> Fetch["fetch_forecast()"]
    Fetch --> Cache{"1時間以内のキャッシュあり？"}
    Cache -- "あり" --> Frame["予報 DataFrame"]
    Cache -- "なし" --> API["Open-Meteo Forecast API"]
    API --> Json["日別予報 JSON"]
    Json --> Convert["天気コードを日本語に変換"]
    Convert --> Frame
    Frame --> Display["週間予報を表で表示"]
    Display --> User
    API -. "通信・応答エラー" .-> Error["エラーメッセージを表示"]
    Error --> User
```

## シーケンス図

```mermaid
sequenceDiagram
    actor User as ユーザー
    participant App as Streamlit アプリ
    participant API as Open-Meteo API
    participant Pandas as pandas

    User->>App: アプリを開く
    App->>App: ページタイトルと説明を表示
    App->>App: fetch_forecast() を呼び出す

    alt キャッシュが有効
        App-->>App: キャッシュ済みの予報データを返す
    else キャッシュなし・期限切れ
        App->>API: 大阪の7日間予報をリクエスト
        API-->>App: 日別予報をJSONで返す
        App->>App: 天気コードを日本語表示に変換
        App->>Pandas: 日付・天気・気温・降水確率・風速を渡す
        Pandas-->>App: DataFrameを返す
    end

    App-->>User: 週間予報を表で表示

    opt 通信または応答データの処理でエラー
        App-->>User: 予報を取得できなかった旨を表示
    end
```