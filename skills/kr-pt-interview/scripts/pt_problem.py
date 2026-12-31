"""Practice problems for PT interviews. All numbers are fictional.

new [field] [--easy]   print a problem; the planted cause is saved, not printed
time <id>              minutes since the problem was given
answer <id>            the planted cause (only after the presentation)
fields                 list fields
selftest               check that every problem is solvable
"""
import json
import random
import sys
import tempfile
import time
from pathlib import Path
from statistics import mean

STORE = Path(tempfile.gettempdir()) / "kr-pt-interview"
LOTS = 16
SHIFT = "작업조"

# equipment (two units), wear (low-high range, unit), gauge (old/new) -> each is a possible cause.
FIELDS = {
    "식각": dict(
        story="건식 식각을 마친 웨이퍼의 패턴 불량이 최근 늘었다.",
        metric="검사 불량률", final="최종 전기 불량률",
        equipment=("식각 챔버", "A", "B", "챔버마다 부품 마모, 온도, 가스 흐름이 달라 식각 결과가 달라질 수 있다"),
        wear=("세정 후 대기", 1, 12, "시간", "대기 중 표면에 자연 산화막이나 오염이 생겨 식각이 고르지 않을 수 있다"),
        gauge=("검사 레시피", "v1", "v2", "검사 감도가 바뀌어 전에는 세지 않던 것까지 불량으로 셌을 수 있다")),
    "증착": dict(
        story="ALD 산화막의 두께가 관리 범위를 벗어나는 비율이 늘었다.",
        metric="두께 이탈률", final="누설전류 불량률",
        equipment=("증착 챔버", "1호", "2호", "챔버마다 온도나 가스 공급·배기가 달라 사이클당 성장량이 달라질 수 있다"),
        wear=("세정 후 대기", 1, 12, "시간", "대기 중 표면의 수산기나 오염 상태가 바뀌어 초기 성장이 달라질 수 있다"),
        gauge=("두께 측정기", "M1", "M2", "측정기 사이의 보정 차이로 두께가 다르게 읽혔을 수 있다")),
    "포토": dict(
        story="노광·현상 후 선폭이 규격을 벗어나는 비율이 늘었다.",
        metric="선폭 이탈률", final="식각 후 전기 불량률",
        equipment=("노광 장비", "S1", "S2", "장비마다 초점이나 노광량이 달라 선폭이 달라질 수 있다"),
        wear=("노광 후 대기", 5, 90, "분", "노광 뒤 굽기 전까지 오래 두면 레지스트 속 산의 확산이나 중화로 선폭이 변할 수 있다"),
        gauge=("선폭 측정 레시피", "v3", "v4", "선의 경계를 정하는 기준이 바뀌어 같은 선폭도 다르게 읽혔을 수 있다")),
    "화학": dict(
        story="유기 소재 생산 배치에서 불순물이 기준을 넘는 비율이 늘었다.",
        metric="불순물 초과율", final="고객 평가 불량률",
        equipment=("반응기", "R1", "R2", "반응기마다 교반이나 열전달이 달라 부반응이 늘 수 있다"),
        wear=("원료 수분", 50, 600, "ppm", "수분에 민감한 반응이면 시약이 분해되어 부반응이 늘 수 있다"),
        gauge=("분석법", "구법", "신법", "분리 성능이 바뀌어 전에는 겹쳐 보이던 불순물까지 셌을 수 있다")),
    "배터리": dict(
        story="전극 코팅의 로딩양이 규격을 벗어나는 비율이 늘었다.",
        metric="로딩 이탈률", final="셀 용량 불량률",
        equipment=("코팅 라인", "L1", "L2", "라인마다 슬롯 다이 간격이나 펌프 상태가 달라 도포량이 달라질 수 있다"),
        wear=("슬러리 보관", 1, 30, "시간", "보관 중 입자가 가라앉거나 뭉쳐 점도가 변할 수 있다"),
        gauge=("로딩 측정기", "G1", "G2", "측정기 보정 차이로 로딩양이 다르게 읽혔을 수 있다")),
}


def r2(xs, ys):
    mx, my = mean(xs), mean(ys)
    sxx, syy = sum((x - mx) ** 2 for x in xs), sum((y - my) ** 2 for y in ys)
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) ** 2 / (sxx * syy) if sxx and syy else 0.0


