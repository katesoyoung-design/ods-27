#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ods-27-figma-export.py
피그마 공식 REST API로 화면(프레임)의 정확한 수치를 뽑아 JSON 파일과 PNG 캡처로 저장한다.
Figma MCP 없이도 AI가 정확한 치수·색상·글꼴·여백으로 코딩할 수 있게 하기 위한 작업용 도구다.
(운영 앱에 반영하지 않는다. 표준 라이브러리만 사용하므로 설치할 것이 없다.)

사용법 (Codespaces 터미널에서, 프로젝트 맨 위 폴더 기준)
  1) 페이지·프레임 목록 보기
     python3 tools/ods-27-figma-export.py --list "피그마 파일 링크"
  2) 한 페이지의 모든 화면 뽑기
     python3 tools/ods-27-figma-export.py --page "페이지 이름" "피그마 파일 링크"
  3) 특정 프레임만 뽑기 (Copy link to selection 링크, 여러 개 가능)
     python3 tools/ods-27-figma-export.py "프레임 링크1" "프레임 링크2"

  옵션
     --no-image   PNG 캡처를 받지 않음
     --scale 1    PNG 배율 (기본 2)
     --out 폴더   저장 위치 (기본 specs/figma)

토큰
  - 피그마 개인 접근 토큰(Personal access token)이 필요하다.
  - 환경변수 FIGMA_TOKEN이 없으면 실행할 때 화면에 보이지 않게 입력받는다.
  - 토큰은 어떤 파일에도 저장하지 않는다.
