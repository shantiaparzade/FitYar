
from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, PageBreak
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.linecharts import HorizontalLineChart

from domain.entities import WorkoutPlan, NutritionPlan, ProgressEntry, UserProfile
from infrastructure.json_storage import paths

logger = logging.getLogger("fityar.pdf")

_styles = getSampleStyleSheet()
_title_style = ParagraphStyle("FitYarTitle", parent=_styles["Title"], textColor=colors.HexColor("#1a1a2e"))
_heading_style = ParagraphStyle("FitYarHeading", parent=_styles["Heading2"], textColor=colors.HexColor("#0f3460"))
_body_style = _styles["BodyText"]
_disclaimer_style = ParagraphStyle("Disclaimer", parent=_styles["Italic"], fontSize=8, textColor=colors.grey)


class PdfReportService:

    def _output_path(self, user_id: str, filename: str) -> Path:
        reports_dir = paths.reports_dir(user_id)
        reports_dir.mkdir(parents=True, exist_ok=True)
        return reports_dir / filename


    def export_workout_plan(self, user_id: str, profile: UserProfile, plan: WorkoutPlan) -> Path:
        filename = f"workout_plan_{plan.plan_id}.pdf"
        out_path = self._output_path(user_id, filename)

        doc = SimpleDocTemplate(str(out_path), pagesize=A4,
                                  topMargin=2 * cm, bottomMargin=2 * cm)
        elements = []

        elements.append(Paragraph("FitYar - Workout Plan", _title_style))
        elements.append(Spacer(1, 0.3 * cm))
        elements.append(Paragraph(
            f"Generated for: {profile.full_name or profile.username} &nbsp;|&nbsp; "
            f"Date: {datetime.now().strftime('%Y-%m-%d')}", _body_style))
        elements.append(Paragraph(
            f"Goal: {plan.goal.value.replace('_', ' ').title()} &nbsp;|&nbsp; "
            f"Level: {plan.experience_level.value.title()}", _body_style))
        elements.append(Spacer(1, 0.5 * cm))

        if plan.warm_up:
            elements.append(Paragraph("Warm-Up", _heading_style))
            elements.append(self._exercise_table(plan.warm_up))
            elements.append(Spacer(1, 0.4 * cm))

        elements.append(Paragraph("Main Exercises", _heading_style))
        elements.append(self._exercise_table(plan.main_exercises))
        elements.append(Spacer(1, 0.4 * cm))

        if plan.progression_strategy:
            elements.append(Paragraph("Progression Strategy", _heading_style))
            elements.append(Paragraph(plan.progression_strategy, _body_style))
            elements.append(Spacer(1, 0.4 * cm))

        elements.append(Spacer(1, 0.6 * cm))
        elements.append(Paragraph(
            "This plan is generated for general fitness purposes and is not a "
            "substitute for guidance from a qualified trainer or medical professional. "
            "Stop any exercise that causes pain and consult a professional if needed.",
            _disclaimer_style))

        doc.build(elements)
        logger.info("Exported workout PDF for user %s: %s", user_id, out_path)
        return out_path

    @staticmethod
    def _exercise_table(exercises) -> Table:
        data = [["Exercise", "Sets", "Reps", "Rest", "Notes"]]
        for ex in exercises:
            data.append([ex.name, str(ex.sets), ex.reps, f"{ex.rest_seconds}s", ex.notes])

        table = Table(data, colWidths=[5 * cm, 1.5 * cm, 2.5 * cm, 1.8 * cm, 5.7 * cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f3460")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f4f8")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        return table


    def export_nutrition_plan(self, user_id: str, profile: UserProfile,
                                plan: NutritionPlan) -> Path:
        filename = f"nutrition_plan_{plan.plan_id}.pdf"
        out_path = self._output_path(user_id, filename)

        doc = SimpleDocTemplate(str(out_path), pagesize=A4,
                                  topMargin=2 * cm, bottomMargin=2 * cm)
        elements = [
            Paragraph("FitYar - Nutrition Guidance", _title_style),
            Spacer(1, 0.3 * cm),
            Paragraph(f"Generated for: {profile.full_name or profile.username} &nbsp;|&nbsp; "
                       f"Date: {datetime.now().strftime('%Y-%m-%d')}", _body_style),
            Spacer(1, 0.5 * cm),
            Paragraph("Daily Targets", _heading_style),
        ]

        macro_data = [
            ["Calories", f"{plan.daily_calories} kcal"],
            ["Protein", f"{plan.protein_g} g"],
            ["Carbohydrates", f"{plan.carbs_g} g"],
            ["Fat", f"{plan.fat_g} g"],
            ["Water Intake", f"{plan.water_intake_liters} L"],
        ]
        table = Table(macro_data, colWidths=[6 * cm, 6 * cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#0f3460")),
            ("TEXTCOLOR", (0, 0), (0, -1), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.5 * cm))

        if plan.meal_suggestions:
            elements.append(Paragraph("Meal Suggestions", _heading_style))
            for suggestion in plan.meal_suggestions:
                elements.append(Paragraph(f"&bull; {suggestion}", _body_style))
            elements.append(Spacer(1, 0.5 * cm))

        elements.append(Paragraph(plan.disclaimer, _disclaimer_style))

        doc.build(elements)
        logger.info("Exported nutrition PDF for user %s: %s", user_id, out_path)
        return out_path


    def export_progress_report(self, user_id: str, profile: UserProfile,
                                  entries: list[ProgressEntry]) -> Path:
        filename = f"progress_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        out_path = self._output_path(user_id, filename)

        doc = SimpleDocTemplate(str(out_path), pagesize=A4,
                                  topMargin=2 * cm, bottomMargin=2 * cm)
        elements = [
            Paragraph("FitYar - Progress Report", _title_style),
            Spacer(1, 0.3 * cm),
            Paragraph(f"Generated for: {profile.full_name or profile.username} &nbsp;|&nbsp; "
                       f"Date: {datetime.now().strftime('%Y-%m-%d')}", _body_style),
            Spacer(1, 0.5 * cm),
        ]

        weight_entries = [e for e in entries if e.weight_kg is not None]
        if len(weight_entries) >= 2:
            elements.append(Paragraph("Weight Trend", _heading_style))
            elements.append(self._weight_chart(weight_entries))
            elements.append(Spacer(1, 0.5 * cm))

        elements.append(Paragraph("Entry Log", _heading_style))
        log_data = [["Date", "Weight (kg)", "Notes"]]
        for e in entries[-20:]:  # most recent 20 entries
            log_data.append([e.date, str(e.weight_kg) if e.weight_kg else "-", e.notes or "-"])
        table = Table(log_data, colWidths=[3 * cm, 3 * cm, 9 * cm])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f3460")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f4f8")]),
        ]))
        elements.append(table)

        latest_with_analysis = next((e for e in reversed(entries) if e.ai_analysis), None)
        if latest_with_analysis:
            elements.append(Spacer(1, 0.5 * cm))
            elements.append(Paragraph("Latest AI Analysis", _heading_style))
            elements.append(Paragraph(latest_with_analysis.ai_analysis, _body_style))

        elements.append(Spacer(1, 0.6 * cm))
        elements.append(Paragraph(
            "AI-generated analysis is qualitative and general in nature; it is not "
            "a medical or clinical body-composition assessment.", _disclaimer_style))

        doc.build(elements)
        logger.info("Exported progress PDF for user %s: %s", user_id, out_path)
        return out_path

    @staticmethod
    def _weight_chart(entries: list[ProgressEntry]) -> Drawing:
        drawing = Drawing(400, 180)
        chart = HorizontalLineChart()
        chart.x = 40
        chart.y = 30
        chart.height = 120
        chart.width = 320
        weights = [e.weight_kg for e in entries]
        chart.data = [weights]
        chart.categoryAxis.categoryNames = [e.date[5:] for e in entries]  # MM-DD
        chart.categoryAxis.labels.angle = 30
        chart.categoryAxis.labels.fontSize = 6
        chart.valueAxis.valueMin = max(0, min(weights) - 5)
        chart.valueAxis.valueMax = max(weights) + 5
        chart.lines[0].strokeColor = colors.HexColor("#0f3460")
        chart.lines[0].strokeWidth = 2
        drawing.add(chart)
        return drawing
