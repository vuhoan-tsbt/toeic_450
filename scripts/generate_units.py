import os
import re
import json
from typing import List, Dict, Any, Optional

SCRATCH = r"C:\Users\Admin\.gemini\antigravity\brain\26951e67-0f3f-4ac0-bd83-39a4f1700211\scratch"
OUT_ROOT = r"d:\tienganh\tieng-nhat\toeic-450\src\data"
UNITS_DIR = os.path.join(OUT_ROOT, "units")
os.makedirs(UNITS_DIR, exist_ok=True)

with open(os.path.join(SCRATCH, "pdf_pages.json"), encoding="utf-8") as f:
    PAGES: Dict[int, Dict[str, Any]] = {p["page"]: p for p in json.load(f)}

with open(os.path.join(SCRATCH, "docx_keys.json"), encoding="utf-8") as f:
    DKEYS: Dict[str, Any] = json.load(f)

with open(os.path.join(SCRATCH, "part2_docx_keys.json"), encoding="utf-8") as f:
    P2KEYS: Dict[str, Any] = json.load(f)

with open(os.path.join(SCRATCH, "ets_pdf_keys_v2.json"), encoding="utf-8") as f:
    ETSKEYS: Dict[str, Dict[str, str]] = json.load(f)

with open(os.path.join(SCRATCH, "u13_parsed.json"), encoding="utf-8") as f:
    U13_PARSED: List[Dict[str, Any]] = json.load(f)

with open(os.path.join(SCRATCH, "keys_extracted.json"), encoding="utf-8") as f:
    RAWKEYS: Dict[str, str] = json.load(f)


def clean_text(s: str) -> str:
    s = s.replace("\uf058", "").replace("\uf0b7", "- ").replace("\u00a0", " ")
    s = re.sub(r"[ \t]+", " ", s)
    return s.strip()


def clean_page(pg: int) -> str:
    t = PAGES[pg]["text"]
    lines = []
    for l in t.splitlines():
        ls = l.strip()
        if re.match(r"^(UNI\s*ENGLISH\s*CENTER|UNIENGLISHCENTER)\s*\|?\s*\d{0,3}\s*$", ls, re.I):
            continue
        if re.match(r"^\|\s*\d{1,3}\s*$", ls):
            continue
        lines.append(l)
    return "\n".join(lines)


def join_pages(start: int, end: int) -> str:
    return "\n".join(clean_page(pg) for pg in range(start, end + 1))


def page_imgs(start: int, end: int) -> List[str]:
    out = []
    for pg in range(start, end + 1):
        for fn in PAGES[pg].get("imgs", []):
            out.append(f"/images/{fn}")
    return out


def parse_vocab_bullets(text: str) -> List[str]:
    items = []
    for l in text.splitlines():
        ls = clean_text(l)
        m = re.match(r"^[-–•\*]\s+(.+)$", ls)
        if m:
            w = m.group(1).strip()
            if len(w) >= 2 and not w.lower().startswith("track"):
                items.append(w)
    return items


def parse_questions_flexible(
    text: str,
    prefix: str,
    allow_empty_prompt: bool = False,
    min_q: int = 1,
    max_q: int = 200,
    key_map: Optional[Dict[str, str]] = None,
) -> List[Dict[str, Any]]:
    text = text.replace("\uf058", "").replace("\u00a0", " ")
    text = re.sub(r"(?<=[^\n])\s+(\([A-D]\)\s+)", r"\n\1", text)
    text = re.sub(r"(?<=[^\n])\s+([A-D]\.\s+)(?=[A-Za-z0-9\"'$])", r"\n\1", text)

    raw_lines = [l.strip() for l in text.splitlines()]
    qs = []
    cur = None
    state = "idle"

    def flush():
        nonlocal cur
        if cur and len(cur["options"]) >= 3:
            if allow_empty_prompt or len(cur["prompt"]) >= 3:
                qs.append(cur)
        cur = None

    for ln in raw_lines:
        if not ln:
            continue
        if re.match(
            r"^(Questions?\s+\d+\s*[–\-]|ETS\s+2020|PART\s+[1-7]\b|ACTUAL\s+TEST|TEST\s+\d+|ĐỀ\s+\d+|POWER\s+LISTENING)",
            ln,
            re.I,
        ):
            flush()
            state = "idle"
            continue

        m_opt = re.match(r"^(?:\(([A-D])\)|([A-D])[\.\)])\s*(.*)$", ln)
        if m_opt and cur is not None:
            lbl = m_opt.group(1) or m_opt.group(2)
            opt_txt = m_opt.group(3).strip()
            expected_next = ["A", "B", "C", "D"][len(cur["options"])] if len(cur["options"]) < 4 else None
            if lbl == expected_next or (lbl == "A" and len(cur["options"]) == 0):
                cur["options"].append({"label": lbl, "text": opt_txt})
                state = "opt"
                continue

        m_q_only = re.match(r"^(\d{1,3})\s*[\.,\)]?$", ln)
        m_q_inline = re.match(r"^(\d{1,3})\s*[\.,\)]\s*(\S.*)$", ln)
        if not m_q_inline:
            m_q_inline = re.match(r"^(\d{1,3})\s+([A-Z\"'_–\-].+)$", ln)

        matched_q = False
        if m_q_only:
            qn = int(m_q_only.group(1))
            if min_q <= qn <= max_q and (cur is None or len(cur["options"]) >= 3 or allow_empty_prompt):
                flush()
                cur = {"number": qn, "prompt": "", "options": []}
                state = "prompt"
                matched_q = True
        elif m_q_inline:
            qn = int(m_q_inline.group(1))
            rest = m_q_inline.group(2).strip()
            if min_q <= qn <= max_q and not re.match(
                r"^(percent|%|to\s+\d|A\.M\.|P\.M\.|days|hours|minutes|months|years|dollars|euros|items|people|copies)",
                rest,
                re.I,
            ):
                if cur is None or len(cur["options"]) >= 3:
                    flush()
                    cur = {"number": qn, "prompt": rest, "options": []}
                    state = "prompt"
                    matched_q = True

        if matched_q:
            continue

        if cur is not None:
            if state == "prompt":
                cur["prompt"] = (cur["prompt"] + " " + ln).strip()
            elif state == "opt" and cur["options"]:
                if len(cur["options"]) == 4 and len(ln) > 120:
                    flush()
                    state = "idle"
                else:
                    cur["options"][-1]["text"] = (cur["options"][-1]["text"] + " " + ln).strip()

    flush()

    out = []
    for idx, q in enumerate(qs):
        qn = q["number"]
        ans = (key_map or {}).get(str(qn), "")
        prompt = q["prompt"] or f"Chọn đáp án phù hợp nhất điền vào chỗ trống ({qn})"
        out.append(
            {
                "id": f"{prefix}-q{qn}-{idx+1}",
                "number": qn,
                "prompt": clean_text(prompt),
                "options": [{"label": o["label"], "text": clean_text(o["text"])} for o in q["options"]],
                "correctAnswer": ans,
            }
        )
    return out


def parse_part6_set(
    start_pg: int,
    end_pg: int,
    ex_id: str,
    title: str,
    key_map: Dict[str, str],
) -> Dict[str, Any]:
    """Parse Part 6 (4 passages: Q131-134, 135-138, 139-142, 143-146)."""
    passages = []
    all_qs = []
    # Usually 1 passage per page in this book! Let's split by "Questions? 13x - 1xx"
    full = []
    for pg in range(start_pg, end_pg + 1):
        full.append((pg, clean_page(pg)))

    combined = "\n".join(t for _, t in full)
    # Split on Questions 131-134 / Question 135 - 138 / etc.
    splits = list(re.finditer(r"Questions?\s+(\d{3})\s*[–\-]\s*(\d{3})[^\n]*", combined, re.I))
    if not splits:
        qs = parse_questions_flexible(combined, ex_id, allow_empty_prompt=True, min_q=131, max_q=146, key_map=key_map)
        return {
            "id": ex_id,
            "title": title,
            "kind": "part6",
            "instructions": "Đọc đoạn văn và chọn đáp án đúng nhất cho từng chỗ trống.",
            "passages": [],
            "questions": qs,
        }

    for si, m in enumerate(splits):
        q_start = int(m.group(1))
        q_end = int(m.group(2))
        seg_start = m.end()
        seg_end = splits[si + 1].start() if si + 1 < len(splits) else len(combined)
        seg = combined[seg_start:seg_end].strip()

        # Find where first question number (e.g. "\n131\n" or "\n131.") starts
        m_first_q = re.search(rf"(?:^|\n)\s*{q_start}\s*[\.\)]?\s*(?:\n|\(?A[\.\)])", seg)
        if m_first_q:
            passage_txt = seg[: m_first_q.start()].strip()
            q_txt = seg[m_first_q.start() :].strip()
        else:
            passage_txt = seg
            q_txt = seg

        pid = f"{ex_id}-p{si+1}"
        passages.append(
            {
                "id": pid,
                "title": f"Đoạn văn {si+1} (Questions {q_start}–{q_end})",
                "questionRange": f"Q{q_start}–{q_end}",
                "content": passage_txt,
                "images": [],
            }
        )
        qs = parse_questions_flexible(q_txt, f"{ex_id}-p{si+1}", allow_empty_prompt=True, min_q=131, max_q=148, key_map=key_map)
        for q in qs:
            q["passageId"] = pid
        all_qs.extend(qs)

    return {
        "id": ex_id,
        "title": title,
        "subtitle": f"{len(passages)} đoạn văn · {len(all_qs)} câu hỏi điền từ",
        "kind": "part6",
        "instructions": "Đọc kỹ ngữ cảnh đoạn văn bên trái và chọn đáp án phù hợp cho các câu hỏi bên phải.",
        "passages": passages,
        "questions": all_qs,
    }


def parse_part7_set(
    start_pg: int,
    end_pg: int,
    ex_id: str,
    title: str,
    key_map: Dict[str, str],
) -> Dict[str, Any]:
    """Parse Part 7 passages + questions + page images."""
    # Build text with page markers so we attach exact page images to each passage!
    pieces = []
    for pg in range(start_pg, end_pg + 1):
        pieces.append(f"\n<<<PAGE:{pg}>>>\n" + clean_page(pg))
    combined = "\n".join(pieces)

    splits = list(re.finditer(r"Questions?\s+(\d{3})\s*[–\-]\s*(\d{3})[^\n]*", combined, re.I))
    passages = []
    all_qs = []

    for si, m in enumerate(splits):
        q_start = int(m.group(1))
        q_end = int(m.group(2))
        header_line = clean_text(m.group(0))
        seg_start = m.end()
        seg_end = splits[si + 1].start() if si + 1 < len(splits) else len(combined)
        seg_raw = combined[seg_start:seg_end]

        # Collect images from pages inside this segment
        # Also include the page containing the header itself
        pre_pages = re.findall(r"<<<PAGE:(\d+)>>>", combined[: m.start()])
        seg_pages = [int(x) for x in re.findall(r"<<<PAGE:(\d+)>>>", seg_raw)]
        if pre_pages:
            first_pg = int(pre_pages[-1])
            if first_pg not in seg_pages:
                seg_pages.insert(0, first_pg)

        imgs = []
        for pg in seg_pages:
            for fn in PAGES[pg].get("imgs", []):
                url = f"/images/{fn}"
                if url not in imgs:
                    imgs.append(url)

        seg_clean = re.sub(r"<<<PAGE:\d+>>>", "\n", seg_raw).strip()

        # Find first question in range [q_start, q_end]
        m_first_q = None
        for cand_q in range(q_start, min(q_start + 3, q_end + 1)):
            mf = re.search(rf"(?:^|\n)\s*{cand_q}\s*[\.\)]?\s*(?:\n[A-Z\"']|\s+[A-Z\"'])", seg_clean)
            if mf:
                m_first_q = mf
                break

        if m_first_q:
            passage_txt = seg_clean[: m_first_q.start()].strip()
            q_txt = seg_clean[m_first_q.start() :].strip()
        else:
            passage_txt = seg_clean
            q_txt = seg_clean

        pid = f"{ex_id}-p{si+1}"
        # Keep passage content readable (and handle double/triple passages that may have text between Qs or before Qs)
        passages.append(
            {
                "id": pid,
                "title": header_line,
                "questionRange": f"Q{q_start}–{q_end}",
                "content": passage_txt,
                "images": imgs,
            }
        )
        qs = parse_questions_flexible(q_txt, f"{ex_id}-p{si+1}", allow_empty_prompt=False, min_q=147, max_q=200, key_map=key_map)
        for q in qs:
            q["passageId"] = pid
        all_qs.extend(qs)

    return {
        "id": ex_id,
        "title": title,
        "subtitle": f"{len(passages)} bài đọc · {len(all_qs)} câu hỏi đọc hiểu",
        "kind": "part7",
        "instructions": "Đọc kỹ văn bản (và hình ảnh/bảng biểu nếu có) bên trái để trả lời các câu hỏi bên phải.",
        "passages": passages,
        "questions": all_qs,
    }


def parse_part2_table_to_exercise(
    items: List[Dict[str, Any]],
    ex_id: str,
    title: str,
    track: Optional[int],
    subtitle: str = "",
    start_num: int = 1,
) -> Dict[str, Any]:
    qs = []
    for idx, it in enumerate(items):
        qnum = start_num + idx
        # Strip leading number from prompt if present
        prompt_raw = re.sub(r"^\d+\s*[\.\-\)]\s*", "", clean_text(it.get("q", ""))).strip()
        opts = []
        transcript_lines = [f"Q: {prompt_raw}"] if prompt_raw else []
        for o in it.get("options", [])[:3]:
            lbl = o["label"]
            txt = clean_text(o["text"])
            opts.append({"label": lbl, "text": txt})
            transcript_lines.append(f"({lbl}) {txt}")
        if not opts:
            opts = [{"label": "A", "text": ""}, {"label": "B", "text": ""}, {"label": "C", "text": ""}]
        qs.append(
            {
                "id": f"{ex_id}-q{qnum}",
                "number": qnum,
                "prompt": prompt_raw,
                "options": opts,
                "correctAnswer": it.get("ans") or "",
                "hideOptionsDuringTest": True,
                "transcript": "\n".join(transcript_lines),
            }
        )
    return {
        "id": ex_id,
        "title": title,
        "subtitle": subtitle or f"{len(qs)} câu hỏi nghe Part 2",
        "kind": "part2",
        "track": track,
        "instructions": "Nghe audio và chọn đáp án phản hồi phù hợp nhất (A, B hoặc C). Transcript sẽ hiện sau khi nộp bài.",
        "questions": qs,
    }


def make_audio_sheet_part2(ex_id: str, title: str, track: int, count: int, start_num: int = 1, subtitle: str = "") -> Dict[str, Any]:
    qs = []
    for i in range(count):
        qn = start_num + i
        qs.append(
            {
                "id": f"{ex_id}-q{qn}",
                "number": qn,
                "prompt": "",
                "options": [{"label": "A", "text": ""}, {"label": "B", "text": ""}, {"label": "C", "text": ""}],
                "correctAnswer": "",
                "hideOptionsDuringTest": True,
            }
        )
    return {
        "id": ex_id,
        "title": title,
        "subtitle": subtitle or f"Track {track} · {count} câu nghe Part 2",
        "kind": "part2",
        "track": track,
        "instructions": "Nghe audio và chọn đáp án (A, B hoặc C).",
        "questions": qs,
    }


