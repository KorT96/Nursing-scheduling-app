import math


morning_hours  = [
    "07:00 - 08:00 AM", "08:00 - 09:00 AM", "09:00 - 10:00 AM", 
    "10:00 - 11:00 AM", "11:00 - 12:00 AM", "12:00 - 01:00 PM", 
    "01:00 - 02:00 PM", "02:00 - 03:00 PM", "03:00 - 04:00 PM",
    "04:00 - 05:00 PM", "05:00 - 06:00 PM", "06:00 - 07:00 PM"
]

evening_hours = [
    "07:00 - 08:00 PM", "08:00 - 09:00 PM", "09:00 - 10:00 PM", 
    "10:00 - 11:00 PM", "11:00 - 12:00 PM", "12:00 - 01:00 AM", 
    "01:00 - 02:00 AM", "02:00 - 03:00 AM", "03:00 - 04:00 AM",
    "04:00 - 05:00 AM", "05:00 - 06:00 AM", "06:00 - 07:00 AM"
]

def get_time_slots(shift_type: str):
    if shift_type.lower() == "evening":
        return evening_hours
    return morning_hours

def generate_schedule(data):
    total_beds = (
        data.breakdown.gen +
        data.breakdown.x2 +
        data.breakdown.x4 +
        data.breakdown.x6 +
        data.breakdown.wesx1 +
        data.breakdown.wesx2 +
        data.breakdown.wesx4 
    )

    intermittent_beds = (
        data.breakdown.gen +
        data.breakdown.x2 +
        data.breakdown.x4 +
        data.breakdown.x6
    )

    wes_total = (
        data.breakdown.wesx1 +
        data.breakdown.wesx2 +
        data.breakdown.wesx4 
    )


    time_slots = get_time_slots(data.shift)
    schedule = []
    for slot in time_slots:
        row = {
            "time_slot": slot,
            "gen" : data.breakdown.gen,
            "x2" : data.breakdown.x2,
            "x4" : data.breakdown.x4,
            "x6" : data.breakdown.x6,
            "wesx1" : data.breakdown.wesx1,
            "wesx2" : data.breakdown.wesx2,
            "wesx4" : data.breakdown.wesx4
        }
        schedule.append(row)
    return {
        "shift_title" : f"{data.shift.capitalize()} Shift",
        "total_staff" : data.staff,
        "total_beds" : total_beds,
        "intermittent_beds" : intermittent_beds,
        "wes_total" : wes_total,
        "schedule" : schedule
    }