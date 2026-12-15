# -*- coding: utf-8 -*-
"""atlas v0.1.0 の図。部品は engine/figkit.py（全ノート共通）。
店のたとえ：ブラウザ＝お客さん、web＝メニュー表を渡す係、api＝カウンターの店員、DB＝帳簿、
受付＝厨房の注文受付、Redis＝伝票差し、worker＝料理人。"""
from figkit import *  # noqa: F401,F403


def roads():
    """2本の道（全体の地図）"""
    r1 = chain("道1　すぐ答える：画面に状態が出るまで", [
        ("お客さん", "ブラウザ", "GET /health"),
        ("店員", "api", "DB に SELECT 1"),
        ("帳簿", "DB", "返事が来れば 200"),
    ])
    r2 = chain("道2　後ろで片付ける：送った文字が DB に残るまで", [
        ("お客さん", "ブラウザ・curl", "POST /v1/debug/jobs"),
        ("店員", "api", "受付に頼み、すぐ 202"),
        ("厨房の受付", "受付", "delay で列に置く"),
        ("伝票差し", "Redis", "列で待つ"),
        ("料理人", "worker", "取り出して INSERT"),
        ("帳簿", "DB", "1行増える"),
    ], "link")
    return r1 + r2


def boxes():
    """どの箱がどこで動いているか"""
    mac = column("Mac で直接動く", [
        tile("ブラウザ", "Chrome など"),
        tile("web", "Next.js・3100"),
    ])
    dk = column("Docker の中（compose.yaml）", [
        tile("api", "Hono・8787", "o"),
        tile("DB", "PostgreSQL・5433"),
        tile("受付", "FastAPI・外に開けない"),
        tile("Redis", "仕事の列・6380"),
        tile("worker", "Celery・番号なし"),
    ])
    return columns(mac, dk)


def repo_tree():
    """フォルダの地図"""
    return tree(("atlas/", "リポの直下", 0, [
        ("apps/", "動かすもの", 1, [
            ("web/", "画面（Next.js）", 0, []),
            ("api/", "窓口（Hono）", 0, []),
            ("worker/", "後ろで動く仕事（Python）", 0, []),
        ]),
        ("packages/", "2つ以上の app が使う部品", 1, [
            ("db/", "表の形・マイグレーション・読み書きのコード", 0, []),
            ("typescript-config/", "型の検査の共通の設定", 0, []),
        ]),
        ("docs/", "企画・要件定義書・基本設計書・ADR", 0, []),
        ("compose.yaml", "Docker で動かす5つの箱", 0, []),
        ("package.json", "pnpm dev などのコマンド", 0, []),
        (".env", "手元の設定（Git に入れない）", 0, []),
    ]))


def api_path():
    """1回の問い合わせが api の中を通る順"""
    return chain("", [
        ("1", "logger", "時間を測り始める"),
        ("2", "cors", "呼んでよい相手か"),
        ("3", "URL ごとの処理", "/health など"),
        ("4", "onError", "throw されたら決まった形に"),
        ("5", "logger", "ログを1行出す"),
    ])


def local_vs_prod():
    """今（手元）と v0.1.0（本番）"""
    now = column("今：手元（#9 まで）", [
        tile("web", "Mac の 3100 番"),
        tile("api・worker・DB・Redis", "Mac の Docker"),
        tile("入口", "http://localhost"),
    ])
    prod = column("v0.1.0：本番（#15 で）", [
        tile("web", "Vercel", "o"),
        tile("api・worker・DB・Redis", "VPS の Docker", "o"),
        tile("入口", "HTTPS の受け口（リバースプロキシ）", "o"),
    ])
    return columns(now, prod)
