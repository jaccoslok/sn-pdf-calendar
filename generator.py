import calendar
import time
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable, Optional

from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from config import DeviceProfile
from fonts import FONT_BOLD, FONT_MEDIUM, FONT_REGULAR, FONT_SEMIBOLD
from layouts import (
    BLACK,
    FILL_GRAY,
    GRAY,
    HEADER_FILL,
    LIGHT_GRAY,
    RULE_GRAY,
    WHITE,
    draw_box,
    draw_centered,
    draw_text,
    fit_text,
    set_black,
    set_gray,
)


def week_id(d: date) -> str:
    return f"week-{d.isocalendar().year}-{d.isocalendar().week:02d}"


def outline_week_id(d: date, year: int, month: int) -> str:
    return f"outline-{year}-{month:02d}-{week_id(d)}"


def outline_week_months(d: date, year: int) -> range:
    first = date(year, 1, 1)
    last = date(year, 12, 31)
    start = min(max(d, first), last)
    end = min(max(d + timedelta(days=6), first), last)
    return range(start.month, end.month + 1)


def day_id(d: date) -> str:
    return f"day-{d.isoformat()}"


def month_id(d: date) -> str:
    return f"month-{d.year}-{d.month:02d}"


def year_id(year: int) -> str:
    return f"year-{year}"


