
import re


class IncidentCorrelationEngine:

    def __init__(self):

        self.stop_words = {
            "the", "a", "an", "is", "are", "was", "were",
            "and", "or", "to", "of", "in", "on", "for",
            "with", "from", "by", "at", "this", "that",
            "it", "has", "have", "had", "due", "may",
            "be", "been", "service", "incident", "failed",
            "failure", "error", "detected", "system"
        }

        self.similarity_threshold = 35.0

    def _tokenize(self, text):

        words = re.findall(
            r"[a-zA-Z0-9]+",
            (text or "").lower()
        )

        return {
            word
            for word in words
            if word not in self.stop_words and len(word) > 2
        }

    def _calculate_similarity(self, incident, candidate):

        incident_text = (
            f"{incident.title or ''} "
            f"{incident.description or ''}"
        )

        candidate_text = (
            f"{candidate.title or ''} "
            f"{candidate.description or ''}"
        )

        incident_words = self._tokenize(incident_text)
        candidate_words = self._tokenize(candidate_text)

        common_words = incident_words.intersection(
            candidate_words
        )

        all_words = incident_words.union(
            candidate_words
        )

        if all_words:
            text_similarity = (
                len(common_words) / len(all_words)
            )
        else:
            text_similarity = 0.0

        incident_service = (
            (incident.service_name or "").strip().lower()
        )

        candidate_service = (
            (candidate.service_name or "").strip().lower()
        )

        service_match = (
            bool(incident_service)
            and incident_service == candidate_service
        )

        incident_category = (
            (incident.category or "").strip().upper()
        )

        candidate_category = (
            (candidate.category or "").strip().upper()
        )

        category_match = (
            bool(incident_category)
            and incident_category == candidate_category
        )

        text_score = text_similarity * 50

        service_score = 30 if service_match else 0

        category_score = 20 if category_match else 0

        total_score = (
            text_score
            + service_score
            + category_score
        )

        return {
            "similarity_score": round(
                min(total_score, 100), 2
            ),
            "text_similarity": round(
                text_similarity * 100, 2
            ),
            "service_match": service_match,
            "category_match": category_match,
            "common_keywords": sorted(common_words)
        }

    def find_related_incidents(
        self,
        incident,
        all_incidents
    ):

        related_incidents = []

        for candidate in all_incidents:

            if candidate.id == incident.id:
                continue

            similarity = self._calculate_similarity(
                incident,
                candidate
            )

            score = similarity["similarity_score"]

            if score >= self.similarity_threshold:

                related_incidents.append({
                    "incident_id": candidate.id,
                    "title": candidate.title,
                    "service_name": candidate.service_name,
                    "category": candidate.category,
                    "severity": candidate.severity,
                    "status": candidate.status,
                    "similarity_score": score,
                    "text_similarity": similarity[
                        "text_similarity"
                    ],
                    "service_match": similarity[
                        "service_match"
                    ],
                    "category_match": similarity[
                        "category_match"
                    ],
                    "common_keywords": similarity[
                        "common_keywords"
                    ]
                })

        related_incidents.sort(
            key=lambda item: item["similarity_score"],
            reverse=True
        )

        return {
            "incident_id": incident.id,
            "related_incident_count": len(
                related_incidents
            ),
            "related_incidents": related_incidents,
            "similarity_threshold": self.similarity_threshold,
            "analysis_type": "weighted_rule_based_similarity"
        }
