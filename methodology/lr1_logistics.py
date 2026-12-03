"""
ЛР №1. Індивідуальне завдання: моделювання логістичного складу.

Відгук Y — середній час простою вантажівки на складі (хв).
Фактори (ПФЕ 2^3):
  X1 — кількість навантажувачів:           основний рівень 6,   крок 2   -> [4; 8]
  X2 — швидкість роботи конвеєра (м/с):    основний рівень 1.0, крок 0.4 -> [0.6; 1.4]
  X3 — інтервал прибуття вантажівок (хв):  основний рівень 20,  крок 10  -> [10; 30]

Файл самодостатній: критичні значення критеріїв обчислюються тут же.
"""
import math
import random


def _betacf(a: float, b: float, x: float) -> float:
    """Ланцюговий дріб для неповної бета-функції (метод Лентца)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 300):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-14:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    """Регуляризована неповна бета-функція I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_front = (
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log(1.0 - x)
    )
    front = math.exp(ln_front)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def _f_cdf(x: float, dfn: float, dfd: float) -> float:
    return _betainc(dfn / 2.0, dfd / 2.0, dfn * x / (dfn * x + dfd))


def f_quantile(p: float, dfn: int, dfd: int) -> float:
    """Квантиль F-розподілу рівня p (бісекція за точною функцією розподілу)."""
    lo, hi = 0.0, 1.0
    while _f_cdf(hi, dfn, dfd) < p:
        hi *= 2.0
        if hi > 1e12:
            break
    for _ in range(200):
        mid = (lo + hi) / 2.0
        if _f_cdf(mid, dfn, dfd) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def get_f_crit_95(dfn: int, dfd: int) -> float:
    """Критичне значення F-критерію Фішера для рівня значущості alpha = 0.05."""
    return f_quantile(0.95, max(dfn, 1), max(dfd, 1))


def get_t_crit_95(df: int) -> float:
    """
    Критичне значення двостороннього критерію Стьюдента (alpha = 0.05).
    Оскільки t^2 з df ступенями вільності має розподіл F(1, df), t = sqrt(F_0.95(1, df)).
    """
    return math.sqrt(f_quantile(0.95, 1, max(df, 1)))


def get_g_crit_95(n_exp: int, m_rep: int) -> float:
    """
    Критичне значення критерію Кохрена (alpha = 0.05) для N дослідів і m паралельних
    запусків: G = 1 / (1 + (N - 1) / F), де F — квантиль F-розподілу рівня
    1 - alpha/N з (m - 1) та (N - 1)(m - 1) ступенями вільності.
    Для N = 8, m = 3 дає табличне G ≈ 0.5157; для m = 2 — 0.6798.
    """
    f = m_rep - 1
    f_q = f_quantile(1.0 - 0.05 / n_exp, f, (n_exp - 1) * f)
    return 1.0 / (1.0 + (n_exp - 1) / f_q)


def simulate_idle_time(x1: float, x2: float, x3: float, seed: int) -> float:
    """
    Імітація середнього часу простою вантажівки (хв) за кодованими факторами
    X1, X2, X3 з додаванням випадкового шуму для заданого random_seed.
    """
    rng = random.Random(seed)
    # Більше навантажувачів (x1=+1), швидший конвеєр (x2=+1) і рідші прибуття (x3=+1)
    # зменшують простій. Доданок x1*x3 — ефект взаємодії: коли вантажівки приїжджають
    # рідко, додаткові навантажувачі дають менший виграш.
    base_y = 40.0 - 5.0 * x1 - 3.5 * x2 - 6.0 * x3 + 2.0 * x1 * x3
    noise = rng.gauss(0.0, 1.2)  # шум ~1.2 хв
    return max(0.0, base_y + noise)


def decode_factors(x1: int, x2: int, x3: int) -> tuple[int, float, int]:
    """Переведення кодованих значень [-1, +1] у реальні фізичні значення."""
    loaders = 6 + x1 * 2
    conveyor = 1.0 + x2 * 0.4
    interval = 20 + x3 * 10
    return loaders, conveyor, interval


