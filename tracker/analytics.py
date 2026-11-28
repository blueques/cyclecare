import math
from datetime import date, timedelta


def determine_phase(cycle_day: int, avg_cycle: int, avg_period: int) -> str:
    ovulation_day = max(avg_period + 3, avg_cycle - 14)
    if cycle_day <= avg_period:
        return "Menstrual"
    if cycle_day < ovulation_day - 1:
        return "Follicular"
    if cycle_day <= ovulation_day + 1:
        return "Ovulatory"
    return "Luteal"


def compute_cycle_prediction(periods, baseline_cycle=28, baseline_period=5) -> dict:
    sorted_periods = sorted(periods, key=lambda p: p.start_date)
    if not sorted_periods:
        return {
            "has_enough_data": False,
            "average_cycle_length": baseline_cycle,
            "average_period_length": baseline_period,
            "regularity_status": "Establishing Baseline",
            "predicted_next_start": None,
            "predicted_next_end": None,
            "estimated_ovulation": None,
            "current_cycle_day": None,
            "current_phase": None,
        }

    intervals = []
    for i in range(1, len(sorted_periods)):
        gap = (sorted_periods[i].start_date - sorted_periods[i - 1].start_date).days
        if 15 <= gap <= 90:
            intervals.append(gap)

    if intervals:
        recent = intervals[-6:]
        weighted_sum = sum(val * (idx + 1) for idx, val in enumerate(recent))
        weight_total = sum(idx + 1 for idx in range(len(recent)))
        avg_cycle = round(weighted_sum / weight_total)
        mean = sum(recent) / len(recent)
        variability = round(math.sqrt(sum((x - mean) ** 2 for x in recent) / len(recent)), 1)
    else:
        avg_cycle = baseline_cycle
        variability = 0.0

    durations = [
        (p.end_date - p.start_date).days + 1
        for p in sorted_periods
        if p.end_date is not None and 1 <= (p.end_date - p.start_date).days + 1 <= 14
    ]
    avg_period = round(sum(durations) / len(durations)) if durations else baseline_period

    if len(intervals) >= 2:
        if variability <= 2.5 and 21 <= avg_cycle <= 35:
            regularity = "Regular"
        elif variability <= 5.5:
            regularity = "Mildly Variable"
        else:
            regularity = "Irregular"
    else:
        regularity = "Establishing Baseline"

    last_start = sorted_periods[-1].start_date
    today = date.today()
    next_start = last_start + timedelta(days=avg_cycle)
    while (next_start - today).days < -7:
        next_start += timedelta(days=avg_cycle)

    next_end = next_start + timedelta(days=avg_period - 1)
    ovulation = next_start - timedelta(days=14)
    cycle_day = max(1, (today - last_start).days + 1)
    phase = determine_phase(((cycle_day - 1) % avg_cycle) + 1, avg_cycle, avg_period)

    return {
        "has_enough_data": True,
        "average_cycle_length": avg_cycle,
        "average_period_length": avg_period,
        "cycle_variability": variability,
        "regularity_status": regularity,
        "predicted_next_start": next_start.isoformat(),
        "predicted_next_end": next_end.isoformat(),
        "estimated_ovulation": ovulation.isoformat(),
        "current_cycle_day": cycle_day,
        "current_phase": phase,
    }


def generate_user_insights(periods, symptoms, prediction: dict) -> list[dict]:
    insights = []
    if not prediction["has_enough_data"]:
        insights.append({
            "title": "Log your latest period to unlock predictions",
            "summary": "Enter at least one past period start date to forecast your next cycle window.",
        })
        return insights

    if prediction["regularity_status"] == "Irregular" or prediction["average_cycle_length"] > 35:
        insights.append({
            "title": "Longer or variable cycles observed",
            "summary": "Cycles exceeding 35 days or shifting significantly can be linked to teen transitions, stress, or PCOS.",
        })
    else:
        insights.append({
            "title": f"Steady {prediction['average_cycle_length']}-day rhythm",
            "summary": f"Next period estimated around {prediction['predicted_next_start']}.",
        })

    high_pain = [s for s in symptoms if s.pain_level >= 4]
    if len(high_pain) >= 2:
        insights.append({
            "title": "Recurring high pain logged",
            "summary": "Consider reviewing the Endometriosis guide and sharing a monthly report with your doctor.",
        })
    return insights
