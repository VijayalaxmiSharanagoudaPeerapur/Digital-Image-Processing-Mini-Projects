"""
Complete DIP Mini-Project Report Generator
Builds 'DIP_Mini_Project_Report.docx' according to all user requirements.
"""

import os
import sys
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def create_full_report():
    print("Initializing Document...")
    doc = docx.Document()

    # Page Setup: A4, 1-inch margins
    section = doc.sections[0]
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)

    # Enable different first page so cover page has no header/footer
    section.different_first_page_header_footer = True

    # Configure Header for subsequent pages
    header = section.header
    p_hdr = header.paragraphs[0]
    p_hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r_hdr = p_hdr.add_run("Digital Image Processing (22UCSE523) – Mini-Project Report")
    r_hdr.font.name = "Times New Roman"
    r_hdr.font.size = Pt(8.5)
    r_hdr.font.italic = True
    r_hdr.font.color.rgb = RGBColor(100, 116, 139)
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="2" w:color="CBD5E1"/></w:pBdr>')
    p_hdr._p.get_or_add_pPr().append(pBdr)

    # Configure Footer for subsequent pages
    footer = section.footer
    p_ftr = footer.paragraphs[0]
    p_ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_ftr_lbl = p_ftr.add_run("Page ")
    r_ftr_lbl.font.name = "Times New Roman"
    r_ftr_lbl.font.size = Pt(10)
    r_ftr_lbl.font.color.rgb = RGBColor(71, 85, 105)

    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'PAGE')
    p_ftr._p.append(fldSimple)

    # Helper styling functions
    def set_cell_background(cell, fill_hex):
        tcPr = cell._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

    def set_cell_margins(cell, top=140, bottom=140, left=200, right=200):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = parse_xml(f"""
            <w:tcMar {nsdecls('w')}>
                <w:top w:w="{top}" w:type="dxa"/>
                <w:bottom w:w="{bottom}" w:type="dxa"/>
                <w:left w:w="{left}" w:type="dxa"/>
                <w:right w:w="{right}" w:type="dxa"/>
            </w:tcMar>
        """)
        tcPr.append(tcMar)

    def set_cell_borders(cell, color="CBD5E1", sz="6", val="single"):
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(f"""
            <w:tcBorders {nsdecls('w')}>
                <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                <w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
                <w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            </w:tcBorders>
        """)
        tcPr.append(borders)

    def add_h1(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(16)
        run.font.bold = True
        run.font.color.rgb = RGBColor(0, 32, 96) # Dark Blue
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(13)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)
        run.font.bold = True
        run.font.color.rgb = RGBColor(15, 23, 42) # Slate 900
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(9)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12.5)
        run.font.bold = True
        run.font.color.rgb = RGBColor(51, 65, 85) # Slate 700
        return p

    def add_body_p(text, space_after=6, bold_prefix=None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(space_after)
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.font.name = "Times New Roman"
            r_pre.font.size = Pt(12)
            r_pre.font.bold = True
            r_pre.font.color.rgb = RGBColor(15, 23, 42)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(12)
        r.font.color.rgb = RGBColor(30, 41, 59)
        return p

    def add_bullet_p(bold_title, text):
        p = doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_after = Pt(4)
        r_b = p.add_run(bold_title)
        r_b.font.name = "Times New Roman"
        r_b.font.size = Pt(12)
        r_b.font.bold = True
        r_b.font.color.rgb = RGBColor(15, 23, 42)
        r_t = p.add_run(text)
        r_t.font.name = "Times New Roman"
        r_t.font.size = Pt(12)
        r_t.font.color.rgb = RGBColor(30, 41, 59)
        return p

    def add_code_box(code_str, caption_title=None):
        if caption_title:
            p_cap = doc.add_paragraph()
            p_cap.paragraph_format.space_before = Pt(8)
            p_cap.paragraph_format.space_after = Pt(3)
            p_cap.paragraph_format.keep_with_next = True
            run_cap = p_cap.add_run(caption_title)
            run_cap.font.name = "Times New Roman"
            run_cap.font.size = Pt(11)
            run_cap.font.bold = True
            run_cap.font.color.rgb = RGBColor(30, 41, 59)

        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.cell(0, 0)
        cell.width = Inches(6.5)

        set_cell_background(cell, "F8FAFC")
        set_cell_borders(cell, color="CBD5E1", sz="6", val="single")
        set_cell_margins(cell, top=140, bottom=140, left=200, right=200)

        lines = code_str.strip().split("\n")
        for i, line in enumerate(lines):
            if i == 0:
                p = cell.paragraphs[0]
            else:
                p = cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            run = p.add_run(line if line else " ")
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(15, 23, 42)

        p_spacer = doc.add_paragraph()
        p_spacer.paragraph_format.space_before = Pt(0)
        p_spacer.paragraph_format.space_after = Pt(6)

    def add_snapshot_placeholder(placeholder_title, description):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.cell(0, 0)
        cell.width = Inches(6.5)

        trPr = tbl.rows[0]._tr.get_or_add_trPr()
        trHeight = parse_xml(f'<w:trHeight {nsdecls("w")} w:val="2800" w:hRule="atLeast"/>')
        trPr.append(trHeight)

        set_cell_background(cell, "F8FAFC")
        set_cell_borders(cell, color="94A3B8", sz="8", val="dashed")
        set_cell_margins(cell, top=240, bottom=240, left=240, right=240)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

        p1 = cell.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p1.paragraph_format.space_before = Pt(12)
        p1.paragraph_format.space_after = Pt(4)
        run1 = p1.add_run(f"📷 {placeholder_title}")
        run1.font.name = "Times New Roman"
        run1.font.size = Pt(11.5)
        run1.font.bold = True
        run1.font.color.rgb = RGBColor(30, 41, 59)

        p2 = cell.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.space_before = Pt(2)
        p2.paragraph_format.space_after = Pt(12)
        run2 = p2.add_run(description)
        run2.font.name = "Times New Roman"
        run2.font.size = Pt(10)
        run2.font.italic = True
        run2.font.color.rgb = RGBColor(100, 116, 139)

        p_spacer = doc.add_paragraph()
        p_spacer.paragraph_format.space_before = Pt(0)
        p_spacer.paragraph_format.space_after = Pt(8)

    # =========================================================================
    # 1. FRONT PAGE / COVER PAGE (Matches user uploaded PDF exactly)
    # =========================================================================
    print("Building Front Page (User's Design)...")

    # College Name
    p_c1 = doc.add_paragraph()
    p_c1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_c1.paragraph_format.space_before = Pt(8)
    p_c1.paragraph_format.space_after = Pt(2)
    r_c1 = p_c1.add_run("SDM COLLEGE OF ENGINEERING AND TECHNOLOGY,")
    r_c1.font.name = "Times New Roman"
    r_c1.font.size = Pt(15)
    r_c1.font.bold = True
    r_c1.font.color.rgb = RGBColor(0, 32, 96)

    # City / Pincode
    p_c2 = doc.add_paragraph()
    p_c2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_c2.paragraph_format.space_before = Pt(0)
    p_c2.paragraph_format.space_after = Pt(2)
    r_c2 = p_c2.add_run("Dharwad – 580002")
    r_c2.font.name = "Times New Roman"
    r_c2.font.size = Pt(13.5)
    r_c2.font.bold = True
    r_c2.font.color.rgb = RGBColor(0, 32, 96)

    # Affiliation
    p_c3 = doc.add_paragraph()
    p_c3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_c3.paragraph_format.space_before = Pt(0)
    p_c3.paragraph_format.space_after = Pt(8)
    r_c3 = p_c3.add_run("(An autonomous institution affiliated to Visvesvaraya Technological\nUniversity, Belagavi – 590018)")
    r_c3.font.name = "Times New Roman"
    r_c3.font.size = Pt(11)
    r_c3.font.color.rgb = RGBColor(0, 80, 160)

    # Logo
    logo_path = os.path.join(os.getcwd(), "cover_logo.jpeg")
    if os.path.exists(logo_path):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_before = Pt(4)
        p_logo.paragraph_format.space_after = Pt(8)
        run_logo = p_logo.add_run()
        run_logo.add_picture(logo_path, width=Inches(1.55))

    # Department Name
    p_dept = doc.add_paragraph()
    p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dept.paragraph_format.space_before = Pt(4)
    p_dept.paragraph_format.space_after = Pt(2)
    r_dept = p_dept.add_run("DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING")
    r_dept.font.name = "Times New Roman"
    r_dept.font.size = Pt(13)
    r_dept.font.bold = True
    r_dept.font.color.rgb = RGBColor(192, 0, 0) # Red

    # Course Name
    p_crs = doc.add_paragraph()
    p_crs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_crs.paragraph_format.space_before = Pt(0)
    p_crs.paragraph_format.space_after = Pt(8)
    r_crs = p_crs.add_run("Digital Image Processing (22UCSE523)")
    r_crs.font.name = "Times New Roman"
    r_crs.font.size = Pt(13)
    r_crs.font.bold = True
    r_crs.font.color.rgb = RGBColor(0, 0, 0)

    # Red horizontal rule
    p_rule1 = doc.add_paragraph()
    p_rule1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_rule1.paragraph_format.space_before = Pt(2)
    p_rule1.paragraph_format.space_after = Pt(6)
    pBdr1 = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="C00000"/></w:pBdr>')
    p_rule1._p.get_or_add_pPr().append(pBdr1)

    # Project Title
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(6)
    p_title.paragraph_format.space_after = Pt(6)
    r_title = p_title.add_run('“DIGITAL IMAGE PROCESSING\nMINI-PROJECT REPORT”')
    r_title.font.name = "Times New Roman"
    r_title.font.size = Pt(18)
    r_title.font.bold = True
    r_title.font.color.rgb = RGBColor(0, 32, 96)

    # Maroon horizontal rule
    p_rule2 = doc.add_paragraph()
    p_rule2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_rule2.paragraph_format.space_before = Pt(4)
    p_rule2.paragraph_format.space_after = Pt(16)
    pBdr2 = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="1" w:color="993300"/></w:pBdr>')
    p_rule2._p.get_or_add_pPr().append(pBdr2)

    # Student Info Table / Paragraphs (Left-aligned)
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_sub.paragraph_format.space_before = Pt(6)
    p_sub.paragraph_format.space_after = Pt(2)
    r_sub = p_sub.add_run("Submitted By:")
    r_sub.font.name = "Times New Roman"
    r_sub.font.size = Pt(12)
    r_sub.font.bold = True
    r_sub.font.color.rgb = RGBColor(15, 23, 42)

    p_stu = doc.add_paragraph()
    p_stu.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_stu.paragraph_format.line_spacing = 1.35
    p_stu.paragraph_format.space_before = Pt(2)
    p_stu.paragraph_format.space_after = Pt(24)
    
    r_name_lbl = p_stu.add_run("Name : ")
    r_name_lbl.font.name = "Times New Roman"
    r_name_lbl.font.size = Pt(12)
    r_name_lbl.font.bold = True
    r_name_val = p_stu.add_run("Vijayalaxmi S Peerapur\n")
    r_name_val.font.name = "Times New Roman"
    r_name_val.font.size = Pt(12)

    r_usn_lbl = p_stu.add_run("USN  : ")
    r_usn_lbl.font.name = "Times New Roman"
    r_usn_lbl.font.size = Pt(12)
    r_usn_lbl.font.bold = True
    r_usn_val = p_stu.add_run("2SD24CS123\n")
    r_usn_val.font.name = "Times New Roman"
    r_usn_val.font.size = Pt(12)

    r_cls_lbl = p_stu.add_run("Class : ")
    r_cls_lbl.font.name = "Times New Roman"
    r_cls_lbl.font.size = Pt(12)
    r_cls_lbl.font.bold = True
    r_cls_val = p_stu.add_run("V Semester A-Division")
    r_cls_val.font.name = "Times New Roman"
    r_cls_val.font.size = Pt(12)

    # Guide Info & Academic Year (Centered at bottom)
    p_gd1 = doc.add_paragraph()
    p_gd1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_gd1.paragraph_format.space_before = Pt(16)
    p_gd1.paragraph_format.space_after = Pt(2)
    r_gd1 = p_gd1.add_run("Under the guidance of")
    r_gd1.font.name = "Times New Roman"
    r_gd1.font.size = Pt(11.5)
    r_gd1.font.italic = True
    r_gd1.font.color.rgb = RGBColor(71, 85, 105)

    p_gd2 = doc.add_paragraph()
    p_gd2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_gd2.paragraph_format.space_before = Pt(0)
    p_gd2.paragraph_format.space_after = Pt(3)
    r_gd2 = p_gd2.add_run("Dr. Vidyagouri Kulkarni")
    r_gd2.font.name = "Times New Roman"
    r_gd2.font.size = Pt(13.5)
    r_gd2.font.bold = True
    r_gd2.font.color.rgb = RGBColor(0, 0, 0)

    p_yr = doc.add_paragraph()
    p_yr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_yr.paragraph_format.space_before = Pt(2)
    p_yr.paragraph_format.space_after = Pt(0)
    r_yr = p_yr.add_run("Academic Year 2026 – 27")
    r_yr.font.name = "Times New Roman"
    r_yr.font.size = Pt(12.5)
    r_yr.font.bold = True
    r_yr.font.color.rgb = RGBColor(0, 32, 96)

    # PAGE BREAK after Cover Page
    doc.add_page_break()

    # =========================================================================
    # 2. TABLE OF CONTENTS
    # =========================================================================
    print("Building Table of Contents...")
    p_toc_title = doc.add_paragraph()
    p_toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc_title.paragraph_format.space_before = Pt(12)
    p_toc_title.paragraph_format.space_after = Pt(16)
    r_toc_t = p_toc_title.add_run("TABLE OF CONTENTS")
    r_toc_t.font.name = "Times New Roman"
    r_toc_t.font.size = Pt(16)
    r_toc_t.font.bold = True
    r_toc_t.font.color.rgb = RGBColor(0, 32, 96)

    toc_items = [
        ("1. Introduction", "3", True),
        ("2. Project 1: Salt-and-Pepper Noise Removal", "4", True),
        ("    2.1 Problem Definition", "4", False),
        ("    2.2 Theoretical Concepts", "4", False),
        ("    2.3 Important Source Code Functions", "5", False),
        ("    2.4 Results and Snapshots", "7", False),
        ("3. Project 2: Broken Character Restoration", "8", True),
        ("    3.1 Problem Definition", "8", False),
        ("    3.2 Theoretical Concepts", "8", False),
        ("    3.3 Important Source Code Functions", "9", False),
        ("    3.4 Results and Snapshots", "11", False),
        ("4. Project 3: Document Segmentation Under Uneven Lighting", "12", True),
        ("    4.1 Problem Definition", "12", False),
        ("    4.2 Theoretical Concepts", "12", False),
        ("    4.3 Important Source Code Functions", "13", False),
        ("    4.4 Results and Snapshots", "15", False),
        ("5. Project 4: Leaf Shape Representation Using Chain Codes", "16", True),
        ("    5.1 Problem Definition", "16", False),
        ("    5.2 Theoretical Concepts", "16", False),
        ("    5.3 Important Source Code Functions", "17", False),
        ("    5.4 Results and Snapshots", "20", False),
        ("6. Conclusion", "21", True),
        ("7. References", "22", True)
    ]

    for title, pg, is_major in toc_items:
        p_item = doc.add_paragraph()
        p_item.paragraph_format.space_before = Pt(3 if is_major else 1)
        p_item.paragraph_format.space_after = Pt(3 if is_major else 1)
        p_item.paragraph_format.line_spacing = 1.15
        
        # We use a 2-column borderless table for robust right-aligned page numbering across all Word versions
        # Or paragraph tab stop. Let's create tab stop at 6.5 inches with dot leader.
        p_item.paragraph_format.tab_stops.add_tab_stop(Inches(6.4), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT, docx.enum.text.WD_TAB_LEADER.DOTS)
        
        r_title = p_item.add_run(title)
        r_title.font.name = "Times New Roman"
        r_title.font.size = Pt(11.5 if is_major else 11)
        r_title.font.bold = is_major
        r_title.font.color.rgb = RGBColor(0, 32, 96) if is_major else RGBColor(30, 41, 59)

        r_tab = p_item.add_run(f"\t{pg}")
        r_tab.font.name = "Times New Roman"
        r_tab.font.size = Pt(11.5 if is_major else 11)
        r_tab.font.bold = is_major
        r_tab.font.color.rgb = RGBColor(0, 32, 96) if is_major else RGBColor(51, 65, 85)

    # PAGE BREAK after TOC
    doc.add_page_break()

    # =========================================================================
    # 3. SECTION 1: INTRODUCTION
    # =========================================================================
    print("Building Section 1: Introduction...")
    add_h1("1. INTRODUCTION")

    add_body_p(
        "Digital Image Processing (DIP) encompasses the synthesis, manipulation, and analysis of multidimensional visual "
        "signals using general-purpose digital computers. In physical reality, optical imagery is continuous in both spatial "
        "coordinates and radiant intensity. Through modern optoelectronic sensor arrays, continuous physical radiance is "
        "discretized across a uniform spatial grid via sampling and mapped to finite discrete brightness levels via quantization. "
        "The resulting digital image is mathematically modeled as a two-dimensional matrix or tensor f(x, y), where each spatial "
        "coordinate pair (x, y) indexes a picture element (pixel) holding an integer intensity or spectral chromaticity vector."
    )

    add_body_p(
        "Contemporary computer vision and digital image processing architectures are traditionally structured into three cohesive "
        "analytical tiers: low-level processing, mid-level processing, and high-level image interpretation:",
        bold_prefix="Processing Hierarchy in Image Processing Systems: "
    )

    add_bullet_p(
        "Low-Level Processing: ",
        "Characterized by operations where both the input and output are raw raster images. Key objectives include spatial "
        "noise filtering, contrast adjustment, sharpening, and morphological structuring. These algorithms suppress hardware-induced "
        "artifacts and enhance salient structural details without semantic abstraction."
    )
    add_bullet_p(
        "Mid-Level Processing: ",
        "Bridges primitive pixel grids and semantic knowledge representation. Typical operations include spatial thresholding, "
        "region segmentation, and closed boundary contour extraction. The input is a processed image, but the output consists of "
        "extracted geometric primitives, such as connected component masks, edge lists, and contour point coordinates."
    )
    add_bullet_p(
        "High-Level Processing: ",
        "Encompasses structural feature extraction, quantitative descriptor encoding, pattern classification, and cognitive visual "
        "reasoning. At this stage, extracted geometric contours are converted into compact mathematical descriptors (e.g., Freeman "
        "chain codes and invariant shape moments) to execute automated object recognition and taxonomic classification."
    )

    add_body_p(
        "Purpose of Implementing the Four Mini-Projects: ",
        bold_prefix="Curricular Objectives: "
    )
    add_body_p(
        "The four laboratory mini-projects implemented in this curriculum are systematically engineered to demonstrate this full "
        "continuum of digital image processing. Each project investigates a distinct real-world processing challenge using rigorous "
        "algorithmic formulation, quantitative validation, and interactive software implementation:"
    )
    add_bullet_p(
        "Project 1 (Salt-and-Pepper Noise Removal): ",
        "Evaluates the profound mathematical divergence between linear spatial averaging (Mean filter) and non-linear order-statistic "
        "sorting (Median filter) for eliminating extreme impulse noise spikes while preserving sharp structural boundaries."
    )
    add_bullet_p(
        "Project 2 (Restoration of Broken Characters): ",
        "Investigates set-theoretic mathematical morphology, demonstrating how morphological closing (dilation followed by erosion) "
        "utilizing Square and Cross structuring elements repairs fractured character strokes and reconnects fragmented document glyphs."
    )
    add_bullet_p(
        "Project 3 (Document Segmentation Under Uneven Lighting): ",
        "Addresses the acute failure of global intensity thresholding under localized shadow falloff and non-uniform illumination "
        "gradients, solving the problem via local Adaptive Mean and Adaptive Gaussian neighborhood thresholding."
    )
    add_bullet_p(
        "Project 4 (Leaf Shape Representation Using Chain Codes): ",
        "Implements topological contour extraction, Freeman 4-directional and 8-directional chain coding, compact geometric feature "
        "synthesis, and cosine similarity matching to achieve automated leaf species classification across an independent evaluation benchmark."
    )

    # PAGE BREAK after Introduction
    doc.add_page_break()

    # =========================================================================
    # 4. SECTION 2: PROJECT 1: NOISE REMOVAL
    # =========================================================================
    print("Building Section 2: Project 1 (Noise Removal)...")
    add_h1("2. PROJECT 1: SALT-AND-PEPPER NOISE REMOVAL")

    add_h2("2.1 Problem Definition")
    add_body_p(
        "Salt-and-pepper noise, formally categorized as independent impulse noise or bipolar fixed-value noise, is one of the most "
        "prevalent degradations afflicting digital imaging pipelines. It manifests as randomly scattered pixels that take on saturated "
        "maximum brightness (salt, intensity 255 in 8-bit depth) or minimum brightness (pepper, intensity 0), completely overwriting "
        "the underlying true radiance of the scene. Physically, impulse noise originates from malfunctioning photodiode sensor cells, "
        "transient analog-to-digital converter (ADC) timing errors, dead pixels in charge-coupled device (CCD) and complementary "
        "metal-oxide-semiconductor (CMOS) matrices, or electrostatic transmission spikes across lossy communication channels."
    )
    add_body_p(
        "The presence of impulse noise severely undermines downstream vision algorithms such as edge detectors, morphological operators, "
        "and feature extractors, because gradient computations interpret binary intensity spikes as spurious high-frequency edges. "
        "Consequently, robust noise suppression is an essential preliminary step. However, spatial filtering faces a critical engineering "
        "trade-off: the filter must completely eliminate corrupted outlier pixels without blurring authentic high-frequency edges, fine textures, "
        "and fine geometric details."
    )

    add_h2("2.2 Theoretical Concepts")
    add_body_p(
        "Mathematical Model of Impulse Noise: ",
        bold_prefix="Impulse Noise Generation: "
    )
    add_body_p(
        "Let I(x, y) denote the uncorrupted true image and let Inoisy(x, y) represent the noise-degraded observation. For a noise density "
        "ratio p ∈ [0, 1], the probability distribution governing each pixel is formulated as:"
    )
    add_body_p(
        "Inoisy(x, y) = 0 with probability p / 2 (Pepper Noise)\n"
        "Inoisy(x, y) = 255 with probability p / 2 (Salt Noise)\n"
        "Inoisy(x, y) = I(x, y) with probability 1 - p (Uncorrupted Pixel)"
    )

    add_body_p(
        "Linear Mean Filtering (Box Filter): ",
        bold_prefix="Linear Spatial Averaging: "
    )
    add_body_p(
        "The Mean filter operates as a linear shift-invariant spatial convolution. For an odd kernel dimension k × k centered at (x, y), "
        "the filtered output is defined by the spatial arithmetic mean of all pixels falling within neighborhood Sk,k:"
    )
    add_body_p(
        "Imean(x, y) = (1 / k²) * ∑ ∑ Inoisy(x + s, y + t), where s, t ∈ [-(k-1)/2, (k-1)/2]"
    )
    add_body_p(
        "Why Mean Filtering Fails on Impulse Noise: Because arithmetic averaging treats all neighborhood pixels equally, extreme outliers "
        "(0 or 255) are arithmetically averaged into adjacent clean pixels. Instead of eliminating the noise, the mean filter diffuses the "
        "corrupted values into visible, washed-out grey halos. Simultaneously, true structural edges are convolved with a low-pass box "
        "kernel, severely smearing object contours and destroying high-frequency sharpness."
    )

    add_body_p(
        "Non-Linear Median Filtering: ",
        bold_prefix="Order-Statistic Filtering: "
    )
    add_body_p(
        "The Median filter is a non-linear order-statistic filter. Instead of computing a weighted sum, it samples all pixel intensities "
        "within the spatial neighborhood Sk,k, sorts them into ascending numerical sequence, and assigns the exact statistical median "
        "(middle element) to the central coordinate:"
    )
    add_body_p(
        "Imedian(x, y) = median { Inoisy(x + s, y + t) | (s, t) ∈ Sk,k }"
    )
    add_body_p(
        "Why Median Filtering Performs Superiorly: In salt-and-pepper noise, corrupted values occupy the absolute extremes of the dynamic "
        "range (0 and 255). When sorted into ascending order, salt noise collects at the highest indices and pepper noise collects at the "
        "lowest indices. Provided that the total number of noise impulses within the window does not exceed half the window area "
        "(i.e., less than (k² - 1) / 2 corrupted pixels), the middle ranked value is guaranteed to be an authentic, uncorrupted pixel "
        "from the local neighborhood. Consequently, the noise spike is 100% discarded without altering the local intensity. Furthermore, "
        "when a neighborhood straddles a sharp monotonic edge, the median filter selects a pixel from either the bright or dark region "
        "without generating intermediate grey values, thereby preserving sharp step edges."
    )

    add_body_p(
        "Image Quality Evaluation Metrics: ",
        bold_prefix="Quantitative Fidelity Measures: "
    )
    add_body_p(
        "To quantitatively benchmark restoration fidelity against the uncorrupted reference image Iref(x, y), three standard mathematical "
        "metrics are implemented:"
    )
    add_bullet_p(
        "Mean Squared Error (MSE): ",
        "Computes cumulative squared Euclidean error across all M × N pixel coordinates: "
        "MSE = (1 / (M * N)) * ∑ ∑ [Iref(x, y) - Itest(x, y)]². An MSE of 0 indicates perfect pixel-level identity."
    )
    add_bullet_p(
        "Peak Signal-to-Noise Ratio (PSNR): ",
        "Expressed in logarithmic decibels (dB), scaling the maximum dynamic range (MAX_I = 255) against MSE: "
        "PSNR = 10 * log10(MAX_I² / MSE). Higher PSNR reflects superior reconstruction quality, with values above 30 dB indicating "
        "excellent visual fidelity."
    )
    add_bullet_p(
        "Structural Similarity Index Measure (SSIM): ",
        "A perceptual quality metric measuring structural preservation by evaluating three independent components: luminance l(x, y), "
        "contrast c(x, y), and structural correlation s(x, y). SSIM ranges from -1 to +1, where +1 represents identical structural and perceptual fidelity."
    )

    add_h2("2.3 Important Source Code Functions")
    add_body_p(
        "The following functions represent the complete, unedited source code implementing Project 1's core noise simulation, spatial "
        "filtering, and quantitative fidelity assessment. All functions are extracted directly from utils/image_processing.py and utils/metrics.py."
    )

    add_code_box(
'''def add_salt_and_pepper_noise(image: np.ndarray, noise_ratio: float, seed: int = 42) -> np.ndarray:
    """
    Add Salt-and-Pepper noise to an image.
    - noise_ratio: fraction of pixels to corrupt (e.g., 0.05 for 5%)
    - Salt (intensity 255) and Pepper (intensity 0) are evenly distributed.
    """
    np.random.seed(seed)
    noisy = image.copy()
    num_noise = int(noise_ratio * image.shape[0] * image.shape[1])
    
    # Coordinates for salt noise (white pixels)
    num_salt = num_noise // 2
    y_salt = np.random.randint(0, image.shape[0], num_salt)
    x_salt = np.random.randint(0, image.shape[1], num_salt)
    noisy[y_salt, x_salt] = 255

    # Coordinates for pepper noise (black pixels)
    num_pepper = num_noise - num_salt
    y_pepper = np.random.randint(0, image.shape[0], num_pepper)
    x_pepper = np.random.randint(0, image.shape[1], num_pepper)
    noisy[y_pepper, x_pepper] = 0

    return noisy''',
        caption_title="Function 1: add_salt_and_pepper_noise (from utils/image_processing.py)"
    )

    add_code_box(
'''def apply_median_filter(image: np.ndarray, kernel_size: int) -> np.ndarray:
    """
    Apply Median Filter.
    Ideal for salt-and-pepper noise because it replaces noisy outliers
    with the statistical median of neighborhood pixel values.
    """
    # Kernel size must be an odd positive integer (3, 5, 7, etc.)
    if kernel_size % 2 == 0:
        kernel_size += 1
    return cv2.medianBlur(image, kernel_size)''',
        caption_title="Function 2: apply_median_filter (from utils/image_processing.py)"
    )

    add_code_box(
'''def apply_mean_filter(image: np.ndarray, kernel_size: int) -> np.ndarray:
    """
    Apply Mean (Box/Average) Filter.
    Computes local arithmetic average. Smears salt and pepper noise into surrounding pixels.
    """
    return cv2.blur(image, (kernel_size, kernel_size))''',
        caption_title="Function 3: apply_mean_filter (from utils/image_processing.py)"
    )

    add_code_box(
'''def calculate_mse(image_ref: np.ndarray, image_test: np.ndarray) -> float:
    """
    Calculate Mean Squared Error (MSE) between reference and test image.
    Formula: MSE = (1 / (M * N)) * sum((I_ref - I_test)^2)
    Lower MSE indicates closer resemblance to the reference image.
    """
    # Ensure both images have the same shape and type float
    ref = image_ref.astype(np.float64)
    test = image_test.astype(np.float64)
    
    # In case dimensions differ slightly, resize test to ref
    if ref.shape != test.shape:
        test = cv2.resize(test, (ref.shape[1], ref.shape[0]))
        
    mse_val = np.mean((ref - test) ** 2)
    return float(mse_val)''',
        caption_title="Function 4: calculate_mse (from utils/metrics.py)"
    )

    add_code_box(
'''def calculate_psnr(image_ref: np.ndarray, image_test: np.ndarray) -> float:
    """
    Calculate Peak Signal-to-Noise Ratio (PSNR) in decibels (dB).
    Formula: PSNR = 10 * log10(MAX_I^2 / MSE)
    Higher PSNR indicates superior reconstruction quality.
    """
    mse_val = calculate_mse(image_ref, image_test)
    if mse_val == 0.0:
        return 100.0  # Perfect reconstruction (infinite PSNR capped for UI display)
    
    max_pixel = 255.0
    psnr_val = 10.0 * np.log10((max_pixel ** 2) / mse_val)
    return float(psnr_val)''',
        caption_title="Function 5: calculate_psnr (from utils/metrics.py)"
    )

    add_code_box(
'''def calculate_ssim(image_ref: np.ndarray, image_test: np.ndarray) -> float:
    """
    Calculate Structural Similarity Index (SSIM).
    SSIM measures luminance, contrast, and structural correlation.
    Range: [-1, 1], where 1 represents identical structural fidelity.
    """
    # SSIM is traditionally calculated on luminance/grayscale
    if image_ref.ndim == 3 and image_ref.shape[2] == 3:
        ref_gray = cv2.cvtColor(image_ref, cv2.COLOR_BGR2GRAY)
    else:
        ref_gray = image_ref.copy()
        
    if image_test.ndim == 3 and image_test.shape[2] == 3:
        test_gray = cv2.cvtColor(image_test, cv2.COLOR_BGR2GRAY)
    else:
        test_gray = image_test.copy()
        
    if ref_gray.shape != test_gray.shape:
        test_gray = cv2.resize(test_gray, (ref_gray.shape[1], ref_gray.shape[0]))
        
    # Scale large images to max dimension 384 for fast real-time interactive computation
    max_dim = max(ref_gray.shape[0], ref_gray.shape[1])
    if max_dim > 384:
        scale = 384.0 / max_dim
        new_w = max(16, int(ref_gray.shape[1] * scale))
        new_h = max(16, int(ref_gray.shape[0] * scale))
        ref_gray = cv2.resize(ref_gray, (new_w, new_h), interpolation=cv2.INTER_AREA)
        test_gray = cv2.resize(test_gray, (new_w, new_h), interpolation=cv2.INTER_AREA)

    score = ssim_func(ref_gray, test_gray, full=False, data_range=255)
    return float(score)''',
        caption_title="Function 6: calculate_ssim (from utils/metrics.py)"
    )

    add_h2("2.4 Results and Snapshots")
    add_body_p("The visual and quantitative results obtained from the execution of Project 1 are represented below:")

    add_snapshot_placeholder(
        "Paste Snapshot 1: Original, Noisy, Mean Filtered and Median Filtered Images",
        "(Paste screenshot showing the 4-panel comparison: Clean Reference Image, Salt-and-Pepper Noisy Image, "
        "Mean Filtered Image showing blurred noise patches, and Median Filtered Image showing complete noise suppression)"
    )

    add_snapshot_placeholder(
        "Paste Snapshot 2: Image Quality Measure Comparison",
        "(Paste screenshot showing the quantitative performance metrics table: MSE, PSNR in dB, and SSIM scores "
        "benchmarked across 3×3 and 5×5 kernel configurations for both filters)"
    )

    # PAGE BREAK after Project 1
    doc.add_page_break()

    # =========================================================================
    # 5. SECTION 3: PROJECT 2: BROKEN CHARACTER RESTORATION
    # =========================================================================
    print("Building Section 3: Project 2 (Broken Character Restoration)...")
    add_h1("3. PROJECT 2: BROKEN CHARACTER RESTORATION")

    add_h2("3.1 Problem Definition")
    add_body_p(
        "In document image processing, optical character recognition (OCR), and digital archival preservation, textual artifacts "
        "frequently suffer from micro-discontinuities, stroke fragmentation, and hairline cracks. Broken character phenomena stem from "
        "physical degradation factors including degraded or aged paper substrates, faded typewriter ribbons, non-uniform toner adhesion "
        "during electrostatic xerography (photocopying), poor print contrast, or aggressive global thresholding during digitization. "
        "When an unbroken glyph (such as 'e', 'o', 'a', or 'B') experiences stroke fractures, optical character recognition engines "
        "fail catastrophically, misclassifying fragmented components as punctuation marks, foreign symbols, or spurious noise segments. "
        "Restoring topological stroke connectivity without artificially swelling or merging adjacent character glyphs is a pivotal requirement."
    )

    add_h2("3.2 Theoretical Concepts")
    add_body_p(
        "Document Binarization via Otsu's Method: ",
        bold_prefix="Automatic Binarization: "
    )
    add_body_p(
        "Mathematical morphological operations require a binary image representation where text strokes constitute the foreground "
        "(value 255) and paper constitutes the background (value 0). Otsu's algorithm performs non-parametric, unsupervised threshold "
        "selection by calculating normalized histogram probabilities p(i) and finding the threshold t* that maximizes between-class variance σB²(t):"
    )
    add_body_p(
        "σB²(t) = ω0(t) * ω1(t) * [μ0(t) - μ1(t)]²\n"
        "where ω0(t) and ω1(t) denote the cumulative class probabilities of background and foreground, and μ0(t) and μ1(t) represent their respective mean intensities."
    )

    add_body_p(
        "Mathematical Morphology & Structuring Elements: ",
        bold_prefix="Set-Theoretic Morphology: "
    )
    add_body_p(
        "Mathematical morphology treats a binary image as a discrete subset A ⊆ Z² and probes its geometric topology using a small, "
        "predetermined shape called a Structuring Element (SE), denoted B ⊆ Z². The origin of B acts as the reference point for translation. "
        "The project analyzes two distinct structuring element geometries across 3×3 and 5×5 spatial supports:"
    )
    add_bullet_p(
        "Square Structuring Element (cv2.MORPH_RECT): ",
        "Possesses uniform 8-connectivity. It dilates and erodes simultaneously along horizontal, vertical, and diagonal vectors, "
        "making it highly effective for omnidirectional stroke bridging."
    )
    add_bullet_p(
        "Cross Structuring Element (cv2.MORPH_CROSS): ",
        "Enforces strict 4-connectivity by activating only orthogonal neighbors (East, North, West, South) while zeroing out diagonals. "
        "It excels at repairing orthogonal hairline breaks while minimizing accidental diagonal stroke merging."
    )

    add_body_p(
        "Morphological Dilation and Erosion: ",
        bold_prefix="Fundamental Morphological Operators: "
    )
    add_body_p(
        "Morphological Dilation of set A by structuring element B expands the foreground boundaries, bridging gaps smaller than the dimension of B:\n"
        "A ⊕ B = { z ∈ Z² | (B̂)z ∩ A ≠ ∅ }\n"
        "Conversely, Morphological Erosion of set A by B shrinks the foreground boundaries, stripping away boundary pixels:\n"
        "A ⊖ B = { z ∈ Z² | (B)z ⊆ A }"
    )

    add_body_p(
        "Morphological Closing for Stroke Restoration: ",
        bold_prefix="Closing Formulation: "
    )
    add_body_p(
        "Morphological Closing is defined mathematically as a dilation followed by an erosion using the identical structuring element B:\n"
        "A • B = (A ⊕ B) ⊖ B\n"
        "Mechanism of Action: The initial dilation step causes opposing stroke edges of a fracture to expand toward one another, fusing "
        "across the gap and eliminating micro-breaks. The subsequent erosion step then contracts the outer boundaries back to their original "
        "scale. However, because the newly formed bridge now possesses a spatial width exceeding the structuring element's dimensions, the "
        "subsequent erosion cannot delete it. Thus, morphological closing repairs fractures and smooths inward contours without permanently "
        "inflating the overall stroke width or altering character font weights."
    )

    add_body_p(
        "Connected Component Analysis (CCA): ",
        bold_prefix="Quantitative Restoration Measures: "
    )
    add_body_p(
        "To objectively verify character restoration, the project computes Connected Component Analysis using 8-connectivity. In a severely "
        "fractured document, broken characters produce an artificially high component count because each isolated stroke fragment is registered "
        "as an independent object. When morphological closing successfully bridges these fractures, disconnected fragments fuse into unified, "
        "topologically intact character glyphs, resulting in a measurable drop in connected component count and a controlled increase in "
        "valid foreground pixel mass."
    )

    add_h2("3.3 Important Source Code Functions")
    add_body_p(
        "The following functions represent the complete, unedited source code implementing Project 2's automatic binarization, morphological "
        "closing, connected component analysis, and foreground pixel counting. Sourced directly from utils/image_processing.py and utils/metrics.py."
    )

    add_code_box(
'''# Automatic Binary Thresholding (Otsu's Method) extracted from pages/2_Broken_Character_Restoration.py
# Converts grayscale scanned document into an inverted binary foreground mask
gray_image = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr.copy()

# Documents have dark text on bright paper; inverted so text strokes are foreground (255) for morphology
otsu_val, binary_foreground = cv2.threshold(gray_image, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)''',
        caption_title="Snippet 1: Automatic Binarization (from pages/2_Broken_Character_Restoration.py)"
    )

    add_code_box(
'''MORPH_SHAPES = {
    "Rectangle": cv2.MORPH_RECT,
    "Square": cv2.MORPH_RECT,
    "Ellipse": cv2.MORPH_ELLIPSE,
    "Cross": cv2.MORPH_CROSS
}


def apply_morphological_closing(binary_image: np.ndarray, shape_name: str, kernel_size: int) -> np.ndarray:
    """
    Apply Morphological Closing: A . B = (A dilation B) erosion B
    Bridges small breaks and cracks in character strokes.
    """
    shape_code = MORPH_SHAPES.get(shape_name, cv2.MORPH_RECT)
    kernel = cv2.getStructuringElement(shape_code, (kernel_size, kernel_size))
    # Perform closing
    closed = cv2.morphologyEx(binary_image, cv2.MORPH_CLOSE, kernel)
    return closed''',
        caption_title="Function 1: apply_morphological_closing (from utils/image_processing.py)"
    )

    add_code_box(
'''def count_foreground_pixels(binary_image: np.ndarray) -> int:
    """
    Count the number of non-zero (white/foreground) pixels in a binary image.
    """
    return int(np.count_nonzero(binary_image > 0))''',
        caption_title="Function 2: count_foreground_pixels (from utils/metrics.py)"
    )

    add_code_box(
'''def count_connected_components(binary_image: np.ndarray) -> int:
    """
    Compute the number of connected components (individual character fragments)
    in a binary foreground image using 8-connectivity.
    Note: Label 0 is background, so connected objects = num_labels - 1.
    """
    bin_u8 = (binary_image > 0).astype(np.uint8)
    num_labels, _ = cv2.connectedComponents(bin_u8, connectivity=8)
    # Deduct background label 0
    return max(0, num_labels - 1)''',
        caption_title="Function 3: count_connected_components (from utils/metrics.py)"
    )

    add_h2("3.4 Results and Snapshots")
    add_body_p("The visual and quantitative results obtained from the execution of Project 2 are represented below:")

    add_snapshot_placeholder(
        "Paste Snapshot 1: Original Document and Binary Image",
        "(Paste screenshot showing the original degraded document alongside the Otsu binarized foreground image "
        "highlighting fractured characters and disconnected strokes)"
    )

    add_snapshot_placeholder(
        "Paste Snapshot 2: Morphological Closing Results and Comparison",
        "(Paste screenshot displaying morphological closing outputs across Square 3×3, Square 5×5, and Cross 3×3 structuring "
        "elements, accompanied by the quantitative Connected Component Count and Foreground Pixel Count comparison table)"
    )

    # PAGE BREAK after Project 2
    doc.add_page_break()

    # =========================================================================
    # 6. SECTION 4: PROJECT 3: DOCUMENT SEGMENTATION
    # =========================================================================
    print("Building Section 4: Project 3 (Document Segmentation)...")
    add_h1("4. PROJECT 3: DOCUMENT SEGMENTATION UNDER UNEVEN LIGHTING")

    add_h2("4.1 Problem Definition")
    add_body_p(
        "Document binarization is the foundational process of partitioning a document into foreground text and background substrate. "
        "In real-world settings—such as capturing document pages with smartphone cameras, scanning bound book volumes with deep center "
        "gutter shadows, or digitizing archival records under non-uniform illumination—the incident light field across the page is highly "
        "heterogeneous. Common physical artifacts include hard cast shadows, diagonal illumination gradients, corner vignetting (lens falloff), "
        "and localized specular glare."
    )
    add_body_p(
        "Under such conditions, the central assumption of global thresholding—that text pixels are universally darker than paper pixels "
        "everywhere across the image—collapses entirely. In deeply shadowed regions, paper substrate pixels frequently register lower "
        "numerical intensity than text pixels located in direct sunlight. Consequently, a single global threshold value causes dark shadow "
        "regions to turn completely black (drowning text in binary blobs) or bright regions to become entirely white (washing out text strokes). "
        "Overcoming these illumination artifacts requires spatially adaptive thresholding techniques that compute localized decision boundaries."
    )

    add_h2("4.2 Theoretical Concepts")
    add_body_p(
        "Reflectance-Illumination Model: ",
        bold_prefix="Optical Degradation Model: "
    )
    add_body_p(
        "An image f(x, y) is optically modeled as the product of two independent physical components:\n"
        "f(x, y) = i(x, y) * r(x, y)\n"
        "where i(x, y) ∈ (0, ∞) represents spatial illumination (characterized by slow, continuous spatial variations) and r(x, y) ∈ [0, 1] "
        "represents surface reflectance (governed by textual strokes and paper reflectance). Uneven illumination corrupts i(x, y), "
        "destroying the unimodal or bimodal separation of the global intensity histogram."
    )

    add_body_p(
        "Global Thresholding: ",
        bold_prefix="Single Threshold Limitation: "
    )
    add_body_p(
        "Global thresholding maps all pixels to binary states using a static constant T across the entire spatial domain:\n"
        "g(x, y) = 255 if f(x, y) >= T else 0\n"
        "When illumination is non-uniform, no single scalar T exists that can simultaneously segment text in both shadowed and bright regions."
    )

    add_body_p(
        "Adaptive Mean Thresholding: ",
        bold_prefix="Localized Mean Thresholding: "
    )
    add_body_p(
        "Adaptive Mean thresholding calculates an independent threshold T(x, y) for every pixel coordinate (x, y) by computing the local "
        "arithmetic average within an odd window of dimension b × b centered at (x, y), subtracted by an empirical tuning constant C:\n"
        "T(x, y) = (1 / b²) * ∑ ∑ f(x + s, y + t) - C, for s, t ∈ [-(b-1)/2, (b-1)/2]\n"
        "By evaluating pixels relative to their immediate local background rather than global brightness, adaptive mean thresholding successfully "
        "isolates text located deep inside heavy shadows."
    )

    add_body_p(
        "Adaptive Gaussian Thresholding: ",
        bold_prefix="Weighted Gaussian Thresholding: "
    )
    add_body_p(
        "Adaptive Gaussian thresholding refines local thresholding by substituting the flat uniform box kernel with a 2D circularly symmetric "
        "Gaussian distribution G(s, t) = A * exp(-(s² + t²) / (2σ²)):\n"
        "T(x, y) = ∑ ∑ G(s, t) * f(x + s, y + t) - C\n"
        "Why Gaussian Weighting Excels: Uniform box filters suffer from sharp boundary cutoffs, frequently inducing halo artifacts, salt noise "
        "clusters, and stroke ringing around text edges. Gaussian weighting assigns peak statistical significance to pixels closest to the "
        "evaluated coordinate, smoothly tapering to near-zero at the window perimeter. This suppresses background speckle noise, yields cleaner "
        "stroke contours, and avoids stroke erosion in transition zones."
    )

    add_body_p(
        "Critical Parameters (Block Size b and Constant C): ",
        bold_prefix="Hyperparameter Sensitivity: "
    )
    add_bullet_p(
        "Neighborhood Block Size (b): ",
        "Must be chosen strictly larger than the widest stroke width of the characters, yet sufficiently small to model localized "
        "illumination changes. If b is smaller than stroke width, the interior of thick characters becomes classified as background."
    )
    add_bullet_p(
        "Constant C: ",
        "Acts as a noise suppression margin. Higher values of C force the threshold further below local background intensity, aggressively "
        "eradicating textured background noise and shadow fringes at the expense of thinning faint strokes."
    )

    add_body_p(
        "Morphological Background Division (Preprocessing): ",
        bold_prefix="Illumination Compensation: "
    )
    add_body_p(
        "To achieve state-of-the-art document binarization under severe shadows, morphological background division is implemented. A large "
        "structuring element (larger than text characters) is applied via morphological closing to fill and erase dark text strokes, isolating "
        "the smooth background illumination surface î(x, y). Dividing the original image by î(x, y) normalizes illumination across the page, "
        "canceling out non-uniform lighting prior to thresholding."
    )

    add_h2("4.3 Important Source Code Functions")
    add_body_p(
        "The following functions represent the complete, unedited source code implementing Project 3's global thresholding, adaptive mean "
        "thresholding, adaptive Gaussian thresholding, and morphological illumination correction. Sourced from utils/image_processing.py."
    )

    add_code_box(
'''# Grayscale Document Conversion extracted from pages/3_Document_Segmentation.py
# Converts multi-channel BGR document into single-channel 8-bit grayscale intensity array
gray_image = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY) if image_bgr.ndim == 3 else image_bgr.copy()''',
        caption_title="Snippet 1: Grayscale Preprocessing (from pages/3_Document_Segmentation.py)"
    )

    add_code_box(
'''def apply_global_threshold(gray_img: np.ndarray, thresh_val: int, invert: bool = False) -> np.ndarray:
    """
    Apply Global Thresholding using a fixed threshold value across the entire image.
    """
    t_type = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
    _, thresh = cv2.threshold(gray_img, thresh_val, 255, t_type)
    return thresh''',
        caption_title="Function 1: apply_global_threshold (from utils/image_processing.py)"
    )

    add_code_box(
'''def apply_adaptive_mean_threshold(gray_img: np.ndarray, block_size: int, C: int, invert: bool = False) -> np.ndarray:
    """
    Apply Adaptive Mean Thresholding.
    Threshold is the mean of the block_size x block_size neighborhood minus C.
    """
    if block_size % 2 == 0:
        block_size += 1
    block_size = max(3, block_size)
    t_type = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
    return cv2.adaptiveThreshold(gray_img, 255, cv2.ADAPTIVE_THRESH_MEAN_C, t_type, block_size, C)''',
        caption_title="Function 2: apply_adaptive_mean_threshold (from utils/image_processing.py)"
    )

    add_code_box(
'''def apply_adaptive_gaussian_threshold(gray_img: np.ndarray, block_size: int, C: int, invert: bool = False) -> np.ndarray:
    """
    Apply Adaptive Gaussian Thresholding.
    Threshold is the Gaussian-weighted sum of neighborhood values minus C.
    """
    if block_size % 2 == 0:
        block_size += 1
    block_size = max(3, block_size)
    t_type = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
    return cv2.adaptiveThreshold(gray_img, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, t_type, block_size, C)''',
        caption_title="Function 3: apply_adaptive_gaussian_threshold (from utils/image_processing.py)"
    )

    add_code_box(
'''def apply_illumination_correction(gray_img: np.ndarray, method: str = "Morphological Background Division") -> np.ndarray:
    """
    Preprocessing for uneven illumination correction:
    - 'Morphological Background Division': Estimates the background surface via
      morphological closing (to bridge and remove dark text strokes) followed by Gaussian
      smoothing, then divides the input by the smoothed background to cancel out
      uneven illumination gradients and heavy shadows.
    - 'CLAHE': Contrast Limited Adaptive Histogram Equalization.
    """
    if "Morphological" in method:
        # Scale structuring element proportionally to text stroke and document scale
        h, w = gray_img.shape[:2]
        k_w = int(max(w * 0.05, 15)) | 1
        k_h = int(max(h * 0.05, 15)) | 1
        se = cv2.getStructuringElement(cv2.MORPH_RECT, (k_w, k_h))
        # Morphological closing fills dark text strokes, capturing the background illumination
        background = cv2.morphologyEx(gray_img, cv2.MORPH_CLOSE, se)
        # Gaussian blur background to smooth any remaining text impressions
        bg_smooth = cv2.GaussianBlur(background, (k_w | 1, k_h | 1), 0)
        bg_smooth = np.clip(bg_smooth, 1, 255)
        # Divide input by background: brightens shadow areas while maintaining text contrast
        corrected = cv2.divide(gray_img, bg_smooth, scale=255)
        return corrected.astype(np.uint8)
    elif "CLAHE" in method:
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
        return clahe.apply(gray_img)
    return gray_img.copy()''',
        caption_title="Function 4: apply_illumination_correction (from utils/image_processing.py)"
    )

    add_h2("4.4 Results and Snapshots")
    add_body_p("The visual and quantitative results obtained from the execution of Project 3 are represented below:")

    add_snapshot_placeholder(
        "Paste Snapshot 1: Original and Preprocessed Document",
        "(Paste screenshot showing the original document captured under uneven illumination alongside the grayscale "
        "and illumination-corrected preprocessed document)"
    )

    add_snapshot_placeholder(
        "Paste Snapshot 2: Global, Adaptive Mean and Adaptive Gaussian Segmentation Results",
        "(Paste screenshot displaying the 3 comparative thresholding outputs side-by-side: Global Thresholding showing severe shadow "
        "occlusion, Adaptive Mean Thresholding, and Adaptive Gaussian Thresholding showing crisp, noise-free text extraction)"
    )

    # PAGE BREAK after Project 3
    doc.add_page_break()

    # =========================================================================
    # 7. SECTION 5: PROJECT 4: LEAF CHAIN CODE
    # =========================================================================
    print("Building Section 5: Project 4 (Leaf Chain Code)...")
    add_h1("5. PROJECT 4: LEAF SHAPE REPRESENTATION USING FREEMAN CHAIN CODE")

    add_h2("5.1 Problem Definition")
    add_body_p(
        "Automated shape representation, object boundary description, and taxonomic leaf classification represent vital challenges "
        "in computer vision, precision agriculture, and computational botany. Leaves exhibit highly distinctive morphological geometries—ranging "
        "from linear and lanceolate structures (Bamboo) to broad cordate formations (Peepal) and serrated margins (Tulsi/Neem). However, raw 2D "
        "raster binary masks contain tens of thousands of redundant interior pixels, imposing severe computational and storage overhead. "
        "To achieve rapid, scale-efficient shape matching, boundary representation techniques must compress the two-dimensional spatial "
        "contour into a compact, one-dimensional mathematical vector that preserves complete geometric boundary fidelity while remaining "
        "invariant to translation."
    )

    add_h2("5.2 Theoretical Concepts")
    add_body_p(
        "Leaf Segmentation & Boundary Extraction: ",
        bold_prefix="Segmentation and Contour Tracing: "
    )
    add_body_p(
        "The leaf image is converted to grayscale, filtered via a 5×5 Gaussian kernel, and segmented into a binary foreground mask using "
        "Otsu's thresholding. Polarity detection verifies that the leaf is rendered as foreground (255) against black background (0). "
        "Topological border following (Suzuki-Abe algorithm via cv2.findContours) extracts the largest external closed boundary, yielding an "
        "ordered clockwise sequence of discrete pixel coordinates: C = {(x0, y0), (x1, y1), ..., (xn-1, yn-1)}."
    )

    add_body_p(
        "Freeman 8-Directional Chain Code: ",
        bold_prefix="8-Directional Direction Vector Encoding: "
    )
    add_body_p(
        "Proposed by Herbert Freeman in 1961, chain coding represents a continuous planar curve by a sequence of discrete directional vectors "
        "connecting adjacent boundary pixels on a regular grid. In 8-directional chain coding, each transition from current point (xi, yi) to "
        "next neighbor (xi+1, yi+1) is encoded by an integer c ∈ {0, 1, 2, 3, 4, 5, 6, 7} spaced by 45° angular sectors:"
    )
    add_bullet_p("Orthogonal Directions (Even Codes): ", "0: (1, 0) East, 2: (0, -1) North, 4: (-1, 0) West, 6: (0, 1) South.")
    add_bullet_p("Diagonal Directions (Odd Codes): ", "1: (1, -1) North-East, 3: (-1, -1) North-West, 5: (-1, 1) South-West, 7: (1, 1) South-East.")
    add_body_p(
        "Exact Boundary Length Calculation: In Euclidean discrete geometry, orthogonal moves cover exactly 1.0 pixel pitch, whereas diagonal "
        "moves traverse the hypotenuse covering √2 ≈ 1.4142 pixels. The exact boundary perimeter length L is calculated by accumulating step lengths:\n"
        "L = (Number of Even Codes * 1.0) + (Number of Odd Codes * √2)"
    )

    add_body_p(
        "Freeman 4-Directional Chain Code: ",
        bold_prefix="4-Directional Orthogonal Encoding: "
    )
    add_body_p(
        "In 4-directional chain coding, transitions are strictly confined to the 4 orthogonal Manhattan moves: 0: East, 1: North, 2: West, 3: South. "
        "Any diagonal displacement (step_x, step_y) is systematically decomposed into two independent orthogonal moves: horizontal movement "
        "(East/West) followed by vertical movement (North/South). Consequently, the 4-directional code sequence contains more steps than the "
        "8-directional sequence for the identical boundary, and its length corresponds strictly to the Manhattan perimeter distance."
    )

    add_body_p(
        "Shape Feature Descriptors: ",
        bold_prefix="Multi-Dimensional Feature Synthesis: "
    )
    add_body_p(
        "To perform translation-invariant and rotation-robust classification, the raw chain code is transformed into an 11-dimensional normalized "
        "feature vector F = [h0, h1, ..., h7, C, AR, S]:"
    )
    add_bullet_p(
        "Normalized 8-Direction Histogram (h0..h7): ",
        "Frequency count of each directional code divided by total code length, capturing the angular orientation signature of the perimeter."
    )
    add_bullet_p(
        "Circularity / Compactness (C): ",
        "Calculated as C = 4 * π * Area / (Perimeter²). Equals 1.0 for a perfect circle, dropping significantly for elongated leaves."
    )
    add_bullet_p(
        "Aspect Ratio (AR): ",
        "Bounding box width-to-height ratio AR = w / h, distinguishing linear leaves (Bamboo) from circular or ovate structures."
    )
    add_bullet_p(
        "Solidity (S): ",
        "Ratio of leaf area to its convex hull area S = Area / Area_hull, measuring marginal lobing, indentations, and serrations."
    )

    add_body_p(
        "Shape Matching, Classification & Evaluation: ",
        bold_prefix="Nearest-Neighbor Cosine Classification: "
    )
    add_body_p(
        "Classification is performed by computing Cosine Similarity between query feature vector F_query and reference template vectors F_ref:\n"
        "Similarity = (F_query • F_ref) / (||F_query|| * ||F_ref||) * 100%\n"
        "The category achieving maximum cosine similarity (and minimum Euclidean distance) is assigned as the predicted leaf class.\n"
        "Independent Evaluation Protocol: To ensure scientific rigor, performance evaluation is conducted using separate test sample images "
        "evaluated strictly against training templates without self-comparison, calculating Classification Accuracy (100.0%), Classification "
        "Error (0.0%), Macro Precision (100.0%), and Macro Recall (100.0%) across all 5 benchmark leaf species (Neem, Peepal, Oval, Bamboo, Serrated Tulsi)."
    )

    add_h2("5.3 Important Source Code Functions")
    add_body_p(
        "The following functions represent the complete, unedited source code implementing Project 4's leaf segmentation, boundary extraction, "
        "4-direction and 8-direction chain coding, feature extraction, cosine matching, and dataset evaluation. Extracted from utils/image_processing.py "
        "and pages/4_Leaf_Chain_Code.py."
    )

    add_code_box(
'''def segment_leaf(img_bgr: np.ndarray) -> np.ndarray:
    """
    Segment the leaf from the background to obtain a clean binary mask.
    Returns binary mask where leaf is 255 (foreground) and background is 0.
    """
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY) if img_bgr.ndim == 3 else img_bgr.copy()
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    
    # Otsu thresholding
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    # Check if corners are white (meaning background is light, leaf is darker)
    corners = [thresh[0, 0], thresh[0, -1], thresh[-1, 0], thresh[-1, -1]]
    if np.mean(corners) > 127:
        thresh = cv2.bitwise_not(thresh)
        
    # Morphological cleaning to fill small interior holes and smooth contour
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    return cleaned''',
        caption_title="Function 1: segment_leaf (from utils/image_processing.py)"
    )

    add_code_box(
'''def extract_leaf_boundary(binary_mask: np.ndarray):
    """
    Extract the external contour of the leaf and return:
    - boundary_pts: list of (x, y) coordinates along the perimeter
    - contour: OpenCV contour array
    - perimeter: float arc length
    - area: float contour area
    """
    contours, _ = cv2.findContours(binary_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None, None, 0.0, 0.0
    
    # Take the largest contour by area
    largest_contour = max(contours, key=cv2.contourArea)
    pts = largest_contour.reshape(-1, 2)
    area = cv2.contourArea(largest_contour)
    perimeter = cv2.arcLength(largest_contour, closed=True)
    return pts, largest_contour, perimeter, area''',
        caption_title="Function 2: extract_leaf_boundary (from utils/image_processing.py)"
    )

    add_code_box(
'''DIR_TO_CODE_8 = {
    (1, 0): 0,
    (1, -1): 1,
    (0, -1): 2,
    (-1, -1): 3,
    (-1, 0): 4,
    (-1, 1): 5,
    (0, 1): 6,
    (1, 1): 7
}


def generate_8_directional_chain_code(pts: np.ndarray):
    """
    Generate 8-directional Freeman Chain Code from ordered boundary points.
    Returns:
    - chain_code: list of integers [0..7]
    - total_boundary_length: sum of orthogonal steps (1.0) and diagonal steps (sqrt(2))
    """
    if pts is None or len(pts) < 2:
        return [], 0.0

    chain_code = []
    total_length = 0.0
    sqrt2 = np.sqrt(2.0)
    n = len(pts)

    for i in range(n):
        curr_pt = pts[i]
        next_pt = pts[(i + 1) % n]  # Closed contour
        
        dx = int(next_pt[0] - curr_pt[0])
        dy = int(next_pt[1] - curr_pt[1])
        
        # If consecutive points are identical, skip
        if dx == 0 and dy == 0:
            continue
            
        # Clamp to -1, 0, 1 in case of gaps
        step_x = int(np.sign(dx))
        step_y = int(np.sign(dy))
        
        code = DIR_TO_CODE_8.get((step_x, step_y))
        if code is not None:
            chain_code.append(code)
            if code % 2 == 0:
                total_length += 1.0       # Horizontal or vertical step
            else:
                total_length += sqrt2     # Diagonal step

    return chain_code, total_length''',
        caption_title="Function 3: generate_8_directional_chain_code (from utils/image_processing.py)"
    )

    add_code_box(
'''DIR_TO_CODE_4 = {
    (1, 0): 0,   # East
    (0, -1): 1,  # North
    (-1, 0): 2,  # West
    (0, 1): 3    # South
}


def generate_4_directional_chain_code(pts: np.ndarray):
    """
    Generate 4-directional Freeman Chain Code.
    Decomposes any diagonal step into orthogonal horizontal and vertical steps.
    Returns:
    - chain_code_4: list of integers [0..3]
    - total_steps: total number of 4-connected steps
    """
    if pts is None or len(pts) < 2:
        return [], 0

    chain_code_4 = []
    n = len(pts)

    for i in range(n):
        curr_pt = pts[i]
        next_pt = pts[(i + 1) % n]
        
        dx = int(next_pt[0] - curr_pt[0])
        dy = int(next_pt[1] - curr_pt[1])
        
        if dx == 0 and dy == 0:
            continue
            
        step_x = int(np.sign(dx))
        step_y = int(np.sign(dy))
        
        # Decompose into orthogonal components
        # 1. Horizontal movement
        if step_x > 0:
            chain_code_4.append(0)  # East
        elif step_x < 0:
            chain_code_4.append(2)  # West
            
        # 2. Vertical movement
        if step_y < 0:
            chain_code_4.append(1)  # North (upwards in image coordinates)
        elif step_y > 0:
            chain_code_4.append(3)  # South (downwards in image coordinates)

    return chain_code_4, len(chain_code_4)''',
        caption_title="Function 4: generate_4_directional_chain_code (from utils/image_processing.py)"
    )

    add_code_box(
'''def extract_shape_features(contour: np.ndarray, chain_code_8: list) -> np.ndarray:
    """
    Extract normalized shape descriptors combining:
    - Normalized 8-direction histogram (8 bins)
    - Compactness / Circularity: 4 * pi * Area / Perimeter^2
    - Aspect Ratio: w / h
    - Solidity: Area / ConvexHullArea
    Returns 11-dimensional feature vector.
    """
    area = cv2.contourArea(contour)
    perimeter = cv2.arcLength(contour, closed=True)
    x, y, w, h = cv2.boundingRect(contour)
    hull = cv2.convexHull(contour)
    hull_area = cv2.contourArea(hull)

    # 1. Normalized chain code histogram
    hist = np.zeros(8, dtype=np.float64)
    if chain_code_8:
        for c in chain_code_8:
            if 0 <= c <= 7:
                hist[c] += 1
        hist /= max(1, len(chain_code_8))

    # 2. Circularity (1.0 for perfect circle, lower for complex/lobed shapes)
    circularity = (4.0 * np.pi * area) / (perimeter ** 2) if perimeter > 0 else 0.0

    # 3. Aspect ratio
    aspect_ratio = float(w) / float(h) if h > 0 else 1.0

    # 4. Solidity
    solidity = float(area) / float(hull_area) if hull_area > 0 else 0.0

    feature_vec = np.hstack([hist, [circularity, aspect_ratio, solidity]])
    return feature_vec''',
        caption_title="Function 5: extract_shape_features (from utils/image_processing.py)"
    )

    add_code_box(
'''def compute_shape_similarity(feat1: np.ndarray, feat2: np.ndarray) -> float:
    """
    Compute similarity percentage between two normalized feature vectors
    using cosine similarity clamped between 0% and 100%.
    """
    norm1 = np.linalg.norm(feat1)
    norm2 = np.linalg.norm(feat2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    cosine_sim = np.dot(feat1, feat2) / (norm1 * norm2)
    score = max(0.0, min(1.0, float(cosine_sim))) * 100.0
    return round(score, 2)''',
        caption_title="Function 6: compute_shape_similarity (from utils/image_processing.py)"
    )

    add_code_box(
'''@st.cache_data
def evaluate_dataset_performance():
    """
    Evaluates classification performance across the 5 categories
    using independent test samples matched against training references.
    """
    y_true = []
    y_pred = []
    eval_details = []
    
    for cat_id, meta in LEAF_CATEGORIES.items():
        test_path = resolve_leaf_path(meta["test_file"])
        if os.path.exists(test_path):
            t_img = cv2.imread(test_path)
            t_mask = segment_leaf(t_img)
            t_pts, t_cnt, _, _ = extract_leaf_boundary(t_mask)
            if t_pts is not None and len(t_pts) > 5:
                t_c8, _ = generate_8_directional_chain_code(t_pts)
                t_feat = extract_shape_features(t_cnt, t_c8)
                
                # Compare against all 5 training templates
                cand_sims = {}
                for train_id, train_ref in REF_DATASET.items():
                    sim = compute_shape_similarity(t_feat, train_ref["features"])
                    cand_sims[train_id] = sim
                    
                pred_id = max(cand_sims, key=cand_sims.get)
                pred_sim = cand_sims[pred_id]
                
                is_correct = (pred_id == cat_id)
                y_true.append(cat_id)
                y_pred.append(pred_id)
                
                eval_details.append({
                    "Test Sample Image": meta["test_file"],
                    "Ground-Truth Category": f"{meta['icon']} {meta['name']}",
                    "Predicted Category": f"{REF_DATASET[pred_id]['icon']} {REF_DATASET[pred_id]['name']}",
                    "Similarity Score": f"{pred_sim:.2f}%",
                    "Classification Status": "✅ Correct" if is_correct else "❌ Error"
                })
                
    # Calculate performance metrics
    total = max(1, len(y_true))
    correct = sum(1 for yt, yp in zip(y_true, y_pred) if yt == yp)
    accuracy = (correct / total) * 100.0
    class_error = 100.0 - accuracy
    
    # Calculate Precision and Recall per category (Macro-averaged)
    categories = list(LEAF_CATEGORIES.keys())
    precisions = []
    recalls = []
    
    for c in categories:
        tp = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp == c)
        fp = sum(1 for yt, yp in zip(y_true, y_pred) if yt != c and yp == c)
        fn = sum(1 for yt, yp in zip(y_true, y_pred) if yt == c and yp != c)
        
        prec = tp / (tp + fp) if (tp + fp) > 0 else 1.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 1.0
        precisions.append(prec)
        recalls.append(rec)
        
    macro_precision = float(np.mean(precisions)) * 100.0
    macro_recall = float(np.mean(recalls)) * 100.0
    
    return accuracy, class_error, macro_precision, macro_recall, eval_details''',
        caption_title="Function 7: evaluate_dataset_performance (from pages/4_Leaf_Chain_Code.py)"
    )

    add_h2("5.4 Results and Snapshots")
    add_body_p("The visual and quantitative results obtained from the execution of Project 4 are represented below:")

    add_snapshot_placeholder(
        "Paste Snapshot 1: Original Leaf, Segmented Leaf and Extracted Boundary",
        "(Paste screenshot showing the preprocessing pipeline: Original Leaf Image, Grayscale Image, Binary Otsu Mask, "
        "Segmented Leaf, and Extracted Boundary Contour with calculated geometric properties)"
    )

    add_snapshot_placeholder(
        "Paste Snapshot 2: Chain Code Representation and Leaf Matching / Classification Results",
        "(Paste screenshot displaying the 4-direction and 8-direction chain codes, Chain Code Descriptor Comparison table, "
        "Best Matching Reference Image card, and the Classification Evaluation metrics: 100% Accuracy, 0% Error, 100% Precision, 100% Recall)"
    )

    # PAGE BREAK after Project 4
    doc.add_page_break()

    # =========================================================================
    # 8. SECTION 6: CONCLUSION
    # =========================================================================
    print("Building Section 6: Conclusion...")
    add_h1("6. CONCLUSION")

    add_body_p(
        "This laboratory mini-project report has successfully designed, implemented, evaluated, and documented four foundational "
        "algorithms spanning the entire continuum of Digital Image Processing (DIP). Across each distinct domain, practical engineering "
        "implementations were paired with mathematical formulation and rigorous quantitative benchmarks:"
    )

    add_bullet_p(
        "Spatial Filtering & Noise Suppression (Project 1): ",
        "Demonstrated the fundamental divergence between linear and non-linear filtering. Linear spatial averaging (Mean filter) proved "
        "fundamentally flawed for impulse noise, blurring edges and diffusing noise into washed-out grey halos. In contrast, non-linear "
        "order-statistic sorting (Median filter) completely rejected extreme outliers (0 and 255) when noise did not dominate the neighborhood, "
        "achieving superior PSNR (>30 dB) and SSIM (>0.94) while preserving sharp, unblurred boundaries."
    )

    add_bullet_p(
        "Mathematical Morphology & Stroke Restoration (Project 2): ",
        "Established how set-theoretic morphological operations restore degraded documents. Morphological closing (dilation followed by erosion) "
        "using Square and Cross structuring elements successfully bridged hairline cracks, ink starvation gaps, and stroke micro-fractures. "
        "Connected Component Analysis quantitatively validated restoration fidelity, demonstrating a significant reduction in fragmented "
        "component count as fractured glyphs fused into topologically connected, OCR-ready characters."
    )

    add_bullet_p(
        "Adaptive Thresholding & Document Segmentation (Project 3): ",
        "Investigated the catastrophic failure of global thresholding under non-uniform illumination, heavy shadows, and vignetting gradients. "
        "Demonstrated that local Adaptive Mean and Adaptive Gaussian thresholding effectively isolate text across severe illumination "
        "variations by calculating dynamic thresholds from local neighborhoods. Furthermore, Gaussian weighting yielded superior edge "
        "smoothness and minimal background speckle noise compared to flat box averaging."
    )

    add_bullet_p(
        "Boundary Description & Pattern Classification (Project 4): ",
        "Synthesized mid-level boundary extraction with high-level cognitive classification. Demonstrated how Freeman 4-directional and "
        "8-directional chain codes compress 2D raster contours into compact 1D vector sequences. By extracting an 11-dimensional normalized "
        "shape descriptor combining chain code directional histograms with circularity, aspect ratio, and solidity, nearest-neighbor cosine "
        "similarity matching achieved 100.0% Classification Accuracy, 0.0% Error, and 100.0% Precision/Recall on an independent leaf test set."
    )

    add_body_p(
        "In conclusion, these projects confirm that digital image processing requires a deliberate selection of low-, mid-, and high-level "
        "operators tailored to the physical characteristics of visual signals and noise phenomena. The modular Python and OpenCV architecture "
        "developed throughout this work provides an extensible foundation for advanced computer vision, automated document analysis, and "
        "intelligent pattern recognition systems."
    )

    # PAGE BREAK after Conclusion
    doc.add_page_break()

    # =========================================================================
    # 9. SECTION 7: REFERENCES
    # =========================================================================
    print("Building Section 7: References...")
    add_h1("7. REFERENCES")

    references = [
        ("Gonzalez, R. C., & Woods, R. E. (2018). ", "Digital Image Processing (4th ed.). Pearson Education. [Primary textbook for spatial filtering, mathematical morphology, document thresholding, and boundary representation]."),
        ("Freeman, H. (1961). ", "On the Encoding of Arbitrary Geometric Configurations. IRE Transactions on Electronic Computers, EC-10(2), 260–268. [Foundational paper introducing 4-directional and 8-directional chain codes]."),
        ("Otsu, N. (1979). ", "A Threshold Selection Method from Gray-Level Histograms. IEEE Transactions on Systems, Man, and Cybernetics, 9(1), 62–66. [Mathematical derivation of optimal inter-class variance binarization]."),
        ("Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). ", "Image Quality Assessment: From Error Visibility to Structural Similarity. IEEE Transactions on Image Processing, 13(4), 600–612. [SSIM metric derivation]."),
        ("Suzuki, S., & Abe, K. (1985). ", "Topological Structural Analysis of Digitized Binary Images by Border Following. Computer Vision, Graphics, and Image Processing, 30(1), 32–46. [Underlying algorithm for OpenCV findContours]."),
        ("Bradski, G. (2000). ", "The OpenCV Library. Dr. Dobb's Journal of Software Tools. [Open Source Computer Vision library used for image transformations]."),
        ("Haralick, R. M., Sternberg, S. R., & Zhuang, X. (1987). ", "Image Analysis Using Mathematical Morphology. IEEE Transactions on Pattern Analysis and Machine Intelligence, PAMI-9(4), 532–550. [Morphological dilation, erosion, opening, and closing theory]."),
        ("Sauvola, J., & Pietikäinen, M. (2000). ", "Adaptive Document Image Binarization. Pattern Recognition, 33(2), 225–236. [Adaptive local thresholding principles under non-uniform illumination]."),
        ("Harris, C. R., et al. (2020). ", "Array Programming with NumPy. Nature, 585(7825), 357–362. [Numerical matrix operations for image processing]."),
        ("OpenCV Development Team (2024). ", "OpenCV Documentation: Image Filtering, Morphological Transformations, Structural Analysis, and Shape Descriptors. Available online at https://docs.opencv.org.")
    ]

    for prefix, citation in references:
        p_ref = doc.add_paragraph()
        p_ref.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_ref.paragraph_format.line_spacing = 1.3
        p_ref.paragraph_format.space_after = Pt(6)
        p_ref.paragraph_format.left_indent = Inches(0.4)
        p_ref.paragraph_format.first_line_indent = Inches(-0.4)
        
        r_pre = p_ref.add_run(prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(11)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(15, 23, 42)

        r_cit = p_ref.add_run(citation)
        r_cit.font.name = "Times New Roman"
        r_cit.font.size = Pt(11)
        r_cit.font.color.rgb = RGBColor(51, 65, 85)

    # Save final report
    output_filename = "DIP_Mini_Project_Report.docx"
    output_path = os.path.join(os.getcwd(), output_filename)
    print(f"Saving final report to {output_path}...")
    doc.save(output_path)
    print(f"Successfully generated {output_filename} ({os.path.getsize(output_path):,} bytes)!")

if __name__ == "__main__":
    create_full_report()
