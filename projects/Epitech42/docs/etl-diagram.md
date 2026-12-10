# Data model and ETL pipeline

```mermaid
flowchart LR
    subgraph Steam
        H[Review histogram<br>appreviewhistogram]
        N[Announcements<br>ISteamNews GetNewsForApp]
        S[Store search]
    end
    subgraph Extract["Extract: src/collect.py, src/steam.py"]
        R[(data/raw/DATE/APPID.json)]
    end
    subgraph Transform["Transform: src/pipeline.py"]
        C[clean.py<br>months, shares, duplicates]
        L[labels.py<br>config/label_rules.json]
        I[impact.py<br>trend and comparison]
        RC[recommend.py<br>trend for every month, advice, tests]
    end
    subgraph Load["Load: data/processed"]
        M[(monthly_APPID.csv)]
        A[(announcements.csv)]
        P[(impact.csv)]
        B[(baseline.csv)]
        MO[(months.csv)]
        BT[(backtest.csv)]
        V[(validation.json)]
        RJ[(recommendations.json)]
    end
    F[report/figures]
    D[Dashboard<br>dashboard/app.py]
    H --> R
    N --> R
    R --> C --> M
    C --> L --> A
    M --> I
    A --> I
    I --> P
    I --> B
    M --> RC
    A --> RC
    RC --> MO
    MO -->|tests| V
    MO -->|tests| BT
    MO -->|advice| RJ
    M --> F
    A --> F
    P --> F
    M --> D
    A --> D
    P --> D
    MO --> D
    V --> D
    S -. live search .-> D
    H -. live search .-> D
    N -. live search .-> D
```

## Tables

```mermaid
erDiagram
    GAME ||--o{ MONTH : has
    GAME ||--o{ ANNOUNCEMENT : has
    MONTH ||--o| UPDATE_MONTH : "compared in"
    MONTH ||--o| MONTH_VS_TREND : "compared in"
    GAME {
        int appid
        string name
    }
    MONTH {
        int appid
        string month
        int positive
        int negative
        int total
        float share_positive
        bool complete
        bool filled
    }
    ANNOUNCEMENT {
        int appid
        string gid
        datetime date
        string month
        string title
        string url
        string label
    }
    UPDATE_MONTH {
        int appid
        string month
        string kind
        string updates
        float share_change_pp
        float reviews_change_pct
        string share_signal
        string reviews_signal
        bool other_major_nearby
    }
    MONTH_VS_TREND {
        int appid
        string game
        string month
        string kind
        float share_change_pp
        float volume
        bool other_major_nearby
        bool sale_month
    }
```
