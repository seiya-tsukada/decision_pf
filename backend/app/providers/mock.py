from typing import Any

class MockDecisionProvider:
    """Deterministic local provider. No network calls or external data transfer."""
    async def evaluate(self, pack: dict[str, Any], record: dict[str, Any], criteria: dict[str, Any]) -> dict[str, Any]:
        missing = [item["key"] for item in pack["criteria"] if item.get("required") and record.get(item["key"]) in (None, "")]
        if missing:
            return {
                "decision": "HOLD", "score": None, "confidence": "high",
                "reasoning": ["必須項目が不足しているため判定を保留しました。"],
                "suggestions": ["不足項目を入力して再実行してください。"],
                "missing_information": missing,
            }
        # The mock deliberately uses transparent heuristics, not a claim of real-world validity.
        text = " ".join(str(v) for v in record.values()).lower()
        if pack["domain"] == "product_management":
            impact = self._number(record.get("customer_impact")) + self._number(record.get("business_impact"))
            effort = self._number(record.get("development_effort"))
            score = max(0, min(100, int(impact * 10 - effort * 2)))
            decision = "YES" if score >= 60 else "NO" if score < 35 else "HOLD"
            reasoning = ["顧客・事業インパクトと開発工数の簡易ヒューリスティックで評価しました。", "本結果はデモ用の仮判定であり、実際の事業判断には追加検証が必要です。"]
            suggestions = ["対象ユーザー数、期待効果、工数見積もりの根拠を確認してください。"]
        else:
            comment = str(record.get("evaluation_comment", ""))
            score = min(100, 35 + len(comment) * 2 + (15 if any(x in text for x in ["達成", "改善", "獲得", "推進"]) else 0))
            decision = "HOLD" if len(comment.strip()) < 20 else ("YES" if score >= 65 else "HOLD")
            reasoning = ["評価コメントの具体性を簡易ルールで確認しました。", "個人の能力・昇給・昇進の適否を判定するものではありません。"]
            suggestions = ["観察可能な行動、成果、期間、裏付けとなる事実を追記してください。"]
        return {"decision": decision, "score": score, "confidence": "low", "reasoning": reasoning, "suggestions": suggestions, "missing_information": []}

    @staticmethod
    def _number(value: Any) -> float:
        try: return float(value)
        except (TypeError, ValueError): return 0.0
