"""Reproducible solution for CUMCM 2025 Problem C.

The pipeline intentionally keeps raw data immutable and writes every derived
dataset, diagnostic and model result below ``outputs/``.  It addresses the four
questions with patient-grouped validation so repeated measurements never leak
between training and validation sets.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.base import clone
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "附件.xlsx"
OUT = ROOT / "outputs"
FIG = OUT / "figures"
TABLE = OUT / "tables"
for directory in (FIG, TABLE):
    directory.mkdir(parents=True, exist_ok=True)

THRESHOLD = 0.04
TIME_GRID = np.arange(10.0, 29.01, 0.25)
RANDOM_STATE = 2025


def week_number(value: object) -> float:
    """Convert ``12w+3`` to decimal weeks; reject malformed values."""
    match = re.fullmatch(r"\s*(\d+)w\+(\d+)\s*", str(value))
    if not match:
        return np.nan
    week, day = map(int, match.groups())
    return week + day / 7.0 if 0 <= day <= 6 else np.nan


def canonicalize(frame: pd.DataFrame) -> pd.DataFrame:
    frame = frame.copy()
    frame.columns = [str(col).replace(" ", "").strip() for col in frame.columns]
    frame["孕周"] = frame["检测孕周"].map(week_number)
    calculated_bmi = frame["体重"] / (frame["身高"] / 100.0) ** 2
    frame["BMI重算"] = calculated_bmi
    frame["BMI来源"] = np.where(frame["孕妇BMI"].notna(), "原始", "身高体重重算")
    frame["BMI"] = frame["孕妇BMI"].fillna(calculated_bmi)
    frame["BMI不一致"] = (frame["孕妇BMI"] - calculated_bmi).abs() > 0.2
    frame["异常标签"] = frame["染色体的非整倍体"].notna().astype(int)
    return frame


def quality_filter(frame: pd.DataFrame, male: bool) -> tuple[pd.DataFrame, dict]:
    mandatory = ["孕妇代码", "孕周", "BMI", "年龄", "身高", "体重"]
    if male:
        mandatory.append("Y染色体浓度")
    valid = frame.dropna(subset=mandatory).copy()
    valid = valid[valid["孕周"].between(8, 35) & valid["BMI"].between(15, 55)]
    if male:
        valid = valid[valid["Y染色体浓度"].between(0, 0.30)]
        valid["达标"] = (valid["Y染色体浓度"] >= THRESHOLD).astype(int)
    report = {
        "raw_rows": int(len(frame)), "kept_rows": int(len(valid)),
        "removed_rows": int(len(frame) - len(valid)),
        "women": int(valid["孕妇代码"].nunique()),
        "bmi_recalculated": int((valid["BMI来源"] == "身高体重重算").sum()),
        "bmi_inconsistent": int(valid["BMI不一致"].sum()),
    }
    return valid.sort_values(["孕妇代码", "孕周"]), report


def kaplan_meier(event: np.ndarray, censor: np.ndarray, grid: np.ndarray) -> np.ndarray:
    """Estimated P(event time <= t), retaining right-censored women."""
    survival = 1.0
    result = []
    for time in grid:
        at_risk = np.sum(np.minimum(event, censor) >= time)
        deaths = np.sum((event == time) & (event <= censor))
        if at_risk:
            survival *= 1.0 - deaths / at_risk
        result.append(1.0 - survival)
    return np.asarray(result)


def patient_summary(male: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for patient, group in male.groupby("孕妇代码", sort=False):
        group = group.sort_values("孕周")
        hits = group.loc[group["达标"] == 1, "孕周"]
        event = float(hits.iloc[0]) if len(hits) else np.nan
        first = group.iloc[0]
        rows.append({
            "孕妇代码": patient, "BMI": group["BMI"].median(), "年龄": group["年龄"].median(),
            "身高": group["身高"].median(), "体重": group["体重"].median(),
            "IVF妊娠": int(str(first["IVF妊娠"]).strip() in {"是", "1", "True"}),
            "怀孕次数": group["怀孕次数"].median(), "生产次数": group["生产次数"].median(),
            "首次观察": group["孕周"].min(), "末次观察": group["孕周"].max(),
            "首次达标": event, "已达标": int(not np.isnan(event)), "检测次数": len(group),
        })
    return pd.DataFrame(rows)


def q1_marginal_model(male: pd.DataFrame) -> dict:
    """GEE accounts for within-woman correlation in repeated Y measurements."""
    y = np.clip(male["Y染色体浓度"].to_numpy(), 1e-4, 1 - 1e-4)
    response = np.log(y / (1 - y))
    x = male[["孕周", "BMI", "年龄", "身高", "体重"]].copy()
    x["孕周平方"] = x["孕周"] ** 2
    x = sm.add_constant(x)
    fitted = sm.GEE(response, x, groups=male["孕妇代码"], family=sm.families.Gaussian()).fit()
    table = pd.DataFrame({"estimate": fitted.params, "robust_se": fitted.bse, "p_value": fitted.pvalues})
    table.to_csv(TABLE / "q1_gee_coefficients.csv", encoding="utf-8-sig")
    return {"n_records": int(len(male)), "n_women": int(male["孕妇代码"].nunique()),
            "qic": float(fitted.qic()[0]) if hasattr(fitted, "qic") else None,
            "coefficients": table.round(6).to_dict(orient="index")}


def segment_bmi(person: pd.DataFrame, groups: int = 3) -> pd.DataFrame:
    """Exact dynamic-programming partition of one-dimensional BMI into K intervals."""
    data = person.sort_values("BMI").reset_index(drop=True).copy()
    x = data["BMI"].to_numpy()
    n = len(data)
    prefix, prefix2 = np.r_[0, np.cumsum(x)], np.r_[0, np.cumsum(x * x)]
    def cost(i: int, j: int) -> float:
        count = j - i
        return prefix2[j] - prefix2[i] ** 2 / count
    dp = np.full((groups + 1, n + 1), np.inf); split = np.zeros((groups + 1, n + 1), dtype=int)
    dp[0, 0] = 0.0
    for k in range(1, groups + 1):
        for j in range(k, n + 1):
            choices = [dp[k - 1, i] + cost(i, j) for i in range(k - 1, j)]
            pos = int(np.argmin(choices)) + k - 1
            dp[k, j], split[k, j] = choices[pos - (k - 1)], pos
    boundaries = []; j = n
    for k in range(groups, 0, -1): boundaries.append((split[k, j], j)); j = split[k, j]
    for label, (left, right) in enumerate(reversed(boundaries), 1): data.loc[left:right - 1, "BMI组"] = label
    return data


def q2_global_optimization(person: pd.DataFrame) -> pd.DataFrame:
    grouped = segment_bmi(person)
    rows = []
    plt.figure(figsize=(8, 5))
    for label, group in grouped.groupby("BMI组"):
        event = group["首次达标"].fillna(np.inf).to_numpy()
        censor = group["末次观察"].to_numpy()
        curve = kaplan_meier(event, censor, TIME_GRID)
        feasible = np.flatnonzero(curve >= 0.95)
        t_star = float(TIME_GRID[feasible[0]]) if len(feasible) else float(TIME_GRID[-1])
        probability = float(curve[feasible[0]]) if len(feasible) else float(curve[-1])
        rows.append({"BMI组": int(label), "样本量": int(len(group)), "BMI下界": float(group.BMI.min()),
                     "BMI上界": float(group.BMI.max()), "推荐周数": t_star, "达标概率": probability,
                     "95%可行": bool(len(feasible))})
        plt.step(TIME_GRID, curve, where="post", label=f"组{int(label)}")
        plt.axvline(t_star, color="grey", alpha=.22)
    plt.axhline(.95, color="black", ls="--", lw=1, label="95% 约束")
    plt.xlabel("检测孕周"); plt.ylabel("Kaplan-Meier 达标概率"); plt.legend(); plt.tight_layout()
    plt.savefig(FIG / "q2_survival_curves.png", dpi=220); plt.close()
    result = pd.DataFrame(rows)
    result.to_csv(TABLE / "q2_bmi_time_optimization.csv", index=False, encoding="utf-8-sig")
    return result


@dataclass
class Candidate:
    name: str
    estimator: object


def grouped_oof(frame: pd.DataFrame, features: list[str], target: str, candidates: list[Candidate]) -> tuple[Candidate, np.ndarray, dict]:
    groups = frame["孕妇代码"].to_numpy(); y = frame[target].to_numpy(); x = frame[features]
    cv = GroupKFold(n_splits=5); scores = {}; best_pred = None; best = None
    for candidate in candidates:
        pred = np.zeros(len(frame))
        for train, test in cv.split(x, y, groups):
            model = clone(candidate.estimator).fit(x.iloc[train], y[train])
            pred[test] = model.predict_proba(x.iloc[test])[:, 1]
        metrics = {"auc": float(roc_auc_score(y, pred)), "ap": float(average_precision_score(y, pred)),
                   "brier": float(brier_score_loss(y, pred))}
        scores[candidate.name] = metrics
        if best is None or metrics["brier"] < scores[best.name]["brier"]:
            best, best_pred = candidate, pred
    return best, best_pred, scores


def q3_personalized_model(male: pd.DataFrame, person: pd.DataFrame) -> dict:
    # A row represents the decision before drawing blood: no laboratory outcome features are used.
    model_frame = male[["孕妇代码", "孕周", "BMI", "年龄", "身高", "体重", "怀孕次数", "生产次数", "IVF妊娠", "达标"]].dropna().copy()
    features = ["孕周", "BMI", "年龄", "身高", "体重", "怀孕次数", "生产次数", "IVF妊娠"]
    candidates = [
        Candidate("logistic", Pipeline([("scale", StandardScaler()), ("model", LogisticRegression(max_iter=3000, class_weight="balanced"))])),
        Candidate("hist_gradient", HistGradientBoostingClassifier(max_iter=250, max_leaf_nodes=12, l2_regularization=1.0, random_state=RANDOM_STATE)),
        Candidate("random_forest", RandomForestClassifier(n_estimators=500, min_samples_leaf=8, class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1)),
    ]
    chosen, _, metrics = grouped_oof(model_frame, features, "达标", candidates)
    final = clone(chosen.estimator).fit(model_frame[features], model_frame["达标"])
    recommendations = []
    for _, row in person.iterrows():
        base = {feature: row[feature] for feature in features if feature != "孕周"}
        grid = pd.DataFrame([{**base, "孕周": time} for time in TIME_GRID])[features]
        probabilities = final.predict_proba(grid)[:, 1]
        hit = np.flatnonzero(probabilities >= .95)
        idx = int(hit[0]) if len(hit) else len(TIME_GRID) - 1
        recommendations.append({"孕妇代码": row["孕妇代码"], "建议周数": float(TIME_GRID[idx]),
                                "预测达标概率": float(probabilities[idx]), "达到95%": bool(len(hit))})
    rec = pd.DataFrame(recommendations)
    rec.to_csv(TABLE / "q3_personalized_recommendations.csv", index=False, encoding="utf-8-sig")
    (TABLE / "q3_model_comparison.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"selected_model": chosen.name, "grouped_cv": metrics, "recommendation_summary": rec.describe(include="all").to_dict()}


def q4_female_classifier(female: pd.DataFrame) -> dict:
    # The health column is constant; aneuploidy is therefore the only valid label.
    features = ["13号染色体的Z值", "18号染色体的Z值", "21号染色体的Z值", "X染色体的Z值",
                "GC含量", "13号染色体的GC含量", "18号染色体的GC含量", "21号染色体的GC含量",
                "被过滤掉读段数的比例", "孕周", "BMI"]
    frame = female.dropna(subset=features).copy()
    candidates = [
        Candidate("logistic", Pipeline([("scale", StandardScaler()), ("model", LogisticRegression(max_iter=3000, class_weight="balanced"))])),
        Candidate("hist_gradient", HistGradientBoostingClassifier(max_iter=250, max_leaf_nodes=10, l2_regularization=2.0, random_state=RANDOM_STATE)),
        Candidate("random_forest", RandomForestClassifier(n_estimators=600, min_samples_leaf=4, class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1)),
    ]
    chosen, prediction, metrics = grouped_oof(frame, features, "异常标签", candidates)
    y = frame["异常标签"].to_numpy()
    thresholds = np.linspace(.01, .99, 99)
    costs = [10 * np.sum((prediction < threshold) & (y == 1)) + np.sum((prediction >= threshold) & (y == 0)) for threshold in thresholds]
    cutoff = float(thresholds[int(np.argmin(costs))])
    decision = prediction >= cutoff
    confusion = {"TP": int(np.sum(decision & (y == 1))), "FP": int(np.sum(decision & (y == 0))),
                 "TN": int(np.sum(~decision & (y == 0))), "FN": int(np.sum(~decision & (y == 1)))}
    final = clone(chosen.estimator).fit(frame[features], y)
    artifact = {"selected_model": chosen.name, "grouped_cv": metrics, "threshold": cutoff,
                "false_negative_cost": 10, "false_positive_cost": 1, "confusion": confusion,
                "n": int(len(frame)), "abnormal_n": int(y.sum())}
    (TABLE / "q4_classifier_report.json").write_text(json.dumps(artifact, ensure_ascii=False, indent=2), encoding="utf-8")
    return artifact


def main() -> None:
    if not RAW.exists():
        raise FileNotFoundError(f"Missing raw workbook: {RAW}")
    male_raw = canonicalize(pd.read_excel(RAW, sheet_name="男胎检测数据"))
    female_raw = canonicalize(pd.read_excel(RAW, sheet_name="女胎检测数据"))
    male, male_quality = quality_filter(male_raw, male=True)
    female, female_quality = quality_filter(female_raw, male=False)
    male.to_csv(TABLE / "male_analysis_dataset.csv", index=False, encoding="utf-8-sig")
    female.to_csv(TABLE / "female_analysis_dataset.csv", index=False, encoding="utf-8-sig")
    person = patient_summary(male); person.to_csv(TABLE / "male_patient_dataset.csv", index=False, encoding="utf-8-sig")
    result = {"data_quality": {"male": male_quality, "female": female_quality},
              "question1": q1_marginal_model(male),
              "question2": q2_global_optimization(person).to_dict(orient="records"),
              "question3": q3_personalized_model(male, person),
              "question4": q4_female_classifier(female)}
    (OUT / "RESULTS_REPORT.json").write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
