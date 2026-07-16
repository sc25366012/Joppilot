import re
import unicodedata
from ginza import text
import pandas as pd
from playwright.sync_api import sync_playwright
from skill_keywords import SKILL_KEYWORDS, SKILLS
from job_category import detect_job_category


BASE_URL = "https://www.hellowork.mhlw.go.jp"
DETAIL_BASE = BASE_URL + "/kensaku/"

MAX_JOBS = 2000

# ----------------------------
# Helper functions
# ----------------------------
def normalize_text(text):
    """Convert full-width (zenkaku) alphanumerics/punctuation to half-width
    so that keyword matching against ASCII skill names (Excel, Python, etc.)
    actually works. HelloWork listings almost always write skill/tool names
    in full-width Latin characters (e.g. Ｅｘｃｅｌ), which never match a
    plain 'excel' substring check without this normalization step."""
    return unicodedata.normalize("NFKC", text)


def extract(pattern, text):
    m = re.search(pattern, text, re.DOTALL)
    if m:
        return m.group(1).strip()
    return ""


def detect_jlpt(text):

    text = text.upper()

    if re.search(r"(N1|Ｎ１|日本語能力試験.?1)", text):
        return "N1"

    if re.search(r"(N2|Ｎ２|日本語能力試験.?2)", text):
        return "N2"

    if re.search(r"(N3|Ｎ３|日本語能力試験.?3)", text):
        return "N3"

    if re.search(r"(N4|Ｎ４|日本語能力試験.?4)", text):
        return "N4"

    if re.search(r"(N5|Ｎ５|日本語能力試験.?5)", text):
        return "N5"
    if "ビジネスレベル" in text:
        return "N2+"

    if "日本語必須" in text:
        return "N3+"
    return "Not Specified"

def detect_experience(text):

    t = text.lower()

    # Fresh / No Experience
    if any(k in t for k in [
        "未経験可",
        "未経験歓迎",
        "未経験ok",
        "未経験者歓迎",
        "経験不問",
        "新卒",
        "第二新卒"
    ]):
        return "No Experience"
        "設計経験",
        "運用経験"

    # 1 Year
    if any(k in t for k in [
        "1年以上",
        "１年以上",
        "１年以上",
        "one year"
    ]):
        return "1+ Years"

    # 2 Years
    if any(k in t for k in [
        "2年以上",
        "２年以上",
        "２年以上"
    ]):
        return "2+ Years"

    # 3 Years
    if any(k in t for k in [
        "3年以上",
        "３年以上",
        "３年以上"
    ]):
        return "3+ Years"

    # 5 Years
    if any(k in t for k in [
        "5年以上",
        "５年以上",
        "５年以上"
    ]):
        return "5+ Years"

    if any(k in t for k in [
        "経験者",
        "実務経験",
        "経験必須"
    ]):
        return "Experienced"

    return "Not Specified"


def detect_skills(normalized_lower_text):

    result = {}

    for skill, keywords in SKILL_KEYWORDS.items():

        found = False

        for kw in keywords:

            kw = kw.lower()

            # Keyword ภาษาญี่ปุ่น
            if re.search(r'[\u3040-\u30ff\u4e00-\u9fff]', kw):

                if kw in normalized_lower_text:
                    found = True
                    break

            # Keyword ภาษาอังกฤษ
            else:

                pattern = rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])"

                if re.search(pattern, normalized_lower_text):
                    found = True
                    break

        result[skill] = int(found)

    return result


