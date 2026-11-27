#!/usr/bin/env python3
"""
CUMCM2025 C题 四问重做（科学版）
1) 人级标签：预测孕妇在指定孕周前是否达标（非当前记录是否已达标）
2) 统一K-means分组 + 最优时点 + 高BMI复查策略
3) 达标时间：分位数回归 + 分周达标概率曲线（放弃硬刷R²）
4) 女胎：相对男胎提前Δ周敏感性（删除错误覆盖率）
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import GradientBoostingClassifier, GradientBoostingRegressor, RandomForestClassifier
from sklearn.linear_model import LogisticRegression, QuantileRegressor
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    mean_absolute_error,
    r2_score,
    roc_auc_score,
    silhouette_score,
)
from sklearn.model_selection import KFold, StratifiedKFold, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import warnings

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RES = ROOT / "results"
FIG = ROOT / "figures"
for p in [
    RES / "problem1",
    RES / "problem2",
    RES / "problem3",
    RES / "problem4",
    FIG / "problem1",
    FIG / "problem2",
    FIG / "problem3",
    FIG / "problem4",
]:
    p.mkdir(parents=True, exist_ok=True)


def parse_week(s):
    if pd.isna(s):
        return np.nan
    s = str(s)
    if "w+" in s:
        a, b = s.split("w+")
        return float(a) + float(b) / 7.0
    if s.endswith("w"):
        return float(s[:-1])
    try:
        return float(s)
    except Exception:
        return np.nan


def save_json(path: Path, obj):
    def conv(o):
        if isinstance(o, (np.floating, np.float32, np.float64)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, dict):
            return {k: conv(v) for k, v in o.items()}
        if isinstance(o, list):
            return [conv(v) for v in o]
        return o

    path.write_text(json.dumps(conv(obj), ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    print("=" * 72)
    print("四问重做开始")
    print("=" * 72)

    # ---------- 数据 ----------
    male = pd.read_csv(DATA / "male_cleaned.csv")
    female = pd.read_csv(DATA / "female_cleaned.csv")
    if "孕周_数值" not in male.columns:
        male["孕周_数值"] = male["检测孕周"].map(parse_week)
    if "孕周_数值" not in female.columns:
        female["孕周_数值"] = female["检测孕周"].map(parse_week)

    male = male.dropna(subset=["孕妇代码", "孕周_数值", "孕妇BMI", "Y染色体浓度"]).copy()
    female = female.dropna(subset=["孕妇代码", "孕周_数值", "孕妇BMI"]).copy()

    # 人级静态特征（取该孕妇各次检测的中位数，避免用“检测时”动态信息泄漏）
    person = (
        male.groupby("孕妇代码")
        .agg(
            年龄=("年龄", "median"),
            身高=("身高", "median"),
            体重=("体重", "median"),
            BMI=("孕妇BMI", "median"),
            检测次数=("孕周_数值", "count"),
            最早孕周=("孕周_数值", "min"),
            最晚孕周=("孕周_数值", "max"),
        )
        .reset_index()
    )

    # 首次达标时间
    hit = male[male["Y染色体浓度"] >= 0.04].groupby("孕妇代码")["孕周_数值"].min()
    person["达标时间"] = person["孕妇代码"].map(hit)
    person["是否曾达标"] = person["达标时间"].notna().astype(int)

    # 对从未观测到达标者：用最晚观测孕周作右删失下界（分析时单独标注）
    person["删失"] = person["达标时间"].isna().astype(int)
    person["分析用达标时间"] = person["达标时间"].fillna(person["最晚孕周"])

    # 仅对“有明确首次达标时间”的孕妇做分组优化（问题2核心样本）
    known = person[person["是否曾达标"] == 1].copy()
    print(f"男胎记录 {len(male)} | 孕妇 {len(person)} | 明确达标孕妇 {len(known)}")

    # ---------- 问题2：统一K-means ----------
    print("\n[问题2] 统一K-means与最优时点")
    Xb = known[["BMI"]].values
    sil = {}
    for k in range(2, 7):
        lab = KMeans(n_clusters=k, random_state=42, n_init=20).fit_predict(Xb)
        sil[k] = silhouette_score(Xb, lab)
    k_best = max(sil, key=sil.get)
    # 业务上优先K=3（可解释），若轮廓很接近最优也可用3
    k_use = 3 if sil[3] >= 0.9 * sil[k_best] else k_best
    km = KMeans(n_clusters=k_use, random_state=42, n_init=20)
    known["cluster"] = km.fit_predict(Xb)
    # 按BMI中心排序编号
    centers = known.groupby("cluster")["BMI"].mean().sort_values()
    remap = {old: i for i, old in enumerate(centers.index)}
    known["组别"] = known["cluster"].map(remap)

    def risk_weight(w):
        if w <= 12:
            return 1
        if w < 28:
            return 3
        return 10

    def optimize_group(gdf, thr=0.95, t_grid=None):
        """最早使达标率>=thr 的时点；并记录曲线。"""
        if t_grid is None:
            t_grid = np.arange(12.0, 28.5, 0.5)
        times = np.sort(gdf["达标时间"].values)
        curve = []
        best = None
        for t in t_grid:
            rate = float(np.mean(times <= t))
            risk = float(sum(risk_weight(w) for w in times if w > t))
            row = {"t": float(t), "rate": rate, "risk": risk}
            curve.append(row)
            if rate + 1e-12 >= thr and best is None:
                best = {**row, "feasible": True}
        if best is None:
            # 不可行：取最大达标率对应最早时点
            best_row = max(curve, key=lambda r: (r["rate"], -r["t"]))
            best = {**best_row, "feasible": False}
        return best, curve

    groups = []
    for g in sorted(known["组别"].unique()):
        gdf = known[known["组别"] == g]
        best95, curve = optimize_group(gdf, thr=0.95)
        best90, _ = optimize_group(gdf, thr=0.90)
        # 高BMI组若95%不可行或时点过晚，给复查策略
        bmi_lo, bmi_hi = float(gdf["BMI"].min()), float(gdf["BMI"].max())
        recheck = None
        if (not best95["feasible"]) or bmi_lo >= 35:
            # 首检：在风险可控下尽量高达标；复查：尽量>=95%
            first, _ = optimize_group(gdf, thr=0.90)
            # 复查时点：95%分位或27周取较小可达标者
            q95 = float(np.quantile(gdf["达标时间"], 0.95))
            t2 = min(28.0, max(first["t"] + 2.0, np.ceil(q95 * 2) / 2))
            rate2 = float(np.mean(gdf["达标时间"] <= t2))
            recheck = {
                "first_t": first["t"],
                "first_rate": first["rate"],
                "recheck_t": float(t2),
                "recheck_rate": rate2,
            }
        item = {
            "group": int(g + 1),
            "n": int(len(gdf)),
            "bmi_min": bmi_lo,
            "bmi_max": bmi_hi,
            "bmi_mean": float(gdf["BMI"].mean()),
            "comp_mean": float(gdf["达标时间"].mean()),
            "comp_std": float(gdf["达标时间"].std()),
            "best_t_95": best95["t"],
            "rate_95": best95["rate"],
            "risk_95": best95["risk"],
            "feasible_95": bool(best95["feasible"]),
            "best_t_90": best90["t"],
            "rate_90": best90["rate"],
            "recheck": recheck,
            "curve": curve,
        }
        groups.append(item)
        print(
            f"  组{g+1}: n={item['n']} BMI[{bmi_lo:.1f},{bmi_hi:.1f}] "
            f"t95={item['best_t_95']:.1f} rate={item['rate_95']:.1%} feas={item['feasible_95']}"
        )

    # 图：风险-达标曲线
    fig, ax = plt.subplots(figsize=(8, 5))
    for item in groups:
        ts = [c["t"] for c in item["curve"]]
        rs = [c["rate"] for c in item["curve"]]
        ax.plot(ts, rs, label=f"G{item['group']}")
        ax.scatter([item["best_t_95"]], [item["rate_95"]], s=40)
    ax.axhline(0.95, ls="--", c="gray", lw=1)
    ax.set_xlabel("NIPT week")
    ax.set_ylabel("Compliance rate")
    ax.set_title("Problem2: compliance vs time by BMI group")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG / "problem2" / "rebuild_compliance_curves.pdf")
    plt.close(fig)

    p2 = {
        "method": "KMeans on person-level BMI + risk-minimizing timepoint under compliance threshold",
        "k_candidates_silhouette": sil,
        "k_used": int(k_use),
        "k_silhouette_best": int(k_best),
        "groups": groups,
        "notes": [
            "仅使用明确观测到Y>=4%的孕妇计算首次达标时间",
            "最优时点：在达标率阈值下最小化未达标风险，其次更早",
            "高BMI或95%不可行时给出首检+复查",
        ],
    }
    save_json(RES / "problem2" / "rebuild.json", p2)
    known.to_csv(DATA / "person_compliance_grouped.csv", index=False, encoding="utf-8-sig")

    # ---------- 问题1：人级、指定时点前是否达标 ----------
    print("\n[问题1] 人级达标概率模型")
    # 目标时点集合：用问题2各组推荐时点 + 统一20/23/25
    target_weeks = sorted(
        set([20.0, 23.0, 24.0, 25.0] + [g["best_t_95"] for g in groups] + [g["best_t_90"] for g in groups])
    )

    # 特征仅基线人级信息（不含检测孕周，避免泄漏）
    def build_person_X(df_person: pd.DataFrame) -> pd.DataFrame:
        X = df_person[["年龄", "身高", "体重", "BMI"]].copy()
        X["BSA"] = 0.007184 * (X["身高"] ** 0.725) * (X["体重"] ** 0.425)
        X["inv_wt"] = 1.0 / (X["体重"] + 0.1)
        X["BMI2"] = X["BMI"] ** 2
        X["BMI_age"] = X["BMI"] * X["年龄"]
        return X.dropna()

    # 对每个目标周T：标签= 是否在T前达标
    # 处理删失：若从未观测达标且最晚孕周<T，则该样本对该T不可判定，剔除
    p1_results = {
        "targets": {},
        "feature_cols": ["年龄", "身高", "体重", "BMI", "BSA", "inv_wt", "BMI2", "BMI_age"],
    }

    def eval_clf(X, y, groups_id):
        pipe = Pipeline(
            [
                ("sc", StandardScaler()),
                (
                    "clf",
                    GradientBoostingClassifier(
                        random_state=42,
                        n_estimators=200,
                        max_depth=2,
                        learning_rate=0.05,
                        subsample=0.9,
                    ),
                ),
            ]
        )
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        try:
            proba = cross_val_predict(pipe, X, y, cv=cv, method="predict_proba")[:, 1]
            pred = (proba >= 0.5).astype(int)
            auc = roc_auc_score(y, proba)
            acc = accuracy_score(y, pred)
            brier = brier_score_loss(y, proba)
            maj = max(y.mean(), 1 - y.mean())
            return {
                "auc": float(auc),
                "acc": float(acc),
                "brier": float(brier),
                "majority_acc": float(maj),
                "n": int(len(y)),
                "pos_rate": float(y.mean()),
            }
        except Exception as e:
            return {"error": str(e), "n": int(len(y))}

    def eval_logit(X, y):
        pipe = Pipeline(
            [
                ("sc", StandardScaler()),
                ("clf", LogisticRegression(max_iter=2000, class_weight="balanced")),
            ]
        )
        cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
        proba = cross_val_predict(pipe, X, y, cv=cv, method="predict_proba")[:, 1]
        pred = (proba >= 0.5).astype(int)
        return {
            "auc": float(roc_auc_score(y, proba)),
            "acc": float(accuracy_score(y, pred)),
            "brier": float(brier_score_loss(y, proba)),
            "majority_acc": float(max(y.mean(), 1 - y.mean())),
            "n": int(len(y)),
            "pos_rate": float(y.mean()),
        }

    for T in target_weeks:
        rows = []
        for _, r in person.iterrows():
            if r["是否曾达标"] == 1:
                y_i = 1 if r["达标时间"] <= T else 0
                rows.append((r["孕妇代码"], y_i))
            else:
                # 删失：若最晚观测>=T仍未达标 => y=0；若最晚观测<T则不可判定
                if r["最晚孕周"] >= T:
                    rows.append((r["孕妇代码"], 0))
                else:
                    continue
        if len(rows) < 40:
            continue
        base = person.dropna(subset=["年龄", "身高", "体重", "BMI"]).set_index("孕妇代码")
        ids2, y2 = [], []
        for pid, lab in rows:
            if pid in base.index:
                ids2.append(pid)
                y2.append(lab)
        if len(ids2) < 40:
            continue
        yT = np.array(y2, dtype=int)
        XTdf = build_person_X(base.loc[ids2].reset_index())
        # 若正负样本极端，跳过
        if yT.mean() <= 0.05 or yT.mean() >= 0.95:
            # 仍记录
            p1_results["targets"][str(T)] = {
                "skipped": "class imbalance extreme",
                "pos_rate": float(yT.mean()),
                "n": int(len(yT)),
            }
            continue
        gbc = eval_clf(XTdf.values, yT, ids2)
        logit = eval_logit(XTdf.values, yT)
        p1_results["targets"][str(T)] = {"gbc": gbc, "logit": logit}
        print(
            f"  T={T:.1f}: n={gbc.get('n')} pos={gbc.get('pos_rate',0):.2f} "
            f"GBC AUC={gbc.get('auc',np.nan):.3f} Logit AUC={logit.get('auc',np.nan):.3f}"
        )

    # 选一个主报告时点：优先23周，否则AUC最高且n够大
    main_T = "23.0" if "23.0" in p1_results["targets"] and "gbc" in p1_results["targets"]["23.0"] else None
    if main_T is None:
        cands = [
            (T, v["gbc"]["auc"])
            for T, v in p1_results["targets"].items()
            if isinstance(v, dict) and "gbc" in v and "auc" in v["gbc"]
        ]
        main_T = max(cands, key=lambda x: x[1])[0] if cands else None
    p1_results["main_target_week"] = main_T
    if main_T:
        p1_results["main_metrics"] = p1_results["targets"][main_T]
    save_json(RES / "problem1" / "rebuild.json", p1_results)

    # ---------- 问题3：分位数 + 概率曲线 ----------
    print("\n[问题3] 分位数回归与达标概率曲线")
    # 用known样本
    X3 = known[["年龄", "身高", "体重", "BMI"]].copy()
    X3["BSA"] = 0.007184 * (X3["身高"] ** 0.725) * (X3["体重"] ** 0.425)
    y3 = known["达标时间"].values
    sc = StandardScaler()
    X3s = sc.fit_transform(X3.values)

    # 分位数回归 q=0.5/0.9
    q_models = {}
    q_metrics = {}
    for q in [0.5, 0.9]:
        # QuantileRegressor 在大样本慢，用GBR quantile
        gbrq = GradientBoostingRegressor(
            loss="quantile",
            alpha=q,
            n_estimators=200,
            max_depth=2,
            learning_rate=0.05,
            random_state=42,
        )
        # 简单5折手写
        kf = KFold(n_splits=5, shuffle=True, random_state=42)
        preds = np.zeros(len(y3))
        for tr, te in kf.split(X3s):
            gbrq.fit(X3s[tr], y3[tr])
            preds[te] = gbrq.predict(X3s[te])
        mae = mean_absolute_error(y3, preds)
        # pinball loss
        diff = y3 - preds
        pinball = np.mean(np.maximum(q * diff, (q - 1) * diff))
        q_metrics[str(q)] = {"mae_to_quantile_pred": float(mae), "pinball": float(pinball)}
        gbrq.fit(X3s, y3)
        q_models[q] = gbrq
        print(f"  q={q}: pinball={pinball:.3f}, MAE(vs point)={mae:.3f}")

    # 经验达标概率曲线：整体 + 按BMI组
    weeks = np.arange(12, 28.5, 0.5)
    emp = {"overall": [], "by_group": {}}
    for t in weeks:
        emp["overall"].append({"t": float(t), "rate": float(np.mean(y3 <= t))})
    for g in sorted(known["组别"].unique()):
        yy = known.loc[known["组别"] == g, "达标时间"].values
        emp["by_group"][str(int(g + 1))] = [
            {"t": float(t), "rate": float(np.mean(yy <= t))} for t in weeks
        ]

    # 多因素逻辑：在固定T上，用基线特征预测是否T前达标（与问题1一致但仅known）
    multi = {}
    for T in [16, 20, 23, 25]:
        ybin = (y3 <= T).astype(int)
        if ybin.mean() < 0.05 or ybin.mean() > 0.95:
            continue
        m = eval_logit(X3s, ybin)
        multi[str(T)] = m
        print(f"  logistic T<={T}: AUC={m['auc']:.3f}, acc={m['acc']:.3f}, maj={m['majority_acc']:.3f}")

    # 对照：直接回归达标时间（如实报告差）
    from sklearn.ensemble import RandomForestRegressor

    rf = RandomForestRegressor(n_estimators=300, max_depth=4, random_state=42, n_jobs=-1)
    pred = cross_val_predict(rf, X3s, y3, cv=5)
    reg_report = {
        "r2": float(r2_score(y3, pred)),
        "mae": float(mean_absolute_error(y3, pred)),
        "note": "如实报告：点预测R²通常很差，故主交付改为概率/分位数",
    }
    print(f"  RF point prediction: R2={reg_report['r2']:.3f}, MAE={reg_report['mae']:.3f}")

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(weeks, [r["rate"] for r in emp["overall"]], lw=2, label="overall")
    for g, arr in emp["by_group"].items():
        ax.plot(weeks, [r["rate"] for r in arr], label=f"G{g}")
    ax.axhline(0.95, ls="--", c="gray")
    ax.set_xlabel("Week")
    ax.set_ylabel("P(compliance <= week)")
    ax.set_title("Problem3: empirical compliance probability curves")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(FIG / "problem3" / "rebuild_prob_curves.pdf")
    plt.close(fig)

    p3 = {
        "point_regression": reg_report,
        "quantile_metrics": q_metrics,
        "empirical_curves": emp,
        "logistic_by_horizon": multi,
        "recommendation": "以分周达标概率曲线+分位数区间作为主结果，不以点预测R²作为成败标准",
    }
    save_json(RES / "problem3" / "rebuild.json", p3)

    # ---------- 问题4：女胎提前Δ敏感性 ----------
    print("\n[问题4] 女胎提前周数敏感性")
    # 女胎人级BMI
    fperson = (
        female.groupby("孕妇代码")
        .agg(BMI=("孕妇BMI", "median"), 年龄=("年龄", "median"), 最晚孕周=("孕周_数值", "max"))
        .reset_index()
    )

    # 用男胎分组边界：按BMI均值最近的组中心分配
    centers = np.array([g["bmi_mean"] for g in groups])
    def assign_group(bmi):
        return int(np.argmin(np.abs(centers - bmi)) + 1)

    # 男胎推荐时点（主时点）
    male_t = {g["group"]: g["best_t_95"] for g in groups}
    # 若有复查策略，女胎主推荐用首检时点更合理
    for g in groups:
        if g["recheck"]:
            male_t[g["group"]] = g["recheck"]["first_t"]

    deltas = [0.5, 1.0, 1.5, 2.0]
    sens = []
    for d in deltas:
        row = {"delta": d, "groups": []}
        for g in groups:
            gid = g["group"]
            mt = male_t[gid]
            ft = max(12.0, mt - d)
            # 女胎该组人数
            fbmi = fperson["BMI"].values
            fg = np.array([assign_group(b) for b in fbmi])
            n_f = int(np.sum(fg == gid))
            # 不使用错误覆盖率；报告：推荐时点、男胎对照、样本规模、提前量
            row["groups"].append(
                {
                    "group": gid,
                    "male_t": float(mt),
                    "female_t": float(ft),
                    "female_n": n_f,
                    "bmi_range": [g["bmi_min"], g["bmi_max"]],
                }
            )
        sens.append(row)
        print(f"  delta={d}: " + ", ".join([f"G{x['group']}->{x['female_t']:.1f}w" for x in row["groups"]]))

    # 推荐delta：1.5（临床折中），并给敏感性表
    p4 = {
        "principle": "女胎NIPT不依赖Y浓度，可相对男胎推荐时点提前Δ周；Δ做敏感性，不虚构覆盖率最优",
        "male_reference_timepoints": male_t,
        "recommended_delta_weeks": 1.5,
        "sensitivity": sens,
        "invalid_metric_removed": "孕周>=推荐时点 的所谓覆盖率（与“提前检测”目标不一致，已删除）",
        "female_person_n": int(len(fperson)),
        "male_female_bmi_mean": {
            "male": float(person["BMI"].mean()),
            "female": float(fperson["BMI"].mean()),
        },
    }
    save_json(RES / "problem4" / "rebuild.json", p4)

    # 图：男女推荐时点
    fig, ax = plt.subplots(figsize=(7, 4.5))
    gs = [g["group"] for g in groups]
    mt = [male_t[g] for g in gs]
    ft = [max(12.0, male_t[g] - 1.5) for g in gs]
    x = np.arange(len(gs))
    ax.bar(x - 0.2, mt, 0.4, label="Male ref")
    ax.bar(x + 0.2, ft, 0.4, label="Female (Δ=1.5)")
    ax.set_xticks(x)
    ax.set_xticklabels([f"G{g}" for g in gs])
    ax.set_ylabel("Week")
    ax.set_title("Problem4: male vs female recommended week")
    ax.legend()
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(FIG / "problem4" / "rebuild_timepoints.pdf")
    plt.close(fig)

    # ---------- 总报告 ----------
    summary = {
        "problem1": {
            "what_changed": "改为人级、固定时点T前是否达标；特征不含检测孕周，避免标签泄漏",
            "main_target_week": p1_results.get("main_target_week"),
            "main_metrics": p1_results.get("main_metrics"),
            "honest_note": "若AUC仅略高于0.5或准确率不高于majority，不得宣称高精度",
        },
        "problem2": {
            "k": k_use,
            "groups": [
                {
                    "group": g["group"],
                    "n": g["n"],
                    "bmi": [g["bmi_min"], g["bmi_max"]],
                    "t95": g["best_t_95"],
                    "rate": g["rate_95"],
                    "recheck": g["recheck"],
                }
                for g in groups
            ],
        },
        "problem3": {
            "point_r2": reg_report["r2"],
            "point_mae": reg_report["mae"],
            "delivery": "empirical probability curves + quantile models + horizon logistics",
        },
        "problem4": {
            "delta": 1.5,
            "sensitivity_deltas": deltas,
            "removed_bad_coverage_metric": True,
        },
    }
    save_json(RES / "REBUILD_SUMMARY.json", summary)

    # markdown
    md = []
    md.append("# 四问重做交付报告（科学版）\n")
    md.append("## 总原则\n")
    md.append("- 不虚报最优；指标与任务匹配\n")
    md.append("- 问题1避免孕周泄漏；问题3不以点预测R²硬刚\n")
    md.append("- 问题2统一K-means口径；问题4删除错误覆盖率\n")

    md.append("\n## 问题1 人级达标概率\n")
    md.append(f"- 主时点: **{main_T} 周**\n")
    if main_T and "gbc" in p1_results["targets"][main_T]:
        g = p1_results["targets"][main_T]["gbc"]
        l = p1_results["targets"][main_T]["logit"]
        md.append(
            f"- GBC: AUC={g['auc']:.3f}, ACC={g['acc']:.3f}, majority={g['majority_acc']:.3f}, n={g['n']}, pos={g['pos_rate']:.3f}\n"
        )
        md.append(
            f"- Logit: AUC={l['auc']:.3f}, ACC={l['acc']:.3f}, majority={l['majority_acc']:.3f}\n"
        )
        if g["auc"] < 0.65:
            md.append("- 结论: 有一定区分度但**不算强模型**；价值在因素识别与风险分层，不在精准点预测\n")
        else:
            md.append("- 结论: 区分度中等偏好，可用于辅助分层\n")
    md.append("- 全时点结果见 `results/problem1/rebuild.json`\n")

    md.append("\n## 问题2 统一分组与时点\n")
    md.append(f"- K={k_use}（轮廓系数候选最优K={k_best}, sil={sil}）\n")
    for g in groups:
        md.append(
            f"- 组{g['group']}: n={g['n']}, BMI[{g['bmi_min']:.1f},{g['bmi_max']:.1f}], "
            f"t95={g['best_t_95']:.1f}, rate={g['rate_95']:.1%}, feasible95={g['feasible_95']}\n"
        )
        if g["recheck"]:
            rc = g["recheck"]
            md.append(
                f"  - 复查策略: 首检{rc['first_t']:.1f}w({rc['first_rate']:.1%}) + 复查{rc['recheck_t']:.1f}w({rc['recheck_rate']:.1%})\n"
            )

    md.append("\n## 问题3 概率/分位数交付\n")
    md.append(f"- 点预测RF: R²={reg_report['r2']:.3f}, MAE={reg_report['mae']:.2f}周（如实差）\n")
    md.append(f"- 分位数pinball: {q_metrics}\n")
    md.append(f"- 分时点logistic: { {k: round(v['auc'],3) for k,v in multi.items()} }\n")
    md.append("- 主图: `figures/problem3/rebuild_prob_curves.pdf`\n")

    md.append("\n## 问题4 女胎方案\n")
    md.append("- 推荐 Δ=1.5 周（并给 0.5/1.0/1.5/2.0 敏感性）\n")
    md.append("- 已删除错误覆盖率指标\n")
    for g in sens[2]["groups"]:  # delta=1.5
        md.append(
            f"- 组{g['group']}: 男{g['male_t']:.1f}w → 女{g['female_t']:.1f}w （女胎该组n={g['female_n']}）\n"
        )

    md.append("\n## 文件\n")
    md.append("- results/problem1/rebuild.json\n")
    md.append("- results/problem2/rebuild.json\n")
    md.append("- results/problem3/rebuild.json\n")
    md.append("- results/problem4/rebuild.json\n")
    md.append("- results/REBUILD_SUMMARY.json\n")
    md.append("- data/person_compliance_grouped.csv\n")

    (ROOT / "REBUILD_REPORT.md").write_text("".join(md), encoding="utf-8")
    print("\n完成。报告: REBUILD_REPORT.md")
    print("=" * 72)


if __name__ == "__main__":
    main()
