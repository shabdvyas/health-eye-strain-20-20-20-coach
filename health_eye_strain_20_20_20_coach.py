"""Eye strain 20-20-20 coach.

Plans screen sessions with a break every 20 minutes (look at
something 20 feet away for 20 seconds), logs completed breaks,
and scores strain risk from session length, lighting and habits.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

WORK_MINUTES = 20
LOOK_SECONDS = 20
DISTANCE_FEET = 20
LONG_BREAK_EVERY = 3  # every 3rd break becomes a longer reset
EXERCISES = [
    "Look out of a window at the farthest object for 20 seconds",
    "Slow blinks x15, then look far away",
    "Figure-eight eye tracing, then look far away",
    "Palming: warm hands over closed eyes for 30 seconds",
    "Near-far focus shifts x10, ending on the far point",
    "Roll shoulders and look far away for 20 seconds",
]

def parse_time(text: str) -> datetime:
    return datetime.strptime(text.strip(), "%H:%M").replace(
        year=2026, month=1, day=1)

def fmt(moment: datetime) -> str:
    return moment.strftime("%I:%M %p").lstrip("0")

@dataclass
class BreakReminder:
    time: str
    kind: str  # eye-break or long-break
    seconds: int
    exercise: str

def plan_session(start: str, total_minutes: int) -> list[BreakReminder]:
    """Reminders every 20 minutes of screen time in a session."""
    cursor = parse_time(start)
    reminders, elapsed, count = [], 0, 0
    while elapsed + WORK_MINUTES < total_minutes:
        cursor += timedelta(minutes=WORK_MINUTES)
        elapsed += WORK_MINUTES
        count += 1
        if count % LONG_BREAK_EVERY == 0:
            reminders.append(BreakReminder(
                fmt(cursor), "long-break", 300,
                "Stand up, walk, hydrate, look far away"))
            cursor += timedelta(minutes=5)
            elapsed += 5
        else:
            reminders.append(BreakReminder(
                fmt(cursor), "eye-break", LOOK_SECONDS,
                EXERCISES[(count - 1) % len(EXERCISES)]))
    return reminders

@dataclass
class DayLog:
    planned_breaks: int
    taken_breaks: int = 0
    screen_hours: float = 0.0
    symptoms: list[str] = field(default_factory=list)

    @property
    def adherence(self) -> float:
        if not self.planned_breaks:
            return 1.0
        return self.taken_breaks / self.planned_breaks

def strain_risk(screen_hours: float, adherence: float,
                dim_room: bool, close_screen: bool,
                dry_eyes: bool) -> tuple[int, str, list[str]]:
    score = int(min(40, screen_hours * 5))
    score += int((1 - adherence) * 30)
    score += 10 if dim_room else 0
    score += 10 if close_screen else 0
    score += 10 if dry_eyes else 0
    score = min(score, 100)
    level = "low" if score < 35 else "moderate" if score < 65 else "high"
    tips = []
    if adherence < 0.7:
        tips.append("You skip most breaks; use a timer you cannot ignore.")
    if dim_room:
        tips.append("Match room light to screen brightness; avoid glare.")
    if close_screen:
        tips.append("Move the screen to arm's length (50-70 cm).")
    if dry_eyes:
        tips.append("Blink fully and often; consider preservative-free "
                    "drops if a clinician agrees.")
    if screen_hours > 8:
        tips.append("Over 8 screen hours: add two 10-minute outdoor "
                    "distance-viewing breaks.")
    return score, level, tips

def setup_checklist() -> list[str]:
    return [
        "Screen 50-70 cm away, top at or just below eye level",
        "Brightness matched to the room, no window glare behind you",
        "Text large enough to read without leaning in",
        "20-20-20 timer running for every screen session",
        "Blink rate reminder: screens cut blinking by about half",
    ]

def weekly_summary(logs: list[DayLog]) -> dict:
    if not logs:
        return {"days": 0}
    avg_adherence = sum(l.adherence for l in logs) / len(logs)
    total_hours = sum(l.screen_hours for l in logs)
    symptom_days = sum(1 for l in logs if l.symptoms)
    grade = ("excellent" if avg_adherence >= 0.9 else
             "good" if avg_adherence >= 0.7 else
             "needs work" if avg_adherence >= 0.5 else "poor")
    return {"days": len(logs), "screen_hours": round(total_hours, 1),
            "avg_break_adherence": round(avg_adherence, 2),
            "days_with_symptoms": symptom_days, "grade": grade}

def next_break_countdown(minutes_since_break: int) -> str:
    remaining = WORK_MINUTES - minutes_since_break
    if remaining > 0:
        return f"Next 20-20-20 break in {remaining} minute(s)."
    return (f"Break overdue by {-remaining} minute(s): look "
            f"{DISTANCE_FEET} feet away for {LOOK_SECONDS} seconds now.")

if __name__ == "__main__":
    print("=== Eye Strain 20-20-20 Coach ===")
    reminders = plan_session("09:00", total_minutes=180)
    print("3-hour morning session reminders:")
    for r in reminders:
        print(f"  {r.time:>8}  {r.kind:10} {r.seconds:3}s  {r.exercise}")
    print("\n", next_break_countdown(23))
    score, level, tips = strain_risk(screen_hours=9, adherence=0.45,
                                     dim_room=True, close_screen=True,
                                     dry_eyes=True)
    print(f"\nStrain risk: {score}/100 ({level})")
    for tip in tips:
        print(" -", tip)
    week = [DayLog(12, 11, 6.5), DayLog(12, 8, 7.0, ["dry eyes"]),
            DayLog(14, 13, 8.0), DayLog(10, 5, 9.0, ["headache"]),
            DayLog(12, 12, 6.0)]
    print("\nWeekly summary:", weekly_summary(week))
    print("\nSetup checklist:")
    for item in setup_checklist():
        print(" [ ]", item)
