"""Generate the ATS-friendly resume PDF (and the site's preview image).

Usage:
    python scripts/resume/generate_resume.py --fonts <dir> [--preview]

<dir> must hold URWGothic-Book.ttf, URWGothic-Demi.ttf and URWGothic-BookOblique.ttf
from https://github.com/ArtifexSoftware/urw-base35-fonts (fonts/ folder). They are a
free metric-compatible stand-in for Century Gothic, licensed for embedding in PDFs.

Requires: reportlab; for --preview also pypdfium2 and pillow.

ATS notes, which the layout below keeps to:
  * every glyph, bullets included, comes from an embedded font with a Unicode map;
  * each bullet is in the same string as the first line of its text;
  * the name is one line, and dates are one line ("Oct 2022 – Present") in the same
    run of text as the employer or university;
  * text is drawn in reading order: name, contact, summary, experience,
    education, skills, certifications, accomplishments, interests.
"""

import argparse
import os

from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import Color, HexColor, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PDF_OUT = os.path.join(ROOT, 'public', 'documents', 'Thomas-Abraham-Resume.pdf')
PREVIEW_OUT = os.path.join(ROOT, 'public', 'images', 'resume', 'resume-preview.webp')

# ---------------------------------------------------------------- content

NAME = 'Thomas Abraham'
TITLE = 'QA Analyst'

SUMMARY = (
    'QA Analyst experienced in testing web, mobile and connected TV applications, '
    'from functional and API testing to building test automation with Puppeteer, '
    'WebdriverIO and BrowserStack. MSc Computer Science graduate who builds practical '
    'tools in JavaScript and Python. Collaborative and detail-focused, working closely '
    'with developers to find root causes and deliver on time.'
)

# (label, shown text, link or None)
CONTACT = [
    ('Location', 'London, UK', None),
    ('Phone', '+44 7735 406197', 'tel:+447735406197'),
    ('Email', 'thomasabraham832@gmail.com', 'mailto:thomasabraham832@gmail.com'),
    ('LinkedIn', 'linkedin.com/in/thomasabraham6813', 'https://www.linkedin.com/in/thomasabraham6813'),
    ('GitHub', 'github.com/thomas-abraham13', 'https://github.com/thomas-abraham13'),
    ('Portfolio', 'thomas-abraham13.github.io', 'https://thomas-abraham13.github.io'),
]

SKILLS = [
    ('AI', 'Claude API, Claude Code, Model Context Protocol'),
    ('Languages', 'JavaScript, TypeScript, Python, SQL, Java, HTML, CSS'),
    ('Test Automation', 'Puppeteer, Playwright, WebdriverIO, Selenium, Appium, Gherkin'),
    ('Testing', 'Functional, regression, stress and API testing across Web, Mobile and Connected TV'),
    ('Tools', 'Git, GitHub Actions, Jira, BrowserStack, Postman, SoapUI, Charles Proxy, Azure DevOps'),
]

CERTIFICATIONS = [
    ('Claude Code in Action', 'Anthropic'),
    ('Building with the Claude API', 'Anthropic'),
    ('Introduction to Model Context Protocol', 'Anthropic'),
    ('JavaScript Intermediate', 'Sololearn'),
    ('Git', 'Udemy'),
    ('Google Cloud Essentials, Baseline: Infrastructure, DevOps Essentials',
     'Google Cloud skill badges, 2020'),
]

EXPERIENCE = [
    {
        'title': 'QA Analyst',
        'org': 'FX Digital, London',
        'dates': 'Oct 2022 – Present',
        'bullets': [
            'QA steer on the majority of internal projects, with a primary focus on the video player.',
            'Contracted out as QA to an external team working on ITVX.',
            'Deploy builds and execute tests across Web, Mobile and Connected TV devices.',
            'Write automated tests in Gherkin on an in-house Puppeteer framework, and automate '
            'real-device testing on BrowserStack with WebdriverIO.',
            'Deliver feature requests and internal changes with a strong focus on test coverage, '
            'tooling and collaboration.',
        ],
    },
    {
        'title': 'Associate Analyst (QA)',
        'org': 'Deloitte USI, Mumbai',
        'dates': 'Aug 2020 – Aug 2021',
        'bullets': [
            'Functional and operational QA tester on a Government and Public Services project.',
            'Scripted test scenarios, executed test cases and performed API testing with SoapUI.',
            'Logged defects and worked with developers to find root causes and understand change '
            'requests; shared findings with senior management to establish best practices.',
            "Completed Deloitte's certification course in Integrated Eligibility.",
        ],
    },
]

