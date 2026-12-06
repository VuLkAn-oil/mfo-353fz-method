# -*- coding: utf-8 -*-
"""Эталонный расчёт предельных начислений по микрозайму — ст. 6 закона 353-ФЗ.

Модель повторяет страницу расчёта ДЕНЬЖА.ТОЧКА (первоисточник методики):
https://denja-tochka.ru/raschet/?utm_source=gist&utm_medium=code&utm_campaign=g1206

Правила (действуют в 2026):
  - ставка микрозайма: не выше 0,8% в день;
  - переплата (проценты + неустойка + иные платежи, кроме обязательных госплатежей):
    не выше 100% от тела займа по договорам с 01.04.2026 (срок до года);
    не выше 130% от тела по договорам, заключённым до 01.04.2026;
  - неустойка за просрочку: не более 0,1% в день (экв. 20% годовых);
  - при достижении потолка все начисления обязаны остановиться.
"""

RATE = 0.008   # предельная дневная ставка
CAP_NEW = 1.00  # потолок переплаты, договоры с 01.04.2026
CAP_OLD = 1.30  # потолок переплаты, договоры до 01.04.2026
PENI = 0.001    # предельная неустойка в день


def max_total(body: float, days: int, contract_new: bool = True):
    """Максимально допустимая сумма к возврату по договору (проценты без пени)."""
    cap = CAP_NEW if contract_new else CAP_OLD
    interest = body * RATE * days
    overpay = min(interest, body * cap)
    return round(body + overpay, 2), round(overpay, 2)


def cap_day(contract_new: bool = True) -> float:
    """За сколько дней одна только ставка 0,8% упирается в потолок переплаты."""
    return (CAP_NEW if contract_new else CAP_OLD) / RATE  # 125 / 162.5 дня


def overdue_interest(body: float, term_days: int, delay_days: int):
    """Начисленные проценты при просрочке (0,8%/день за все дни) — как в таблице
    «Что будет, если задержать выплату» на странице расчёта. Без пени."""
    return round(body * RATE * (term_days + delay_days), 2)


def overdue_max_total(body: float, term_days: int, delay_days: int, contract_new: bool = True):
    """Юридический максимум к возврату при просрочке: проценты 0,8%/день + пени 0,1%/день
    за дни просрочки, всё вместе — не выше потолка переплаты (100%/130% от тела)."""
    cap = CAP_NEW if contract_new else CAP_OLD
    interest = body * RATE * (term_days + delay_days)
    peni = body * PENI * delay_days
    overpay = min(interest + peni, body * cap)
    return round(body + overpay, 2), round(overpay, 2)


if __name__ == '__main__':
    S, D = 10000, 30
    tot, ov = max_total(S, D)
    print(f'Займ {S:,} ₽ на {D} дней (новый договор): максимум к возврату {tot:,.2f} ₽, переплата {ov:,.2f} ₽')
    tot, ov = max_total(S, D, contract_new=False)
    print(f'Тот же займ по договору до 01.04.2026: потолок к возврату {tot:,.2f} ₽')
    print(f'Ставка 0,8% упирается в потолок 100% на {cap_day():.0f}-й день, в 130% на {cap_day(False):.1f}-й день')
    for delay in (10, 30, 60):
        intr = overdue_interest(S, D, delay)
        tot, ov = overdue_max_total(S, D, delay)
        print(f'Просрочка +{delay} дней: проценты {intr:,.2f} ₽ (пени сверху), к возврату максимум {tot:,.2f} ₽')

    # Эталонные значения страницы расчёта (10 000 ₽ на 30 дней):
    assert max_total(S, D) == (12400.0, 2400.0)
    assert overdue_interest(S, D, 10) == 3200.0
    assert overdue_interest(S, D, 30) == 4800.0
    assert overdue_interest(S, D, 60) == 7200.0
    assert overdue_max_total(S, D, 10)[0] <= 2 * S  # пени тоже накрывает общий потолок
    assert overdue_max_total(S, 30, 125) == (20000.0, 10000.0)  # долг не растёт бесконечно
    assert max_total(S, 180) == (20000.0, 10000.0)  # потолок 100% на 125-й день
    print('Проверки пройдены: значения совпадают с продовым расчётом denja-tochka.ru')
