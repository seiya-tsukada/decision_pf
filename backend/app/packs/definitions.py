PACKS = {
    "pdm-prioritization": {
        "id": "pdm-prioritization",
        "name": "PdM Prioritization",
        "domain": "product_management",
        "description": "施策の優先順位と検証準備状況をレビューします。",
        "criteria": [
            {"key": "customer_impact", "name": "顧客インパクト", "weight": 30, "required": True},
            {"key": "business_impact", "name": "事業インパクト", "weight": 30, "required": True},
            {"key": "development_effort", "name": "開発工数", "weight": 20, "required": True},
            {"key": "strategic_fit", "name": "戦略整合性", "weight": 20, "required": False},
        ],
    },
    "hr-evaluation-review": {
        "id": "hr-evaluation-review",
        "name": "HR Evaluation Review",
        "domain": "human_resources",
        "description": "人事評価コメントと設定された評価基準の整合性をレビューします。人事上の最終判断は行いません。",
        "criteria": [
            {"key": "goal_achievement", "name": "目標達成の根拠", "weight": 30, "required": True},
            {"key": "evidence_specificity", "name": "成果の具体性", "weight": 30, "required": True},
            {"key": "reproducibility", "name": "成果の再現性", "weight": 20, "required": False},
            {"key": "team_contribution", "name": "チーム貢献の根拠", "weight": 20, "required": False},
        ],
    },
}