EDUCATION = [
    {
        'title': 'MSc Computer Science',
        'org': 'Queen Mary University of London, London, England',
        'dates': 'Sep 2021 – Sep 2022',
        'bullets': [
            'Studied Machine Learning and Bayesian Networks. Dissertation used logistic regression, '
            'random forest and Elo ratings to predict end-of-season NBA seeds.',
        ],
    },
    {
        'title': 'BSc Computer Applications',
        'org': 'CHRIST University, Bangalore, India',
        'dates': 'Jun 2017 – Jul 2020',
        'bullets': [
            'Member of the University Basketball Team.',
            "Built Inbound, an Android app in Java connecting Bangalore's basketball community "
            'with local match times and scores.',
        ],
    },
]

ACCOMPLISHMENTS = (
    'Recorded audiobooks for visually impaired children as part of a Deloitte initiative '
    'with the Samarthanam Trust for the Disabled.'
)

INTERESTS = 'Sports prediction using machine learning, test automation, basketball and bouldering'

# ---------------------------------------------------------------- design

PAGE_W, PAGE_H = A4
SIDEBAR_W = 187.1
SIDE_X = 19.8
SIDE_W = SIDEBAR_W - 2 * SIDE_X
MAIN_X = 209.8
MAIN_R = 569.8
MAIN_W = MAIN_R - MAIN_X
RULE_X = 204.1

SIDEBAR_BG = Color(0.352941, 0.431373, 0.501961)
SIDEBAR_BAND = Color(0.27451, 0.345098, 0.415686)
SIDEBAR_SUB = Color(0.862745, 0.890196, 0.917647)
HEADING = HexColor('#16365C')
TEXT = HexColor('#333333')
MUTED = HexColor('#555555')
RULE = Color(0.788235, 0.807843, 0.831373)

REG, BOLD, ITAL = 'URWGothic-Book', 'URWGothic-Demi', 'URWGothic-BookOblique'
BULLET = '•  '


def register_fonts(font_dir):
    for name in (REG, BOLD, ITAL):
        pdfmetrics.registerFont(TTFont(name, os.path.join(font_dir, f'{name}.ttf')))


def wrap(text, font, size, width):
    words, lines, line = text.split(), [], ''
    for word in words:
        trial = f'{line} {word}' if line else word
        if pdfmetrics.stringWidth(trial, font, size) <= width:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


