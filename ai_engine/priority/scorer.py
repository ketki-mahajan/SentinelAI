
class IncidentPriorityScorer:

    def calculate_priority(self, severity, category, confidence):

        severity_scores = {
            "CRITICAL": 50,
            "HIGH": 35,
            "MEDIUM": 20,
            "LOW": 10
        }

        category_scores = {
            "DATABASE": 20,
            "NETWORK": 18,
            "AUTHENTICATION": 12,
            "PAYMENT": 20,
            "API_PERFORMANCE": 15,
            "INFRASTRUCTURE": 18,
            "GENERAL": 5
        }

        confidence_scores = {
            "HIGH": 10,
            "MEDIUM": 5,
            "LOW": 0
        }

        severity = severity.upper()
        category = category.upper()
        confidence = confidence.upper()

        if severity not in severity_scores:
            raise ValueError("Invalid severity level")

        if category not in category_scores:
            category = "GENERAL"

        if confidence not in confidence_scores:
            raise ValueError("Invalid confidence level")

        total_score = (
            severity_scores[severity]
            + category_scores[category]
            + confidence_scores[confidence]
        )

        if total_score >= 75:
            priority = "P1"
        elif total_score >= 55:
            priority = "P2"
        elif total_score >= 35:
            priority = "P3"
        else:
            priority = "P4"

        return {
            "priority": priority,
            "priority_score": total_score,
            "severity": severity,
            "category": category,
            "confidence": confidence
        }
