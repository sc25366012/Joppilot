"""
job_category.py
Scoring-based Job Category Detection
"""

import re
import unicodedata


CATEGORY_WEIGHTS = {

    # =====================
    # Data
    # =====================

    "Data Analyst": {
        "data analyst":5,
        "データアナリスト":5,
        "データ分析":5,
        "分析":3,
        "sql":3,
        "tableau":4,
        "power bi":4,
        "excel":2,
        "pandas":2,
        "etl":3,
        "dashboard":3,
        "visualization":2,
        "bi":2
    },

    "Data Scientist": {
        "data scientist":5,
        "データサイエンティスト":5,
        "machine learning":4,
        "機械学習":4,
        "deep learning":4,
        "tensorflow":4,
        "pytorch":4,
        "numpy":2,
        "scikit":3,
        "sklearn":3,
        "python":2,
        "xgboost":3,
        "lightgbm":3,
        "catboost":3,
        "statistics":2
    },

    "AI Engineer": {
        "ai":4,
        "人工知能":5,
        "生成ai":5,
        "generative ai":5,
        "llm":5,
        "langchain":5,
        "rag":5,
        "openai":4,
        "chatgpt":3,
        "claude":3,
        "gemini":3,
        "embedding":3,
        "vector database":3
    },

    # =====================
    # Software
    # =====================

    "Backend Engineer": {
        "backend":5,
        "バックエンド":5,
        "java":3,
        "spring":4,
        "spring boot":4,
        "django":4,
        "flask":3,
        "fastapi":4,
        "laravel":4,
        "node.js":3,
        "express":3,
        "rest api":3,
        "graphql":2,
        "c#":3,
        ".net":4,
        "asp.net":4,
        "vb.net":3,
        "php":3,
        "go":3,
        "golang":3
    },

    "Frontend Engineer": {
        "frontend":5,
        "フロントエンド":5,
        "react":4,
        "vue":4,
        "angular":4,
        "next.js":3,
        "javascript":3,
        "typescript":3,
        "html":2,
        "css":2,
        "jquery":2,
        "bootstrap":2,
        "tailwind":3,
        "sass":2
    },

    "Full Stack Engineer": {
        "full stack":5,
        "fullstack":5,
        "full-stack":5,
        "フルスタック":5
    },

    "Web Engineer": {
        "web engineer":5,
        "web application":4,
        "web開発":5,
        "webシステム":4,
        "webアプリ":4
    },

    "Programmer": {
        "programmer":5,
        "プログラマ":5,
        "開発":2,
        "coding":2,
        "pg":2
    },

    "System Engineer": {
        "system engineer":5,
        "システムエンジニア":5,
        "要件定義":4,
        "基本設計":3,
        "詳細設計":3,
        "設計":2
    },

    # =====================
    # Infrastructure
    # =====================

    "Infrastructure Engineer": {
        "インフラ":5,
        "サーバ":3,
        "windows server":4,
        "linux server":4,
        "active directory":4,
        "vmware":3,
        "hyper-v":3,
        "virtualization":3,
        "linux":2
    },

    "Cloud Engineer": {
        "aws":4,
        "azure":4,
        "gcp":4,
        "cloud":3,
        "aws ec2":2,
        "s3":2,
        "lambda":2,
        "cloudformation":2
    },

    "DevOps Engineer": {
        "docker":4,
        "kubernetes":4,
        "terraform":4,
        "jenkins":3,
        "ansible":3,
        "ci/cd":3,
        "github actions":2,
        "gitlab ci":2
    },

    "Network Engineer": {
        "network":4,
        "ネットワーク":4,
        "cisco":3
    },

    "Database Engineer": {
        "database":3,
        "データベース":3,
        "mysql":3,
        "postgresql":3,
        "oracle":3,
        "sql server":3,
        "mongodb":3,
        "redis":2,
        "db2":3,
        "sqlite":2
    },

    "Security Engineer": {
        "security engineer":5,
        "cyber security":5,
        "information security":4,
        "セキュリティエンジニア":5,
        "soc":4,
        "siem":4,
        "脆弱性":3
    },

    # =====================
    # Others
    # =====================

    "QA Engineer": {
        "qa":5,
        "quality assurance":5,
        "tester":4,
        "テスター":4,
        "品質保証":4,
        "テスト":3,
        "検証":3,
        "junit":2,
        "jest":2
    },

    "IT Support": {
        "helpdesk":5,
        "ヘルプデスク":5,
        "it support":5,
        "technical support":4
    },

    "IT Assistant": {
        "it assistant":5,
        "itアシスタント":5,
        "サポート業務":3,
        "pc設定":3
    },

    "PMO": {
        "pmo":5,
        "project management office":5,
        "プロジェクト管理":4,
        "進捗管理":3,
        "課題管理":3
    },

    "Embedded Engineer": {
        "embedded":5,
        "組込み":5,
        "組み込み":5,
        "firmware":4,
        "c言語":3
    }

}


def detect_job_category(job_title, required_skills="", body=""):

    text = unicodedata.normalize(
        "NFKC",
        f"{job_title} {required_skills} {body}"
    ).lower()

    scores = {}

    # ----------------------------
    # Bonus from Job Title
    # ----------------------------
    title = unicodedata.normalize("NFKC", job_title).lower()

    TITLE_BONUS = {
        "Programmer": ["プログラマ", "programmer"],
        "System Engineer": ["システムエンジニア", "system engineer"],
        "PMO": ["pmo", "ｐｍｏ"],
        "IT Assistant": ["itアシスタント", "ｉｔアシスタント", "it assistant"],
        "QA Engineer": ["テスター", "qa", "品質"],
        "Data Analyst": ["データアナリスト", "data analyst"],
        "Data Scientist": ["データサイエンティスト", "data scientist"],
        "Backend Engineer": ["バックエンド", "backend"],
        "Frontend Engineer": ["フロントエンド", "frontend"],
        "Infrastructure Engineer": ["インフラ"]
    }

    for category, words in TITLE_BONUS.items():
        scores[category] = 0

        for word in words:
            if word.lower() in title:
                scores[category] += 20

    # ----------------------------
    # Keyword Score
    # ----------------------------
    for category, keywords in CATEGORY_WEIGHTS.items():

        score = scores.get(category, 0)

        for keyword, weight in keywords.items():

            if keyword.lower() in text:
                score += weight

        scores[category] = score

    best_category = max(scores, key=scores.get)

    if scores[best_category] == 0:
        return "Other"

    return best_category