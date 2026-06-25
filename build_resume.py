"""Build Christian_Audio_Engineer_Resume.pdf from data.json.

Usage:
    python build_resume.py
    python build_resume.py --data custom_data.json --out resume.pdf
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether,
    Flowable,
)


class HRule(Flowable):
    def __init__(self, width, thickness=1.0, color=HexColor("#0EA5E9"), space_after=4):
        super().__init__()
        self.width = width
        self.thickness = thickness
        self.color = color
        self.space_after = space_after

    def wrap(self, availWidth, availHeight):
        return (self.width, self.thickness + self.space_after)

    def draw(self):
        self.canv.setStrokeColor(self.color)
        self.canv.setLineWidth(self.thickness)
        self.canv.line(0, self.space_after, self.width, self.space_after)


INK = HexColor("#0F1419")
BODY = HexColor("#1F2937")
MUTED = HexColor("#6B7280")
ACCENT = HexColor("#0EA5E9")
BG_DARK = HexColor("#0F172A")


def build_styles():
    s = getSampleStyleSheet()
    s.add(ParagraphStyle("Name", parent=s["Heading1"], fontName="Helvetica-Bold",
                         fontSize=26, leading=30, textColor=white,
                         alignment=TA_LEFT, spaceAfter=2))
    s.add(ParagraphStyle("Tagline", parent=s["Normal"], fontName="Helvetica",
                         fontSize=11, leading=14, textColor=HexColor("#94A3B8"),
                         alignment=TA_LEFT))
    s.add(ParagraphStyle("Section", parent=s["Heading2"], fontName="Helvetica-Bold",
                         fontSize=11, leading=14, textColor=INK,
                         spaceBefore=10, spaceAfter=4))
    s.add(ParagraphStyle("Role", parent=s["Normal"], fontName="Helvetica-Bold",
                         fontSize=10.5, leading=13, textColor=INK,
                         spaceBefore=4, spaceAfter=1))
    s.add(ParagraphStyle("Meta", parent=s["Normal"], fontName="Helvetica-Oblique",
                         fontSize=9, leading=11, textColor=MUTED, spaceAfter=2))
    s.add(ParagraphStyle("Body", parent=s["Normal"], fontName="Helvetica",
                         fontSize=9.5, leading=12, textColor=BODY, spaceAfter=2,
                         alignment=TA_LEFT, leftIndent=10))
    s.add(ParagraphStyle("Contact", parent=s["Normal"], fontName="Helvetica",
                         fontSize=9, leading=12, textColor=HexColor("#CBD5E1"),
                         alignment=TA_LEFT))
    return s


def header_block(data, styles):
    name = data["name"].upper()
    tagline = data.get("tagline", "")
    location = data.get("location", "")
    secondary = data.get("secondary_location", "")
    email = data.get("email", "")
    phone = data.get("phone", "")
    links = data.get("links", {})

    contact_parts = []
    if location:
        contact_parts.append(location)
    if secondary:
        contact_parts.append(secondary)
    if email:
        contact_parts.append(email)
    if phone:
        contact_parts.append(phone)
    for label in ("spotify", "soundcloud", "linkedin", "website"):
        if links.get(label):
            contact_parts.append(label.capitalize())

    contact_line = " &nbsp;|&nbsp; ".join(contact_parts) if contact_parts else "Contact &nbsp;|&nbsp; Email &nbsp;|&nbsp; Phone"

    header_data = [[
        Paragraph(name, styles["Name"]),
        Paragraph(tagline, styles["Tagline"]),
    ]]
    header_table = Table(header_data, colWidths=[4.4 * inch, 2.6 * inch])
    header_table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, 0), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ("BACKGROUND", (0, 0), (-1, -1), BG_DARK),
    ]))

    contact_table = Table(
        [[Paragraph(contact_line, styles["Contact"])]],
        colWidths=[7.0 * inch],
    )
    contact_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BG_DARK),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))

    return [header_table, contact_table, Spacer(1, 8)]


def section_rule():
    return HRule(width=7.0 * inch, thickness=1.0, color=ACCENT, space_after=4)


def section(title, items, styles):
    flow = [Paragraph(title.upper(), styles["Section"]), section_rule(), Spacer(1, 4)]
    for item in items:
        if isinstance(item, tuple):
            role, meta, bullets = item
            block = [Paragraph(role, styles["Role"])]
            if meta:
                block.append(Paragraph(meta, styles["Meta"]))
            for b in bullets:
                block.append(Paragraph(f"• {b}", styles["Body"]))
            flow.append(KeepTogether(block))
        else:
            flow.append(Paragraph(f"• {item}", styles["Body"]))
    return flow


def build(data, out_path):
    styles = build_styles()
    doc = SimpleDocTemplate(
        str(out_path),
        pagesize=LETTER,
        leftMargin=0.6 * inch,
        rightMargin=0.6 * inch,
        topMargin=0,
        bottomMargin=0.5 * inch,
        title=f"{data['name']} — {data.get('tagline', 'Resume')}",
        author=data["name"],
    )

    story = header_block(data, styles)

    if data.get("highlights"):
        story += section("Highlights", data["highlights"], styles)

    if data.get("experience"):
        exp_items = []
        for e in data["experience"]:
            meta_parts = []
            if e.get("org"):
                meta_parts.append(e["org"])
            if e.get("duration"):
                meta_parts.append(e["duration"])
            meta = " &nbsp;•&nbsp; ".join(meta_parts)
            exp_items.append((e["role"], meta, e.get("bullets", [])))
        story += section("Professional Experience", exp_items, styles)

    # creative / industry — derived from experience entries that aren't "Assistant/Head Engineer"
    # but to keep the json simple, we just skip a separate creative section if all roles are in experience.

    if data.get("skills"):
        skill_strings = [f"{s['title']}: {s.get('body', '')}" for s in data["skills"]]
        story += section("Technical Skills", skill_strings, styles)

    if data.get("education"):
        edu = data["education"]
        meta_parts = [edu.get("school", "")]
        if edu.get("year"):
            meta_parts.append(edu["year"])
        if edu.get("gpa"):
            meta_parts.append(f"GPA {edu['gpa']}")
        meta = " &nbsp;•&nbsp; ".join(p for p in meta_parts if p)
        story += section(
            "Education",
            [(edu.get("credential", ""), meta, [edu["details"]] if edu.get("details") else [])],
            styles,
        )

    # show contact placeholder note if missing
    has_contact = bool(data.get("email") or data.get("phone") or data.get("links", {}).get("spotify"))
    if not has_contact:
        note = Paragraph(
            "<i>Contact details, studio names, and project links will be added when provided.</i>",
            ParagraphStyle("placeholder", parent=styles["Body"],
                           fontName="Helvetica-Oblique", textColor=ACCENT),
        )
        story.append(Spacer(1, 6))
        story.append(note)

    doc.build(story)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default="data.json")
    p.add_argument("--out", default="Christian_Audio_Engineer_Resume.pdf")
    args = p.parse_args()

    data_path = Path(args.data)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    data = json.loads(data_path.read_text(encoding="utf-8"))
    build(data, out_path)
    print(f"Built: {out_path}")


if __name__ == "__main__":
    main()