class PlannerGenerator:
    def __init__(self, c: canvas.Canvas, profile: DeviceProfile, year: int, week_start: str):
        self.c = c
        self.profile = profile
        self.year = year
        self.week_start = week_start
        self.page_width = profile.width
        self.page_height = profile.height
        self.compact = profile.key == "nomad"
        self.margin = 28
        self.destinations = set()
        self.week_starts = set()
        self.start_time = time.perf_counter()

    def start_page(self, key: str) -> None:
        c = self.c
        c.setPageSize((self.page_width, self.page_height))
        c.bookmarkPage(key)
        self.destinations.add(key)
        c.setFillColorRGB(*WHITE)
        c.rect(0, 0, self.page_width, self.page_height, fill=1, stroke=0)

    def finish_page(self) -> None:
        self.c.showPage()

    def link(self, x1: float, y1: float, x2: float, y2: float, key: str,
             fill=False) -> None:
        if key not in self.destinations:
            raise RuntimeError(f"Link target not registered yet: {key}")
        self.c.linkRect("", key, (x1, y1, x2, y2), relative=1, thickness=0)

    def safe_header(self, title: str, subtitle: Optional[str] = None) -> float:
        c = self.c
        set_black(c)
        c.setFont(FONT_BOLD, 15 if not self.compact else 13)
        c.drawString(self.margin, self.page_height - self.margin - 14, title)
        if subtitle:
            c.setFont(FONT_REGULAR, 8 if not self.compact else 7)
            c.setFillColorRGB(*LIGHT_GRAY)
            c.drawRightString(self.page_width - self.margin,
                              self.page_height - self.margin - 12, subtitle)
        c.setStrokeColorRGB(*RULE_GRAY)
        c.setLineWidth(0.8)
        c.line(self.margin, self.page_height - self.margin - 20,
               self.page_width - self.margin, self.page_height - self.margin - 20)
        return self.page_height - self.margin - 32

    def nav_line(self, y: float, left: str, left_key: str,
                 center: str = "", center_key: str = "",
                 right: str = "", right_key: str = "") -> None:
        c = self.c
        size = 7.5 if not self.compact else 6.8
        set_black(c)
        c.setFont(FONT_MEDIUM, size)
        c.setFillColorRGB(*GRAY)
        if left:
            c.drawString(self.margin, y, left)
            c.linkRect("", left_key, (self.margin, y - 3,
                                      self.margin + max(50, len(left) * size * 0.65), y + 10),
                       relative=1, thickness=0)
        if center:
            c.drawCentredString(self.page_width / 2, y, center)
            width = max(50, len(center) * size * 0.65)
            c.linkRect("", center_key, (self.page_width / 2 - width / 2, y - 3,
                                        self.page_width / 2 + width / 2, y + 10),
                       relative=1, thickness=0)
        if right:
            c.drawRightString(self.page_width - self.margin, y, right)
            width = max(50, len(right) * size * 0.65)
            c.linkRect("", right_key, (self.page_width - self.margin - width, y - 3,
                                       self.page_width - self.margin, y + 10),
                       relative=1, thickness=0)

    def year_page(self) -> None:
        key = year_id(self.year)
        self.start_page(key)
        y = self.safe_header(f"{self.year}", "Year Overview")
        col_gap = 8 if not self.compact else 5
        cols = 3
        cell_w = (self.page_width - 2 * self.margin - (cols - 1) * col_gap) / cols
        cell_h = (y - self.margin - 20) / 4
        cal = calendar.Calendar(
            firstweekday=0 if self.week_start == "monday" else 6
        )

        for month in range(1, 13):
            row, col = divmod(month - 1, cols)
            x = self.margin + col * (cell_w + col_gap)
            top = y - row * cell_h
            name = calendar.month_name[month]
            draw_box(self.c, x, top - cell_h + 14, cell_w, cell_h - 14,
                     fill=FILL_GRAY)
            set_black(self.c)
            self.c.setFont(FONT_SEMIBOLD, 8 if not self.compact else 7)
            self.c.drawString(x + 6, top - 10, name)
            link_w = stringWidth(name, FONT_SEMIBOLD, 8 if not self.compact else 7)
            self.c.linkRect("", month_id(date(self.year, month, 1)),
                            (x + 4, top - 13, x + link_w + 10, top), relative=1, thickness=0)

            weekdays = cal.iterweekdays()
            labels = [calendar.day_abbr[i] for i in weekdays]
            grid_top = top - 18
            day_w = cell_w / 7
            # The grid starts 30pt below the card top (weekday labels + gap)
            # and the card ends 14pt above the cell bottom, so six rows must
            # fit in cell_h - 44; leave 4pt bottom padding.
            day_h = min(21, (cell_h - 48) / 6)
            for i, label in enumerate(labels):
                draw_centered(self.c, label[:1], x + day_w * (i + 0.5),
                              grid_top - 7, 5.5 if self.compact else 6)

            grid_y = grid_top - 12
            for week_index, week in enumerate(cal.monthdatescalendar(self.year, month)):
                for day_index, d in enumerate(week):
                    cy = grid_y - week_index * day_h
                    cx = x + day_index * day_w
                    if d.month == month:
                        draw_centered(self.c, str(d.day),
                                      cx + day_w / 2, cy - day_h / 2 - 1,
                                      6.5 if not self.compact else 5.8)
                        self.c.linkRect("", day_id(d),
                                        (cx, cy - day_h, cx + day_w, cy),
                                        relative=1, thickness=0)
            # Months whose grid needs more than six rows (e.g. a month that
            # starts on a Sunday with a Monday week start) get a taller card.
            # The extra height comes from the row gap below the card.
            weeks_needed = len(cal.monthdatescalendar(self.year, month))
            if weeks_needed > 6:
                extra = (weeks_needed - 6) * day_h
                draw_box(self.c, x, top - cell_h + 14 - extra, cell_w,
                         cell_h - 14 + extra, fill=FILL_GRAY)
                # Redraw the grid on top of the taller card.
                for i, label in enumerate(labels):
                    draw_centered(self.c, label[:1], x + day_w * (i + 0.5),
                                  grid_top - 7, 5.5 if self.compact else 6)
                for week_index, week in enumerate(cal.monthdatescalendar(self.year, month)):
                    for day_index, d in enumerate(week):
                        cy = grid_y - week_index * day_h
                        cx = x + day_index * day_w
                        if d.month == month:
                            draw_centered(self.c, str(d.day),
                                          cx + day_w / 2, cy - day_h / 2 - 1,
                                          6.5 if not self.compact else 5.8)
                            self.c.linkRect("", day_id(d),
                                            (cx, cy - day_h, cx + day_w, cy),
                                            relative=1, thickness=0)
        self.finish_page()

    def month_page(self, month: int) -> None:
        key = month_id(date(self.year, month, 1))
        name = calendar.month_name[month]
        self.start_page(key)
        y = self.safe_header(f"{name} {self.year}", f"Month {month:02d}")
        nav_bottom = self.margin + 18
        if month > 1:
            prev_month = month - 1
            prev_key = month_id(date(self.year, prev_month, 1))
            prev_label = f"< {calendar.month_name[prev_month]}"
        else:
            prev_key = year_id(self.year)
            prev_label = "< Year Overview"
        if month < 12:
            next_month = month + 1
            next_key = month_id(date(self.year, next_month, 1))
            next_label = f"{calendar.month_name[next_month]} >"
        else:
            next_key = year_id(self.year)
            next_label = "Year Overview >"
        self.nav_line(nav_bottom, prev_label, prev_key, "Year Overview",
                      year_id(self.year), next_label, next_key)

        cal = calendar.Calendar(firstweekday=0 if self.week_start == "monday" else 6)
        firstweekday = 0 if self.week_start == "monday" else 6
        weekdays = [calendar.day_name[(firstweekday + i) % 7] for i in range(7)]
        x0 = self.margin
        grid_w = self.page_width - 2 * self.margin
        col_w = grid_w / 8
        day_w = (grid_w - col_w) / 7
        header_y = y - 14
        set_gray(self.c)
        for i, label in enumerate(["Wk"] + weekdays):
            cx = x0 + i * col_w if i == 0 else x0 + col_w + (i - 1) * day_w
            dw = col_w if i == 0 else day_w
            draw_box(self.c, cx, header_y - 18, dw, 18, fill=HEADER_FILL,
                     radius=3)
            draw_centered(self.c, label[:3] if i else label,
                          cx + dw / 2, header_y - 12, 7, bold=True)

        weeks = cal.monthdatescalendar(self.year, month)
        table_top = header_y - 18
        available_h = table_top - nav_bottom - 28
        row_h = available_h / max(6, len(weeks))
        for r, week in enumerate(weeks):
            top = table_top - r * row_h
            set_black(self.c)
            wk_num = week[0].isocalendar().week
            cx = x0
            draw_box(self.c, cx, top - row_h, col_w, row_h, fill=FILL_GRAY,
                     radius=3)
            draw_centered(self.c, str(wk_num), cx + col_w / 2,
                          top - row_h / 2 - 3, 8, bold=True)
            if self.week_start == "monday":
                actual_week = week[0] - timedelta(days=week[0].weekday())
            else:
                actual_week = week[0] - timedelta(days=(week[0].weekday() + 1) % 7)
            week_key = week_id(actual_week)
            if week_key in self.week_starts:
                self.c.linkRect("", week_key,
                                (cx + 2, top - row_h + 2, cx + col_w - 2, top - 2),
                                relative=1, thickness=0)

            for i, d in enumerate(week):
                cx = x0 + col_w + i * day_w
                if d.month == month:
                    draw_box(self.c, cx, top - row_h, day_w, row_h,
                             radius=3)
                    c = self.c
                    c.setFillColorRGB(*BLACK)
                    c.setFont(FONT_SEMIBOLD, 9)
                    c.drawString(cx + 4, top - 12, str(d.day))
                    c.linkRect("", day_id(d),
                               (cx + 2, top - row_h + 2, cx + day_w - 2, top - 2),
                               relative=1, thickness=0)
                else:
                    draw_box(self.c, cx, top - row_h, day_w, row_h,
                             fill=FILL_GRAY, radius=3)
        self.finish_page()

    def week_page(self, week_start_date: date) -> None:
        iso_year, iso_week = week_start_date.isocalendar().year, week_start_date.isocalendar().week
        key = week_id(week_start_date)
        start = week_start_date
        end = start + timedelta(days=6)
        self.start_page(key)
        for month in outline_week_months(start, self.year):
            self.c.bookmarkPage(outline_week_id(start, self.year, month))
        y = self.safe_header(
            f"Week {iso_week:02d}",
            f"{start.strftime('%b %-d')} to {end.strftime('%b %-d, %Y')}",
        )

        month_for_week = start if start.year == self.year else end
        month_link_key = month_id(date(self.year, month_for_week.month, 1))
        prev_start = start - timedelta(days=7)
        next_start = start + timedelta(days=7)
        prev_label = "< Previous Week" if week_id(prev_start) in self.week_starts else ""
        prev_key = week_id(prev_start) if prev_label else ""
        next_label = "Next Week >" if week_id(next_start) in self.week_starts else ""
        next_key = week_id(next_start) if next_label else ""
        self.nav_line(y - 2, prev_label, prev_key,
                      "Month(s)", month_link_key,
                      next_label, next_key)

        left = self.margin
        width = self.page_width - 2 * self.margin
        reflect_top = y - 38
        sections = ["Key Wins / Completed", "Blockers / Carry-over", "Next Week Priorities"]
        section_h = (reflect_top - self.margin - 20) / 3
        for i, title in enumerate(sections):
            top_s = reflect_top - i * section_h
            draw_text(self.c, title, left, top_s - 10, 8, True)
            # The first rule under the header is black; the rest are gray.
            self.c.setStrokeColorRGB(*BLACK)
            self.c.setLineWidth(0.8)
            self.c.line(left, top_s - 14, left + width, top_s - 14)
            set_gray(self.c)
            line_y = top_s - 14 - 20
            while line_y > top_s - section_h + 10:
                self.c.line(left, line_y, left + width, line_y)
                line_y -= 20
        self.finish_page()

    def daily_page(self, d: date) -> None:
        key = day_id(d)
        self.start_page(key)
        iso = d.isocalendar()
        y = self.safe_header(d.strftime("%A, %B %-d, %Y"),
                             f"Week {iso.week:02d}")

        monday_start = d - timedelta(days=d.weekday())
        sunday_start = d - timedelta(days=(d.weekday() + 1) % 7)
        week_start_date = monday_start if self.week_start == "monday" else sunday_start
        self.nav_line(y - 2, "Week Review", week_id(week_start_date),
                      "Month", month_id(d),
                      "Year Overview", year_id(self.year))

        table_top = y - 20
        left = self.margin
        width = self.page_width - 2 * self.margin
        fractions = [0.16, 0.20, 0.42, 0.11, 0.11]
        headers = ["Time", "Client", "Project / Task", "Hours", "AI Hrs"]
        if self.compact:
            fractions = [0.18, 0.20, 0.40, 0.11, 0.11]
            headers = ["Time", "Customer", "Project / Task", "Hours", "AI"]

        set_black(self.c)
        header_h = 22
        draw_box(self.c, left, table_top - header_h, width, header_h,
                 fill=HEADER_FILL, radius=4)
        # Keep a plain full-width rect for the header so downstream layout
        # checks can identify the table boundary.
        self.c.rect(left, table_top - header_h, width, header_h, fill=0, stroke=0)
        cx = left
        size = 7 if not self.compact else 6
        for i, (fraction, header) in enumerate(zip(fractions, headers)):
            cw = width * fraction
            if i:
                self.c.setStrokeColorRGB(*RULE_GRAY)
                self.c.setLineWidth(0.5)
                self.c.line(cx, table_top - header_h + 3, cx, table_top - 3)
            draw_centered(self.c, header, cx + cw / 2, table_top - 14, size, True)
            cx += cw

        former_footer_h = 32
        notes_ratio = 0.45
        available = table_top - header_h - former_footer_h - self.margin - 20
        top_for_rows = table_top - header_h
        available_notes = available * notes_ratio
        table_area = available - available_notes
        original_row_h = max(18, table_area / 8)
        while top_for_rows - 8 * original_row_h < self.margin + notes_ratio * 180:
            original_row_h -= 1
        original_row_h = max(17, original_row_h)
        table_height = 8 * original_row_h + former_footer_h
        row_count = 10
        row_h = table_height / row_count

        for i in range(row_count):
            top = top_for_rows - i * row_h
            set_gray(self.c)
            self.c.setStrokeColorRGB(*RULE_GRAY)
            self.c.setLineWidth(0.5)
            self.c.rect(left, top - row_h, width, row_h, fill=0, stroke=1)
            cx = left
            for fraction in fractions[:-1]:
                cx += width * fraction
                self.c.line(cx, top - row_h + 2, cx, top - 2)

        notes_top = top_for_rows - table_height - 12
        draw_text(self.c, "Notes", left, notes_top - 9, 8, True)
        gap = 10
        column_width = (width - gap) / 2
        right_column = left + column_width + gap
        line_spacing = 20 if not self.compact else 18
        # Black rule right under the header, evenly spaced with the ruled lines.
        self.c.setStrokeColorRGB(*BLACK)
        self.c.setLineWidth(0.8)
        self.c.line(left, notes_top - 16, left + width, notes_top - 16)
        set_gray(self.c)
        line_y = notes_top - 16 - line_spacing
        while line_y > self.margin + 22:
            self.c.line(left, line_y, left + column_width, line_y)
            self.c.line(right_column, line_y, left + width, line_y)
            line_y -= line_spacing

        prev_d = d - timedelta(days=1)
        next_d = d + timedelta(days=1)
        nav_y = self.margin + 5
        if d > date(self.year, 1, 1) and d < date(self.year, 12, 31):
            self.nav_line(nav_y, "< Previous Day", day_id(prev_d), "", "",
                          "Next Day >", day_id(next_d))
        elif d == date(self.year, 1, 1):
            self.nav_line(nav_y, "Year Overview", year_id(self.year), "", "",
                          "Next Day >", day_id(next_d))
        else:
            self.nav_line(nav_y, "< Previous Day", day_id(prev_d), "", "",
                          "", "")
        self.finish_page()

    def generate(self) -> None:
        # Register destinations before drawing so links can resolve forward or backward.
        self.destinations.update([year_id(self.year)])
        for month in range(1, 13):
            self.destinations.add(month_id(date(self.year, month, 1)))

        boundary = date(self.year, 1, 1) - timedelta(days=14)
        boundary_end = date(self.year, 12, 31) + timedelta(days=14)
        while boundary <= boundary_end:
            self.destinations.add(week_id(boundary))
            boundary += timedelta(days=1)

        d = date(self.year, 1, 1)
        while d.year == self.year:
            self.destinations.add(day_id(d))
            d += timedelta(days=1)

        first = date(self.year, 1, 1)
        offset = first.weekday() if self.week_start == "monday" else (first.weekday() + 1) % 7
        start = first - timedelta(days=offset) - timedelta(days=7)
        week_starts = []
        while start <= date(self.year, 12, 31) + timedelta(days=7):
            week_starts.append(start)
            self.week_starts.add(week_id(start))
            start += timedelta(days=7)
        for start in week_starts:
            self.destinations.add(week_id(start))
            self.destinations.add(week_id(start - timedelta(days=7)))
            self.destinations.add(week_id(start + timedelta(days=7)))

        self.year_page()
        for month in range(1, 13):
            self.month_page(month)

        # Weekly pages are chronological and at the end of the overview/calendar section.
        for start in week_starts:
            self.week_page(start)

        d = date(self.year, 1, 1)
        while d.year == self.year:
            self.daily_page(d)
            d += timedelta(days=1)

        self.c.addOutlineEntry(f"{self.year} Year Overview", year_id(self.year), level=0)
        for month in range(1, 13):
            first_day = date(self.year, month, 1)
            self.c.addOutlineEntry(
                f"{calendar.month_name[month]} {self.year}", month_id(first_day), level=1
            )
            for start in week_starts:
                if month not in outline_week_months(start, self.year):
                    continue
                iso = start.isocalendar()
                self.c.addOutlineEntry(
                    f"Week {iso.week:02d}, {iso.year}",
                    outline_week_id(start, self.year, month),
                    level=2,
                )
                for offset in range(7):
                    d = start + timedelta(days=offset)
                    if d.year == self.year and d.month == month:
                        self.c.addOutlineEntry(
                            d.strftime("%A, %B %-d, %Y"), day_id(d), level=3
                        )


def generate_planner(profile: DeviceProfile, year: int, week_start: str,
                     output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    week_label = "MonStart" if week_start == "monday" else "SunStart"
    output = output_dir / f"{profile.filename_name}_{year}_Planner_{week_label}.pdf"
    c = canvas.Canvas(str(output), pagesize=(profile.width, profile.height),
                      pageCompression=1)
    c.setTitle(f"{profile.name} {year} Planner")
    c.setAuthor("Supernote PDF Planner")
    c.setSubject(f"{week_start.title()}-start annual planner")
    generator = PlannerGenerator(c, profile, year, week_start)
    generator.generate()
    c.save()
    elapsed = time.perf_counter() - generator.start_time
    print(f"Generated {output} ({c.getPageNumber()} pages, {elapsed:.2f}s)")
    return output