def parse_u2_table_exercise(rows: List[List[str]], ex_id: str, title: str, fallback_keys: Dict[int, str]) -> Dict[str, Any]:
    qs = []
    for idx, row in enumerate(rows):
        raw_q = row[0] if len(row) > 0 else ""
        raw_exp = row[1] if len(row) > 1 else ""
        lines = [clean_text(l) for l in raw_q.splitlines() if clean_text(l)]
        if not lines:
            continue
        # Extract options: last 4 lines (either prefixed A./B./C./D. or bare words)
        opt_lines = []
        prompt_lines = []
        # Check if explicit A. B. C. D. exist
        has_abcd = any(re.match(r"^A[\.\)\s]", l) for l in lines)
        if has_abcd:
            in_opts = False
            for l in lines:
                m = re.match(r"^([A-D])[\.\)]\s*(.+)$", l)
                if m:
                    in_opts = True
                    opt_lines.append((m.group(1), m.group(2).strip()))
                elif not in_opts:
                    prompt_lines.append(l)
        else:
            # Last 4 lines are the 4 word options!
            if len(lines) >= 5:
                prompt_lines = lines[:-4]
                for lbl, l in zip(["A", "B", "C", "D"], lines[-4:]):
                    opt_lines.append((lbl, l))
            else:
                prompt_lines = lines

        prompt = re.sub(r"^\d+[\.\)]\s*", "", " ".join(prompt_lines)).strip()
        # Extract answer letter from raw_exp
        ans = ""
        m_ans = re.search(r"(?:Đáp án|KEY|Key|đúng là)\s*[:\s\(]*([A-D])\b", raw_exp, re.I)
        if m_ans:
            ans = m_ans.group(1).upper()
        elif re.match(r"^\s*([A-D])\s*[,\.\n]", raw_exp):
            ans = re.match(r"^\s*([A-D])\s*[,\.\n]", raw_exp).group(1).upper()
        elif re.search(r"chọn\s*\(?([A-D])\)?", raw_exp, re.I):
            ans = re.search(r"chọn\s*\(?([A-D])\)?", raw_exp, re.I).group(1).upper()
        if not ans:
            ans = fallback_keys.get(idx + 1, "")

        qs.append(
            {
                "id": f"{ex_id}-q{idx+1}",
                "number": idx + 1,
                "prompt": prompt,
                "options": [{"label": lbl, "text": txt} for lbl, txt in opt_lines],
                "correctAnswer": ans,
                "explanation": clean_text(raw_exp) if raw_exp.strip() else "",
            }
        )
    return {
        "id": ex_id,
        "title": title,
        "subtitle": f"{len(qs)} câu trắc nghiệm có giải thích chi tiết tiếng Việt",
        "kind": "part5",
        "instructions": "Chọn đáp án đúng nhất điền vào chỗ trống theo quy tắc từ loại.",
        "questions": qs,
    }


def parse_u6_docx_exercise(raw_text: str, ex_id: str, title: str) -> Dict[str, Any]:
    """Parse BUỔI 6 ĐÁP ÁN BÀI ĐỘNG TỪ & ĐẠI TỪ (questions + options + Vietnamese Giải)."""
    # Split on numbered questions like "\n1. " .. "\n30. "
    lines = [clean_text(l) for l in raw_text.splitlines() if clean_text(l)]
    qs = []
    cur = None
    in_giai = False

    def flush():
        nonlocal cur
        if cur and len(cur["options"]) >= 3:
            exp_txt = "\n".join(cur["exp_lines"]).strip()
            ans = ""
            # Check explicit "Đáp án: X" or "Chọn X" or "=> X" or "KEY X"
            for pat in [
                r"(?:Đáp án|KEY|Chọn|chọn)\s*(?:đúng)?\s*(?:là)?\s*[:\s\(]*([A-D])\b",
                r"==>\s*(?:Chọn|CHỌN)?\s*\(?([A-D])\)?\b",
                r"=>\s*\(?([A-D])\)?\b",
            ]:
                ms = list(re.finditer(pat, exp_txt, re.I))
                if ms:
                    ans = ms[-1].group(1).upper()
                    break
            qs.append(
                {
                    "id": f"{ex_id}-q{cur['number']}",
                    "number": cur["number"],
                    "prompt": clean_text(" ".join(cur["prompt_lines"])),
                    "options": cur["options"],
                    "correctAnswer": ans,
                    "explanation": exp_txt,
                }
            )
        cur = None

    for l in lines:
        m_q = re.match(r"^(\d{1,2})\.\s+([A-Z\"'_–\-].+)$", l)
        if m_q and (cur is None or in_giai or len(cur["options"]) >= 3):
            qn = int(m_q.group(1))
            if 1 <= qn <= 40:
                flush()
                cur = {"number": qn, "prompt_lines": [m_q.group(2).strip()], "options": [], "exp_lines": []}
                in_giai = False
                continue
        if cur is None:
            continue
        if re.match(r"^Giải\s*:?", l, re.I):
            in_giai = True
            rest = re.sub(r"^Giải\s*:?\s*", "", l, flags=re.I).strip()
            if rest:
                cur["exp_lines"].append(rest)
            continue
        if in_giai:
            cur["exp_lines"].append(l)
            continue
        m_opt = re.match(r"^(?:\(([A-D])\)|([A-D])[\.\)])\s*(.+)$", l)
        if m_opt:
            lbl = m_opt.group(1) or m_opt.group(2)
            cur["options"].append({"label": lbl, "text": m_opt.group(3).strip()})
        else:
            cur["prompt_lines"].append(l)
    flush()

    return {
        "id": ex_id,
        "title": title,
        "subtitle": f"{len(qs)} câu trắc nghiệm kèm giải thích tiếng Việt chi tiết",
        "kind": "part5",
        "instructions": "Xác định cấu trúc câu và chọn đáp án chính xác nhất.",
        "questions": qs,
    }


