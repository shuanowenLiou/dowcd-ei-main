# 兒童早療聯合評估門診線上預約及查詢系統

## 啟動及指令說明
```shell
poetry install
```

### 啟動開發環境
```shell
poetry run fastapi dev src/main.py
```

## 資料夾結構及用途
- api: API 路由及 schemas
- application: 依賴注入、例外處理
- domain: 領域邏輯及服務層
- infrastructure: Repository 實作、安全機制
- db: 資料庫設定、ORM models
- config: 環境設定
- rbac: 角色權限初始資料

## 環境變數說明
- APP_DATABASE_URL: PostgreSQL 連線字串
- APP_JWT_SECRET: JWT 簽章密鑰
- APP_JWT_ISSUER: JWT 發行者
- APP_JWT_AUDIENCE: JWT 接收者
- APP_CORS_ORIGINS: 允許的 CORS 來源

## 套件
### 框架
- FastAPI v0.117
- Python v3.13

### 第三方套件
- ORM: SQLAlchemy 2.0
- 資料庫遷移: Alembic
- 認證機制: PyJWT
- 密碼雜湊: Argon2
- 驗證: Pydantic
