import math

morning_hours = [
    "07:00 - 08:00 AM", "08:00 - 09:00 AM", "09:00 - 10:00 AM",
    "10:00 - 11:00 AM", "11:00 - 12:00 PM", "12:00 - 01:00 PM",
    "01:00 - 02:00 PM", "02:00 - 03:00 PM", "03:00 - 04:00 PM",
    "04:00 - 05:00 PM", "05:00 - 06:00 PM", "06:00 - 07:00 PM",
]

evening_hours = [
    "07:00 - 08:00 PM", "08:00 - 09:00 PM", "09:00 - 10:00 PM",
    "10:00 - 11:00 PM", "11:00 - 12:00 AM", "12:00 - 01:00 AM",
    "01:00 - 02:00 AM", "02:00 - 03:00 AM", "03:00 - 04:00 AM",
    "04:00 - 05:00 AM", "05:00 - 06:00 AM", "06:00 - 07:00 AM",
]


def get_time_slots(shift_type: str):
    if shift_type and shift_type.lower() == "evening":
        return evening_hours
    return morning_hours


class _SlotAllocator:
    #Assigns unique staff within a single hour so no nurse is double-booked in that slot.

    def __init__(self, total_staff: int, hour_idx: int):
        self.total_staff = max(1, int(total_staff))
        self.used_in_slot = set()
        self.cursor = hour_idx % self.total_staff


    def take(self, count: int):
        picked = []
        for _ in range(count):
            if len(self.used_in_slot) >= self.total_staff:
                picked.append("Unassigned")
                continue

            found = None
            for step in range(self.total_staff):
                candidate = ((self.cursor + step) % self.total_staff) + 1
                if candidate not in self.used_in_slot:
                    found = candidate
                    self.cursor = candidate % self.total_staff
                    self.used_in_slot.add(candidate)
                    break

            picked.append(f"Staff {found}" if found is not None else "Unassigned")
        return picked


def _build_pairings(count: int, ratio: float, allocator: _SlotAllocator) -> str:
    if not count or count <= 0:
        return '<span class="empty-col">—</span>'

    html_parts = []
    if ratio >= 1:
        step_size = int(ratio)
        p_num = 1
        while p_num <= count:
            pts = []
            for _ in range(step_size):
                if p_num > count:
                    break
                pts.append(f"Pt {p_num}")
                p_num += 1
            [s_label] = allocator.take(1)
            html_parts.append(
                f'<div class="assignment-block"><span class="patient-label">{" & ".join(pts)}</span> / <span class="staff-label">{s_label}</span></div><br>'
            )
    else:
        need = max(1, int(round(1 / ratio)))
        for p in range(1, count + 1):
            s_arr = allocator.take(need)
            html_parts.append(
                f'<div class="assignment-block"><span class="patient-label">Pt {p}</span> (<span class="staff-label">{" & ".join(s_arr)}</span>)</div><br>'
            )
    return "".join(html_parts)


def generate_schedule(data):
    breakdown = data.breakdown
    gen = int(breakdown.gen or 0)
    x2 = int(breakdown.x2 or 0)
    x4 = int(breakdown.x4 or 0)
    x6 = int(breakdown.x6 or 0)
    wesx1 = int(breakdown.wesx1 or 0)
    wesx2 = int(breakdown.wesx2 or 0)
    wesx4 = int(breakdown.wesx4 or 0)

    total_staff = max(1, int(data.staff or 1))
    total_beds = gen + x2 + x4 + x6 + wesx1 + wesx2 + wesx4
    intermittent_beds= gen + x2 + x4 + x6
    wes_total = wesx1 + wesx2 + wesx4

    time_slots = get_time_slots(data.shift)
    schedule = []

    for idx, slot in enumerate(time_slots):
        allocator = _SlotAllocator(total_staff=total_staff, hour_idx=idx)

        if gen > 0:
            [g_staff] = allocator.take(1)
            gen_cell = f'<div class="assignment-block"><span class="patient-label">{gen} Beds</span> / <span class="staff-label">{g_staff}</span></div>'
        else:
            gen_cell = '<span class="empty-col">—</span>'

        row = {
            "time_slot": slot,
            "gen": gen_cell,
            "x2": _build_pairings(x2, 4, allocator),
            "x4": _build_pairings(x4, 4, allocator),
            "x6": _build_pairings(x6, 3, allocator),
            "wesx1": _build_pairings(wesx1, 1, allocator),
            "wesx2": _build_pairings(wesx2, 0.5, allocator),
            "wesx4": _build_pairings(wesx4, 0.25, allocator),
        }
        schedule.append(row)

    return {
        "shift_title": f"{(data.shift or 'morning').capitalize()} Shift",
        "total_staff": total_staff,
        "total_beds": total_beds,
        "intermittent_beds": intermittent_beds,
        "wes_total": wes_total,
        "schedule": schedule,
    }
