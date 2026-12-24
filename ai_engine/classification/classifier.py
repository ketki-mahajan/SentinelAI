
class IncidentClassifier:

    def __init__(self):

        self.category_keywords = {
            "DATABASE": {
                "database": 3,
                "sql": 2,
                "postgres": 3,
                "postgresql": 3,
                "connection pool": 4,
                "query timeout": 4,
                "database timeout": 5,
                "connection timeout": 4,
                "database connection": 4,
                "database unavailable": 5
            },

            "NETWORK": {
                "network": 3,
                "connection refused": 4,
                "dns": 3,
                "socket": 2,
                "connectivity": 3,
                "network timeout": 4
            },

            "AUTHENTICATION": {
                "login": 2,
                "authentication": 4,
                "unauthorized": 4,
                "password": 3,
                "access denied": 4,
                "token": 2
            },

            "PAYMENT": {
                "payment": 8,
                "payment gateway": 6,
                "payment processing": 7,
                "transaction": 5,
                "billing": 4,
                "refund": 4,
                "checkout": 4,
                "payment failed": 6,
                "payment failure": 6
            },

            "API_PERFORMANCE": {
                "api": 2,
                "latency": 4,
                "response time": 4,
                "slow response": 4,
                "timeout": 2
            },

            "INFRASTRUCTURE": {
                "server": 3,
                "cpu": 3,
                "memory": 3,
                "disk": 3,
                "container": 3,
                "deployment": 3
            }
        }

    def classify(self, title, description):

        text = f"{title or ''} {description or ''}".lower()

        scores = {}

        for category, keywords in self.category_keywords.items():

            score = sum(
                weight
                for keyword, weight in keywords.items()
                if keyword in text
            )

            scores[category] = score

        # Prefer the primary business domain when a payment
        # incident also mentions a database-related root cause.
        if (
            "payment" in text
            or "transaction" in text
            or "billing" in text
        ):
            scores["PAYMENT"] += 5

        if not any(scores.values()):

            return {
                "category": "GENERAL",
                "confidence": "LOW",
                "scores": scores
            }

        best_category = max(
            scores,
            key=scores.get
        )

        total_score = sum(scores.values())

        confidence_score = (
            scores[best_category] / total_score
        )

        if confidence_score >= 0.75:
            confidence = "HIGH"

        elif confidence_score >= 0.50:
            confidence = "MEDIUM"

        else:
            confidence = "LOW"

        return {
            "category": best_category,
            "confidence": confidence,
            "scores": scores
        }