class Resume:
    def __init__(self, path):
        # initialFontName keeps ReportLab from embedding an unused Helvetica.
        self.c = canvas.Canvas(path, pagesize=A4, pageCompression=1, initialFontName=REG)
        self.c.setTitle(f'{NAME} - Resume')
        self.c.setAuthor(NAME)
        self.c.setSubject(f'Resume - {TITLE}')
        self.c.setKeywords('QA Analyst, Test Automation, Puppeteer, WebdriverIO, BrowserStack')
        self.c.setCreator('scripts/resume/generate_resume.py')
        self.side_bands = []

    # -- primitives
    def text(self, x, y, s, font, size, color, link=None):
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        self.c.drawString(x, y, s)
        if link:
            w = pdfmetrics.stringWidth(s, font, size)
            self.c.linkURL(link, (x, y - 2, x + w, y + size), relative=0, thickness=0)

    def para(self, x, y, s, font, size, color, width, leading):
        for line in wrap(s, font, size, width):
            self.text(x, y, line, font, size, color)
            y -= leading
        return y

    def bullet(self, x, y, s, size, width, leading):
        indent = pdfmetrics.stringWidth(BULLET, REG, size)
        lines = wrap(s, REG, size, width - indent)
        self.text(x, y, BULLET + lines[0], REG, size, TEXT)
        for line in lines[1:]:
            y -= leading
            self.text(x + indent, y, line, REG, size, TEXT)
        return y - leading - 1

    # -- sidebar
    def side_heading(self, y, label):
        # Band is painted later with the background, so text order stays logical.
        self.side_bands.append(y)
        self.text(SIDE_X, y + 8.7, label, BOLD, 12.5, white)
        return y - 15

    def side_item(self, y, label, value, link=None, label_lines=False):
        if label_lines:
            for line in wrap(label, BOLD, 7.9, SIDE_W):
                self.text(SIDE_X, y, line, BOLD, 7.9, white)
                y -= 10.9
        else:
            self.text(SIDE_X, y, label, BOLD, 8, white)
            y -= 9.9
        for line in wrap(value, REG, 7.9, SIDE_W):
            self.text(SIDE_X, y, line, REG, 7.9, SIDEBAR_SUB, link)
            y -= 10.9
        return y - 5.6

    # -- main column
    def main_heading(self, y, label, rule=True):
        if rule:
            self.c.setStrokeColor(RULE)
            self.c.setLineWidth(0.6)
            self.c.line(RULE_X, y + 26, MAIN_R, y + 26)
        self.text(MAIN_X, y, label, BOLD, 13, HEADING)
        return y - 22

    def entry(self, y, e):
        self.text(MAIN_X, y, e['title'], BOLD, 10.2, TEXT)
        y -= 11.5
        # Org and dates share one run of text so parsers keep them together;
        # a right-aligned date column gets split off into its own block.
        t = self.c.beginText(MAIN_X, y)
        t.setFillColor(MUTED)
        t.setFont(ITAL, 8.4)
        t.textOut(e['org'])
        t.setFont(REG, 8.4)
        t.textOut(f"  |  {e['dates']}")
        self.c.drawText(t)
        y -= 13.5
        for b in e['bullets']:
            y = self.bullet(MAIN_X, y, b, 8.6, MAIN_W, 13.7)
        return y - 8

    def build(self):
        c = self.c
        # Backgrounds first: they hold no text, so order does not matter to parsers.
        c.setFillColor(SIDEBAR_BG)
        c.rect(0, 0, SIDEBAR_W, PAGE_H, stroke=0, fill=1)
        # Band positions are fixed by the sidebar flow below; draw them now.
        band_ys = self.layout_sidebar(dry_run=True)
        c.setFillColor(SIDEBAR_BAND)
        for by in band_ys:
            c.rect(0, by, SIDEBAR_W, 25.5, stroke=0, fill=1)

        # 1. Name and title, then contact: what every parser looks for first.
        self.text(SIDE_X, 790, NAME, BOLD, 17, white)
        self.text(SIDE_X, 770, TITLE, REG, 12.5, white)
        y = 700
        y = self.side_heading(y, 'Contact')
        for label, value, link in CONTACT:
            y = self.side_item(y, label, value, link)
        contact_end = y

        # 2. Summary and main column.
        y = self.para(MAIN_X, 800, SUMMARY, REG, 8.8, TEXT, MAIN_W, 15)
        y -= 26
        y = self.main_heading(y, 'Work History')
        for e in EXPERIENCE:
            y = self.entry(y, e)
        y -= 18
        y = self.main_heading(y, 'Education')
        for e in EDUCATION:
            y = self.entry(y, e)
        y -= 18
        y = self.main_heading(y, 'Accomplishments')
        y = self.para(MAIN_X, y, ACCOMPLISHMENTS, REG, 8.6, TEXT, MAIN_W, 14) - 26
        y = self.main_heading(y, 'Interests')
        y = self.para(MAIN_X, y, INTERESTS, REG, 8.6, TEXT, MAIN_W, 14)
        if y < 30:
            raise SystemExit(f'Main column overflows the page (ends at y={y:.0f}).')

        # 3. Rest of the sidebar.
        self.layout_sidebar(start=contact_end)
        c.showPage()
        c.save()

    def layout_sidebar(self, start=None, dry_run=False):
        """Lay out Skills and Certifications. With dry_run, only return band y positions."""
        if dry_run:
            saved = self.c
            self.c = canvas.Canvas(os.devnull, pagesize=A4, initialFontName=REG)
            self.side_bands = []
            y = 700
            y = self.side_heading(y, 'Contact')
            for label, value, link in CONTACT:
                y = self.side_item(y, label, value, link)
            start = y
        y = start - 20
        y = self.side_heading(y, 'Skills')
        for label, value in SKILLS:
            y = self.side_item(y, label, value)
        y -= 20
        y = self.side_heading(y, 'Certifications')
        for name, issuer in CERTIFICATIONS:
            y = self.side_item(y, name, issuer, label_lines=True)
        if y < 20:
            raise SystemExit(f'Sidebar overflows the page (ends at y={y:.0f}).')
        if dry_run:
            self.c = saved
            bands, self.side_bands = self.side_bands, []
            return bands
        return y


def render_preview(pdf_path, out_path, width=1401):
    import pypdfium2 as pdfium

    page = pdfium.PdfDocument(pdf_path)[0]
    image = page.render(scale=width / page.get_width()).to_pil()
    image.save(out_path, 'WEBP', quality=90)
    print(f'Wrote {out_path} ({image.width}x{image.height})')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--fonts', required=True, help='folder holding the URW Gothic .ttf files')
    ap.add_argument('--out', default=PDF_OUT)
    ap.add_argument('--preview', action='store_true', help='also write the site preview image')
    args = ap.parse_args()

    register_fonts(args.fonts)
    Resume(args.out).build()
    print(f'Wrote {args.out}')
    if args.preview:
        render_preview(args.out, PREVIEW_OUT)


if __name__ == '__main__':
    main()
