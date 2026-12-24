
import matplotlib.pyplot as plt

contamination = [0.05, 0.10, 0.15, 0.20, 0.25]

precision = [1.00, 1.00, 1.00, 1.00, 0.875]
recall = [0.20, 0.30, 0.50, 0.60, 0.70]
f1_score = [0.3333, 0.4615, 0.6667, 0.7500, 0.7778]

plt.figure(figsize=(10, 6))

plt.plot(
    contamination,
    precision,
    marker="o",
    label="Precision"
)

plt.plot(
    contamination,
    recall,
    marker="s",
    label="Recall"
)

plt.plot(
    contamination,
    f1_score,
    marker="^",
    label="F1 Score"
)

plt.title("SentinelAI - Isolation Forest Evaluation")
plt.xlabel("Contamination Value")
plt.ylabel("Performance Score")

plt.xticks(contamination)
plt.ylim(0, 1.1)

plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    "ai_engine/anomaly_detection/evaluation_chart.png",
    dpi=300
)

plt.show()

print("Evaluation chart saved successfully.")
