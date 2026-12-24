
class IncidentRecommendationEngine:

    def __init__(self):

        self.recommendations = {

            "DATABASE": {
                "immediate_actions": [
                    "Check database server availability.",
                    "Inspect active database connections.",
                    "Identify connection pool exhaustion.",
                    "Review database timeout errors.",
                    "Inspect slow-running database queries."
                ],
                "preventive_actions": [
                    "Configure appropriate connection pool limits.",
                    "Optimize slow database queries.",
                    "Implement database health monitoring.",
                    "Configure database failover and recovery.",
                    "Establish alerts for database connection failures."
                ],
                "verification_steps": [
                    "Verify that database connections are successful.",
                    "Confirm that connection pool utilization is stable.",
                    "Check that database queries complete within expected time."
                ]
            },

            "PAYMENT": {
                "immediate_actions": [
                    "Check payment service availability.",
                    "Inspect failed payment transactions.",
                    "Verify payment gateway connectivity.",
                    "Review transaction processing logs.",
                    "Identify whether failures affect all or selected transactions."
                ],
                "preventive_actions": [
                    "Implement safe transaction retry mechanisms.",
                    "Monitor payment gateway availability.",
                    "Add transaction failure alerts.",
                    "Improve payment service error handling.",
                    "Implement transaction reconciliation monitoring."
                ],
                "verification_steps": [
                    "Verify payment gateway connectivity.",
                    "Test a controlled payment transaction.",
                    "Confirm transaction status consistency."
                ]
            },

            "API_PERFORMANCE": {
                "immediate_actions": [
                    "Inspect API response time metrics.",
                    "Identify slow API endpoints.",
                    "Check server resource utilization.",
                    "Review downstream service dependencies.",
                    "Inspect API timeout and error-rate metrics."
                ],
                "preventive_actions": [
                    "Optimize slow API operations.",
                    "Implement caching where appropriate.",
                    "Configure API performance monitoring.",
                    "Establish response-time alert thresholds.",
                    "Review API capacity and scalability."
                ],
                "verification_steps": [
                    "Measure API response times after corrective action.",
                    "Verify that error rates return to normal.",
                    "Check downstream service response times."
                ]
            },

            "AUTHENTICATION": {
                "immediate_actions": [
                    "Inspect authentication failure logs.",
                    "Validate token expiration and signing.",
                    "Review user access permissions.",
                    "Check authentication service availability.",
                    "Identify unusual login failure patterns."
                ],
                "preventive_actions": [
                    "Improve authentication monitoring.",
                    "Implement secure token management.",
                    "Review access-control policies.",
                    "Configure alerts for unusual login failures.",
                    "Regularly audit authentication configurations."
                ],
                "verification_steps": [
                    "Verify authentication service availability.",
                    "Test authorized access using a controlled account.",
                    "Confirm that access-control policies work correctly."
                ]
            },

            "NETWORK": {
                "immediate_actions": [
                    "Check network connectivity.",
                    "Verify DNS resolution.",
                    "Inspect affected service endpoints.",
                    "Review firewall and network errors.",
                    "Check connectivity to downstream services."
                ],
                "preventive_actions": [
                    "Implement network health monitoring.",
                    "Configure service availability alerts.",
                    "Review network redundancy.",
                    "Monitor downstream service connectivity.",
                    "Establish network failure detection."
                ],
                "verification_steps": [
                    "Verify connectivity to affected endpoints.",
                    "Confirm DNS resolution is successful.",
                    "Check that downstream services are reachable."
                ]
            },

            "INFRASTRUCTURE": {
                "immediate_actions": [
                    "Inspect CPU and memory utilization.",
                    "Check available disk space.",
                    "Verify container and server health.",
                    "Review recent deployment changes.",
                    "Inspect infrastructure resource utilization."
                ],
                "preventive_actions": [
                    "Configure infrastructure monitoring.",
                    "Establish resource utilization alerts.",
                    "Implement capacity planning.",
                    "Improve deployment health checks.",
                    "Review infrastructure scaling policies."
                ],
                "verification_steps": [
                    "Confirm server and container health.",
                    "Verify CPU, memory and disk utilization.",
                    "Check application availability after corrective action."
                ]
            },

            "GENERAL": {
                "immediate_actions": [
                    "Inspect application logs.",
                    "Identify the affected service.",
                    "Review recent application changes.",
                    "Collect additional diagnostic information.",
                    "Identify dependencies associated with the incident."
                ],
                "preventive_actions": [
                    "Improve application logging.",
                    "Configure service health monitoring.",
                    "Establish incident alerting.",
                    "Document investigation findings.",
                    "Review recurring incident patterns."
                ],
                "verification_steps": [
                    "Confirm that the affected service is operational.",
                    "Review application logs for recurring errors.",
                    "Monitor service health after corrective action."
                ]
            }
        }

    def generate_recommendations(
        self,
        category,
        severity,
        priority,
        root_cause=None
    ):

        category = (category or "GENERAL").upper()
        severity = (severity or "MEDIUM").upper()
        priority = (priority or "P3").upper()

        if category not in self.recommendations:
            category = "GENERAL"

        if severity not in [
            "CRITICAL", "HIGH", "MEDIUM", "LOW"
        ]:
            severity = "MEDIUM"

        if priority not in ["P1", "P2", "P3", "P4"]:
            priority = "P3"

        rule = self.recommendations[category]

        immediate_actions = list(
            rule["immediate_actions"]
        )

        preventive_actions = list(
            rule["preventive_actions"]
        )

        verification_steps = list(
            rule["verification_steps"]
        )

        if severity == "CRITICAL" or priority == "P1":

            urgency = "URGENT"

            immediate_actions.insert(
                0,
                "Escalate the incident immediately to the responsible engineering team."
            )

            immediate_actions.append(
                "Verify service recovery before closing the incident."
            )

        elif severity == "HIGH" or priority == "P2":

            urgency = "HIGH"

            immediate_actions.insert(
                0,
                "Prioritize investigation and closely monitor service health."
            )

        else:

            urgency = "NORMAL"

        root_cause_summary = (
            root_cause.strip()
            if isinstance(root_cause, str) and root_cause.strip()
            else (
                "Root cause analysis is not yet available. "
                "Investigate the incident before selecting a fix."
            )
        )

        root_cause_lower = root_cause_summary.lower()

        if category == "DATABASE" and (
            "connection pool" in root_cause_lower
            or "connection" in root_cause_lower
        ):

            immediate_actions.insert(
                1,
                "Investigate database connection pool usage and connection limits."
            )

        elif category == "PAYMENT" and (
            "gateway" in root_cause_lower
            or "transaction" in root_cause_lower
        ):

            immediate_actions.insert(
                1,
                "Investigate payment gateway responses and transaction failures."
            )

        elif category == "API_PERFORMANCE" and (
            "latency" in root_cause_lower
            or "response" in root_cause_lower
        ):

            immediate_actions.insert(
                1,
                "Investigate latency patterns and slow request processing."
            )

        elif category == "NETWORK" and (
            "connectivity" in root_cause_lower
            or "network" in root_cause_lower
        ):

            immediate_actions.insert(
                1,
                "Investigate network connectivity and affected service endpoints."
            )

        return {
            "category": category,
            "severity": severity,
            "priority": priority,
            "urgency": urgency,
            "root_cause": root_cause_summary,
            "immediate_actions": list(
                dict.fromkeys(immediate_actions)
            ),
            "preventive_actions": list(
                dict.fromkeys(preventive_actions)
            ),
            "verification_steps": list(
                dict.fromkeys(verification_steps)
            ),
            "analysis_type": "rule_based_recommendation"
        }