def build(field, easy, rng):
    """Draw lots until the planted cause is clearly the best single explanation."""
    f = FIELDS[field]
    names = {k: f[k][0] for k in ("equipment", "wear", "gauge")}
    cause = rng.choice(list(names))
    decoy = rng.choice([k for k in (*names, "shift") if k != cause])
    while True:
        level = {k: [rng.random() < 0.5 for _ in range(LOTS)] for k in (*names, "shift")}
        if not easy:  # the decoy often moves together with the cause
            level[decoy] = [c if rng.random() < 0.75 else not c for c in level[cause]]
        x = {k: [float(v) for v in vs] for k, vs in level.items()}
        x["wear"] = [round((rng.uniform(0.55, 1) if v else rng.uniform(0, 0.45)), 2) for v in level["wear"]]
        base = [rng.gauss(3.0, 0.35) for _ in range(LOTS)]
        metric = [round(max(0.5, b + 5 * e), 1) for b, e in zip(base, x[cause])]
        real = 0 if cause == "gauge" else 1
        final = [round(max(0.3, rng.gauss(2.0, 0.25) + 2.5 * e * real), 1) for e in x[cause]]
        fit = {k: r2(v, metric) for k, v in x.items()}
        others = [v for k, v in fit.items() if k != cause]
        final_ok = r2(x[cause], final) < 0.1 if cause == "gauge" else r2(x[cause], final) > 0.6
        decoy_ok = max(others) < 0.12 if easy else 0.2 < fit[decoy] < 0.45 and max(others) < 0.45
        if fit[cause] > 0.85 and decoy_ok and final_ok:
            return f, names, cause, decoy, x, metric, final, fit


def show(field, easy, seed):
    f, names, cause, decoy, x, metric, final, fit = build(field, easy, random.Random(seed))
    _, lo, hi, unit, _ = f["wear"]
    pick = lambda k, v: f[k][2] if v else f[k][1]
    head = ["로트", names["equipment"], f"{names['wear']}({unit})", names["gauge"], SHIFT,
            f"{f['metric']}(%)", f"{f['final']}(%)"]
    rows = [[f"{i + 1:02d}", pick("equipment", x["equipment"][i]), str(round(lo + (hi - lo) * x["wear"][i])),
             pick("gauge", x["gauge"][i]), "야간" if x["shift"][i] else "주간", f"{metric[i]:.1f}", f"{final[i]:.1f}"]
            for i in range(LOTS)]
    table = "\n".join("| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head), *rows])
    ident = f"{time.strftime('%m%d%H%M%S')}-{random.randrange(1000):03d}"
    label = SHIFT if decoy == "shift" else names[decoy]
    answer = {
        "field": field, "cause": names[cause], "mechanism": f[cause][-1],
        "decoy": None if easy else label,
        "fit_r2": {(SHIFT if k == "shift" else names[k]): round(v, 2) for k, v in fit.items()},
        "note": ("측정이 바뀐 것이다. 검사 지표만 오르고 최종 불량률은 그대로다."
                 if cause == "gauge" else "검사 지표와 최종 불량률이 함께 올랐다. 측정만의 문제가 아니다."),
        "limit": "표가 보여 주는 것은 상관관계다. 실제 기구는 추가 확인이 필요하다."}
    STORE.mkdir(exist_ok=True)
    (STORE / f"{ident}.json").write_text(
        json.dumps({"started": time.time(), "answer": answer}, ensure_ascii=False), encoding="utf-8")
    return f"""문제 번호: {ident}
분야: {field} (가상의 자료)

{f['story']} 최근 {LOTS}개 로트의 자료는 다음과 같다. 로트 번호는 생산 순서다.

{table}

1. 자료에서 확인되는 사실과 가장 가능성 높은 원인을 근거와 함께 설명하시오.
2. 그 원인이 맞는지 확인할 방법과, 확인되기 전에 할 조치를 제시하시오.
3. 재발을 막을 방법과 이 자료만으로 알 수 없는 것을 설명하시오."""


def load(ident):
    path = STORE / f"{Path(ident).name}.json"
    if not path.exists():
        sys.exit("그 번호의 문제가 없습니다.")
    return json.loads(path.read_text(encoding="utf-8"))


def selftest():
    causes = set()
    for field in FIELDS:
        for seed in range(60):
            for easy in (True, False):
                *_, cause, _, _, _, _, fit = build(field, easy, random.Random(seed))
                assert max(fit, key=fit.get) == cause
                causes.add((field, cause))
    assert len(causes) == 3 * len(FIELDS)
    return f"ok: {len(FIELDS)}개 분야, {len(FIELDS) * 120}문제"


def main(args):
    if args[:1] == ["new"]:
        easy, rest = "--easy" in args, [a for a in args[1:] if a != "--easy"]
        field = rest[0] if rest else random.choice(list(FIELDS))
        if field not in FIELDS:
            sys.exit("가능한 분야: " + ", ".join(FIELDS))
        return show(field, easy, random.randrange(10**9))
    if args[:1] == ["fields"]:
        return ", ".join(FIELDS)
    if args[:1] == ["selftest"]:
        return selftest()
    if len(args) == 2 and args[0] == "time":
        return f"{(time.time() - load(args[1])['started']) / 60:.1f}분 지남"
    if len(args) == 2 and args[0] == "answer":
        return json.dumps(load(args[1])["answer"], ensure_ascii=False, indent=2)
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(main(sys.argv[1:]))