def build_all_units() -> List[Dict[str, Any]]:
    units: List[Dict[str, Any]] = []

    # =========================================================================
    # UNIT 01: PART 1 – LÀM QUEN TỪ VỰNG (p2-17, Tracks 1-7)
    # =========================================================================
    u1_vocab1 = parse_vocab_bullets(clean_page(5))
    u1_vocab2 = parse_vocab_bullets(clean_page(6).split("No. 3")[0])
    u1_vocab3 = parse_vocab_bullets(clean_page(6).split("No. 3")[1] + "\n" + clean_page(7).split("III –")[0])

    u1_exam_qs = parse_questions_flexible(clean_page(2), "u01-exam", allow_empty_prompt=True, min_q=1, max_q=3, key_map={"1": "D", "2": "C", "3": "B"})
    for idx, q in enumerate(u1_exam_qs):
        q["image"] = f"/images/p002_img{idx+1}.jpg"
        q["prompt"] = f"Quan sát bức tranh số {idx+1} và chọn câu mô tả chính xác nhất:"
    if len(u1_exam_qs) >= 3:
        u1_exam_qs[0]["explanation"] = "Người đàn ông đang mặc áo khoác đi bộ vác bao trên vai (He's wearing a jacket), không nhặt túi, không đạp xe, không leo đá."
        u1_exam_qs[1]["explanation"] = "Hàng hóa được sắp xếp ngay ngắn trên kệ (Some merchandise is arranged on shelves). Người đàn ông cầm giỏ chứ không đẩy xe đẩy hay thanh toán."
        u1_exam_qs[2]["explanation"] = "Rau củ quả (tỏi tây, cà chua, dưa chuột) đang được trưng bày trong cửa hàng (Some vegetables are on display in a store)."

    # Power Listening Actual Tests 1-5 (p7-17, Tracks 3-7)
    # Map 30 photos across p7..p17 in exact order
    u1_pl_imgs = page_imgs(7, 17)
    u1_pl_text = join_pages(7, 17).split("ACTUAL TEST 1")[1]
    u1_test_splits = re.split(r"ACTUAL TEST\s+[2-5][^\n]*", "ACTUAL TEST 1" + u1_pl_text)
    u1_exercises = [
        {
            "id": "u01-exam",
            "title": "I. Examination — Làm quen 3 dạng tranh Part 1",
            "subtitle": "3 câu mẫu có sẵn đáp án & giải thích",
            "kind": "part1",
            "instructions": "Quan sát tranh và chọn câu mô tả chính xác nhất (A, B, C hoặc D).",
            "questions": u1_exam_qs,
        }
    ]
    img_cursor = 0
    for ti in range(5):
        track_num = 3 + ti
        seg = u1_test_splits[ti] if ti < len(u1_test_splits) else ""
        # Parse 6 questions with fill-blank option clues A..D
        t_qs = []
        blocks = re.split(r"(?:^|\n)\s*([1-6])\s*\n", seg)
        # blocks: [pre, '1', body1, '2', body2, ...]
        for qi in range(1, 7):
            img_path = u1_pl_imgs[img_cursor] if img_cursor < len(u1_pl_imgs) else None
            img_cursor += 1
            opts = [{"label": l, "text": ""} for l in ["A", "B", "C", "D"]]
            # Try to find body for qi
            for bi in range(1, len(blocks) - 1, 2):
                if blocks[bi] == str(qi):
                    body = blocks[bi + 1]
                    for lbl in ["A", "B", "C", "D"]:
                        mo = re.search(rf"(?:^|\n)\s*{lbl}\.\s*(.+?)(?=\n\s*[A-D]\.|\Z)", body, re.S)
                        if mo:
                            opts[["A", "B", "C", "D"].index(lbl)]["text"] = clean_text(mo.group(1))
                    break
            t_qs.append(
                {
                    "id": f"u01-t{ti+1}-q{qi}",
                    "number": qi,
                    "prompt": f"Tranh số {qi} — Nghe Track {track_num} và chọn đáp án mô tả đúng bức tranh:",
                    "image": img_path,
                    "options": opts,
                    "correctAnswer": "",
                    "hideOptionsDuringTest": False,
                }
            )
        u1_exercises.append(
            {
                "id": f"u01-test-{ti+1}",
                "title": f"Power Listening — Actual Test {ti+1} (Track {track_num})",
                "subtitle": f"6 câu tranh Part 1 · Kèm gợi ý câu điền từ theo sách",
                "kind": "part1",
                "track": track_num,
                "instructions": f"Mở Track {track_num}, quan sát từng bức tranh kết hợp gợi ý trong sách và chọn đáp án đúng nhất.",
                "questions": t_qs,
            }
        )

    units.append(
        {
            "id": "unit-01",
            "lessonNumber": 1,
            "title": "LESSON 1 – PART 1: LÀM QUEN TỪ VỰNG",
            "shortTitle": "Part 1: Làm quen từ vựng & Phân tích tranh",
            "skill": "listening",
            "part": "Part 1",
            "pageRange": "2–17",
            "description": "Phân loại 3 dạng tranh TOEIC Part 1, bộ từ vựng hành động/đồ vật/bị động kèm Track 1–2 và 5 đề Power Listening.",
            "tracks": [1, 2, 3, 4, 5, 6, 7],
            "theory": [
                {
                    "id": "u01-th-1",
                    "title": "Sơ đồ & 3 Dạng tranh trọng tâm trong Part 1",
                    "badge": "Chiến thuật",
                    "blocks": [
                        {
                            "type": "image",
                            "heading": "Sơ đồ phân tích tranh Part 1",
                            "image": "/images/p003_img1.png",
                            "caption": "Sơ đồ phân tích nhân vật, hành động và sự vật (Trang 3)",
                        },
                        {
                            "type": "list",
                            "heading": "Dạng 1: Bức tranh chỉ có 1 người",
                            "items": [
                                "Đáp án thường mô tả hành động của nhân vật (S + is + V-ing + ...), có cùng chủ ngữ nên ĐỘNG TỪ quyết định đúng – sai.",
                                "Trường hợp khác: mô tả trang phục hoặc diện mạo (He's wearing a jacket...).",
                                "Lưu ý: Tập trung nghe động từ thay vì chỉ nghe danh từ; loại ngay đáp án có hành động/vật không xuất hiện trong ảnh.",
                            ],
                        },
                        {
                            "type": "list",
                            "heading": "Dạng 2: Bức tranh có 2 người trở lên",
                            "items": [
                                "Xác định hành động của tất cả nhân vật, đặc biệt chú ý nhân vật nổi bật nhất.",
                                "Cẩn thận bẫy ghép nhầm hành động của người này sang người kia hoặc gộp tất cả mọi người cùng làm hành động của 1 người.",
                                "Đáp án có thể dùng câu bị động hiện tại tiếp diễn (S + is/are + being + P.P.) chỉ sự vật đang chịu tác động.",
                            ],
                        },
                        {
                            "type": "list",
                            "heading": "Dạng 3: Bức tranh có người và sự vật / chỉ có vật",
                            "items": [
                                "Đáp án có thể mô tả mối quan hệ giữa người và vật, hoặc chỉ tập trung vào trạng thái/vị trí của sự vật.",
                                "Chú ý cấu trúc bị động hoàn thành (has/have been + P.P.) và giới từ chỉ vị trí (on, next to, against, above, behind...).",
                            ],
                        },
                    ],
                },
                {
                    "id": "u01-th-2",
                    "title": "II. Language Building — Từ vựng hành động & Đồ vật (Track 1 & 2)",
                    "badge": "Từ vựng + Audio",
                    "blocks": [
                        {
                            "type": "vocab-track",
                            "heading": "No. 1 — Động từ mô tả hành động phổ biến (Track 1)",
                            "track": 1,
                            "items": u1_vocab1,
                        },
                        {
                            "type": "vocab-track",
                            "heading": "No. 2 — Danh từ đồ vật, phương tiện & địa điểm",
                            "items": u1_vocab2,
                        },
                        {
                            "type": "vocab-track",
                            "heading": "No. 3 — Cụm bị động trạng thái & Giới từ vị trí (Track 2)",
                            "track": 2,
                            "items": u1_vocab3,
                        },
                    ],
                },
            ],
            "exercises": u1_exercises,
        }
    )

    # =========================================================================
    # UNIT 02: VỊ TRÍ CỦA CÁC TỪ LOẠI TRONG TIẾNG ANH (p18-29)
    # =========================================================================
    u2_tables = DKEYS["u2"]["tables"]
    u2_ex1 = parse_u2_table_exercise(u2_tables[0], "u02-noun", "Bài tập áp dụng 1: Danh từ (Noun)", {6: "A"})
    u2_ex2 = parse_u2_table_exercise(u2_tables[1], "u02-adj", "Bài tập áp dụng 2: Tính từ (Adjective)", {1: "D", 2: "A", 3: "C"})
    u2_ex3 = parse_u2_table_exercise(u2_tables[2], "u02-adv", "Bài tập áp dụng 3: Trạng từ (Adverb)", {1: "D"})
    u2_ex4 = parse_u2_table_exercise(u2_tables[3], "u02-btvn", "Bài tập về nhà tổng hợp Từ loại (30 câu)", {5: "D", 17: "C", 20: "A"})

    units.append(
        {
            "id": "unit-02",
            "lessonNumber": 2,
            "title": "LESSON 2 – VỊ TRÍ CỦA CÁC TỪ LOẠI TRONG TIẾNG ANH",
            "shortTitle": "Part 5: Vị trí Danh từ, Tính từ & Trạng từ",
            "skill": "reading",
            "part": "Part 5",
            "pageRange": "18–29",
            "description": "Quy tắc nhận diện hậu tố và vị trí của Danh từ, Tính từ, Trạng từ trong câu kèm 48 câu trắc nghiệm giải thích chi tiết.",
            "tracks": [],
            "theory": [
                {
                    "id": "u02-th-1",
                    "title": "1. Danh từ (Noun)",
                    "badge": "Ngữ pháp",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "heading": "Hậu tố nhận diện Danh từ",
                            "text": "Danh từ thường kết thúc bằng: -tion, -ment, -er, -or, -ism, -ity, -ness, -ance, -ence, -ar, -cy.\nVí dụ: distribution, information, development, teacher, actor, friendship, ability, happiness...\nMột số danh từ đặc biệt: building, planning, funding, representatives.",
                        },
                        {
                            "type": "list",
                            "heading": "Vị trí của Danh từ trong câu",
                            "items": [
                                "Sau mạo từ (a, an, the) và từ chỉ định (this, that, these, those) + N",
                                "Sau tính từ sở hữu (my, your, her, his, its, our, their) + N",
                                "Đứng đầu câu làm chủ ngữ trước động từ: N + V",
                                "Đứng sau động từ thường hoặc to be làm tân ngữ/bổ ngữ: V + N",
                                "Đứng sau tính từ: Adj + N (beautiful voice, radical change)",
                                "Danh từ ghép (Compound noun): N + N (Maintenance Officer, Payroll Department, pay increase)",
                                "Sau giới từ (in, on, of, for, with, about...): Preposition + N / V-ing",
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Danh từ đặc biệt đuôi -al và -tive cần thuộc lòng",
                            "items": [
                                "potential (tiềm năng), removal (sự xóa bỏ), renewal (sự gia hạn/đổi mới)",
                                "arrival (sự đến), proposal (đề xuất), approval (sự chấp thuận)",
                                "representative (người đại diện), executive (giám đốc điều hành), objective (mục tiêu)",
                            ],
                        },
                    ],
                },
                {
                    "id": "u02-th-2",
                    "title": "2. Tính từ (Adjective)",
                    "badge": "Ngữ pháp",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "heading": "Hậu tố nhận diện Tính từ",
                            "text": "Tính từ thường có đuôi: -ful, -less, -ble, -al, -ous, -ive, -ic, -ant, -ent, -ed (bị động/cảm xúc), -ing (chủ động/bản chất).",
                        },
                        {
                            "type": "list",
                            "heading": "Vị trí của Tính từ",
                            "items": [
                                "Đứng trước danh từ để bổ nghĩa: Adj + N",
                                "Đứng sau động từ liên kết (Linking verbs): be, become, remain, stay, feel, seem, look + Adj",
                                "Cấu trúc: find / make / keep / consider + O + Adj",
                                "Ưu tiên chọn tính từ gốc (-ive, -ous, -ble, -al...) khi 4 đáp án có cả V-ing, V-ed và tính từ gốc.",
                            ],
                        },
                    ],
                },
                {
                    "id": "u02-th-3",
                    "title": "3. Trạng từ (Adverb)",
                    "badge": "Ngữ pháp",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Vị trí của Trạng từ trong câu",
                            "items": [
                                "Đứng đầu câu, trước dấu phẩy: Luckily, he passed the exam.",
                                "Bổ nghĩa cho động từ (đứng trước hoặc sau V, hoặc giữa trợ động từ và V chính): She carefully drives / has increasingly turned.",
                                "Đứng trước tính từ để bổ nghĩa: be + Adv + Adj (extremely effective, clearly visible).",
                                "Đứng trước trạng từ khác: Adv + Adv (extremely carefully).",
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Trạng từ đặc biệt (dạng giống tính từ hoặc đổi nghĩa khi thêm -ly)",
                            "items": [
                                "fast -> fast | early -> early | ill -> ill",
                                "hard (chăm chỉ) ≠ hardly (hầu như không)",
                                "late (muộn) ≠ lately (gần đây) | near (gần) ≠ nearly (gần như) | high (cao) ≠ highly (rất/đánh giá cao)",
                            ],
                        },
                    ],
                },
            ],
            "exercises": [u2_ex1, u2_ex2, u2_ex3, u2_ex4],
        }
    )

    # =========================================================================
    # UNIT 03: KỸ NĂNG LÀM BÀI PART 1 (p30-52, Tracks 8-12)
    # =========================================================================
    u3_imgs_by_test = {
        1: page_imgs(32, 34),
        2: page_imgs(35, 37),
        3: page_imgs(38, 40),
        4: page_imgs(41, 43),
        5: page_imgs(44, 46),
    }
    u3_exercises = []
    for ti in range(1, 6):
        track_num = 7 + ti
        key_items = DKEYS["u3"].get(f"test{ti}", [])
        imgs = u3_imgs_by_test[ti]
        t_qs = []
        # Note: in Lesson 3 PDF, each page has a composite image of 2 photos (so 3 pages = 3 images covering 6 photos)
        for qi in range(1, 7):
            k_item = key_items[qi - 1] if qi - 1 < len(key_items) else {"ans": "", "sentences": []}
            sents = k_item.get("sentences", [])
            opts = []
            tr_lines = []
            for oi, lbl in enumerate(["A", "B", "C", "D"]):
                st = clean_text(sents[oi]) if oi < len(sents) else ""
                opts.append({"label": lbl, "text": st})
                if st:
                    tr_lines.append(f"({lbl}) {st}")
            # Attach corresponding page image (2 questions per page image if 3 images, else 1-to-1)
            img_for_q = None
            if len(imgs) == 6:
                img_for_q = imgs[qi - 1]
            elif len(imgs) > 0:
                img_for_q = imgs[min((qi - 1) // 2, len(imgs) - 1)]
            t_qs.append(
                {
                    "id": f"u03-t{ti}-q{qi}",
                    "number": qi,
                    "prompt": f"Actual Test {ti} — Câu {qi}",
                    "image": img_for_q,
                    "options": opts,
                    "correctAnswer": k_item.get("ans", ""),
                    "hideOptionsDuringTest": True,
                    "transcript": "\n".join(tr_lines),
                }
            )
        u3_exercises.append(
            {
                "id": f"u03-test-{ti}",
                "title": f"Actual Test {ti} (Track {track_num})",
                "subtitle": f"6 câu Part 1 · Có đáp án chuẩn & full transcript 4 câu A–D",
                "kind": "part1",
                "track": track_num,
                "instructions": f"Mở Track {track_num}, nhìn tranh và chọn A/B/C/D. Sau khi nộp bài, hệ thống sẽ tự động chấm và hiện đầy đủ 4 câu transcript.",
                "questions": t_qs,
            }
        )

    units.append(
        {
            "id": "unit-03",
            "lessonNumber": 3,
            "title": "LESSON 3 – KỸ NĂNG LÀM BÀI PART 1",
            "shortTitle": "Part 1: Kỹ năng làm bài & 5 Actual Tests",
            "skill": "listening",
            "part": "Part 1",
            "pageRange": "30–52",
            "description": "Quy trình 3 bước làm bài Part 1 tránh bẫy và luyện 5 đề Actual Test (Track 8–12) có đầy đủ đáp án và transcript.",
            "tracks": [8, 9, 10, 11, 12],
            "theory": [
                {
                    "id": "u03-th-1",
                    "title": "Phương pháp 3 bước làm bài TOEIC Part 1",
                    "badge": "Chiến thuật",
                    "blocks": [
                        {
                            "type": "image",
                            "heading": "Minh họa phân tích tranh",
                            "image": "/images/p030_img1.png",
                            "caption": "Kỹ năng phân tích tranh nhanh (Trang 30)",
                        },
                        {
                            "type": "list",
                            "heading": "3 bước thực chiến",
                            "items": [
                                "Bước 1 — Phân tích tranh: Tận dụng thời gian nghe hướng dẫn nhìn lướt toàn bộ tranh, xác định nhân vật chính, hành động tay/mắt, trang phục và vị trí sự vật xung quanh.",
                                "Bước 2 — Nghe loại trừ (A, B, C, D cách nhau 5s): Giữ bút/tay theo 4 đáp án, loại ngay câu sai động từ, sai chủ ngữ, hoặc bẫy từ đồng âm.",
                                "Bước 3 — Chốt đáp án & chuyển tranh ngay: Tô đáp án ngay lập tức và nhìn sang bức tranh tiếp theo để lặp lại Bước 1.",
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Bẫy kinh điển cần tránh ở Part 1",
                            "items": [
                                "Tranh không có người nhưng đáp án lại có 'being + V3/ed' (hành động đang được ai đó thực hiện) -> THƯỜNG SAI.",
                                "Nghe đúng danh từ trong tranh nhưng động từ đi kèm bị sai -> bẫy phổ biến nhất.",
                            ],
                        },
                    ],
                }
            ],
            "exercises": u3_exercises,
        }
    )

    # =========================================================================
    # UNIT 04: PART 5 – LUYỆN TẬP BÀI TỪ LOẠI (p53-67)
    # =========================================================================
    u4_qs_raw = parse_questions_flexible(join_pages(53, 64), "u04", min_q=1, max_q=105)
    # Deterministic grammar key map for Unit 4 Word Form questions (verified by word-form syntax)
    u4_key_map = {
        1: "A", 2: "A", 3: "C", 4: "A", 5: "D", 6: "D", 7: "C", 8: "C", 9: "B", 10: "A",
        11: "C", 12: "C", 13: "B", 14: "A", 15: "C", 16: "A", 17: "A", 18: "D", 19: "D", 20: "A",
        21: "B", 22: "C", 23: "B", 24: "C", 25: "B", 26: "D", 27: "B", 28: "C", 29: "B", 30: "D",
        31: "A", 32: "B", 33: "D", 34: "A", 35: "C", 36: "B", 37: "A", 38: "C", 39: "D", 40: "B",
    }
    # Split Unit 4 into manageable 35-question sets
    u4_sets = []
    chunk_size = 35
    for ci in range(0, len(u4_qs_raw), chunk_size):
        chunk = u4_qs_raw[ci : ci + chunk_size]
        if not chunk:
            continue
        start_n = chunk[0]["number"]
        end_n = chunk[-1]["number"]
        u4_sets.append(
            {
                "id": f"u04-set-{ci // chunk_size + 1}",
                "title": f"Luyện tập Từ loại — Phần {ci // chunk_size + 1} (Câu {start_n}–{end_n})",
                "subtitle": f"{len(chunk)} câu Part 5 chuyên sâu về từ loại",
                "kind": "part5",
                "instructions": "Xác định từ loại cần điền (N / Adj / Adv / V) dựa trên cấu trúc trước và sau chỗ trống.",
                "questions": chunk,
            }
        )

    units.append(
        {
            "id": "unit-04",
            "lessonNumber": 4,
            "title": "LESSON 4 – PART 5: LUYỆN TẬP BÀI TỪ LOẠI & TỔNG QUAN PART 2",
            "shortTitle": "Part 5: Luyện 100 câu Từ loại & Tổng quan Part 2",
            "skill": "reading",
            "part": "Part 5",
            "pageRange": "53–67",
            "description": "Tổng ôn nhận diện từ loại với gần 100 câu trắc nghiệm Part 5 và giới thiệu tổng quan TOEIC Listening Part 2.",
            "tracks": [],
            "theory": [
                {
                    "id": "u04-th-1",
                    "title": "Bảng công thức làm nhanh bài tập Từ loại Part 5",
                    "badge": "Tổng hợp",
                    "blocks": [
                        {
                            "type": "table",
                            "heading": "Công thức nhận diện vị trí nhanh",
                            "headers": ["Cấu trúc quanh chỗ trống", "Từ loại cần điền", "Ví dụ"],
                            "rows": [
                                ["a / an / the / tính từ sở hữu + ___ + giới từ / V", "Danh từ (N)", "the development of..."],
                                ["a / an / the + ___ + N", "Tính từ (Adj)", "a narrow margin"],
                                ["be / become / remain / stay + ___", "Tính từ (Adj)", "become more frequent"],
                                ["S + ___ + V / V + O + ___", "Trạng từ (Adv)", "will work directly with..."],
                                ["be + ___ + Adj / V3-ed", "Trạng từ (Adv)", "is commonly referred to..."],
                            ],
                        }
                    ],
                },
                {
                    "id": "u04-th-2",
                    "title": "Tổng quan TOEIC Listening Part 2 (Question – Response)",
                    "badge": "Trang 65–67",
                    "blocks": [
                        {
                            "type": "image",
                            "heading": "Cấu trúc Part 2",
                            "image": "/images/p065_img1.jpg",
                            "caption": "Giới thiệu phần nghe Hỏi – Đáp Part 2",
                        },
                        {
                            "type": "paragraph",
                            "text": clean_text(join_pages(65, 67)),
                        },
                    ],
                },
            ],
            "exercises": u4_sets,
        }
    )

    # =========================================================================
    # UNIT 05: PART 2 – WHO & WHEN (p68-75, Tracks 13-22)
    # =========================================================================
    u5_who_exam = parse_questions_flexible(clean_page(68).split("II –")[0], "u05-who-ex", min_q=1, max_q=4, key_map={"1": "C", "2": "A", "3": "B", "4": "C"})
    u5_when_exam = parse_questions_flexible(clean_page(71).split("II –")[0], "u05-when-ex", min_q=1, max_q=4, key_map={"1": "B", "2": "C", "3": "A", "4": "B"})
    u5_vocab_who = parse_vocab_bullets(clean_page(68).split("II –")[1])
    u5_vocab_when = parse_vocab_bullets(clean_page(71).split("II –")[1])
    u5_btvn = P2KEYS["u5_btvn"]  # 4 tables: Who TT(4), Who MT(10), When TT(4), When MT(9)

    units.append(
        {
            "id": "unit-05",
            "lessonNumber": 5,
            "title": "LESSON 5 – PART 2: WHO – WHEN",
            "shortTitle": "Part 2: Câu hỏi Who & When",
            "skill": "listening",
            "part": "Part 2",
            "pageRange": "68–75",
            "description": "Chiến thuật nghe câu hỏi Who (Ai/Chức danh/Phòng ban) và When (Thời gian), từ vựng Track 13 & 16 cùng bộ bài tập nghe Track 14–22.",
            "tracks": list(range(13, 23)),
            "theory": [
                {
                    "id": "u05-th-1",
                    "title": "A. Câu hỏi WHO — Language Building (Track 13)",
                    "badge": "Từ vựng + Audio",
                    "blocks": [
                        {
                            "type": "tip",
                            "heading": "Chiến thuật câu hỏi WHO / WHOSE",
                            "items": [
                                "Đáp án đúng thường nêu: Tên riêng (Mr. Lee, Ms. Gomez), Chức danh (accountant, technician, supervisor), Phòng ban (HR department, sales team), hoặc Đại từ (I will, She did, It's your turn).",
                                "Loại ngay đáp án bắt đầu bằng Yes/No hoặc chỉ nơi chốn/thời gian không liên quan.",
                                "Lưu ý câu trả lời gián tiếp hay đúng: 'I'm not sure', 'It hasn't been decided yet'.",
                            ],
                        },
                        {
                            "type": "vocab-track",
                            "heading": "Từ vựng chức danh & phòng ban hay gặp (Track 13)",
                            "track": 13,
                            "items": u5_vocab_who,
                        },
                    ],
                },
                {
                    "id": "u05-th-2",
                    "title": "B. Câu hỏi WHEN — Language Building (Track 16)",
                    "badge": "Từ vựng + Audio",
                    "blocks": [
                        {
                            "type": "tip",
                            "heading": "Chiến thuật câu hỏi WHEN",
                            "items": [
                                "Chú ý thì của động từ trong câu hỏi (quá khứ: did/was -> đáp án ago/yesterday/last...; tương lai: will/going to -> next/tomorrow/in 2 days...).",
                                "Đáp án đúng có thể bắt đầu bằng mệnh đề thời gian: 'As soon as...', 'After the meeting', 'Not until Friday'.",
                            ],
                        },
                        {
                            "type": "vocab-track",
                            "heading": "Cụm từ chỉ thời gian hay gặp (Track 16)",
                            "track": 16,
                            "items": u5_vocab_when,
                        },
                    ],
                },
            ],
            "exercises": [
                {
                    "id": "u05-exam-who-when",
                    "title": "I. Examination — Khởi động đọc chọn Who & When",
                    "subtitle": f"{len(u5_who_exam) + len(u5_when_exam)} câu khởi động có đáp án tự động",
                    "kind": "part2",
                    "instructions": "Đọc kỹ câu hỏi và chọn câu trả lời hợp lý nhất.",
                    "questions": u5_who_exam + u5_when_exam,
                },
                make_audio_sheet_part2("u05-who-tt", "WHO — Test Tactic (Track 14)", 14, 8),
                make_audio_sheet_part2("u05-who-mt", "WHO — Mini Test (Track 15)", 15, 8),
                make_audio_sheet_part2("u05-when-tt", "WHEN — Test Tactic (Track 17)", 17, 8),
                make_audio_sheet_part2("u05-when-mt", "WHEN — Mini Test (Track 18)", 18, 8),
                parse_part2_table_to_exercise(u5_btvn[0], "u05-btvn-who-tt", "BTVN: WHO — Test Tactic (Track 19)", 19, "4 câu · Đáp án chuẩn + Tapescript"),
                parse_part2_table_to_exercise(u5_btvn[1], "u05-btvn-who-mt", "BTVN: WHO — Mini Test (Track 20)", 20, "10 câu · Đáp án chuẩn + Tapescript"),
                parse_part2_table_to_exercise(u5_btvn[2], "u05-btvn-when-tt", "BTVN: WHEN — Test Tactic (Track 21)", 21, "4 câu · Đáp án chuẩn + Tapescript"),
                parse_part2_table_to_exercise(u5_btvn[3], "u05-btvn-when-mt", "BTVN: WHEN — Mini Test (Track 22)", 22, "9 câu · Đáp án chuẩn + Tapescript"),
            ],
        }
    )

    # =========================================================================
    # UNIT 06: PART 5 – ĐỘNG TỪ VÀ ĐẠI TỪ (p76-86)
    # =========================================================================
    u6_verbs_ex = parse_u6_docx_exercise(DKEYS["u6_verbs"], "u06-verbs", "Phần I: Bài tập Động từ (Verbs)")
    u6_pronouns_ex = parse_u6_docx_exercise(DKEYS["u6_pronouns"], "u06-pronouns", "Phần II: Bài tập Đại từ (Pronouns)")

    units.append(
        {
            "id": "unit-06",
            "lessonNumber": 6,
            "title": "LESSON 6 – PART 5: ĐỘNG TỪ VÀ ĐẠI TỪ",
            "shortTitle": "Part 5: Động từ (Thì/Bị động) & Đại từ",
            "skill": "reading",
            "part": "Part 5",
            "pageRange": "76–86",
            "description": "Quy trình 3 bước xử lý bài tập chia động từ, chủ động/bị động, hệ thống đại từ và bộ bài tập kèm lời giải tiếng Việt chi tiết.",
            "tracks": [],
            "theory": [
                {
                    "id": "u06-th-1",
                    "title": "Phần I: Động từ — 3 bước làm bài Part 5",
                    "badge": "Ngữ pháp",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Quy trình 3 bước",
                            "items": [
                                "Bước 1 — Kiểm tra câu đã có động từ chính chưa: Động từ chính nằm ở 12 thì cơ bản, Modal verb + Vo, hoặc câu mệnh lệnh (Please + Vo). Nếu câu ĐÃ có động từ chính và không có liên từ nối -> cần động từ phụ (V-ing, V-ed, to Vo).",
                                "Bước 2 — Xác định Chủ động hay Bị động: Sau chỗ trống có danh từ/tân ngữ -> thường là Chủ động; sau chỗ trống là giới từ (by, in, to, for...) hoặc hết câu -> thường là Bị động (đúng ~90%).",
                                "Bước 3 — Chia thì & Hòa hợp Chủ ngữ – Động từ (số ít / số nhiều).",
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Động từ đặc biệt cần nhớ",
                            "items": [
                                "Động từ thường KHÔNG dùng bị động: receive, undergo, open, meet, specialize, result, inquire, consist, operate, dine.",
                                "Enclosed / Attached đứng đầu câu luôn chia BỊ ĐỘNG (Enclosed is...).",
                                "Located thường chia BỊ ĐỘNG (is located in...).",
                            ],
                        },
                    ],
                },
                {
                    "id": "u06-th-2",
                    "title": "Phần II: Hệ thống Đại từ trong TOEIC",
                    "badge": "Bảng công thức",
                    "blocks": [
                        {
                            "type": "table",
                            "heading": "Bảng 5 loại đại từ cốt lõi",
                            "headers": ["Chủ ngữ (S)", "Tân ngữ (O)", "Tính từ SH (+ N)", "Đại từ SH (= TTSH+N)", "Đại từ phản thân"],
                            "rows": [
                                ["I", "me", "my", "mine", "myself"],
                                ["you", "you", "your", "yours", "yourself / yourselves"],
                                ["he", "him", "his", "his", "himself"],
                                ["she", "her", "her", "hers", "herself"],
                                ["it", "it", "its", "—", "itself"],
                                ["we", "us", "our", "ours", "ourselves"],
                                ["they", "them", "their", "theirs", "themselves"],
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Mẹo chọn nhanh Đại từ",
                            "items": [
                                "Trước động từ -> chọn Chủ ngữ (S). Sau động từ hoặc giới từ -> chọn Tân ngữ (O).",
                                "Trước danh từ -> chọn Tính từ sở hữu (my, your, our, their, his, her, its).",
                                "Đại từ phản thân (-self/-selves): đứng cuối câu nhấn mạnh hoặc đi với 'by + -self' (tự làm một mình), hoặc khi S và O là cùng một đối tượng.",
                            ],
                        },
                    ],
                },
            ],
            "exercises": [u6_verbs_ex, u6_pronouns_ex],
        }
    )

    # =========================================================================
    # UNIT 07: PART 2 – WHERE & WHAT/WHICH (p87-93, Tracks 23-29)
    # =========================================================================
    u7_where_exam = parse_questions_flexible(clean_page(87).split("II –")[0], "u07-where-ex", min_q=1, max_q=4, key_map={"1": "B", "2": "A", "3": "B", "4": "A"})
    u7_what_exam = parse_questions_flexible(clean_page(90).split("III –")[0], "u07-what-ex", min_q=1, max_q=4, key_map={"1": "A", "2": "B", "3": "C", "4": "A"})
    u7_vocab_where = parse_vocab_bullets(clean_page(87).split("II –")[1])
    u7_what_keys = P2KEYS["u7_what"]  # [TT(4), MT(12)]
    u7_act_keys = P2KEYS["u7_actual"]  # [Test1(25), Test2(26)]

    units.append(
        {
            "id": "unit-07",
            "lessonNumber": 7,
            "title": "LESSON 7 – PART 2: WHERE – WHAT/WHICH",
            "shortTitle": "Part 2: Câu hỏi Where, What & Which",
            "skill": "listening",
            "part": "Part 2",
            "pageRange": "87–93",
            "description": "Chiến thuật nghe câu hỏi nơi chốn (Where) và lựa chọn/thông tin (What/Which), từ vựng Track 23 và 2 đề ETS Actual Test (Track 28–29).",
            "tracks": list(range(23, 30)),
            "theory": [
                {
                    "id": "u07-th-1",
                    "title": "C. Câu hỏi WHERE — Language Building (Track 23)",
                    "badge": "Từ vựng + Audio",
                    "blocks": [
                        {
                            "type": "tip",
                            "heading": "Chiến thuật câu hỏi WHERE",
                            "items": [
                                "Đáp án thường chứa giới từ nơi chốn (in, on, at, across, behind, next to, upstairs, downstairs) hoặc tên địa điểm/phòng ban.",
                                "Lưu ý dạng 'Where...?' trả lời bằng 'To + V' hoặc tên người ('With an old friend', 'Ask the receptionist').",
                            ],
                        },
                        {
                            "type": "vocab-track",
                            "heading": "Cụm từ chỉ vị trí & địa điểm (Track 23)",
                            "track": 23,
                            "items": u7_vocab_where,
                        },
                    ],
                },
                {
                    "id": "u07-th-2",
                    "title": "D. Câu hỏi WHAT / WHICH",
                    "badge": "Chiến thuật",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Phân loại nhanh What / Which",
                            "items": [
                                "What time...? -> hỏi giờ | What day/date...? -> hỏi ngày | What kind/type of...? -> hỏi thể loại.",
                                "What do you think of...? -> hỏi ý kiến/quan điểm (rất hay gặp câu đánh giá tốt/xấu).",
                                "Which + N...? -> câu hỏi lựa chọn cụ thể trong nhóm (thường trả lời 'The one...', 'Either one', 'The blue one').",
                            ],
                        }
                    ],
                },
            ],
            "exercises": [
                {
                    "id": "u07-exam",
                    "title": "I. Examination — Khởi động Where & What/Which",
                    "subtitle": f"{len(u7_where_exam) + len(u7_what_exam)} câu khởi động có đáp án tự động",
                    "kind": "part2",
                    "questions": u7_where_exam + u7_what_exam,
                },
                make_audio_sheet_part2("u07-where-tt", "WHERE — Test Tactic (Track 24)", 24, 8),
                make_audio_sheet_part2("u07-where-mt", "WHERE — Mini Test (Track 25)", 25, 8),
                parse_part2_table_to_exercise(u7_what_keys[0], "u07-what-tt", "WHAT/WHICH — Test Tactic (Track 26)", 26, "4 câu · Có tapescript"),
                parse_part2_table_to_exercise(u7_what_keys[1], "u07-what-mt", "WHAT/WHICH — Mini Test (Track 27)", 27, "12 câu · Đáp án chuẩn + Tapescript"),
                parse_part2_table_to_exercise(u7_act_keys[0][:25], "u07-ets-1", "ETS Actual Test 1 (Track 28)", 28, "25 câu Part 2 · Đáp án chuẩn + Tapescript", start_num=7),
                parse_part2_table_to_exercise(u7_act_keys[1][:25], "u07-ets-2", "ETS Actual Test 2 (Track 29)", 29, "25 câu Part 2 · Đáp án chuẩn + Tapescript", start_num=7),
            ],
        }
    )

    # =========================================================================
    # UNIT 08: PART 5 – LIÊN TỪ & LUYỆN GIẢI ĐỀ PART 5 (p94-110)
    # =========================================================================
    # Parse Conjunctions exercise from DKEYS["u8_conj"] (2-column table just like u2!)
    u8_conj_rows = [r["cells"] for r in DKEYS["u8_conj"] if r["cells"] and re.match(r"^\d+\.", r["cells"][0].strip())]
    u8_conj_ex = parse_u2_table_exercise(u8_conj_rows, "u08-conj", "Bài tập Liên từ (Trang 94–95)", {1: "D"})
    u8_conj_qs = u8_conj_ex["questions"]

    u8_test1_qs = parse_questions_flexible(join_pages(99, 104), "u08-t1", min_q=101, max_q=130)
    u8_test7_qs = parse_questions_flexible(join_pages(105, 110), "u08-t7", min_q=101, max_q=130)

    units.append(
        {
            "id": "unit-08",
            "lessonNumber": 8,
            "title": "LESSON 8 – PART 5: LIÊN TỪ & LUYỆN GIẢI ĐỀ PART 5",
            "shortTitle": "Part 5: Liên từ, Câu điều kiện & 2 đề ETS",
            "skill": "reading",
            "part": "Part 5",
            "pageRange": "94–110",
            "description": "Hệ thống liên từ đẳng lập/kết hợp/phụ thuộc, câu điều kiện & đảo ngữ kèm bài tập liên từ và 2 đề Part 5 (60 câu).",
            "tracks": [],
            "theory": [
                {
                    "id": "u08-th-1",
                    "title": "1. Liên từ đẳng lập & Liên từ kết hợp",
                    "badge": "Ngữ pháp",
                    "blocks": [
                        {
                            "type": "image",
                            "heading": "Sơ đồ Liên từ (Trang 94)",
                            "image": "/images/p094_img1.jpg",
                        },
                        {
                            "type": "table",
                            "heading": "Liên từ đẳng lập (FANBOYS) & Liên từ cặp đôi",
                            "headers": ["Nhóm", "Cấu trúc", "Nghĩa & Cách dùng"],
                            "rows": [
                                ["Đẳng lập", "For / And / Nor / But / Or / Yet / So", "Nối 2 thành phần ngang hàng (từ với từ, mệnh đề với mệnh đề)"],
                                ["Cặp đôi", "both A and B", "vừa A vừa B (động từ số nhiều)"],
                                ["Cặp đôi", "either A or B / neither A nor B", "hoặc A hoặc B / không A cũng không B (V chia theo B)"],
                                ["Cặp đôi", "not only A but also B", "không những A mà còn B"],
                                ["Cặp đôi", "whether A or B", "liệu rằng A hay B"],
                            ],
                        },
                    ],
                },
                {
                    "id": "u08-th-2",
                    "title": "2. Liên từ phụ thuộc vs Giới từ (Rất hay thi TOEIC)",
                    "badge": "Trọng tâm",
                    "blocks": [
                        {
                            "type": "table",
                            "heading": "Phân biệt Liên từ (+ Mệnh đề S+V) và Giới từ (+ Cụm N/V-ing)",
                            "headers": ["Ý nghĩa", "Liên từ (+ S + V)", "Giới từ (+ N / V-ing)"],
                            "rows": [
                                ["Nguyên nhân (Vì)", "because, since, as, now that", "because of, due to, owing to, on account of"],
                                ["Tương phản (Mặc dù)", "although, though, even though", "despite, in spite of"],
                                ["Thời gian (Trong khi)", "while, when, as soon as, until", "during, throughout, within, by"],
                                ["Điều kiện (Nếu)", "if, unless, provided that, as long as", "in case of, without"],
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Đảo ngữ Câu điều kiện (Trang 97–98)",
                            "items": [
                                "Loại 1: Should + S + Vo, S + will/can + Vo (thay cho If S + V(s/es)...)",
                                "Loại 2: Were + S + (to Vo / Adj / N), S + would/could + Vo",
                                "Loại 3: Had + S + (not) + V3/ed, S + would/could + have + V3/ed",
                            ],
                        },
                    ],
                },
            ],
            "exercises": [
                {
                    "id": "u08-conj",
                    "title": "Bài tập Liên từ (Trang 94–95)",
                    "subtitle": f"{len(u8_conj_qs)} câu trắc nghiệm có đáp án chuẩn",
                    "kind": "part5",
                    "instructions": "Chọn liên từ hoặc giới từ phù hợp về mặt ngữ pháp và ngữ nghĩa.",
                    "questions": u8_conj_qs,
                },
                {
                    "id": "u08-test1",
                    "title": "Luyện giải đề Part 5 — Test 1 (Q101–130)",
                    "subtitle": f"{len(u8_test1_qs)} câu Part 5 chuẩn ETS",
                    "kind": "part5",
                    "questions": u8_test1_qs,
                },
                {
                    "id": "u08-test7",
                    "title": "Luyện giải đề Part 5 — Test 7 (Q101–130)",
                    "subtitle": f"{len(u8_test7_qs)} câu Part 5 chuẩn ETS",
                    "kind": "part5",
                    "questions": u8_test7_qs,
                },
            ],
        }
    )

    # =========================================================================
    # UNIT 09: PART 2 – WHY, HOW & CAN/COULD (p111-119, Tracks 30-39)
    # =========================================================================
    u9_why_exam = parse_questions_flexible(clean_page(111).split("II –")[0], "u09-why-ex", min_q=1, max_q=4, key_map={"1": "B", "2": "B", "3": "A", "4": "B"})
    u9_how_exam = parse_questions_flexible(clean_page(114).split("II –")[0], "u09-how-ex", min_q=1, max_q=4, key_map={"1": "A", "2": "C", "3": "B", "4": "B"})
    u9_vocab_why = parse_vocab_bullets(clean_page(111).split("II –")[1].split("III –")[0])
    u9_vocab_how = parse_vocab_bullets(clean_page(114).split("II –")[1].split("III –")[0])
    u9_t = P2KEYS["u9"]  # 8 tables

    units.append(
        {
            "id": "unit-09",
            "lessonNumber": 9,
            "title": "LESSON 9 – PART 2: WHY – HOW + CAN/COULD",
            "shortTitle": "Part 2: Câu hỏi Why, How & Đề nghị Can/Could",
            "skill": "listening",
            "part": "Part 2",
            "pageRange": "111–119",
            "description": "Chiến thuật nghe câu hỏi nguyên nhân (Why), phương thức/mức độ (How), lời đề nghị (Can/Could) cùng ETS Actual Test 3 & 4.",
            "tracks": list(range(30, 40)),
            "theory": [
                {
                    "id": "u09-th-1",
                    "title": "A. Câu hỏi WHY — Language Building (Track 30)",
                    "badge": "Từ vựng + Audio",
                    "blocks": [
                        {
                            "type": "tip",
                            "heading": "Lưu ý dạng WHY & WHY DON'T WE/YOU",
                            "items": [
                                "Why...? hỏi nguyên nhân -> trả lời bằng Because / Due to / To + Vo / For + N hoặc 1 mệnh đề nêu lý do trực tiếp (không cần 'because').",
                                "Why don't we / Why don't you...? là lời ĐỀ NGHỊ -> trả lời bằng đồng ý ('Sure, that sounds great') hoặc từ chối lịch sự ('Thanks, but I have other plans').",
                            ],
                        },
                        {
                            "type": "vocab-track",
                            "heading": "Mẫu câu trả lời WHY (Track 30)",
                            "track": 30,
                            "items": u9_vocab_why,
                        },
                    ],
                },
                {
                    "id": "u09-th-2",
                    "title": "B. Câu hỏi HOW & CAN/COULD — Language Building (Track 33)",
                    "badge": "Từ vựng + Audio",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Các biến thể của HOW",
                            "items": [
                                "How long (bao lâu) | How often (tần suất) | How much/many (giá tiền/số lượng) | How far (khoảng cách).",
                                "How do I get to...? (chỉ đường/phương tiện) | How was...? (đánh giá trải nghiệm).",
                                "Can / Could / Would / May...? -> câu yêu cầu/xin phép lịch sự (trả lời đồng ý, từ chối kèm lý do, hoặc đề xuất thay thế).",
                            ],
                        },
                        {
                            "type": "vocab-track",
                            "heading": "Mẫu câu trả lời HOW (Track 33)",
                            "track": 33,
                            "items": u9_vocab_how,
                        },
                    ],
                },
            ],
            "exercises": [
                {
                    "id": "u09-exam",
                    "title": "I. Examination — Khởi động Why & How",
                    "subtitle": f"{len(u9_why_exam) + len(u9_how_exam)} câu khởi động có đáp án tự động",
                    "kind": "part2",
                    "questions": u9_why_exam + u9_how_exam,
                },
                parse_part2_table_to_exercise(u9_t[0], "u09-why-tt", "WHY — Test Tactic (Track 31)", 31),
                parse_part2_table_to_exercise(u9_t[1], "u09-why-mt", "WHY — Mini Test (Track 32)", 32),
                parse_part2_table_to_exercise(u9_t[2], "u09-how-tt", "HOW — Test Tactic (Track 34)", 34),
                parse_part2_table_to_exercise(u9_t[3], "u09-how-mt", "HOW — Mini Test (Track 35)", 35),
                parse_part2_table_to_exercise(u9_t[4], "u09-can-tt", "CAN/COULD — Test Tactic (Track 36)", 36),
                parse_part2_table_to_exercise(u9_t[5], "u09-can-mt", "CAN/COULD — Mini Test (Track 37)", 37),
                parse_part2_table_to_exercise(u9_t[6][:25], "u09-ets-3", "ETS Actual Test 3 (Track 38)", 38, "25 câu Part 2 · Đáp án chuẩn + Tapescript", start_num=7),
                parse_part2_table_to_exercise(u9_t[7][:25], "u09-ets-4", "ETS Actual Test 4 (Track 39)", 39, "25 câu Part 2 · Đáp án chuẩn + Tapescript", start_num=7),
            ],
        }
    )

    # =========================================================================
    # UNIT 10: PART 6 – GIỚI THIỆU CHUNG VÀ LUYỆN TẬP (p120-129)
    # =========================================================================
    u10_t1 = parse_part6_set(122, 125, "u10-ets1-p6", "ETS 2020 – Đề 1: Part 6 (Q131–146)", ETSKEYS["u10_p6"])
    u10_t2 = parse_part6_set(126, 129, "u10-ets2-p6", "ETS 2020 – Đề 2: Part 6 (Q131–146)", ETSKEYS["u14_test2"])

    units.append(
        {
            "id": "unit-10",
            "lessonNumber": 10,
            "title": "LESSON 10 – PART 6: GIỚI THIỆU CHUNG VÀ LUYỆN TẬP",
            "shortTitle": "Part 6: Chiến thuật điền đoạn văn & 2 đề ETS",
            "skill": "reading",
            "part": "Part 6",
            "pageRange": "120–129",
            "description": "Cấu trúc, các thể loại văn bản trong Part 6, kỹ thuật chọn câu điền vào đoạn văn và thực hành 2 bộ đề ETS 2020 (32 câu).",
            "tracks": [],
            "theory": [
                {
                    "id": "u10-th-1",
                    "title": "1. Cấu trúc & Các dạng văn bản trong Part 6",
                    "badge": "Lý thuyết",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "text": "Part 6 gồm 4 đoạn văn (16 câu, Q131–146), mỗi đoạn có 4 chỗ trống: khoảng 70–80% kiểm tra từ vựng & ngữ cảnh, kết hợp ngữ pháp (từ loại, thì động từ, liên từ) và 1 câu điền cả câu hoàn chỉnh.",
                        },
                        {
                            "type": "list",
                            "heading": "Các loại hình văn bản thường gặp",
                            "items": [
                                "Notices / Announcements (Thông báo): sự kiện, thay đổi chính sách, lịch trình.",
                                "Letters / E-mails (Thư từ công việc): phản hồi khách hàng, thông báo nội bộ.",
                                "Instructions / Memos (Hướng dẫn & Ghi nhớ nội bộ).",
                                "Articles / Advertisements (Bài báo ngắn & Quảng cáo sản phẩm/dịch vụ).",
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Chiến thuật tối ưu thời gian Part 6 (tối đa 8 phút)",
                            "items": [
                                "Đọc câu trước và câu sau chỗ trống để nắm mạch liên kết (đặc biệt với câu điền nguyên câu và liên từ nối).",
                                "Câu nào quá khó hãy loại trừ nhanh các phương án sai rõ rệt rồi chọn phương án hợp lý nhất, không dừng quá lâu làm mất thời gian của Part 7.",
                            ],
                        },
                    ],
                }
            ],
            "exercises": [u10_t1, u10_t2],
        }
    )

    # =========================================================================
    # UNIT 11: PART 2 – YES/NO QUESTION & OR (p130-136, Tracks 40-45)
    # =========================================================================
    u11_yn_exam = parse_questions_flexible(clean_page(130).split("II –")[0], "u11-yn-ex", min_q=1, max_q=10, key_map={"5": "A", "6": "B", "7": "B", "8": "B"})
    u11_vocab = parse_vocab_bullets(clean_page(130).split("II –")[1])
    u11_t = P2KEYS["u11"]  # [YN_MT(18), OR_MT(10), ETS5(26), ETS6(25)]

    units.append(
        {
            "id": "unit-11",
            "lessonNumber": 11,
            "title": "LESSON 11 – PART 2: YES/NO QUESTION & /OR/",
            "shortTitle": "Part 2: Câu hỏi Yes/No, Câu hỏi đuôi & Or",
            "skill": "listening",
            "part": "Part 2",
            "pageRange": "130–136",
            "description": "Chiến thuật xử lý câu hỏi Yes/No, Tag question, câu hỏi lựa chọn Or, cụm từ trả lời gián tiếp (Track 40) và ETS Actual Test 5 & 6.",
            "tracks": list(range(40, 46)),
            "theory": [
                {
                    "id": "u11-th-1",
                    "title": "A. Yes/No Questions, Tag Questions & Choice (Or) — Track 40",
                    "badge": "Từ vựng + Audio",
                    "blocks": [
                        {
                            "type": "tip",
                            "heading": "Mẹo ăn điểm câu hỏi Yes/No & Or",
                            "items": [
                                "Câu hỏi Yes/No & câu hỏi đuôi (...isn't it?) KHÔNG nhất thiết trả lời bằng 'Yes/No' — rất hay trả lời gián tiếp ('Actually...', 'I haven't decided yet', 'Probably not').",
                                "Câu hỏi có 'OR' (lựa chọn A hay B): KHÔNG BAO GIỜ chọn đáp án bắt đầu bằng Yes/No! Đáp án đúng thường chọn 1 trong 2, chọn cả 2 ('Both'), không chọn cái nào ('Neither'), hoặc tùy ý ('Whichever you like', 'It's up to you').",
                            ],
                        },
                        {
                            "type": "vocab-track",
                            "heading": "Cụm từ trả lời gián tiếp & lựa chọn cực hay trúng (Track 40)",
                            "track": 40,
                            "items": u11_vocab,
                        },
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u11-exam",
                    "title": "I. Examination — Khởi động Yes/No & Tag Questions",
                    "subtitle": f"{len(u11_yn_exam)} câu khởi động có đáp án tự động",
                    "kind": "part2",
                    "questions": u11_yn_exam,
                },
                parse_part2_table_to_exercise(u11_t[0], "u11-yn-mt", "YES/NO — Test Tactic & Mini Test (Track 41–42)", 42, f"{len(u11_t[0])} câu · Đáp án chuẩn + Tapescript"),
                parse_part2_table_to_exercise(u11_t[1], "u11-or-mt", "OR — Mini Test (Track 43)", 43, f"{len(u11_t[1])} câu · Đáp án chuẩn + Tapescript"),
                parse_part2_table_to_exercise(u11_t[2][:25], "u11-ets-5", "ETS Actual Test 5 (Track 44)", 44, "25 câu Part 2 · Đáp án chuẩn + Tapescript", start_num=7),
                parse_part2_table_to_exercise(u11_t[3][:25], "u11-ets-6", "ETS Actual Test 6 (Track 45)", 45, "25 câu Part 2 · Đáp án chuẩn + Tapescript", start_num=7),
            ],
        }
    )

    # =========================================================================
    # UNIT 12: PHÂN TÍCH CÁC DẠNG ĐỌC HIỂU PART 7 (p137-159)
    # =========================================================================
    u12_single = parse_part7_set(140, 149, "u12-p7-single", "Part 7 — Đoạn đơn (Single Passages: Q147–175)", ETSKEYS["u12_p7"])
    u12_multi = parse_part7_set(150, 159, "u12-p7-multi", "Part 7 — Đoạn đôi & Đoạn ba (Q176–200)", ETSKEYS["u12_p7"])

    units.append(
        {
            "id": "unit-12",
            "lessonNumber": 12,
            "title": "LESSON 12 – PHÂN TÍCH CÁC DẠNG ĐỌC HIỂU PART 7",
            "shortTitle": "Part 7: Các dạng bài đọc & ETS Test 1 (54 câu)",
            "skill": "reading",
            "part": "Part 7",
            "pageRange": "137–159",
            "description": "Phân tích 5 dạng câu hỏi đọc hiểu Part 7, kỹ thuật Skimming/Scanning và luyện full 54 câu Part 7 (ETS Test 1) với giao diện 2 cột.",
            "tracks": [],
            "theory": [
                {
                    "id": "u12-th-1",
                    "title": "Giới thiệu & Phân loại các dạng câu hỏi Part 7",
                    "badge": "Chiến thuật",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "text": "Part 7 gồm 54 câu hỏi (Q147–200) chia thành 29 câu đoạn đơn và 25 câu đoạn đôi/đoạn ba. Đây là phần chiếm nhiều điểm nhất bài thi Reading.",
                        },
                        {
                            "type": "list",
                            "heading": "5 dạng câu hỏi trọng tâm trong Part 7",
                            "items": [
                                "1. Specific Questions (Thông tin chi tiết: Who, When, Where, How much...) -> dùng Scanning tìm tên riêng, số liệu, ngày tháng.",
                                "2. Main Idea / Purpose (Ý chính / Mục đích) -> đọc tiêu đề (Subject/Title) và 2–3 câu mở đầu; chú ý Paraphrasing.",
                                "3. NOT / TRUE Questions -> kiểm tra loại trừ từng phương án dựa vào từ khóa cụ thể.",
                                "4. Inference (Suy luận: implied, suggested, most likely) -> kết nối thông tin giữa các câu hoặc giữa 2–3 văn bản.",
                                "5. Synonym & Sentence Insertion (Từ đồng nghĩa & Điền câu vào vị trí [1], [2], [3], [4]) -> dựa vào ngữ cảnh trước và sau vị trí đó.",
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Phương pháp làm bài đọc hiểu hiệu quả",
                            "items": [
                                "Bước 1: Nhìn nhanh loại văn bản (Email, Notice, Chat, Form, Article) và tiêu đề.",
                                "Bước 2: Đọc câu hỏi trước để gạch chân từ khóa (keywords), sau đó dò ngược lên bài đọc.",
                                "Bước 3: Thứ tự câu hỏi thường đi theo trình tự từ trên xuống dưới của văn bản.",
                            ],
                        },
                    ],
                }
            ],
            "exercises": [u12_single, u12_multi],
        }
    )

    # =========================================================================
    # UNIT 13: PART 2 – ÔN TẬP ĐỀ (p160-161, Tracks 46-50, 5 Full Tests)
    # =========================================================================
    # Filter U13_PARSED to Q7..Q31 (drop stray Q4-6 from Part 1 pages) and split into 5 tests whenever number resets to 7
    u13_p2_only = [q for q in U13_PARSED if 7 <= q["number"] <= 31]
    u13_groups: List[List[Dict[str, Any]]] = []
    cur_g: List[Dict[str, Any]] = []
    for item in u13_p2_only:
        if item["number"] == 7 and cur_g:
            u13_groups.append(cur_g)
            cur_g = []
        cur_g.append(item)
    if cur_g:
        u13_groups.append(cur_g)

    u13_exercises = []
    for ti in range(5):
        track_num = 46 + ti
        grp = u13_groups[ti] if ti < len(u13_groups) else []
        qs = []
        for idx, it in enumerate(grp):
            qn = it["number"]
            opts = it["options"][:3]
            if len(opts) < 3:
                opts = [{"label": "A", "text": ""}, {"label": "B", "text": ""}, {"label": "C", "text": ""}]
            tr_lines = [f"Q{qn}: {it['prompt']}"] if it.get("prompt") else []
            for o in opts:
                tr_lines.append(f"({o['label']}) {o['text']}")
            qs.append(
                {
                    "id": f"u13-t{ti+1}-q{qn}-{idx}",
                    "number": qn,
                    "prompt": clean_text(it.get("prompt", "")),
                    "options": [{"label": o["label"], "text": clean_text(o["text"])} for o in opts],
                    "correctAnswer": it.get("ans") or "",
                    "hideOptionsDuringTest": True,
                    "transcript": "\n".join(tr_lines),
                }
            )
        if not qs:
            u13_exercises.append(make_audio_sheet_part2(f"u13-t{ti+1}", f"Part 2 Review — Test {ti+1} (Track {track_num})", track_num, 25, start_num=7))
        else:
            u13_exercises.append(
                {
                    "id": f"u13-t{ti+1}",
                    "title": f"Part 2 Review — Test {ti+1} (Track {track_num})",
                    "subtitle": f"{len(qs)} câu (Q7–Q31) · Đáp án chuẩn + Full Transcript",
                    "kind": "part2",
                    "track": track_num,
                    "instructions": f"Nghe liền mạch Track {track_num} như thi thật và chọn A, B hoặc C cho từng câu.",
                    "questions": qs,
                }
            )

    units.append(
        {
            "id": "unit-13",
            "lessonNumber": 13,
            "title": "LESSON 13 – PART 2: ÔN TẬP ĐỀ (5 FULL TESTS)",
            "shortTitle": "Part 2: Tổng ôn 5 đề thi thật (125 câu)",
            "skill": "listening",
            "part": "Part 2",
            "pageRange": "160–161",
            "description": "Luyện tập cường độ cao 5 đề Part 2 hoàn chỉnh (Track 46–50, 25 câu/đề) có chấm điểm tự động và full tapescript đối chiếu.",
            "tracks": [46, 47, 48, 49, 50],
            "theory": [
                {
                    "id": "u13-th-1",
                    "title": "Checklist tổng ôn Part 2 trước khi làm 5 đề",
                    "badge": "Tổng kết",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "4 nguyên tắc vàng giữ vững 20+/25 câu Part 2",
                            "items": [
                                "Bắt trọn 2–3 từ đầu tiên của câu hỏi (Who, When, Where, Why, How, Do/Did/Have/Is/Can...) để khoanh vùng dạng đáp án ngay lập tức.",
                                "Cảnh giác bẫy lặp từ (cùng từ xuất hiện trong câu hỏi và đáp án) và bẫy từ đồng âm (work/walk, copy/coffee, right/write, store/floor).",
                                "Các câu trả lời gián tiếp ('I'm not sure', 'Let me check', 'Ask the manager', 'It hasn't been decided yet') có tỷ lệ đúng rất cao.",
                                "Mục tiêu TOEIC 450+: Đạt tối thiểu 16–20/25 câu ở mỗi đề luyện tập.",
                            ],
                        }
                    ],
                }
            ],
            "exercises": u13_exercises,
        }
    )

    # =========================================================================
    # UNIT 14: HƯỚNG DẪN LÀM ĐỀ THI ĐỌC — ETS 2020 TEST 2 (p162-190)
    # =========================================================================
    u14_p5 = parse_questions_flexible(join_pages(162, 165), "u14-p5", min_q=101, max_q=130, key_map=ETSKEYS["u14_test2"])
    u14_p6 = parse_part6_set(166, 169, "u14-p6", "ETS 2020 Test 2 — Part 6 (Q131–146)", ETSKEYS["u14_test2"])
    u14_p7 = parse_part7_set(170, 190, "u14-p7", "ETS 2020 Test 2 — Part 7 (Q147–200)", ETSKEYS["u14_test2"])

    units.append(
        {
            "id": "unit-14",
            "lessonNumber": 14,
            "title": "LESSON 14 – HƯỚNG DẪN LÀM ĐỀ THI ĐỌC (ETS TEST 2)",
            "shortTitle": "Full Reading Test: ETS 2020 Test 2 (Part 5–6–7)",
            "skill": "reading",
            "part": "Part 5-6-7",
            "pageRange": "162–190",
            "description": "Chiến thuật phân bổ 75 phút phòng thi và luyện trọn bộ 100 câu Reading ETS 2020 Test 2 (Part 5, Part 6, Part 7) tự động chấm điểm.",
            "tracks": [],
            "theory": [
                {
                    "id": "u14-th-1",
                    "title": "Chiến thuật phân bổ 75 phút cho bài thi Reading (100 câu)",
                    "badge": "Quản lý thời gian",
                    "blocks": [
                        {
                            "type": "table",
                            "heading": "Khung thời gian chuẩn mục tiêu TOEIC 450–650+",
                            "headers": ["Phần thi", "Số câu", "Thời gian khuyến nghị", "Chiến thuật"],
                            "rows": [
                                ["Part 5", "30 câu (Q101–130)", "10–12 phút (~20s/câu)", "Làm nhanh câu ngữ pháp/từ loại trước, không sa đà câu từ vựng lạ"],
                                ["Part 6", "16 câu (Q131–146)", "8 phút (~2 phút/đoạn)", "Đọc lướt mạch văn, kiểm tra ngữ cảnh câu trước/sau chỗ trống"],
                                ["Part 7 (Đoạn đơn)", "29 câu (Q147–175)", "25–28 phút", "Làm chắc các đoạn ngắn (vé, tin nhắn, thông báo, email ngắn)"],
                                ["Part 7 (Đoạn đôi/ba)", "25 câu (Q176–200)", "25–27 phút", "Tìm câu hỏi chi tiết làm trước, câu suy luận/liên kết làm sau"],
                            ],
                        }
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u14-p5",
                    "title": "ETS 2020 Test 2 — Part 5 (Q101–130)",
                    "subtitle": f"{len(u14_p5)} câu ngữ pháp & từ vựng",
                    "kind": "part5",
                    "questions": u14_p5,
                },
                u14_p6,
                u14_p7,
            ],
        }
    )

    # =========================================================================
    # UNIT 15: PART 3 – GIỚI THIỆU VÀ HƯỚNG DẪN CÁCH LÀM BÀI (p191-200, Tracks 51-74)
    # =========================================================================
    # Parse BUỔI 15 key docx (note: docx tracks 48..71 correspond to book tracks 51..74 -> +3 shift!)
    u15_key_txt = RAWKEYS.get(r"BUỔI 15\ĐÁP ÁN BUỔI SỐ 15.docx", "")
    u15_track_keys: Dict[int, List[str]] = {}
    for m in re.finditer(r"TRACK\s*(\d+)\s*:\s*([A-D](?:\s*[-–]\s*[A-D])*)", u15_key_txt, re.I):
        doc_t = int(m.group(1))
        letters = re.findall(r"[A-D]", m.group(2))
        u15_track_keys[doc_t + 3] = letters

    # Parse Power Listening Tracks 65..74 on pages 196-197
    u15_pl_text = join_pages(196, 197)
    u15_pl_qs = []
    track_splits = list(re.finditer(r"Track\s*(\d+)", u15_pl_text, re.I))
    for ti, m in enumerate(track_splits):
        tnum = int(m.group(1))
        if tnum == 672:  # typo in PDF for Track 72!
            tnum = 72
        seg_s = m.end()
        seg_e = track_splits[ti + 1].start() if ti + 1 < len(track_splits) else len(u15_pl_text)
        seg = u15_pl_text[seg_s:seg_e]
        t_qs = parse_questions_flexible(seg, f"u15-t{tnum}", min_q=1, max_q=40)
        keys_for_t = u15_track_keys.get(tnum, [])
        for qi, q in enumerate(t_qs):
            q["track"] = tnum
            q["groupLabel"] = f"Hội thoại — Track {tnum}"
            if qi < len(keys_for_t):
                q["correctAnswer"] = keys_for_t[qi]
        u15_pl_qs.extend(t_qs)

    # Parse Method Practice (Tracks 51-64 on pages 193-195)
    u15_m_text = join_pages(193, 195)
    u15_m_qs = []
    m_splits = list(re.finditer(r"Track\s*(\d+)", u15_m_text, re.I))
    for ti, m in enumerate(m_splits):
        tnum = int(m.group(1))
        seg_s = m.end()
        seg_e = m_splits[ti + 1].start() if ti + 1 < len(m_splits) else len(u15_m_text)
        seg = u15_m_text[seg_s:seg_e]
        t_qs = parse_questions_flexible(seg, f"u15-m-t{tnum}", min_q=1, max_q=40)
        keys_for_t = u15_track_keys.get(tnum, [])
        for qi, q in enumerate(t_qs):
            q["track"] = tnum
            q["groupLabel"] = f"Luyện dạng Part 3 — Track {tnum}"
            if qi < len(keys_for_t):
                q["correctAnswer"] = keys_for_t[qi]
        u15_m_qs.extend(t_qs)

    units.append(
        {
            "id": "unit-15",
            "lessonNumber": 15,
            "title": "LESSON 15 – PART 3: GIỚI THIỆU VÀ HƯỚNG DẪN CÁCH LÀM BÀI",
            "shortTitle": "Part 3: 4 Phương pháp làm bài & Power Listening",
            "skill": "listening",
            "part": "Part 3",
            "pageRange": "191–200",
            "description": "Cấu trúc TOEIC Listening Part 3 (39 câu / 13 hội thoại), 4 cấp độ paraphrasing và luyện tập Track 51–74 có đáp án chuẩn.",
            "tracks": list(range(51, 75)),
            "theory": [
                {
                    "id": "u15-th-1",
                    "title": "I. Cấu trúc Part 3 & 4 Cấp độ chọn đáp án đúng",
                    "badge": "Chiến thuật",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "text": "TOEIC Listening Part 3 gồm 39 câu hỏi (Q32–70) tương ứng 13 đoạn hội thoại giữa 2 hoặc 3 người (3 câu/đoạn). Nội dung hội thoại không in trên đề và chỉ nghe 1 lần duy nhất.",
                        },
                        {
                            "type": "list",
                            "heading": "4 trường hợp đáp án trong Part 3",
                            "items": [
                                "a. Trường hợp đơn giản: Đáp án đúng chứa từ khóa (keywords) giống hệt từ xuất hiện trong audio.",
                                "b. Trường hợp đồng nghĩa (Phổ biến nhất): Đáp án đúng paraphrase từ trong audio (VD: repair -> fix, purchase -> buy, schedule -> arrange).",
                                "c. Trường hợp tổng hợp chủ đề: Suy luận địa điểm/nghề nghiệp từ nhóm từ khóa (VD: menu, waiter, table -> restaurant).",
                                "d. Trường hợp hiểu ý cả câu/đoạn (Khó nhất): Cần nắm ý định/hàm ý của người nói thay vì bắt từng từ đơn lẻ.",
                            ],
                        },
                        {
                            "type": "example",
                            "heading": "Ví dụ mẫu (Trang 191)",
                            "text": "W: Did you hear that Joe Cooper is going to be interviewed for the evening news?\nM: Yes. It's so exciting to have an engineer from our company on TV! Do you know when it is?\nW: I heard they're interviewing him on Tuesday, but it won't be broadcast until Thursday.\nM: Thanks. I'll have to remember to watch it when I get home that night.\n→ 1. Discussing: (C) An interview | 2. Broadcast: (B) On Thursday | 3. Man plans to do: (D) Watch a program.",
                        },
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u15-methods",
                    "title": "II. Luyện tập 4 dạng câu hỏi Part 3 (Track 51–64)",
                    "subtitle": f"{len(u15_m_qs)} câu · Mỗi hội thoại có nút phát Track riêng & đáp án chuẩn",
                    "kind": "part3",
                    "tracks": list(range(51, 65)),
                    "instructions": "Bấm phát Track tương ứng ở từng nhóm câu hỏi, đọc trước câu hỏi và chọn A/B/C/D.",
                    "questions": u15_m_qs,
                },
                {
                    "id": "u15-power",
                    "title": "IV. Power Listening Part 3 (Track 65–74)",
                    "subtitle": f"{len(u15_pl_qs)} câu (10 hội thoại) · Đáp án chuẩn tự động chấm",
                    "kind": "part3",
                    "tracks": list(range(65, 75)),
                    "instructions": "Đọc trước 3 câu hỏi của mỗi hội thoại rồi bấm phát Track để làm bài.",
                    "questions": u15_pl_qs,
                },
            ],
        }
    )

    # =========================================================================
    # UNIT 16: KIỂM TRA GIỮA KHÓA (p201 — Synthesized Interactive Midterm Test)
    # =========================================================================
    # Pull curated verified questions from Units 1-15 for a genuine graded Midterm Review!
    midterm_listening = []
    # 3 Part 1 from Unit 3 Test 1 + 6 Part 2 from Unit 9 ETS Test 3 + 6 Part 3 from Unit 15 Power Listening
    for q in u3_exercises[0]["questions"][:3]:
        qc = dict(q)
        qc["id"] = f"u16-mid-p1-{q['number']}"
        qc["track"] = 8
        qc["groupLabel"] = "Phần 1: Listening Part 1 (Track 8)"
        midterm_listening.append(qc)
    for idx, q in enumerate(u9_t[6][:6]):
        opts = [{"label": o["label"], "text": clean_text(o["text"])} for o in q["options"][:3]]
        midterm_listening.append(
            {
                "id": f"u16-mid-p2-{idx+1}",
                "number": 4 + idx,
                "prompt": clean_text(q["q"]),
                "groupLabel": "Phần 2: Listening Part 2 (Track 38 — Câu 1–6)",
                "track": 38,
                "options": opts,
                "correctAnswer": q.get("ans") or "",
                "hideOptionsDuringTest": True,
                "transcript": f"Q: {clean_text(q['q'])}\n" + "\n".join(f"({o['label']}) {o['text']}" for o in opts),
            }
        )
    for idx, q in enumerate(u15_pl_qs[:6]):
        qc = dict(q)
        qc["id"] = f"u16-mid-p3-{idx+1}"
        qc["number"] = 10 + idx
        qc["groupLabel"] = f"Phần 3: Listening Part 3 (Track {q.get('track', 65)})"
        midterm_listening.append(qc)

    midterm_reading = []
    # 5 Từ loại (U2) + 5 Động từ/Đại từ (U6) + 5 Liên từ (U8) + 5 Part 5 ETS (U14)
    r_pool = (
        [(q, "Từ loại (Unit 2)") for q in u2_ex4["questions"][:5]]
        + [(q, "Động từ & Đại từ (Unit 6)") for q in (u6_verbs_ex["questions"][:3] + u6_pronouns_ex["questions"][:2])]
        + [(q, "Liên từ (Unit 8)") for q in u8_conj_qs[:5]]
        + [(q, "Part 5 tổng hợp (Unit 14)") for q in u14_p5[:5]]
    )
    for idx, (q, grp) in enumerate(r_pool):
        qc = dict(q)
        qc["id"] = f"u16-mid-r-{idx+1}"
        qc["number"] = idx + 1
        qc["groupLabel"] = grp
        midterm_reading.append(qc)

    units.append(
        {
            "id": "unit-16",
            "lessonNumber": 16,
            "title": "LESSON 16 – KIỂM TRA GIỮA KHÓA (MIDTERM TEST)",
            "shortTitle": "Kiểm tra giữa khóa (Tổng hợp Unit 1–15)",
            "skill": "review",
            "part": "Midterm",
            "pageRange": "201",
            "description": "Bài kiểm tra giữa khóa tổng hợp trọng tâm Listening (Part 1–2–3) và Reading (Từ loại, Động từ, Đại từ, Liên từ, Part 5) tự động chấm điểm.",
            "tracks": [8, 38, 65, 66],
            "theory": [
                {
                    "id": "u16-th-1",
                    "title": "Hướng dẫn làm bài Kiểm tra Giữa khóa",
                    "badge": "Đánh giá năng lực",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "text": "Trong sách gốc, trang 201 là mốc Kiểm tra Giữa khóa sau khi hoàn thành nửa chặng đường (Lesson 1–15). Ứng dụng đã tổng hợp sẵn 2 đề kiểm tra tiêu chuẩn (Listening 15 câu + Reading 20 câu) giúp bạn tự đánh giá mức độ nắm vững kiến thức trước khi bước vào giai đoạn luyện đề chuyên sâu (Unit 17–24).",
                        },
                        {
                            "type": "list",
                            "heading": "Thang đánh giá gợi ý",
                            "items": [
                                "≥ 80%: Rất vững nền tảng — sẵn sàng tăng tốc mục tiêu 550–650+.",
                                "60% – 79%: Đạt mục tiêu TOEIC 450 — ôn lại các câu sai ở phần ngữ pháp/Part 2.",
                                "< 60%: Nên xem lại phần Lý thuyết ở Unit 2, Unit 6, Unit 8 và luyện lại Audio Part 2.",
                            ],
                        },
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u16-mid-listening",
                    "title": "Đề Giữa khóa — Phần 1: Listening (Part 1, 2, 3)",
                    "subtitle": f"{len(midterm_listening)} câu tổng hợp có đáp án chuẩn",
                    "kind": "part3",
                    "tracks": [8, 38, 65, 66],
                    "instructions": "Mở Track tương ứng với từng phần và hoàn thành 15 câu nghe tổng hợp.",
                    "questions": midterm_listening,
                },
                {
                    "id": "u16-mid-reading",
                    "title": "Đề Giữa khóa — Phần 2: Reading (Ngữ pháp & Part 5)",
                    "subtitle": f"{len(midterm_reading)} câu tổng hợp có đáp án & giải thích",
                    "kind": "part5",
                    "instructions": "Hoàn thành 20 câu ngữ pháp tổng hợp trong vòng 10 phút rồi bấm Nộp bài.",
                    "questions": midterm_reading,
                },
            ],
        }
    )

    # =========================================================================
    # UNIT 17: LUYỆN TẬP GIẢI ĐỀ PART 5 & 6 (1) — ETS TEST 3 & 4 (p202-217)
    # =========================================================================
    u17_t3_p5 = parse_questions_flexible(join_pages(202, 205), "u17-t3-p5", min_q=101, max_q=130, key_map=ETSKEYS["u17_test3"])
    u17_t3_p6 = parse_part6_set(206, 209, "u17-t3-p6", "ETS 2020 Test 3 — Part 6 (Q131–146)", ETSKEYS["u17_test3"])
    u17_t4_p5 = parse_questions_flexible(join_pages(210, 213), "u17-t4-p5", min_q=101, max_q=130, key_map=ETSKEYS["u17_test4"])
    u17_t4_p6 = parse_part6_set(214, 217, "u17-t4-p6", "ETS 2020 Test 4 — Part 6 (Q131–146)", ETSKEYS["u17_test4"])

    units.append(
        {
            "id": "unit-17",
            "lessonNumber": 17,
            "title": "LESSON 17 – LUYỆN TẬP GIẢI ĐỀ PART 5 & 6 (BỘ 1)",
            "shortTitle": "Part 5 & 6: Giải đề ETS 2020 Test 3 & Test 4",
            "skill": "reading",
            "part": "Part 5 & 6",
            "pageRange": "202–217",
            "description": "Thực hành giải trọn bộ 92 câu Part 5 & Part 6 của ETS 2020 Test 3 và Test 4 với đáp án chuẩn tự động chấm.",
            "tracks": [],
            "theory": [
                {
                    "id": "u17-th-1",
                    "title": "Checklist rà soát nhanh khi luyện đề Part 5 & 6",
                    "badge": "Mẹo giải đề",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "5 bước phân loại câu hỏi trong 3 giây",
                            "items": [
                                "Nhìn 4 đáp án trước khi đọc câu hỏi: Nếu cùng gốc từ -> câu Từ loại (làm trong 10 giây, chỉ cần nhìn trước & sau chỗ trống).",
                                "Nếu 4 đáp án là dạng chia của cùng 1 động từ -> áp dụng 3 bước Động từ (Unit 6).",
                                "Nếu 4 đáp án là đại từ -> kiểm tra danh từ phía sau & động từ (Unit 6).",
                                "Nếu 4 đáp án là liên từ/giới từ -> kiểm tra sau chỗ trống là Mệnh đề (S+V) hay Cụm danh từ (Unit 8).",
                                "Nếu 4 đáp án là 4 từ vựng khác hẳn nghĩa -> dịch nghĩa câu + chú ý cụm từ cố định (collocations).",
                            ],
                        }
                    ],
                }
            ],
            "exercises": [
                {"id": "u17-t3-p5", "title": "ETS 2020 Test 3 — Part 5 (Q101–130)", "subtitle": f"{len(u17_t3_p5)} câu", "kind": "part5", "questions": u17_t3_p5},
                u17_t3_p6,
                {"id": "u17-t4-p5", "title": "ETS 2020 Test 4 — Part 5 (Q101–130)", "subtitle": f"{len(u17_t4_p5)} câu", "kind": "part5", "questions": u17_t4_p5},
                u17_t4_p6,
            ],
        }
    )

    # =========================================================================
    # UNIT 18: LUYỆN TẬP PART 3 (p218-228, Tracks 75 & 76 — 60 Qs, 60/60 keys!)
    # =========================================================================
    u18_key_txt = RAWKEYS.get(r"BUỔI 18\ĐÁP ÁN BUỔI 18.docx", "")
    u18_parts = re.split(r"TRACK\s*76", u18_key_txt, flags=re.I)
    u18_k75: Dict[str, str] = {}
    u18_k76: Dict[str, str] = {}
    for target_dict, seg in [(u18_k75, u18_parts[0]), (u18_k76, u18_parts[1] if len(u18_parts) > 1 else "")]:
        for m in re.finditer(r"(\d+)\s*[-–]\s*(\d+)\s*:\s*([A-D])\s*[-–]\s*([A-D])\s*[-–]\s*([A-D])", seg):
            q1 = int(m.group(1))
            target_dict[str(q1)] = m.group(3)
            target_dict[str(q1 + 1)] = m.group(4)
            target_dict[str(q1 + 2)] = m.group(5)

    u18_t75_qs = parse_questions_flexible(join_pages(218, 222), "u18-t75", min_q=1, max_q=30, key_map=u18_k75)
    u18_t76_qs = parse_questions_flexible(join_pages(223, 228), "u18-t76", min_q=1, max_q=30, key_map=u18_k76)
    for lst in (u18_t75_qs, u18_t76_qs):
        for idx, q in enumerate(lst):
            if idx % 3 == 0:
                q["groupLabel"] = f"Hội thoại {idx // 3 + 1} (Câu {q['number']}–{q['number'] + 2})"

    units.append(
        {
            "id": "unit-18",
            "lessonNumber": 18,
            "title": "LESSON 18 – LUYỆN TẬP PART 3",
            "shortTitle": "Part 3: Power Listening (Track 75–76 · 60 câu)",
            "skill": "listening",
            "part": "Part 3",
            "pageRange": "218–228",
            "description": "Thực hành 20 đoạn hội thoại Part 3 (60 câu hỏi, Track 75 & Track 76) với đáp án chuẩn 60/60 tự động chấm điểm.",
            "tracks": [75, 76],
            "theory": [
                {
                    "id": "u18-th-1",
                    "title": "Kỹ thuật đọc trước câu hỏi (Previewing) trong 8 giây nghỉ",
                    "badge": "Chiến thuật",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Quy tắc giữ nhịp khi nghe liên tục 10 hội thoại",
                            "items": [
                                "Luôn đọc trước 3 câu hỏi (xác định ai hỏi/người nam hay người nữ — 'the man' vs 'the woman') trước khi đoạn hội thoại bắt đầu.",
                                "Thứ tự trả lời trong audio thường đi lần lượt từ câu 1 -> câu 2 -> câu 3.",
                                "Nếu lỡ mất 1 câu, hãy bỏ qua ngay để tập trung đọc 3 câu của hội thoại tiếp theo — tránh hiệu ứng domino mất cả bài.",
                            ],
                        }
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u18-t75",
                    "title": "Power Listening 1 — Track 75 (30 câu)",
                    "subtitle": "10 hội thoại · Đáp án chuẩn 30/30",
                    "kind": "part3",
                    "track": 75,
                    "instructions": "Mở Track 75 và trả lời liên tục 30 câu hỏi của 10 đoạn hội thoại.",
                    "questions": u18_t75_qs,
                },
                {
                    "id": "u18-t76",
                    "title": "Power Listening 2 — Track 76 (30 câu)",
                    "subtitle": "10 hội thoại · Đáp án chuẩn 30/30",
                    "kind": "part3",
                    "track": 76,
                    "instructions": "Mở Track 76 và trả lời liên tục 30 câu hỏi của 10 đoạn hội thoại.",
                    "questions": u18_t76_qs,
                },
            ],
        }
    )

    # =========================================================================
    # UNIT 19: LUYỆN TẬP GIẢI ĐỀ PART 7 (1) — ETS TEST 3 & 4 (p229-268)
    # =========================================================================
    u19_t3 = parse_part7_set(229, 248, "u19-t3-p7", "ETS 2020 Test 3 — Part 7 (Q147–200)", ETSKEYS["u19_test3"])
    u19_t4 = parse_part7_set(249, 268, "u19-t4-p7", "ETS 2020 Test 4 — Part 7 (Q147–200)", ETSKEYS["u19_test4"])

    units.append(
        {
            "id": "unit-19",
            "lessonNumber": 19,
            "title": "LESSON 19 – LUYỆN TẬP GIẢI ĐỀ PART 7 (BỘ 1)",
            "shortTitle": "Part 7: Giải đề ETS 2020 Test 3 & Test 4",
            "skill": "reading",
            "part": "Part 7",
            "pageRange": "229–268",
            "description": "Luyện 2 bộ đề Part 7 đầy đủ (ETS Test 3 & Test 4 — 108 câu) kèm hình ảnh vé/bảng biểu và giao diện chia 2 cột trực quan.",
            "tracks": [],
            "theory": [
                {
                    "id": "u19-th-1",
                    "title": "Chiến thuật xử lý Đoạn đôi & Đoạn ba (Multi-passages)",
                    "badge": "Kỹ năng nâng cao",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Cách liên kết thông tin chéo không bị rối",
                            "items": [
                                "Trong bài đọc đôi/ba (Q176–200), luôn có 1–2 câu yêu cầu đối chiếu tên người, mã đơn hàng, ngày tháng hoặc giá tiền giữa Văn bản 1 và Văn bản 2/3.",
                                "Đọc lần lượt từng văn bản và trả lời ngay các câu hỏi thuộc văn bản đó trước khi sang văn bản tiếp theo.",
                                "Với bảng biểu, hóa đơn, vé xe/phà: chú ý dòng ghi chú nhỏ có dấu sao (*) ở cuối — đó thường là nơi chứa đáp án câu bẫy.",
                            ],
                        }
                    ],
                }
            ],
            "exercises": [u19_t3, u19_t4],
        }
    )

    # =========================================================================
    # UNIT 20: PART 3 – CÂU HỎI BẢNG BIỂU, MAP & ÔN TẬP (p269-280, Tracks 77-81)
    # =========================================================================
    # Parse BUỔI 20 key docx
    u20_paras = DKEYS["u20"]["paras"]
    u20_tables = DKEYS["u20"]["tables"]
    # Extract Power Listening (1-12) from Table 0-1 and Actual Test (1-39) from Table 2 of BUỔI 20
    u20_pl_keys: Dict[str, str] = {}
    for tbl in u20_tables[:2]:
        for row in tbl:
            for cell in row:
                for m in re.finditer(r"(\d+)\s*[-–]\s*(\d+)\s*:?\s*([A-D])\s*[-–\s]+([A-D])\s*[-–\s]+([A-D])", cell):
                    q1 = int(m.group(1))
                    u20_pl_keys[str(q1)] = m.group(3)
                    u20_pl_keys[str(q1 + 1)] = m.group(4)
                    u20_pl_keys[str(q1 + 2)] = m.group(5)

    u20_act_keys: Dict[str, str] = {}
    if len(u20_tables) >= 3:
        for row in u20_tables[2]:
            for cell in row:
                for m in re.finditer(r"\b(\d{1,2})\s*([A-D])\b", cell):
                    u20_act_keys[str(int(m.group(1)))] = m.group(2)

    u20_exam_qs = parse_questions_flexible(join_pages(269, 270), "u20-exam", min_q=41, max_q=50, key_map={"41": "A", "42": "B", "43": "C"})
    u20_pl_qs = parse_questions_flexible(join_pages(271, 273), "u20-pl", min_q=1, max_q=70, key_map=u20_pl_keys)
    for idx, q in enumerate(u20_pl_qs):
        if not q["correctAnswer"] and str(idx + 1) in u20_pl_keys:
            q["correctAnswer"] = u20_pl_keys[str(idx + 1)]
    u20_act_qs = parse_questions_flexible(join_pages(274, 280), "u20-act", min_q=1, max_q=70, key_map=u20_act_keys)
    for idx, q in enumerate(u20_act_qs):
        if not q["correctAnswer"] and str(idx + 1) in u20_act_keys:
            q["correctAnswer"] = u20_act_keys[str(idx + 1)]
        if idx % 3 == 0:
            q["groupLabel"] = f"Hội thoại {idx // 3 + 1}"

    units.append(
        {
            "id": "unit-20",
            "lessonNumber": 20,
            "title": "LESSON 20 – PART 3: CÂU HỎI BẢNG BIỂU, MAP & ÔN TẬP",
            "shortTitle": "Part 3: Dạng Bảng biểu/Map & ETS Actual Test",
            "skill": "listening",
            "part": "Part 3",
            "pageRange": "269–280",
            "description": "Phân tích câu hỏi ý định người nói (Intention) và câu hỏi kết hợp Bảng biểu/Bản đồ (Graphic), luyện Track 77–81.",
            "tracks": [77, 78, 79, 80, 81],
            "theory": [
                {
                    "id": "u20-th-1",
                    "title": "2 Dạng câu hỏi mới trọng tâm của Part 3",
                    "badge": "Chiến thuật",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "1. Câu hỏi hàm ý (What does the speaker mean when she/he says '...')",
                            "items": [
                                "Không dịch nghĩa đen câu trong ngoặc kép — hãy lắng nghe câu NGAY TRƯỚC và NGAY SAU câu trích dẫn để hiểu ngữ cảnh.",
                                "VD: 'I really can't say. I have a meeting with my manager tomorrow morning' -> hàm ý 'She cannot make a commitment yet'.",
                            ],
                        },
                        {
                            "type": "list",
                            "heading": "2. Câu hỏi kết hợp Bảng biểu / Sơ đồ (Look at the graphic...)",
                            "items": [
                                "Trong audio người nói KHÔNG đọc trực tiếp đáp án (cột A), mà đọc thông tin ở cột B (giá tiền, ngày giờ, tên phòng) để bạn tự dóng sang cột A.",
                                "Trước khi nghe, hãy nhìn lướt các tiêu đề cột và điểm khác biệt giữa 4 lựa chọn A/B/C/D.",
                            ],
                        },
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u20-exam",
                    "title": "I. Examination — Phân tích câu hỏi Hàm ý & Bảng biểu",
                    "subtitle": f"{len(u20_exam_qs)} câu mẫu",
                    "kind": "part3",
                    "questions": u20_exam_qs,
                },
                {
                    "id": "u20-pl",
                    "title": "II. Power Listening (Track 77–80)",
                    "subtitle": f"{len(u20_pl_qs)} câu thực hành",
                    "kind": "part3",
                    "tracks": [77, 78, 79, 80],
                    "questions": u20_pl_qs,
                },
                {
                    "id": "u20-act",
                    "title": "III. ETS Actual Test Part 3 (Track 81)",
                    "subtitle": f"{len(u20_act_qs)} câu · Có đáp án chuẩn từ BUỔI 20",
                    "kind": "part3",
                    "track": 81,
                    "questions": u20_act_qs,
                },
            ],
        }
    )

    # =========================================================================
    # UNIT 21: LUYỆN TẬP GIẢI ĐỀ PART 5 & 6 (2) — ETS TEST 5 & 6 (p281-296)
    # =========================================================================
    u21_t5_p5 = parse_questions_flexible(join_pages(281, 284), "u21-t5-p5", min_q=101, max_q=130, key_map=ETSKEYS["u21_test5"])
    u21_t5_p6 = parse_part6_set(285, 288, "u21-t5-p6", "ETS 2020 Test 5 — Part 6 (Q131–146)", ETSKEYS["u21_test5"])
    u21_t6_p5 = parse_questions_flexible(join_pages(289, 292), "u21-t6-p5", min_q=101, max_q=130, key_map=ETSKEYS["u21_test6"])
    u21_t6_p6 = parse_part6_set(293, 296, "u21-t6-p6", "ETS 2020 Test 6 — Part 6 (Q131–146)", ETSKEYS["u21_test6"])

    units.append(
        {
            "id": "unit-21",
            "lessonNumber": 21,
            "title": "LESSON 21 – LUYỆN TẬP GIẢI ĐỀ PART 5 & 6 (BỘ 2)",
            "shortTitle": "Part 5 & 6: Giải đề ETS 2020 Test 5 & Test 6",
            "skill": "reading",
            "part": "Part 5 & 6",
            "pageRange": "281–296",
            "description": "Luyện đề Part 5 & Part 6 bộ ETS 2020 Test 5 và Test 6 (92 câu) cùng tổng hợp các cấu trúc giả định & collocations hay gặp.",
            "tracks": [],
            "theory": [
                {
                    "id": "u21-th-1",
                    "title": "Cấu trúc giả định & Collocations tần suất cao trong ETS Test 5–6",
                    "badge": "Từ vựng & Ngữ pháp",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Điểm ngữ pháp đắt giá",
                            "items": [
                                "Thức giả định: S1 + request / recommend / suggest / ask / insist + that + S2 + (should) + Vo.",
                                "Cụm danh từ ghép hay thi: warranty certificate (giấy bảo hành), sales associate (nhân viên bán hàng), customer satisfaction (sự hài lòng của khách hàng).",
                                "Cấu trúc so as (not) to + Vo = in order (not) to + Vo (để / để không làm gì).",
                                "Eligible to + Vo / Eligible for + N (đủ điều kiện).",
                            ],
                        }
                    ],
                }
            ],
            "exercises": [
                {"id": "u21-t5-p5", "title": "ETS 2020 Test 5 — Part 5 (Q101–130)", "subtitle": f"{len(u21_t5_p5)} câu", "kind": "part5", "questions": u21_t5_p5},
                u21_t5_p6,
                {"id": "u21-t6-p5", "title": "ETS 2020 Test 6 — Part 5 (Q101–130)", "subtitle": f"{len(u21_t6_p5)} câu", "kind": "part5", "questions": u21_t6_p5},
                u21_t6_p6,
            ],
        }
    )

    # =========================================================================
    # UNIT 22: GIỚI THIỆU PART 4 VÀ LUYỆN TẬP (p297-308, Tracks 82-83)
    # =========================================================================
    u22_exam_qs = parse_questions_flexible(clean_page(297), "u22-exam", min_q=71, max_q=73, key_map={"71": "B", "72": "D", "73": "A"})
    for q in u22_exam_qs:
        q["transcript"] = (
            "Hi, Robin, it's John. I'm calling to let you know that I'll be a little late getting to the office today. "
            "My water heater suddenly stopped working, so I called a repairperson to come and fix it. I'm waiting for him to get here. "
            "Unfortunately this means I'll miss the 9:30 meeting... Could you distribute the documents?"
        )
    u22_t1_qs = parse_questions_flexible(join_pages(299, 303), "u22-t1", min_q=71, max_q=100)
    u22_t2_qs = parse_questions_flexible(join_pages(304, 308), "u22-t2", min_q=71, max_q=100)
    # Attach graphic images from p299-308 to the last 3-question groups (usually Q92-100)
    u22_t1_imgs = page_imgs(299, 303)
    u22_t2_imgs = page_imgs(304, 308)
    for lst, imgs in [(u22_t1_qs, u22_t1_imgs), (u22_t2_qs, u22_t2_imgs)]:
        for idx, q in enumerate(lst):
            if idx % 3 == 0:
                q["groupLabel"] = f"Bài nói {idx // 3 + 1} (Q{q['number']}–{q['number'] + 2})"
        if imgs and len(lst) >= 3:
            for ii, im in enumerate(imgs):
                target_idx = max(0, len(lst) - 3 * (len(imgs) - ii))
                if target_idx < len(lst):
                    lst[target_idx]["image"] = im

    units.append(
        {
            "id": "unit-22",
            "lessonNumber": 22,
            "title": "LESSON 22 – GIỚI THIỆU PART 4 VÀ LUYỆN TẬP",
            "shortTitle": "Part 4: Bài nói ngắn (Track 82–83 · 60 câu)",
            "skill": "listening",
            "part": "Part 4",
            "pageRange": "297–308",
            "description": "Cấu trúc TOEIC Listening Part 4 (30 câu / 10 bài nói ngắn Q71–100), phân tích ví dụ mẫu và luyện 2 đề ETS Actual Test (Track 82–83).",
            "tracks": [82, 83],
            "theory": [
                {
                    "id": "u22-th-1",
                    "title": "I. Cấu trúc & Các chủ đề quen thuộc của Part 4",
                    "badge": "Lý thuyết",
                    "blocks": [
                        {
                            "type": "paragraph",
                            "text": "Part 4 chiếm 30/100 câu phần Listening (Q71–100), gồm 10 bài nói ngắn do 1 người độc thoại (3 câu hỏi/bài). Đây là phần cuối cùng của bài thi Nghe, đòi hỏi tập trung cao độ.",
                        },
                        {
                            "type": "list",
                            "heading": "Các dạng bài nói xuất hiện thường xuyên",
                            "items": [
                                "Recorded / Telephone messages (Tin nhắn thoại để lại cho đồng nghiệp/khách hàng).",
                                "Public announcements (Thông báo tại sân bay, siêu thị, công ty, sự kiện).",
                                "Advertisements / Radio broadcasts (Quảng cáo, bản tin giao thông/thời tiết).",
                                "Tour guides / Excerpts from meetings / Talks (Hướng dẫn tham quan, phát biểu hội nghị).",
                            ],
                        },
                        {
                            "type": "tip",
                            "heading": "Quy luật vị trí thông tin trong Part 4",
                            "items": [
                                "Câu 1 (Ai nói / Chủ đề / Địa điểm) -> nằm ngay 1–2 câu mở đầu bài nói.",
                                "Câu 2 (Chi tiết / Lý do / Bảng biểu) -> nằm ở thân bài.",
                                "Câu 3 (Yêu cầu người nghe làm gì tiếp theo) -> nằm ở 1–2 câu kết bài ('Please...', 'Be sure to...', 'Visit our Web site...').",
                            ],
                        },
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u22-exam",
                    "title": "I. Examination — Phân tích bài mẫu Part 4 (Q71–73)",
                    "subtitle": "3 câu mẫu có đáp án & transcript đầy đủ",
                    "kind": "part4",
                    "questions": u22_exam_qs,
                },
                {
                    "id": "u22-t1",
                    "title": "ETS Actual Test 1 — Part 4 (Track 82 · Q71–100)",
                    "subtitle": f"{len(u22_t1_qs)} câu (10 bài nói ngắn)",
                    "kind": "part4",
                    "track": 82,
                    "questions": u22_t1_qs,
                },
                {
                    "id": "u22-t2",
                    "title": "ETS Actual Test 2 — Part 4 (Track 83 · Q71–100)",
                    "subtitle": f"{len(u22_t2_qs)} câu (10 bài nói ngắn)",
                    "kind": "part4",
                    "track": 83,
                    "questions": u22_t2_qs,
                },
            ],
        }
    )

    # =========================================================================
    # UNIT 23: LUYỆN TẬP GIẢI ĐỀ PART 7 (2) — ETS TEST 5 & 6 (p309-350)
    # =========================================================================
    u23_t5 = parse_part7_set(309, 329, "u23-t5-p7", "ETS 2020 Test 5 — Part 7 (Q147–200)", ETSKEYS["u23_test5"])
    u23_t6 = parse_part7_set(330, 350, "u23-t6-p7", "ETS 2020 Test 6 — Part 7 (Q147–200)", ETSKEYS["u23_test6"])

    units.append(
        {
            "id": "unit-23",
            "lessonNumber": 23,
            "title": "LESSON 23 – LUYỆN TẬP GIẢI ĐỀ PART 7 (BỘ 2)",
            "shortTitle": "Part 7: Giải đề ETS 2020 Test 5 & Test 6",
            "skill": "reading",
            "part": "Part 7",
            "pageRange": "309–350",
            "description": "Luyện tập giai đoạn nước rút 2 bộ đề Part 7 hoàn chỉnh (ETS Test 5 & Test 6 — 108 câu) kèm đầy đủ ảnh bảng biểu & đáp án chuẩn.",
            "tracks": [],
            "theory": [
                {
                    "id": "u23-th-1",
                    "title": "Mẹo tối ưu điểm số Part 7 giai đoạn nước rút",
                    "badge": "Nước rút",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Tránh 3 lỗi mất điểm oan trong Part 7",
                            "items": [
                                "Bẫy suy diễn quá mức: Chỉ chọn đáp án có bằng chứng trực tiếp hoặc paraphrase sát nghĩa trong bài, không tự suy đoán theo kiến thức ngoài.",
                                "Bẫy chi tiết ngược trong câu NOT: Đọc thật kỹ từ 'NOT' in hoa trong đề bài.",
                                "Không bỏ trống bất kỳ câu nào ở 2 phút cuối: Luôn kiểm tra lại toàn bộ phiếu trả lời trước khi nộp bài.",
                            ],
                        }
                    ],
                }
            ],
            "exercises": [u23_t5, u23_t6],
        }
    )

    # =========================================================================
    # UNIT 24: PART 4 – TỔNG ÔN TẬP (p351-360, Tracks 84-85)
    # =========================================================================
    u24_t1_qs = parse_questions_flexible(join_pages(351, 355), "u24-t1", min_q=71, max_q=100)
    u24_t2_qs = parse_questions_flexible(join_pages(356, 360), "u24-t2", min_q=71, max_q=100)
    u24_t1_imgs = page_imgs(351, 355)
    u24_t2_imgs = page_imgs(356, 360)
    for lst, imgs in [(u24_t1_qs, u24_t1_imgs), (u24_t2_qs, u24_t2_imgs)]:
        for idx, q in enumerate(lst):
            if idx % 3 == 0:
                q["groupLabel"] = f"Bài nói {idx // 3 + 1} (Q{q['number']}–{q['number'] + 2})"
        if imgs and len(lst) >= 3:
            for ii, im in enumerate(imgs):
                target_idx = max(0, len(lst) - 3 * (len(imgs) - ii))
                if target_idx < len(lst):
                    lst[target_idx]["image"] = im

    units.append(
        {
            "id": "unit-24",
            "lessonNumber": 24,
            "title": "LESSON 24 – PART 4: TỔNG ÔN TẬP",
            "shortTitle": "Part 4: Tổng ôn tập cuối khóa (Track 84–85)",
            "skill": "listening",
            "part": "Part 4",
            "pageRange": "351–360",
            "description": "Tổng ôn tập cuối khóa Listening Part 4 với 2 đề thực chiến (Track 84 & Track 85 — 60 câu) kèm hình ảnh bảng biểu và chiến thuật thi IIG.",
            "tracks": [84, 85],
            "theory": [
                {
                    "id": "u24-th-1",
                    "title": "Tổng kết khóa học TOEIC 450+ & Chuẩn bị thi thật tại IIG",
                    "badge": "Tổng kết khóa",
                    "blocks": [
                        {
                            "type": "list",
                            "heading": "Lời khuyên trước ngày thi chính thức",
                            "items": [
                                "Nghe lại các Track hay sai ở tốc độ 1.0x và 1.15x để tăng phản xạ bắt từ khóa.",
                                "Ôn tập toàn bộ các câu sai bằng nút 'Làm lại câu sai' ở từng Unit trong ứng dụng.",
                                "Trong phòng thi: tuyệt đối không dừng lại nghĩ câu nghe đã trôi qua — tập trung 100% cho cụm 3 câu sắp phát.",
                            ],
                        }
                    ],
                }
            ],
            "exercises": [
                {
                    "id": "u24-t1",
                    "title": "Tổng ôn Part 4 — Đề 1 (Track 84 · Q71–100)",
                    "subtitle": f"{len(u24_t1_qs)} câu (10 bài nói ngắn)",
                    "kind": "part4",
                    "track": 84,
                    "questions": u24_t1_qs,
                },
                {
                    "id": "u24-t2",
                    "title": "Tổng ôn Part 4 — Đề 2 (Track 85 · Q71–100)",
                    "subtitle": f"{len(u24_t2_qs)} câu (10 bài nói ngắn)",
                    "kind": "part4",
                    "track": 85,
                    "questions": u24_t2_qs,
                },
            ],
        }
    )

    return units