"""

import argparse
import getpass
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

API = "https://api.figma.com/v1"
CHUNK = 10          # 한 번에 요청할 프레임 수
PAUSE = 3           # 요청 사이 대기(초) - 사용량 제한 대비


# ---------------------------------------------------------------- 통신
def fetch_json(path, token):
    req = urllib.request.Request(API + path, headers={"X-Figma-Token": token})
    try:
        with urllib.request.urlopen(req, timeout=120) as res:
            return json.loads(res.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:300]
        if e.code == 429:
            wait = e.headers.get("Retry-After", "?")
            sys.exit("[중단] 피그마 사용량 제한(429)에 걸렸습니다. %s초 뒤에 다시 시도하세요.\n"
                     "좌석이 View/Collab이면 제한이 매우 낮습니다. 응답: %s" % (wait, body))
        if e.code in (401, 403):
            sys.exit("[중단] 권한 오류(%d). 토큰이 맞는지, 이 파일을 볼 권한이 있는지 확인하세요. 응답: %s" % (e.code, body))
        if e.code == 404:
            sys.exit("[중단] 파일이나 프레임을 찾을 수 없습니다(404). 링크를 확인하세요. 응답: %s" % body)
        sys.exit("[중단] 피그마 API 오류 %d: %s" % (e.code, body))
    except urllib.error.URLError as e:
        sys.exit("[중단] 피그마에 접속할 수 없습니다: %s" % e.reason)


def download(url, dest):
    with urllib.request.urlopen(url, timeout=120) as res, open(dest, "wb") as f:
        f.write(res.read())


# ---------------------------------------------------------------- 링크 해석
def parse_link(link):
    m = re.search(r"figma\.com/(?:design|file|proto|board)/([A-Za-z0-9]+)", link)
    if not m:
        sys.exit("[중단] 피그마 링크 형식이 아닙니다: %s" % link)
    key = m.group(1)
    q = urllib.parse.parse_qs(urllib.parse.urlparse(link).query)
    node = None
    if "node-id" in q:
        node = q["node-id"][0].replace("-", ":")
    return key, node


# ---------------------------------------------------------------- 값 변환
def r2(v):
    return None if v is None else round(float(v), 2)


def color_str(c, opacity=1.0):
    a = (c.get("a", 1.0)) * (opacity if opacity is not None else 1.0)
    r, g, b = [int(round(c.get(k, 0) * 255)) for k in ("r", "g", "b")]
    if a >= 0.999:
        return "#%02X%02X%02X" % (r, g, b)
    return "rgba(%d, %d, %d, %s)" % (r, g, b, round(a, 3))


def paints(lst):
    out = []
    for p in lst or []:
        if p.get("visible") is False:
            continue
        t = p.get("type")
        if t == "SOLID":
            out.append(color_str(p.get("color", {}), p.get("opacity", 1.0)))
        elif t and t.startswith("GRADIENT"):
            stops = ["%s %d%%" % (color_str(s["color"]), round(s["position"] * 100)) for s in p.get("gradientStops", [])]
            out.append("%s(%s)" % (t.lower(), ", ".join(stops)))
        elif t == "IMAGE":
            out.append("image")
    return out


def effects(lst):
    out = []
    for e in lst or []:
        if e.get("visible") is False:
            continue
        t = e.get("type")
        if t in ("DROP_SHADOW", "INNER_SHADOW"):
            o = e.get("offset", {})
            out.append({
                "type": t,
                "x": r2(o.get("x")), "y": r2(o.get("y")),
                "blur": r2(e.get("radius")), "spread": r2(e.get("spread", 0)),
                "color": color_str(e.get("color", {})),
            })
        else:
            out.append({"type": t, "radius": r2(e.get("radius"))})
    return out


def simplify(n, origin, style_names, comp_names, stats):
    if n.get("visible") is False:
        return None
    d = {"name": n.get("name"), "type": n.get("type"), "id": n.get("id")}

    bb = n.get("absoluteBoundingBox")
    if bb:
        d["box"] = {
            "x": r2(bb["x"] - origin[0]), "y": r2(bb["y"] - origin[1]),
            "w": r2(bb["width"]), "h": r2(bb["height"]),
        }

    if n.get("layoutMode") and n["layoutMode"] != "NONE":
        d["autoLayout"] = {
            "direction": n["layoutMode"],
            "gap": r2(n.get("itemSpacing", 0)),
            "padding": [r2(n.get("paddingTop", 0)), r2(n.get("paddingRight", 0)),
                        r2(n.get("paddingBottom", 0)), r2(n.get("paddingLeft", 0))],
            "mainAlign": n.get("primaryAxisAlignItems"),
            "crossAlign": n.get("counterAxisAlignItems"),
            "wrap": n.get("layoutWrap"),
        }
    sizing = {k: n.get(k) for k in ("layoutSizingHorizontal", "layoutSizingVertical") if n.get(k)}
    if sizing:
        d["sizing"] = sizing
    if n.get("layoutPositioning") == "ABSOLUTE":
        d["absolutePosition"] = True

    f = paints(n.get("fills"))
    if f and n.get("type") != "TEXT":
        d["fill"] = f
        for c in f:
            stats["colors"][c] = stats["colors"].get(c, 0) + 1
    s = paints(n.get("strokes"))
    if s:
        d["stroke"] = {"color": s, "weight": r2(n.get("strokeWeight")), "align": n.get("strokeAlign")}
        if n.get("individualStrokeWeights"):
            d["stroke"]["sides"] = n["individualStrokeWeights"]
        for c in s:
            stats["colors"][c] = stats["colors"].get(c, 0) + 1
    if n.get("rectangleCornerRadii"):
        d["radius"] = [r2(v) for v in n["rectangleCornerRadii"]]
    elif n.get("cornerRadius"):
        d["radius"] = r2(n["cornerRadius"])
    e = effects(n.get("effects"))
    if e:
        d["effects"] = e
    if n.get("opacity") is not None and n["opacity"] < 1:
        d["opacity"] = r2(n["opacity"])
    if n.get("clipsContent"):
        d["clip"] = True

    if n.get("type") == "TEXT":
        st = n.get("style", {})
        tc = paints(n.get("fills"))
        d["text"] = n.get("characters")
        d["font"] = {
            "family": st.get("fontFamily"),
            "weight": st.get("fontWeight"),
            "size": r2(st.get("fontSize")),
            "lineHeight": r2(st.get("lineHeightPx")),
            "letterSpacing": r2(st.get("letterSpacing")),
            "align": st.get("textAlignHorizontal"),
            "color": tc[0] if tc else None,
        }
        if st.get("textDecoration"):
            d["font"]["decoration"] = st["textDecoration"]
        key = "%s %s %spx/%spx %s" % (st.get("fontFamily"), st.get("fontWeight"), r2(st.get("fontSize")),
                                     r2(st.get("lineHeightPx")), tc[0] if tc else "")
        stats["fonts"][key] = stats["fonts"].get(key, 0) + 1
        for c in tc:
            stats["colors"][c] = stats["colors"].get(c, 0) + 1

    st_ids = n.get("styles") or {}
    named = {k: style_names.get(v) for k, v in st_ids.items() if style_names.get(v)}
    if named:
        d["figmaStyles"] = named
    if n.get("type") == "INSTANCE" and n.get("componentId"):
        d["component"] = comp_names.get(n["componentId"], n["componentId"])

    kids = []
    for c in n.get("children") or []:
        k = simplify(c, origin, style_names, comp_names, stats)
        if k:
            kids.append(k)
    if kids:
        d["children"] = kids
    return d


def prune(o):
    """값이 없는 항목을 지워 파일 크기(=AI가 읽을 양)를 줄인다."""
    if isinstance(o, dict):
        return {k: prune(v) for k, v in o.items() if v is not None and v != [] and v != {}}
    if isinstance(o, list):
        return [prune(v) for v in o]
    return o


# ---------------------------------------------------------------- 파일명
def safe_name(name, node_id):
    base = re.sub(r"[^0-9A-Za-z가-힣 _\-.]", "", name or "frame").strip()
    base = re.sub(r"\s+", "_", base)[:60] or "frame"
    return "%s__%s" % (base, node_id.replace(":", "-"))


# ---------------------------------------------------------------- 목록
def list_frames(key, token, depth=3):
    data = fetch_json("/files/%s?depth=%d" % (key, depth), token)
    pages = []
    for page in data.get("document", {}).get("children", []):
        frames = []
        for c in page.get("children", []):
            if c.get("type") == "SECTION":
                for cc in c.get("children", []):
                    if cc.get("type") in ("FRAME", "COMPONENT", "COMPONENT_SET"):
                        frames.append((cc, c.get("name")))
            elif c.get("type") in ("FRAME", "COMPONENT", "COMPONENT_SET"):
                frames.append((c, None))
        pages.append((page, frames))
    return data.get("name"), pages


# ---------------------------------------------------------------- 추출
def export(key, ids, token, out, want_image, scale, link_for):
    os.makedirs(out, exist_ok=True)
    img_dir = os.path.join(out, "img")
    if want_image:
        os.makedirs(img_dir, exist_ok=True)
    stats = {"colors": {}, "fonts": {}}
    index = []
    for i in range(0, len(ids), CHUNK):
        chunk = ids[i:i + CHUNK]
        print("  - 수치 읽는 중 (%d~%d / %d)" % (i + 1, i + len(chunk), len(ids)))
        data = fetch_json("/files/%s/nodes?ids=%s" % (key, urllib.parse.quote(",".join(chunk))), token)
        images = {}
        if want_image:
            time.sleep(PAUSE)
            print("  - 캡처 받는 중")
            images = fetch_json("/images/%s?ids=%s&format=png&scale=%s" % (
                key, urllib.parse.quote(",".join(chunk)), scale), token).get("images", {}) or {}
        for nid in chunk:
            node = (data.get("nodes") or {}).get(nid)
            if not node or not node.get("document"):
                print("    ! 건너뜀(찾을 수 없음): %s" % nid)
                continue
            doc = node["document"]
            style_names = {k: v.get("name") for k, v in (node.get("styles") or {}).items()}
            comp_names = {k: v.get("name") for k, v in (node.get("components") or {}).items()}
            bb = doc.get("absoluteBoundingBox") or {"x": 0, "y": 0}
            tree = simplify(doc, (bb["x"], bb["y"]), style_names, comp_names, stats)
            base = safe_name(doc.get("name"), nid)
            payload = {
                "_about": "피그마 REST API에서 뽑은 정확한 수치. 레이어 이름(name)은 잘못된 경우가 많으니 클래스 이름에 쓰지 말 것(규칙 15번).",
                "source": link_for(nid),
                "exportedAt": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "frame": prune(tree),
            }
            with open(os.path.join(out, base + ".json"), "w", encoding="utf-8") as fp:
                json.dump(payload, fp, ensure_ascii=False, separators=(",", ":"))
            png = ""
            if want_image and images.get(nid):
                png = os.path.join("img", base + ".png")
                try:
                    download(images[nid], os.path.join(out, png))
                except Exception as ex:  # 캡처 실패는 수치 저장에 영향 없음
                    print("    ! 캡처 저장 실패: %s (%s)" % (doc.get("name"), ex))
                    png = ""
            box = (tree or {}).get("box", {})
            index.append((doc.get("name"), nid, base + ".json", png, box.get("w"), box.get("h"), link_for(nid)))
            print("    ✓ %s (%sx%s)" % (doc.get("name"), box.get("w"), box.get("h")))
        if i + CHUNK < len(ids):
            time.sleep(PAUSE)
    write_index(out, index)
    write_tokens(out, stats)


def write_index(out, rows):
    path = os.path.join(out, "_index.md")
    keep = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) == 6 and re.match(r"^[0-9]+:[0-9]+", cells[1]):
                    keep[cells[1]] = line.rstrip("\n")
    for name, nid, js, png, w, h, link in rows:
        keep[nid] = "| %s | %s | %s | %s | %sx%s | %s |" % (name, nid, js, png or "-", w, h, link)
    with open(path, "w", encoding="utf-8") as f:
        f.write("# 피그마 추출 목록\n\n"
                "AI는 화면을 코딩할 때 해당 JSON의 수치를 그대로 쓴다(규칙 11-2). PNG는 모양 확인용.\n\n"
                "| 프레임 이름 | 노드 ID | 수치 파일 | 캡처 | 크기 | 피그마 링크 |\n|---|---|---|---|---|---|\n")
        for line in keep.values():
            f.write(line + "\n")


def write_tokens(out, stats):
    path = os.path.join(out, "_tokens-summary.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# 추출한 화면에서 쓰인 색상·글꼴 집계 (이번 실행분)\n\n"
                "디자인 토큰 표를 정리할 때 참고한다. 많이 쓰인 순서.\n\n## 색상\n\n| 값 | 사용 횟수 |\n|---|---|\n")
        for c, n in sorted(stats["colors"].items(), key=lambda x: -x[1]):
            f.write("| %s | %d |\n" % (c, n))
        f.write("\n## 글꼴 (글꼴 굵기 크기/줄높이 색상)\n\n| 값 | 사용 횟수 |\n|---|---|\n")
        for k, n in sorted(stats["fonts"].items(), key=lambda x: -x[1]):
            f.write("| %s | %d |\n" % (k, n))


# ---------------------------------------------------------------- 실행
def main():
    ap = argparse.ArgumentParser(description="피그마 화면 수치 추출 (ODS-27)")
    ap.add_argument("links", nargs="+", help="피그마 파일 또는 프레임 링크")
    ap.add_argument("--list", action="store_true", help="페이지·프레임 목록만 보기")
    ap.add_argument("--page", help="이 이름의 페이지 안 모든 화면 추출")
    ap.add_argument("--no-image", action="store_true", help="PNG 캡처 받지 않기")
    ap.add_argument("--scale", default="2", help="PNG 배율 (기본 2)")
    ap.add_argument("--out", default=os.path.join("specs", "figma"), help="저장 폴더")
    a = ap.parse_args()

    token = os.environ.get("FIGMA_TOKEN") or getpass.getpass("피그마 개인 접근 토큰 입력(화면에 안 보임): ").strip()
    if not token:
        sys.exit("[중단] 토큰이 없습니다.")

    key, node = parse_link(a.links[0])
    link_for = lambda nid: "https://www.figma.com/design/%s/?node-id=%s" % (key, nid.replace(":", "-"))

    if a.list or a.page:
        fname, pages = list_frames(key, token)
        if a.list:
            print("\n파일: %s" % fname)
            for page, frames in pages:
                print("\n[페이지] %s  (화면 %d개)" % (page.get("name"), len(frames)))
                for fr, sec in frames:
                    bb = fr.get("absoluteBoundingBox") or {}
                    print("   - %s%s  id=%s  %sx%s" % ("[%s] " % sec if sec else "", fr.get("name"), fr.get("id"),
                                                     r2(bb.get("width")), r2(bb.get("height"))))
            return
        target = [p for p in pages if p[0].get("name") == a.page]
        if not target:
            sys.exit("[중단] '%s' 페이지가 없습니다. --list로 정확한 이름을 확인하세요." % a.page)
        ids = [fr.get("id") for fr, _ in target[0][1]]
        print("'%s' 페이지 화면 %d개를 추출합니다." % (a.page, len(ids)))
        time.sleep(PAUSE)
        export(key, ids, token, a.out, not a.no_image, a.scale, link_for)
    else:
        ids = []
        for link in a.links:
            k, n = parse_link(link)
            if k != key:
                sys.exit("[중단] 한 번에 한 피그마 파일의 링크만 넣어 주세요.")
            if not n:
                sys.exit("[중단] 프레임 링크가 아닙니다(node-id 없음). 프레임 선택 후 Copy link to selection으로 복사하세요.")
            ids.append(n)
        print("프레임 %d개를 추출합니다." % len(ids))
        export(key, ids, token, a.out, not a.no_image, a.scale, link_for)

    print("\n완료: %s 폴더를 확인하세요 (_index.md, _tokens-summary.md, *.json, img/*.png)" % a.out)


if __name__ == "__main__":
    main()
