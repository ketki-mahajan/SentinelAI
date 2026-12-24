
class IncidentKnowledgeBase:

    def __init__(self):

        self.knowledge = [

            {
                "category": "DATABASE",
                "keywords": [
                    "database",
                    "postgres",
                    "connection",
                    "timeout",
                    "pool"
                ],
                "problem": "Database connection failure",
                "root_cause": (
                    "Database connection pool exhaustion, "
                    "database unavailability, or slow queries."
                ),
                "solution": [
                    "Check database server availability.",
                    "Inspect active database connections.",
                    "Review connection pool limits.",
                    "Identify slow-running queries.",
                    "Verify database timeout settings."
                ]
            },

            {
                "category": "PAYMENT",
                "keywords": [
                    "payment",
                    "transaction",
                    "gateway",
                    "billing"
                ],
                "problem": "Payment processing failure",
                "root_cause": (
                    "Payment gateway timeout, transaction failure, "
                    "or database connectivity issues."
                ),
                "solution": [
                    "Check payment gateway availability.",
                    "Inspect failed transactions.",
                    "Verify payment API credentials.",
                    "Review transaction timeout settings.",
                    "Check payment service logs."
                ]
            },

            {
                "category": "NETWORK",
                "keywords": [
                    "network",
                    "connection",
                    "latency",
                    "dns",
                    "unreachable"
                ],
                "problem": "Network connectivity failure",
                "root_cause": (
                    "Network interruption, DNS resolution failure, "
                    "or excessive network latency."
                ),
                "solution": [
                    "Check network connectivity.",
                    "Verify DNS resolution.",
                    "Inspect network latency.",
                    "Check firewall configurations.",
                    "Review network service availability."
                ]
            },

            {
                "category": "AUTHENTICATION",
                "keywords": [
                    "authentication",
                    "login",
                    "unauthorized",
                    "token",
                    "permission"
                ],
                "problem": "Authentication failure",
                "root_cause": (
                    "Invalid credentials, expired tokens, "
                    "or incorrect access permissions."
                ),
                "solution": [
                    "Verify user credentials.",
                    "Check token expiration.",
                    "Inspect authentication service logs.",
                    "Review access permissions.",
                    "Validate authentication configuration."
                ]
            },

            {
                "category": "API_PERFORMANCE",
                "keywords": [
                    "api",
                    "slow",
                    "latency",
                    "response",
                    "performance"
                ],
                "problem": "API performance degradation",
                "root_cause": (
                    "High server load, slow database queries, "
                    "or inefficient API processing."
                ),
                "solution": [
                    "Inspect API response times.",
                    "Check server resource utilization.",
                    "Identify slow API endpoints.",
                    "Review database query performance.",
                    "Monitor request traffic."
                ]
            },

            {
                "category": "INFRASTRUCTURE",
                "keywords": [
                    "server",
                    "cpu",
                    "memory",
                    "disk",
                    "infrastructure"
                ],
                "problem": "Infrastructure resource failure",
                "root_cause": (
                    "Resource exhaustion, server instability, "
                    "or infrastructure configuration problems."
                ),
                "solution": [
                    "Check CPU utilization.",
                    "Inspect available memory.",
                    "Monitor disk space.",
                    "Review server health.",
                    "Investigate infrastructure alerts."
                ]
            }
        ]

    def get_knowledge(self):
        return self.knowledge

    def get_categories(self):
        return list({
            item["category"] for item in self.knowledge
        })
