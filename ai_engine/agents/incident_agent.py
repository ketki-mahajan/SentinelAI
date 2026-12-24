
from ai_engine.classification.classifier import IncidentClassifier
from ai_engine.priority.scorer import IncidentPriorityScorer
from ai_engine.root_cause.analyzer import RootCauseAnalyzer
from ai_engine.correlation.correlator import IncidentCorrelationEngine
from ai_engine.recommendations.engine import IncidentRecommendationEngine
from ai_engine.rag.retriever import RAGRetriever
from ai_engine.llm.ollama_client import OllamaClient


class IncidentOrchestrationAgent:

    def __init__(self):
        self.classifier = IncidentClassifier()
        self.priority_scorer = IncidentPriorityScorer()
        self.root_cause_analyzer = RootCauseAnalyzer()
        self.correlation_engine = IncidentCorrelationEngine()
        self.recommendation_engine = IncidentRecommendationEngine()
        self.rag_retriever = RAGRetriever()
        self.llm_client = OllamaClient()

    @staticmethod
    def _get_value(item, key, default=""):
        """Safely read a value from a dictionary or object."""

        if isinstance(item, dict):
            return item.get(key, default)

        return getattr(item, key, default)

    def _build_llm_prompt(
        self,
        incident,
        related_logs,
        classification,
        priority_analysis,
        root_cause_analysis,
        retrieved_knowledge
    ):
        """Build an evidence-grounded incident investigation prompt."""

        incident_details = {
            "incident_id": self._get_value(incident, "id"),
            "title": self._get_value(incident, "title"),
            "description": self._get_value(incident, "description"),
            "severity": self._get_value(incident, "severity"),
            "affected_service": self._get_value(
                incident, "service_name"
            ),
            "incident_category": classification.get("category"),
            "classification_confidence": classification.get("confidence"),
            "priority": priority_analysis.get("priority"),
            "priority_score": priority_analysis.get("priority_score")
        }

        log_details = []

        for log in (related_logs or [])[:15]:
            log_details.append({
                "log_id": self._get_value(log, "id", None),
                "level": self._get_value(log, "level"),
                "service": self._get_value(log, "service_name"),
                "message": self._get_value(log, "message"),
                "timestamp": str(
                    self._get_value(log, "timestamp", "")
                )
            })

        knowledge_details = []

        for item in (retrieved_knowledge or [])[:3]:
            knowledge_details.append({
                "category": item.get("category", ""),
                "problem": item.get("problem", ""),
                "root_cause": item.get("root_cause", ""),
                "relevance_score": item.get("relevance_score", "")
            })

        rule_based_root_cause = root_cause_analysis.get(
            "root_cause", ""
        )

        root_cause_category = root_cause_analysis.get(
            "category", "UNKNOWN"
        )

        prompt = f"""
You are SentinelAI, an evidence-driven production incident
investigation assistant.

Your primary responsibility is accurate technical analysis.
Evidence quality is more important than confidence or detail.

========================
INCIDENT DETAILS
========================

{incident_details}

========================
SUPPLIED APPLICATION LOGS
========================

{log_details}

IMPORTANT:
Each log_id is the actual database ID of that application log.
Use these IDs when referring to logs.
Never create temporary log reference numbers.

========================
RULE-BASED ROOT CAUSE ANALYSIS
========================

{rule_based_root_cause}

Root cause category:
{root_cause_category}

IMPORTANT:
This is a rule-based hypothesis, not independently verified proof.

========================
RETRIEVED TECHNICAL KNOWLEDGE
========================

{knowledge_details}

IMPORTANT:
RAG content is general technical reference material.
It is not evidence that a particular event occurred in this incident.

========================
STRICT EVIDENCE RULES
========================

1. CONFIRMED FACTS

- Use only the supplied incident record and application logs.
- Preserve the exact meaning of every supplied log message.
- An application log proves that the message was recorded.
  It does not independently prove that the statement in the
  message is completely accurate.
- For example, a log saying "payment system completely unavailable"
  means that the application recorded an unavailability claim.
  Do not present complete service unavailability as independently
  verified without supporting evidence.
- A transaction failure does not automatically mean a complete
  payment service outage.
- A payment processing failure does not automatically mean
  a payment gateway failure.
- Never assume all customers or transactions are affected.
- Never invent metrics, events, log messages, or service names.

2. ROOT CAUSE ANALYSIS

- Distinguish the incident category from the suspected root cause.
- A PAYMENT incident may have a DATABASE-related cause.
- Rule-based analysis provides hypotheses, not proof.
- RAG provides troubleshooting guidance, not incident-specific proof.
- Similarity scores are relevance scores, not probabilities.
- Connection pool exhaustion must not be called confirmed unless
  the supplied evidence directly establishes it.
- Slow database queries must not be called confirmed unless
  the supplied evidence directly establishes them.
- Do not create multiple hypotheses just to fill the response.
- If evidence is insufficient, write:
  "Insufficient evidence to confirm the root cause."

3. LOG REFERENCES

- Use the actual supplied database log_id.
- Never use invented sequential log references.
- Never refer to a log ID that was not supplied.
- Quote or accurately summarize the actual message.
- Do not claim a log contains information that it does not contain.
- Distinguish duplicate messages from independent evidence.
- Do not treat unrelated successful events as failure evidence.

4. SAFE INVESTIGATION

- Start with read-only investigation.
- Verify the affected service and scope.
- Inspect relevant application and database logs.
- Check database connectivity and connection pool metrics.
- Review query performance and timeout configuration when relevant.
- Identify the actual failure point before suggesting remediation.
- Do not automatically recommend restarting or terminating
  production resources.
- Never claim a suggested action has already been executed.
- Never claim that the incident has been resolved without verification.

5. PRIORITY AND IMPACT

- Preserve the supplied severity and priority.
- Do not independently change severity or priority.
- Never invent downtime, financial losses, customer impact,
  transaction counts, or service availability.
- Clearly identify unavailable information.

========================
REQUIRED RESPONSE FORMAT
========================

## 1. INCIDENT EXPLANATION

Explain the incident using confirmed information.

Include:
- Incident title and category.
- Affected service, if available.
- What the incident record and logs actually establish.
- What remains unverified.

Do not present the incident title as proof of the technical cause.

## 2. POSSIBLE ROOT CAUSES

List only relevant technical hypotheses.

For each include:
- Possible cause.
- Supporting evidence, if available.
- What remains unverified.

Do not present hypotheses as confirmed root causes.

## 3. EVIDENCE

Separate into:

**Confirmed incident details**
- Information recorded in the incident record.

**Application log evidence**
- Actual log IDs and their supplied messages.
- Explain that log statements are recorded claims,
  not necessarily independently verified facts.

**Retrieved technical knowledge**
- General RAG guidance, not incident-specific proof.

## 4. IMMEDIATE INVESTIGATION

Provide ordered and practical read-only checks.
Only include checks relevant to the supplied evidence.

## 5. PREVENTION

Suggest relevant monitoring, alerting, testing,
and engineering improvements.

Separate general recommendations from confirmed fixes.

## 6. CONFIDENCE AND LIMITATIONS

State:
- Directly confirmed information.
- Most plausible technical hypothesis.
- Missing evidence.
- Additional checks required.
- Supplied severity and priority.

Use clear, concise, professional technical language.

Do not exaggerate impact.
Do not fabricate evidence.
Do not claim an action was executed.
Do not claim the issue was resolved.

Return exactly the six requested sections.
"""

        return prompt

    def process_incident(self, incident, related_logs, all_incidents):

        try:

            # 1. Incident classification
            classification = self.classifier.classify(
                incident.title,
                incident.description or ""
            )

            category = classification["category"]

            # 2. Priority scoring
            priority_analysis = self.priority_scorer.calculate_priority(
                incident.severity,
                category,
                classification["confidence"]
            )

            # 3. Rule-based root cause analysis
            root_cause_analysis = self.root_cause_analyzer.analyze(
                incident,
                related_logs
            )

            root_cause = root_cause_analysis.get("root_cause", "")

            # 4. Semantic RAG retrieval
            rag_query = " ".join([
                incident.title or "",
                incident.description or "",
                category,
                root_cause
            ])

            retrieved_knowledge = self.rag_retriever.retrieve(
                rag_query,
                top_k=3
            )

            # 5. Related incident correlation
            correlation = self.correlation_engine.find_related_incidents(
                incident,
                all_incidents
            )

            # 6. Recommendation engine
            recommendations = self.recommendation_engine.generate_recommendations(
                category=category,
                severity=incident.severity,
                priority=priority_analysis["priority"],
                root_cause=root_cause
            )

            # 7. LLM-powered investigation
            llm_analysis = {
                "status": "unavailable",
                "model": "llama3.2:3b",
                "response": None
            }

            try:

                prompt = self._build_llm_prompt(
                    incident=incident,
                    related_logs=related_logs,
                    classification=classification,
                    priority_analysis=priority_analysis,
                    root_cause_analysis=root_cause_analysis,
                    retrieved_knowledge=retrieved_knowledge
                )

                result = self.llm_client.generate(
                    prompt=prompt,
                    system=(
                        "You are SentinelAI, a careful production "
                        "incident investigation assistant. "
                        "Treat application logs as recorded claims, "
                        "not automatically verified facts. "
                        "Use actual database log IDs. "
                        "Separate confirmed evidence from hypotheses "
                        "and general technical knowledge. "
                        "Never invent evidence, metrics, or impact. "
                        "Never exaggerate service failures. "
                        "Recommend safe investigation before remediation."
                    ),
                    temperature=0.1
                )

                llm_analysis = {
                    "status": "completed",
                    "model": result.get("model", "llama3.2:3b"),
                    "response": result.get("response", "")
                }

            except Exception as llm_error:

                llm_analysis = {
                    "status": "unavailable",
                    "model": "llama3.2:3b",
                    "response": None,
                    "error": str(llm_error)
                }

            root_cause_analysis["llm_analysis"] = llm_analysis

            return {
                "agent": "IncidentOrchestrationAgent",
                "incident_id": incident.id,
                "workflow_status": "completed",
                "classification": classification,
                "priority_analysis": priority_analysis,
                "root_cause_analysis": root_cause_analysis,
                "rag_analysis": {
                    "retrieval_status": "completed",
                    "retrieved_count": len(retrieved_knowledge),
                    "knowledge": retrieved_knowledge
                },
                "correlation": correlation,
                "recommendations": recommendations,
                "llm_analysis": llm_analysis
            }

        except Exception as error:

            return {
                "agent": "IncidentOrchestrationAgent",
                "incident_id": getattr(incident, "id", None),
                "workflow_status": "failed",
                "error": str(error)
            }