# ----------------------------
# Main scraping logic
# ----------------------------
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto(BASE_URL)

    print("=" * 70)
    print("ค้นหาใน HelloWork ให้เสร็จ")
    print("เมื่ออยู่หน้าผลการค้นหาแล้ว")
    print("กลับมากด Enter ที่ Terminal")
    print("=" * 70)

    input()

    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(5000)

    with open("page.html", "w", encoding="utf-8") as f:
        f.write(page.locator("body").inner_html())

    print("บันทึก page.html แล้ว")

    links = []

    while len(links) < MAX_JOBS:

        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

        jobs = page.locator("a:has-text('詳細を表示')")

        print(f"หน้านี้พบ {jobs.count()} งาน")

        for i in range(jobs.count()):

            href = jobs.nth(i).get_attribute("href")

            if href is None:
                continue

            if href.startswith("./"):
                href = DETAIL_BASE + href[2:]

            elif href.startswith("/"):
                href = BASE_URL + href

            if href not in links:
                links.append(href)

            if len(links) >= MAX_JOBS:
                break

        print("เก็บแล้ว", len(links), "งาน")

        if len(links) >= MAX_JOBS:
            break

        print("Links ทั้งหมด:", page.locator("a").count())

        for i in range(page.locator("a").count()):
            txt = page.locator("a").nth(i).inner_text()
            print(i, repr(txt))
        
        print("\n===== PAGINATION =====")

        pagination = page.locator("ul.pagination a")

        print("จำนวน =", pagination.count())

        for i in range(pagination.count()):
            print(i, repr(pagination.nth(i).inner_text()))

        next_btn = page.locator('input[name="fwListNaviBtnNext"]')

        print("Next =", next_btn.count())

        clicked = False

        for i in range(next_btn.count()):

            btn = next_btn.nth(i)

            print(
                i,
                "visible =", btn.is_visible(),
                "enabled =", btn.is_enabled()
            )

            if btn.is_visible() and btn.is_enabled():

                btn.click()

                clicked = True

                break

        if not clicked:
            print("ไม่มีหน้าถัดไป")
            break

        page.wait_for_load_state("networkidle")
        page.wait_for_timeout(2000)

    rows = []

    for i, url in enumerate(links):
        print("=" * 60)
        print(f"กำลังอ่านงาน {i + 1}/{len(links)}")

        try:
            detail = context.new_page()
            detail.goto(url, timeout=30000)
            detail.wait_for_load_state("networkidle", timeout=30000)

            body = detail.locator("body").inner_text()
        except Exception as e:
            print(f"  ⚠️ ข้ามงานนี้ (โหลดหน้าไม่สำเร็จ): {e}")
            try:
                detail.close()
            except Exception:
                pass
            continue

        # ----------------------------
        # Job Title
        # ----------------------------
        job_title = extract(r"職種(?:\s*職種解説)?\s*(.+?)\n",body)

        # ----------------------------
        # Job Description
        # ----------------------------
        # หมายเหตุ: ต้อง anchor ที่ "仕事内容" + TAB (ตัว header จริงของ
        # section) ไม่ใช่ "仕事内容" เฉยๆ เพราะคำว่า "仕事内容" ไปปรากฏใน
        # เมนู breadcrumb ด้านบนของหน้า ("▼仕事内容へ") ก่อนหน้า section
        # จริงด้วย ถ้าไม่ระบุ \t ตามหลัง regex เดิมจะไป match breadcrumb
        # แล้วดึงเนื้อหาไปเรื่อยๆ จนเกือบสุดหน้า (บั๊กที่ทำให้ Required
        # Skills มีข้อมูลทั้งหน้า รวมชื่อบริษัท ที่อยู่ เงินเดือน ฯลฯ)
        job_description = extract(
            r"仕事内容\t(.*?)(?:試用期間\t|派遣・請負等\t|等\t,?\s*必要な経験|賃金・手当)",
            body,
        )

        # ----------------------------
        # Required experience / skills section (必要な経験・知識・技能等)
        # ----------------------------
        experience = extract(
            r"必要な経験・知識・技能等\s*(.*?)(?:試用期間\t|派遣・請負等\t|賃金・手当)",
            body,
        )

        # PC skill section header ("必要なＰＣスキル") ไม่ปรากฏในทุกประกาศ
        # เก็บไว้เผื่อกรณีที่มี แต่ไม่ error ถ้าไม่เจอ (extract คืนค่าว่าง)
        pc_skill = extract(
            r"必要なＰＣスキル\s*(.*?)(?:必要な免許|必要な経験|年齢)",
            body,
        )

        required_skills = "\n".join(
            [s for s in [job_description, pc_skill, experience] if s]
        )
        normalized_required = normalize_text(required_skills).lower()

        # ----------------------------
        # Normalize + รวมข้อความไว้หา Skill
        # ----------------------------
        normalized_body = normalize_text(body).lower()

        row = {

            "Job Title": job_title,

            "Job Category": detect_job_category(
                normalize_text(job_title),
                normalized_required,
                normalized_body
            ),

            "JLPT": detect_jlpt(body),

            "Experience": detect_experience(body),

            "Required Skills": normalized_required.replace("\n", ", "),
        }

        # ----------------------------
        # Detect skills (ใช้ text ที่ normalize แล้ว + boundary match)
        # ----------------------------
        row.update(detect_skills(normalized_body))

        rows.append(row)
        detail.close()

    # ----------------------------
    # Export Excel
    # ----------------------------
    df = pd.DataFrame(rows)

    columns = [
        "Job Title",
        "Job Category",
        "JLPT",
        "Experience",
        "Required Skills"
    ] + SKILLS    
    
    df = df.reindex(columns=columns)

    print(f"กำลังบันทึก Excel ({len(rows)} งาน)...")
    df.to_excel("jobs7.xlsx", index=False)

    print("=" * 60)
    print("บันทึก jobs7.xlsx สำเร็จ")
    print("จำนวนข้อมูล =", len(df))
    print("=" * 60)

    input("กด Enter เพื่อปิด")

    browser.close()