def run_experiment():
    n_factors = 3
    n_exp = 2**n_factors  # 8 дослідів
    m_rep = 3  # 3 паралельні запуски (репліки) на дослід
    seeds_base = [42, 100, 2026]

    # Матриця ПФЕ 2^3: X1 змінюється найшвидше, як у методичці
    design_matrix = [
        (1, x1, x2, x3) for x3 in (-1, 1) for x2 in (-1, 1) for x1 in (-1, 1)
    ]

    rows = []
    for idx, (x0, x1, x2, x3) in enumerate(design_matrix, start=1):
        loaders, conveyor, interval = decode_factors(x1, x2, x3)
        replicas = [
            simulate_idle_time(x1, x2, x3, seed=seeds_base[r] + idx * 10)
            for r in range(m_rep)
        ]
        y_mean = sum(replicas) / m_rep
        s2_u = sum((y - y_mean) ** 2 for y in replicas) / (m_rep - 1)
        rows.append(
            {
                "exp": idx, "x0": x0, "x1": x1, "x2": x2, "x3": x3,
                "loaders": loaders, "conveyor": conveyor, "interval": interval,
                "replicas": replicas, "y_mean": y_mean, "s2_u": s2_u,
            }
        )

    print("=== ЛОГІСТИЧНИЙ СКЛАД: МАТРИЦЯ ПФЕ (2^3) ТА РЕЗУЛЬТАТИ СИМУЛЯЦІЇ ===")
    print("Відгук Y — середній час простою вантажівки, хв.")
    print(
        f"Базові seed реплік: {seeds_base}; у досліді №u використовується seed = "
        "база + 10*u (щоб шум був незалежним між дослідами)."
    )
    print(
        f"{'№':>2} | {'X0':>2} | {'X1':>2} | {'X2':>2} | {'X3':>2} | "
        f"{'Y1':>7} | {'Y2':>7} | {'Y3':>7} | {'Y_сер':>7} | {'S^2_u':>9}"
    )
    print("-" * 78)
    for r in rows:
        y1, y2, y3 = r["replicas"]
        print(
            f"{r['exp']:>2} | {r['x0']:>+2} | {r['x1']:>+2} | {r['x2']:>+2} | {r['x3']:>+2} | "
            f"{y1:>7.3f} | {y2:>7.3f} | {y3:>7.3f} | {r['y_mean']:>7.3f} | {r['s2_u']:>9.3f}"
        )

    print("\nРеальні значення факторів у дослідах:")
    print(f"{'№':>2} | {'Навантажувачі':>13} | {'Конвеєр, м/с':>12} | {'Інтервал, хв':>12}")
    for r in rows:
        print(
            f"{r['exp']:>2} | {r['loaders']:>13} | {r['conveyor']:>12.1f} | {r['interval']:>12}"
        )

    # 1. Коефіцієнти лінійної регресії: Y = b0 + b1*X1 + b2*X2 + b3*X3
    b0 = sum(r["x0"] * r["y_mean"] for r in rows) / n_exp
    b1 = sum(r["x1"] * r["y_mean"] for r in rows) / n_exp
    b2 = sum(r["x2"] * r["y_mean"] for r in rows) / n_exp
    b3 = sum(r["x3"] * r["y_mean"] for r in rows) / n_exp
    coeffs = [b0, b1, b2, b3]

    print("\n=== КОЕФІЦІЄНТИ ЛІНІЙНОГО РІВНЯННЯ РЕГРЕСІЇ ===")
    print(f"b0 = {b0:.4f}, b1 = {b1:.4f}, b2 = {b2:.4f}, b3 = {b3:.4f}")
    print(f"Рівняння: Y = {b0:.4f} + ({b1:.4f})*X1 + ({b2:.4f})*X2 + ({b3:.4f})*X3")

    # 2. Критерій Кохрена (однорідність дисперсій)
    sum_s2 = sum(r["s2_u"] for r in rows)
    g_calc = max(r["s2_u"] for r in rows) / sum_s2 if sum_s2 > 0 else 0.0
    g_crit = get_g_crit_95(n_exp, m_rep)
    cochran_ok = g_calc < g_crit

    print("\n=== 1. ПЕРЕВІРКА ЗА КРИТЕРІЄМ КОХРЕНА ===")
    print(f"G_розр = {g_calc:.4f}, G_табл (alpha=0.05) = {g_crit:.4f}")
    print(
        "Висновок: Дисперсії однорідні."
        if cochran_ok
        else "Висновок: Дисперсії НЕ однорідні (потрібно збільшити кількість реплік)."
    )

    # Дисперсія відтворення
    s2_rep = sum_s2 / n_exp
    # Дисперсія окремого коефіцієнта b_i для ортогонального плану 2^k з m репліками:
    # S^2(b_i) = S^2_відтв / (N * m)
    s2_coeff = s2_rep / (n_exp * m_rep)
    s_coeff = math.sqrt(s2_coeff)
    df_rep = n_exp * (m_rep - 1)
    t_crit = get_t_crit_95(df_rep)

    print("\n=== 2. ПЕРЕВІРКА ЗНАЧУЩОСТІ КОЕФІЦІЄНТІВ (КРИТЕРІЙ СТЬЮДЕНТА) ===")
    print(f"S^2_відтв = {s2_rep:.3f}, S(b_i) = {s_coeff:.4f}, t_крит = {t_crit:.3f}")
    significant_mask = []
    names = ["b0", "b1 (Навант.)", "b2 (Конвеєр)", "b3 (Інтервал)"]
    for name, b_val in zip(names, coeffs):
        t_calc = abs(b_val) / s_coeff if s_coeff > 0 else 0.0
        is_sig = t_calc > t_crit
        significant_mask.append(is_sig)
        status = "ЗНАЧУЩИЙ" if is_sig else "незначущий -> обнуляємо"
        print(f"  {name:<14}: b = {b_val:+.4f}, |t_розр| = {t_calc:.3f} -> {status}")

    b0_eff = b0 if significant_mask[0] else 0.0
    b1_eff = b1 if significant_mask[1] else 0.0
    b2_eff = b2 if significant_mask[2] else 0.0
    b3_eff = b3 if significant_mask[3] else 0.0

    # Кількість значущих коефіцієнтів (враховуючи b0)
    k_sig = sum(significant_mask)
    df_ad = max(n_exp - k_sig, 1)

    # Дисперсія адекватності:
    # S^2_ад = (m / (N - k_sig)) * sum_{u=1..N} (Y_сер_u - Y_передб_u)^2
    sq_diff_ad = 0.0
    for r in rows:
        y_pred = b0_eff + b1_eff * r["x1"] + b2_eff * r["x2"] + b3_eff * r["x3"]
        sq_diff_ad += (r["y_mean"] - y_pred) ** 2

    s2_ad = (m_rep / df_ad) * sq_diff_ad
    f_calc = s2_ad / s2_rep if s2_rep > 0 else 0.0
    f_crit = get_f_crit_95(df_ad, df_rep)
    fisher_ok = f_calc < f_crit

    print("\n=== 3. ПЕРЕВІРКА АДЕКВАТНОСТІ МОДЕЛІ (КРИТЕРІЙ ФІШЕРА) ===")
    print(
        f"Уточнене рівняння: Y = {b0_eff:.4f} + ({b1_eff:.4f})*X1 + "
        f"({b2_eff:.4f})*X2 + ({b3_eff:.4f})*X3"
    )
    print(f"S^2_адекв = {s2_ad:.3f} (df={df_ad}), S^2_відтв = {s2_rep:.3f} (df={df_rep})")
    print(f"F_розр = {f_calc:.3f}, F_табл = {f_crit:.3f}")
    if fisher_ok:
        print("Висновок: Лінійна модель АДЕКВАТНА на рівні значущості alpha = 0.05.")
    else:
        print(
            "Висновок: Лінійна модель НЕ АДЕКВАТНА (є ефекти взаємодії факторів, "
            "зокрема X1*X3; потрібен ПФЕ з взаємодіями чи центральні точки)."
        )


if __name__ == "__main__":
    run_experiment()