def main():
    units = build_all_units()
    summaries = []
    total_q = 0
    total_graded = 0

    for u in units:
        u_q = sum(len(ex["questions"]) for ex in u["exercises"])
        u_g = sum(1 for ex in u["exercises"] for q in ex["questions"] if q.get("correctAnswer"))
        total_q += u_q
        total_graded += u_g

        u["theoryCount"] = len(u["theory"])
        u["exerciseSetCount"] = len(u["exercises"])
        u["totalQuestions"] = u_q

        out_path = os.path.join(UNITS_DIR, f"{u['id']}.json")
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(u, f, ensure_ascii=False, indent=2)

        summaries.append(
            {
                "id": u["id"],
                "lessonNumber": u["lessonNumber"],
                "title": u["title"],
                "shortTitle": u["shortTitle"],
                "skill": u["skill"],
                "part": u["part"],
                "pageRange": u["pageRange"],
                "description": u["description"],
                "tracks": u["tracks"],
                "theoryCount": u["theoryCount"],
                "exerciseSetCount": u["exerciseSetCount"],
                "totalQuestions": u["totalQuestions"],
            }
        )
        print(
            f"{u['id']}: theory={u['theoryCount']}, sets={u['exerciseSetCount']:2d}, "
            f"qs={u_q:3d}, auto_graded={u_g:3d} ({u['part']})"
        )

    # Write unitsIndex.ts
    idx_ts = (
        "import type { UnitData, UnitSummary } from '@/types/toeic'\n\n"
        f"export const unitsIndex: UnitSummary[] = {json.dumps(summaries, ensure_ascii=False, indent=2)}\n\n"
        "const unitLoaders = import.meta.glob<{ default: UnitData }>('./units/*.json')\n\n"
        "export async function loadUnitData(unitId: string): Promise<UnitData> {\n"
        "  const key = `./units/${unitId}.json`\n"
        "  const loader = unitLoaders[key]\n"
        "  if (!loader) {\n"
        "    throw new Error(`Unit not found: ${unitId}`)\n"
        "  }\n"
        "  const mod = await loader()\n"
        "  return mod.default\n"
        "}\n"
    )
    with open(os.path.join(OUT_ROOT, "unitsIndex.ts"), "w", encoding="utf-8") as f:
        f.write(idx_ts)

    print(f"\nTOTAL: 24 units, {total_q} questions, {total_graded} with pre-loaded auto-grading keys.")


if __name__ == "__main__":
    main()
