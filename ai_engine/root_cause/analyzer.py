
class RootCauseAnalyzer:

    def __init__(self):

        self.root_cause_rules = {
            "DATABASE": {
                "keywords": {
                    "database timeout": 5,
                    "connection timeout": 5,
                    "database connection": 4,
                    "connection pool": 4,
                    "postgres": 3,
                    "sql error": 3,
                    "query timeout": 4
                },
                "root_cause": (
                    "The incident is likely related to database "
                    "connectivity, connection pool exhaustion, "
                    "or slow database queries."
                ),
                "recommendation": (
                    "Check database availability, connection pool "
                    "utilization, query execution time, database "
                    "server health, and timeout configurations."
                )
            },

            "PAYMENT": {
                "keywords": {
                    "payment failed": 5,
                    "payment unavailable": 5,
                    "payment processing": 4,
                    "transaction failed": 4,
                    "billing error": 3,
                    "refund failed": 3
                },
                "root_cause": (
                    "The incident is likely related to payment "
                    "transaction processing or payment service failure."
                ),
                "recommendation": (
                    "Inspect payment service logs, validate payment "
                    "gateway connectivity, review transaction failures, "
                    "and verify database dependencies."
                )
            },

            "API_PERFORMANCE": {
                "keywords": {
                    "api response time": 5,
                    "high latency": 5,
                    "slow response": 4,
                    "response time exceeded": 5,
                    "request timeout": 3,
                    "api timeout": 4
                },
                "root_cause": (
                    "The service may be experiencing elevated API "
                    "latency or slow request processing."
                ),
                "recommendation": (
                    "Review API response-time metrics, slow database "
                    "queries, server resource utilization, and "
                    "downstream service dependencies."
                )
            },

            "AUTHENTICATION": {
                "keywords": {
                    "authentication failed": 5,
                    "unauthorized": 4,
                    "invalid token": 4,
                    "access denied": 4,
                    "login failed": 3,
                    "password": 2
                },
                "root_cause": (
                    "The incident may be related to authentication "
                    "failures, invalid credentials, or access control."
                ),
                "recommendation": (
                    "Review authentication logs, validate token "
                    "expiration and signing, check user permissions, "
                    "and inspect access-control configurations."
                )
            },

            "NETWORK": {
                "keywords": {
                    "connection refused": 5,
                    "network unavailable": 5,
                    "dns failure": 4,
                    "connection reset": 4,
                    "network timeout": 4,
                    "connectivity failure": 4
                },
                "root_cause": (
                    "The incident may be caused by network connectivity "
                    "problems or unavailable downstream services."
                ),
                "recommendation": (
                    "Check network connectivity, DNS resolution, "
                    "service endpoints, firewall rules, and "
                    "downstream service availability."
                )
            },

            "INFRASTRUCTURE": {
                "keywords": {
                    "high cpu": 5,
                    "high memory": 5,
                    "disk full": 5,
                    "server unavailable": 5,
                    "container failure": 4,
                    "deployment failure": 4
                },
                "root_cause": (
                    "The incident may be related to infrastructure "
                    "resource exhaustion or service deployment failure."
                ),
                "recommendation": (
                    "Inspect CPU, memory and disk utilization, "
                    "container health, deployment status, and "
                    "infrastructure monitoring metrics."
                )
            }
        }

    def analyze(self, incident, related_logs):

        title = (incident.title or "").lower()
        description = (incident.description or "").lower()

        log_messages = [
            (log.message or "").lower()
            for log in related_logs
        ]

        incident_text = f"{title} {description}"

        combined_text = " ".join(
            [incident_text] + log_messages
        )

        scores = {}
        matched_keywords = {}
        evidence_logs = {}
        evidence_details = {}

        for category, rule in self.root_cause_rules.items():

            matches = [
                keyword
                for keyword in rule["keywords"]
                if keyword in combined_text
            ]

            score = sum(
                rule["keywords"][keyword]
                for keyword in matches
            )

            matching_logs = [
                message
                for message in log_messages
                if any(
                    keyword in message
                    for keyword in matches
                )
            ]

            scores[category] = score
            matched_keywords[category] = matches
            evidence_logs[category] = matching_logs

            evidence_details[category] = [
                {
                    "source": "application_log",
                    "message": message
                }
                for message in matching_logs
            ]

        best_category = max(
            scores,
            key=scores.get
        )

        best_score = scores[best_category]

        if best_score == 0:

            return {
                "root_cause": (
                    "The exact root cause could not be determined "
                    "from the available incident information and logs."
                ),
                "recommendation": (
                    "Collect additional application logs, review "
                    "service metrics, and investigate the affected "
                    "service and its dependencies."
                ),
                "analysis_type": "rule_based",
                "confidence": "LOW",
                "category": "GENERAL",
                "evidence": [],
                "evidence_details": [],
                "matching_log_count": 0,
                "related_log_count": len(log_messages),
                "category_scores": scores
            }

        rule = self.root_cause_rules[best_category]

        matching_logs = evidence_logs[best_category]

        matched_log_count = len(matching_logs)

        incident_has_evidence = any(
            keyword in incident_text
            for keyword in matched_keywords[best_category]
        )

        if (
            best_score >= 10
            and matched_log_count >= 2
            and incident_has_evidence
        ):
            confidence = "HIGH"

        elif best_score >= 5:
            confidence = "MEDIUM"

        else:
            confidence = "LOW"

        return {
            "root_cause": rule["root_cause"],
            "recommendation": rule["recommendation"],
            "analysis_type": "rule_based",
            "confidence": confidence,
            "category": best_category,
            "evidence": matched_keywords[best_category],
            "evidence_details": evidence_details[best_category],
            "matching_log_count": matched_log_count,
            "related_log_count": len(log_messages),
            "category_scores": scores
        }
