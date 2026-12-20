"""
Creator Engine — Editable OpenXML Office Document Exporters (.pptx Presentations & .docx Documents)
Generates ECMA-376 valid PPTX slide decks and DOCX rich documents using stdlib zipfile + lxml,
keeping text, shapes, tables, speaker notes, and BrandDNA typography genuinely editable.
"""

from __future__ import annotations

import hashlib
import os
import re
import zipfile
from typing import Any, Dict, List, Optional, Tuple

import cv2
from lxml import etree

from engines.quality.brand_dna import BrandDNAV1, validate_brand_dna
from engines.reflow.scene_graph import SceneGraphV1, validate_scene_graph
from engines.rendering.creative_renderer import _rasterize_scene_bgr, _resolve_color, _resolve_font


NS_CT = "http://schemas.openxmlformats.org/package/2006/content-types"
NS_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"

REL_SLIDE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide"
REL_SLIDE_LAYOUT = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout"
REL_SLIDE_MASTER = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster"
REL_NOTES_SLIDE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide"
REL_IMAGE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
REL_OFFICE_DOC = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument"
REL_STYLES = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles"


def _sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(65536):
            h.update(chunk)
    return h.hexdigest()


def _to_emu(px: float) -> int:
    # 96 DPI -> 1 px = 9525 EMU
    return int(round(max(0.0, px) * 9525))


def _hex6(val: Optional[str], fallback: str = "7650D7") -> str:
    if not val:
        return fallback
    clean = val.strip().lstrip("#")
    if len(clean) == 6:
        return clean.upper()
    return fallback


def _xml_bytes(root: etree._Element) -> bytes:
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def _sp_el(sp_id: int, name: str, x: int, y: int, cx: int, cy: int, prst: str = "rect", fill_hex: str = "7650D7", stroke_hex: Optional[str] = None, stroke_w_pt: float = 0.0) -> etree._Element:
    sp = etree.Element(f"{{{NS_P}}}sp")
    nv = etree.SubElement(sp, f"{{{NS_P}}}nvSpPr")
    etree.SubElement(nv, f"{{{NS_P}}}cNvPr", id=str(sp_id), name=name)
    etree.SubElement(nv, f"{{{NS_P}}}cNvSpPr")
    etree.SubElement(nv, f"{{{NS_P}}}nvPr")

    spPr = etree.SubElement(sp, f"{{{NS_P}}}spPr")
    xfrm = etree.SubElement(spPr, f"{{{NS_A}}}xfrm")
    etree.SubElement(xfrm, f"{{{NS_A}}}off", x=str(x), y=str(y))
    etree.SubElement(xfrm, f"{{{NS_A}}}ext", cx=str(max(9525, cx)), cy=str(max(9525, cy)))
    prstGeom = etree.SubElement(spPr, f"{{{NS_A}}}prstGeom", prst=prst)
    etree.SubElement(prstGeom, f"{{{NS_A}}}avLst")

    if fill_hex:
        solidFill = etree.SubElement(spPr, f"{{{NS_A}}}solidFill")
        etree.SubElement(solidFill, f"{{{NS_A}}}srgbClr", val=fill_hex)
    else:
        etree.SubElement(spPr, f"{{{NS_A}}}noFill")

    if stroke_hex and stroke_w_pt > 0:
        ln = etree.SubElement(spPr, f"{{{NS_A}}}ln", w=str(int(stroke_w_pt * 12700)))
        sf = etree.SubElement(ln, f"{{{NS_A}}}solidFill")
        etree.SubElement(sf, f"{{{NS_A}}}srgbClr", val=stroke_hex)
    else:
        ln = etree.SubElement(spPr, f"{{{NS_A}}}ln")
        etree.SubElement(ln, f"{{{NS_A}}}noFill")
    return sp


def _textbox_el(
    sp_id: int,
    name: str,
    text: str,
    x: int,
    y: int,
    cx: int,
    cy: int,
    font_family: str,
    font_size_pt: float,
    color_hex: str,
    bold: bool = False,
    italic: bool = False,
    align: str = "left",
) -> etree._Element:
    sp = _sp_el(sp_id, name, x, y, cx, cy, prst="rect", fill_hex="")
    cNvSpPr = sp.find(f"{{{NS_P}}}nvSpPr/{{{NS_P}}}cNvSpPr")
    if cNvSpPr is not None:
        cNvSpPr.set("txBox", "1")
    txBody = etree.SubElement(sp, f"{{{NS_P}}}txBody")
    etree.SubElement(txBody, f"{{{NS_A}}}bodyPr", wrap="square", rtlCol="0")
    etree.SubElement(txBody, f"{{{NS_A}}}lstStyle")

    algn = "ctr" if align == "center" else ("r" if align == "right" else "l")
    sz_hundredths = str(int(round(max(8.0, font_size_pt) * 100)))
    for line in (text or "").splitlines() or [""]:
        p = etree.SubElement(txBody, f"{{{NS_A}}}p")
        etree.SubElement(p, f"{{{NS_A}}}pPr", algn=algn)
        r = etree.SubElement(p, f"{{{NS_A}}}r")
        rPr = etree.SubElement(
            r,
            f"{{{NS_A}}}rPr",
            lang="en-US",
            sz=sz_hundredths,
            b="1" if bold else "0",
            i="1" if italic else "0",
        )
        sf = etree.SubElement(rPr, f"{{{NS_A}}}solidFill")
        etree.SubElement(sf, f"{{{NS_A}}}srgbClr", val=color_hex)
        etree.SubElement(rPr, f"{{{NS_A}}}latin", typeface=font_family)
        t = etree.SubElement(r, f"{{{NS_A}}}t")
        t.text = line
    return sp


def _table_el(
    sp_id: int,
    name: str,
    headers: List[str],
    rows: List[List[str]],
    x: int,
    y: int,
    cx: int,
    cy: int,
    header_hex: str,
    cell_text_hex: str,
    font_family: str,
) -> etree._Element:
    cols = max(1, len(headers) or (len(rows[0]) if rows else 1))
    all_rows = ([headers] if headers else []) + rows
    if not all_rows:
        all_rows = [["Item", "Value"]]
    col_w = int(cx / cols)
    row_h = int(cy / max(1, len(all_rows)))

    gf = etree.Element(f"{{{NS_P}}}graphicFrame")
    nv = etree.SubElement(gf, f"{{{NS_P}}}nvGraphicFramePr")
    etree.SubElement(nv, f"{{{NS_P}}}cNvPr", id=str(sp_id), name=name)
    etree.SubElement(nv, f"{{{NS_P}}}cNvGraphicFramePr")
    etree.SubElement(nv, f"{{{NS_P}}}nvPr")
    xfrm = etree.SubElement(gf, f"{{{NS_P}}}xfrm")
    etree.SubElement(xfrm, f"{{{NS_A}}}off", x=str(x), y=str(y))
    etree.SubElement(xfrm, f"{{{NS_A}}}ext", cx=str(cx), cy=str(cy))

    graphic = etree.SubElement(gf, f"{{{NS_A}}}graphic")
    gData = etree.SubElement(graphic, f"{{{NS_A}}}graphicData", uri="http://schemas.openxmlformats.org/drawingml/2006/table")
    tbl = etree.SubElement(gData, f"{{{NS_A}}}tbl")
    etree.SubElement(tbl, f"{{{NS_A}}}tblPr", firstRow="1", bandRow="1")
    grid = etree.SubElement(tbl, f"{{{NS_A}}}tblGrid")
    for _ in range(cols):
        etree.SubElement(grid, f"{{{NS_A}}}gridCol", w=str(col_w))

    for r_idx, row_vals in enumerate(all_rows):
        tr = etree.SubElement(tbl, f"{{{NS_A}}}tr", h=str(row_h))
        is_hdr = r_idx == 0 and bool(headers)
        for c_idx in range(cols):
            val = str(row_vals[c_idx]) if c_idx < len(row_vals) else ""
            tc = etree.SubElement(tr, f"{{{NS_A}}}tc")
            txBody = etree.SubElement(tc, f"{{{NS_A}}}txBody")
            etree.SubElement(txBody, f"{{{NS_A}}}bodyPr")
            etree.SubElement(txBody, f"{{{NS_A}}}lstStyle")
            p = etree.SubElement(txBody, f"{{{NS_A}}}p")
            r = etree.SubElement(p, f"{{{NS_A}}}r")
            rPr = etree.SubElement(r, f"{{{NS_A}}}rPr", lang="en-US", sz="1400", b="1" if is_hdr else "0")
            sf = etree.SubElement(rPr, f"{{{NS_A}}}solidFill")
            etree.SubElement(sf, f"{{{NS_A}}}srgbClr", val="FFFFFF" if is_hdr else cell_text_hex)
            etree.SubElement(rPr, f"{{{NS_A}}}latin", typeface=font_family)
            t = etree.SubElement(r, f"{{{NS_A}}}t")
            t.text = val
            tcPr = etree.SubElement(tc, f"{{{NS_A}}}tcPr")
            bg = etree.SubElement(tcPr, f"{{{NS_A}}}solidFill")
            etree.SubElement(bg, f"{{{NS_A}}}srgbClr", val=header_hex if is_hdr else ("232634" if r_idx % 2 == 1 else "1B1E29"))
    return gf


def export_scene_to_pptx(
    scene_input: Dict[str, Any] | SceneGraphV1,
    output_path: str,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
    asset_paths: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Export SceneGraph (single or multi-page pages[]) to an editable ECMA-376 .pptx deck."""
    scene = scene_input if isinstance(scene_input, SceneGraphV1) else validate_scene_graph(scene_input)
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)

    w_px, h_px = scene.canvas.width, scene.canvas.height
    slide_cx, slide_cy = _to_emu(w_px), _to_emu(h_px)

    pages = scene.pages if scene.pages else []
    slide_specs: List[Dict[str, Any]] = []
    if pages:
        for pg in pages:
            slide_specs.append({"id": pg.id, "name": pg.name, "notes": pg.notes, "layers": pg.layers, "background": pg.background or scene.canvas.background})
    else:
        slide_specs.append({"id": scene.id, "name": "Slide 1", "notes": None, "layers": scene.layers, "background": scene.canvas.background})

    media_blobs: Dict[str, bytes] = {}
    slide_xmls: List[Tuple[bytes, bytes, Optional[bytes]]] = []
    img_counter = 1

    for s_idx, spec in enumerate(slide_specs, start=1):
        sld = etree.Element(f"{{{NS_P}}}sld", nsmap={"p": NS_P, "a": NS_A, "r": NS_R})
        cSld = etree.SubElement(sld, f"{{{NS_P}}}cSld")
        bg_hex = _hex6(_resolve_color(spec["background"].value, brand_dna, "#101116"))
        bg = etree.SubElement(cSld, f"{{{NS_P}}}bg")
        bgPr = etree.SubElement(bg, f"{{{NS_P}}}bgPr")
        sf = etree.SubElement(bgPr, f"{{{NS_A}}}solidFill")
        etree.SubElement(sf, f"{{{NS_A}}}srgbClr", val=bg_hex)
        etree.SubElement(bgPr, f"{{{NS_A}}}effectLst")

        spTree = etree.SubElement(cSld, f"{{{NS_P}}}spTree")
        nvGrp = etree.SubElement(spTree, f"{{{NS_P}}}nvGrpSpPr")
        etree.SubElement(nvGrp, f"{{{NS_P}}}cNvPr", id="1", name="")
        etree.SubElement(nvGrp, f"{{{NS_P}}}cNvGrpSpPr")
        etree.SubElement(nvGrp, f"{{{NS_P}}}nvPr")
        grpSpPr = etree.SubElement(spTree, f"{{{NS_P}}}grpSpPr")
        xfrm = etree.SubElement(grpSpPr, f"{{{NS_A}}}xfrm")
        etree.SubElement(xfrm, f"{{{NS_A}}}off", x="0", y="0")
        etree.SubElement(xfrm, f"{{{NS_A}}}ext", cx="0", cy="0")
        etree.SubElement(xfrm, f"{{{NS_A}}}chOff", x="0", y="0")
        etree.SubElement(xfrm, f"{{{NS_A}}}chExt", cx="0", cy="0")

        s_rels = etree.Element("Relationships", xmlns=NS_REL)
        etree.SubElement(s_rels, "Relationship", Id="rId1", Type=REL_SLIDE_LAYOUT, Target="../slideLayouts/slideLayout1.xml")

        ordered = sorted((l for l in spec["layers"] if l.visible and l.type != "group"), key=lambda l: l.geometry.zIndex)
        sp_id = 2
        for layer in ordered:
            g = layer.geometry
            x, y, cx, cy = _to_emu(g.x), _to_emu(g.y), _to_emu(g.width), _to_emu(g.height)
            fill_hex = _hex6(_resolve_color(layer.style.fill, brand_dna, "#7650D7"))
            stroke_hex = _hex6(_resolve_color(layer.style.stroke, brand_dna, "#FFFFFF")) if layer.style.stroke and layer.style.stroke != "none" else None
            sw_pt = float(layer.style.strokeWidth or 0.0)
            txt = (layer.content.text or "").strip() if layer.content else ""

            if layer.type == "table" and layer.content.tableData:
                td = layer.content.tableData
                spTree.append(
                    _table_el(
                        sp_id,
                        layer.id,
                        td.headers,
                        td.rows,
                        x,
                        y,
                        cx,
                        cy,
                        _hex6(_resolve_color(td.headerBg or "$dna.color.primary", brand_dna, "#7650D7")),
                        "F0F0F6",
                        _resolve_font("$dna.font.body", brand_dna, "Inter"),
                    )
                )
            elif layer.type in ("qr", "chart") or (layer.type in ("image", "logo_slot") and asset_paths and layer.content.assetId in asset_paths):
                # Render crisp embedded PNG for complex data-viz/QR/raster image layers
                media_name = f"media_s{s_idx}_{img_counter}.png"
                img_counter += 1
                if layer.type in ("image", "logo_slot") and asset_paths and layer.content.assetId in asset_paths and os.path.isfile(asset_paths[layer.content.assetId]):
                    with open(asset_paths[layer.content.assetId], "rb") as mf:
                        media_blobs[media_name] = mf.read()
                else:
                    sub_scene = SceneGraphV1.model_validate(
                        {
                            **scene.model_dump(),
                            "pages": None,
                            "layers": [layer.model_dump()],
                        }
                    )
                    bgr = _rasterize_scene_bgr(sub_scene, brand_dna=brand_dna, asset_paths=asset_paths)
                    x1, y1 = max(0, int(g.x)), max(0, int(g.y))
                    x2, y2 = min(w_px, max(x1 + 2, int(g.x + g.width))), min(h_px, max(y1 + 2, int(g.y + g.height)))
                    ok, enc = cv2.imencode(".png", bgr[y1:y2, x1:x2])
                    if ok:
                        media_blobs[media_name] = enc.tobytes()

                if media_name in media_blobs:
                    rel_id = f"rImg{img_counter}"
                    etree.SubElement(s_rels, "Relationship", Id=rel_id, Type=REL_IMAGE, Target=f"../media/{media_name}")
                    pic = etree.SubElement(spTree, f"{{{NS_P}}}pic")
                    nvPic = etree.SubElement(pic, f"{{{NS_P}}}nvPicPr")
                    etree.SubElement(nvPic, f"{{{NS_P}}}cNvPr", id=str(sp_id), name=layer.id)
                    etree.SubElement(nvPic, f"{{{NS_P}}}cNvPicPr")
                    etree.SubElement(nvPic, f"{{{NS_P}}}nvPr")
                    blipFill = etree.SubElement(pic, f"{{{NS_P}}}blipFill")
                    blip = etree.SubElement(blipFill, f"{{{NS_A}}}blip")
                    blip.set(f"{{{NS_R}}}embed", rel_id)
                    stretch = etree.SubElement(blipFill, f"{{{NS_A}}}stretch")
                    etree.SubElement(stretch, f"{{{NS_A}}}fillRect")
                    spPr = etree.SubElement(pic, f"{{{NS_P}}}spPr")
                    pxf = etree.SubElement(spPr, f"{{{NS_A}}}xfrm")
                    etree.SubElement(pxf, f"{{{NS_A}}}off", x=str(x), y=str(y))
                    etree.SubElement(pxf, f"{{{NS_A}}}ext", cx=str(cx), cy=str(cy))
                    pg = etree.SubElement(spPr, f"{{{NS_A}}}prstGeom", prst="rect")
                    etree.SubElement(pg, f"{{{NS_A}}}avLst")
            elif layer.type == "text":
                fs_pt = max(8.0, float(layer.style.fontSize or 24.0) * 0.75)
                fam = _resolve_font(layer.style.fontFamily, brand_dna, "Inter")
                bold = str(layer.style.fontWeight or "400") in ("700", "800", "bold")
                spTree.append(
                    _textbox_el(
                        sp_id,
                        layer.id,
                        txt,
                        x,
                        y,
                        cx,
                        cy,
                        fam,
                        fs_pt,
                        fill_hex,
                        bold=bold,
                        italic=layer.style.fontStyle == "italic",
                        align=layer.style.align or "left",
                    )
                )
            else:
                prst = "ellipse" if layer.type == "ellipse" else ("roundRect" if (layer.style.cornerRadius or 0) > 2 else "rect")
                sp = _sp_el(sp_id, layer.id, x, y, cx, cy, prst=prst, fill_hex=fill_hex, stroke_hex=stroke_hex, stroke_w_pt=sw_pt)
                spTree.append(sp)
                if txt:
                    sp_id += 1
                    spTree.append(
                        _textbox_el(
                            sp_id,
                            f"{layer.id}_label",
                            txt,
                            x,
                            y,
                            cx,
                            cy,
                            _resolve_font("$dna.font.body", brand_dna, "Inter"),
                            18.0,
                            "F0F0F6",
                            bold=True,
                            align="center",
                        )
                    )
            sp_id += 1

        notes_bytes: Optional[bytes] = None
        if spec.get("notes"):
            etree.SubElement(s_rels, "Relationship", Id="rNotes1", Type=REL_NOTES_SLIDE, Target=f"../notesSlides/notesSlide{s_idx}.xml")
            notes = etree.Element(f"{{{NS_P}}}notes", nsmap={"p": NS_P, "a": NS_A, "r": NS_R})
            ncSld = etree.SubElement(notes, f"{{{NS_P}}}cSld")
            nsp = etree.SubElement(ncSld, f"{{{NS_P}}}spTree")
            nnv = etree.SubElement(nsp, f"{{{NS_P}}}nvGrpSpPr")
            etree.SubElement(nnv, f"{{{NS_P}}}cNvPr", id="1", name="")
            etree.SubElement(nnv, f"{{{NS_P}}}cNvGrpSpPr")
            etree.SubElement(nnv, f"{{{NS_P}}}nvPr")
            ng = etree.SubElement(nsp, f"{{{NS_P}}}grpSpPr")
            nxf = etree.SubElement(ng, f"{{{NS_A}}}xfrm")
            etree.SubElement(nxf, f"{{{NS_A}}}off", x="0", y="0")
            etree.SubElement(nxf, f"{{{NS_A}}}ext", cx="0", cy="0")
            etree.SubElement(nxf, f"{{{NS_A}}}chOff", x="0", y="0")
            etree.SubElement(nxf, f"{{{NS_A}}}chExt", cx="0", cy="0")
            nsp.append(_textbox_el(2, "SpeakerNotes", str(spec["notes"]), 457200, 457200, 5486400, 3657600, "Inter", 12.0, "111827"))
            notes_bytes = _xml_bytes(notes)

        slide_xmls.append((_xml_bytes(sld), _xml_bytes(s_rels), notes_bytes))

    # Build package metadata XML
    ct = etree.Element("Types", xmlns=NS_CT)
    etree.SubElement(ct, "Default", Extension="rels", ContentType="application/vnd.openxmlformats-package.relationships+xml")
    etree.SubElement(ct, "Default", Extension="xml", ContentType="application/xml")
    etree.SubElement(ct, "Default", Extension="png", ContentType="image/png")
    etree.SubElement(ct, "Override", PartName="/ppt/presentation.xml", ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml")
    etree.SubElement(ct, "Override", PartName="/ppt/slideMasters/slideMaster1.xml", ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml")
    etree.SubElement(ct, "Override", PartName="/ppt/slideLayouts/slideLayout1.xml", ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml")

    root_rels = etree.Element("Relationships", xmlns=NS_REL)
    etree.SubElement(root_rels, "Relationship", Id="rId1", Type=REL_OFFICE_DOC, Target="ppt/presentation.xml")

    pres = etree.Element(f"{{{NS_P}}}presentation", nsmap={"p": NS_P, "a": NS_A, "r": NS_R})
    smIdLst = etree.SubElement(pres, f"{{{NS_P}}}sldMasterIdLst")
    smId = etree.SubElement(smIdLst, f"{{{NS_P}}}sldMasterId", id="2147483648")
    smId.set(f"{{{NS_R}}}id", "rIdMaster")
    sldIdLst = etree.SubElement(pres, f"{{{NS_P}}}sldIdLst")
    etree.SubElement(pres, f"{{{NS_P}}}sldSz", cx=str(slide_cx), cy=str(slide_cy), type="custom")
    etree.SubElement(pres, f"{{{NS_P}}}notesSz", cx="6858000", cy="9144000")

    pres_rels = etree.Element("Relationships", xmlns=NS_REL)
    etree.SubElement(pres_rels, "Relationship", Id="rIdMaster", Type=REL_SLIDE_MASTER, Target="slideMasters/slideMaster1.xml")

    for i, (_sb, _rb, notes_b) in enumerate(slide_xmls, start=1):
        rid = f"rSlide{i}"
        etree.SubElement(pres_rels, "Relationship", Id=rid, Type=REL_SLIDE, Target=f"slides/slide{i}.xml")
        sid = etree.SubElement(sldIdLst, f"{{{NS_P}}}sldId", id=str(255 + i))
        sid.set(f"{{{NS_R}}}id", rid)
        etree.SubElement(ct, "Override", PartName=f"/ppt/slides/slide{i}.xml", ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml")
        if notes_b is not None:
            etree.SubElement(ct, "Override", PartName=f"/ppt/notesSlides/notesSlide{i}.xml", ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml")

    # Minimal master & layout XML
    sm = etree.Element(f"{{{NS_P}}}sldMaster", nsmap={"p": NS_P, "a": NS_A, "r": NS_R})
    sm_cs = etree.SubElement(sm, f"{{{NS_P}}}cSld")
    sm_sp = etree.SubElement(sm_cs, f"{{{NS_P}}}spTree")
    sm_nv = etree.SubElement(sm_sp, f"{{{NS_P}}}nvGrpSpPr")
    etree.SubElement(sm_nv, f"{{{NS_P}}}cNvPr", id="1", name="")
    etree.SubElement(sm_nv, f"{{{NS_P}}}cNvGrpSpPr")
    etree.SubElement(sm_nv, f"{{{NS_P}}}nvPr")
    etree.SubElement(sm_sp, f"{{{NS_P}}}grpSpPr")
    sm_ll = etree.SubElement(sm, f"{{{NS_P}}}sldLayoutIdLst")
    slid = etree.SubElement(sm_ll, f"{{{NS_P}}}sldLayoutId", id="2147483649")
    slid.set(f"{{{NS_R}}}id", "rId1")

    sm_rels = etree.Element("Relationships", xmlns=NS_REL)
    etree.SubElement(sm_rels, "Relationship", Id="rId1", Type=REL_SLIDE_LAYOUT, Target="../slideLayouts/slideLayout1.xml")

    sl = etree.Element(f"{{{NS_P}}}sldLayout", nsmap={"p": NS_P, "a": NS_A, "r": NS_R}, type="blank")
    sl_cs = etree.SubElement(sl, f"{{{NS_P}}}cSld")
    sl_sp = etree.SubElement(sl_cs, f"{{{NS_P}}}spTree")
    sl_nv = etree.SubElement(sl_sp, f"{{{NS_P}}}nvGrpSpPr")
    etree.SubElement(sl_nv, f"{{{NS_P}}}cNvPr", id="1", name="")
    etree.SubElement(sl_nv, f"{{{NS_P}}}cNvGrpSpPr")
    etree.SubElement(sl_nv, f"{{{NS_P}}}nvPr")
    etree.SubElement(sl_sp, f"{{{NS_P}}}grpSpPr")

    sl_rels = etree.Element("Relationships", xmlns=NS_REL)
    etree.SubElement(sl_rels, "Relationship", Id="rId1", Type=REL_SLIDE_MASTER, Target="../slideMasters/slideMaster1.xml")

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _xml_bytes(ct))
        zf.writestr("_rels/.rels", _xml_bytes(root_rels))
        zf.writestr("ppt/presentation.xml", _xml_bytes(pres))
        zf.writestr("ppt/_rels/presentation.xml.rels", _xml_bytes(pres_rels))
        zf.writestr("ppt/slideMasters/slideMaster1.xml", _xml_bytes(sm))
        zf.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", _xml_bytes(sm_rels))
        zf.writestr("ppt/slideLayouts/slideLayout1.xml", _xml_bytes(sl))
        zf.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", _xml_bytes(sl_rels))
        for i, (sb, rb, nb) in enumerate(slide_xmls, start=1):
            zf.writestr(f"ppt/slides/slide{i}.xml", sb)
            zf.writestr(f"ppt/slides/_rels/slide{i}.xml.rels", rb)
            if nb is not None:
                zf.writestr(f"ppt/notesSlides/notesSlide{i}.xml", nb)
        for mname, blob in media_blobs.items():
            zf.writestr(f"ppt/media/{mname}", blob)

    with zipfile.ZipFile(output_path, "r") as check_zf:
        if check_zf.testzip() is not None:
            raise RuntimeError("Generated PPTX ZIP archive failed integrity check.")

    return {
        "file_path": output_path,
        "format": "pptx",
        "slide_count": len(slide_xmls),
        "file_size_bytes": os.path.getsize(output_path),
        "sha256": _sha256_file(output_path),
    }


def _docx_p(body: etree._Element, text: str, style: Optional[str] = None, bold: bool = False, size_half_pt: Optional[int] = None, color_hex: Optional[str] = None) -> None:
    p = etree.SubElement(body, f"{{{NS_W}}}p")
    if style:
        pPr = etree.SubElement(p, f"{{{NS_W}}}pPr")
        etree.SubElement(pPr, f"{{{NS_W}}}pStyle", **{f"{{{NS_W}}}val": style})
    r = etree.SubElement(p, f"{{{NS_W}}}r")
    if bold or size_half_pt or color_hex:
        rPr = etree.SubElement(r, f"{{{NS_W}}}rPr")
        if bold:
            etree.SubElement(rPr, f"{{{NS_W}}}b")
        if size_half_pt:
            etree.SubElement(rPr, f"{{{NS_W}}}sz", **{f"{{{NS_W}}}val": str(size_half_pt)})
        if color_hex:
            etree.SubElement(rPr, f"{{{NS_W}}}color", **{f"{{{NS_W}}}val": color_hex})
    t = etree.SubElement(r, f"{{{NS_W}}}t")
    if text.startswith(" ") or text.endswith(" "):
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t.text = text


def _docx_table(body: etree._Element, rows: List[List[str]]) -> None:
    tbl = etree.SubElement(body, f"{{{NS_W}}}tbl")
    tblPr = etree.SubElement(tbl, f"{{{NS_W}}}tblPr")
    borders = etree.SubElement(tblPr, f"{{{NS_W}}}tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        etree.SubElement(
            borders,
            f"{{{NS_W}}}{side}",
            **{f"{{{NS_W}}}val": "single", f"{{{NS_W}}}sz": "4", f"{{{NS_W}}}color": "CBD5E1"},
        )
    for r_idx, row in enumerate(rows):
        tr = etree.SubElement(tbl, f"{{{NS_W}}}tr")
        for cell in row:
            tc = etree.SubElement(tr, f"{{{NS_W}}}tc")
            p = etree.SubElement(tc, f"{{{NS_W}}}p")
            r = etree.SubElement(p, f"{{{NS_W}}}r")
            if r_idx == 0:
                rPr = etree.SubElement(r, f"{{{NS_W}}}rPr")
                etree.SubElement(rPr, f"{{{NS_W}}}b")
            t = etree.SubElement(r, f"{{{NS_W}}}t")
            t.text = cell


def export_document_to_docx(
    title: str,
    markdown_body: str,
    output_path: str,
    subtitle: Optional[str] = None,
    brand_dna_input: Optional[Dict[str, Any] | BrandDNAV1] = None,
) -> Dict[str, Any]:
    """Export Markdown copy/proposals/reports to a genuine editable ECMA-376 .docx file."""
    brand_dna = (
        brand_dna_input
        if isinstance(brand_dna_input, BrandDNAV1) or brand_dna_input is None
        else validate_brand_dna(brand_dna_input)
    )
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    primary_hex = _hex6(_resolve_color("$dna.color.primary", brand_dna, "#1F2937"), "1F2937")
    heading_font = _resolve_font("$dna.font.heading", brand_dna, "Georgia")
    body_font = _resolve_font("$dna.font.body", brand_dna, "Inter")

    doc = etree.Element(f"{{{NS_W}}}document", nsmap={"w": NS_W})
    body = etree.SubElement(doc, f"{{{NS_W}}}body")
    _docx_p(body, title or "Creator Engine Document", style="Heading1", bold=True, size_half_pt=44, color_hex=primary_hex)
    if subtitle:
        _docx_p(body, subtitle, bold=False, size_half_pt=24, color_hex="4B5563")

    lines = (markdown_body or "").replace("\r\n", "\n").split("\n")
    idx = 0
    while idx < len(lines):
        raw = lines[idx].strip()
        if not raw:
            idx += 1
            continue
        # Parse Markdown table block
        if raw.startswith("|") and "|" in raw[1:]:
            table_rows: List[List[str]] = []
            while idx < len(lines) and lines[idx].strip().startswith("|"):
                line_s = lines[idx].strip()
                cells = [c.strip() for c in line_s.strip("|").split("|")]
                if not all(re.match(r"^:?-{2,}:?$", c or "") for c in cells):
                    table_rows.append(cells)
                idx += 1
            if table_rows:
                _docx_table(body, table_rows)
            continue

        if raw.startswith("### "):
            _docx_p(body, raw[4:].strip(), style="Heading3", bold=True, size_half_pt=26, color_hex="1F2937")
        elif raw.startswith("## "):
            _docx_p(body, raw[3:].strip(), style="Heading2", bold=True, size_half_pt=32, color_hex=primary_hex)
        elif raw.startswith("# "):
            _docx_p(body, raw[2:].strip(), style="Heading1", bold=True, size_half_pt=38, color_hex=primary_hex)
        elif raw.startswith(("- ", "* ")):
            _docx_p(body, f"• {raw[2:].strip()}", size_half_pt=22)
        else:
            clean = re.sub(r"[*_`]+", "", raw)
            _docx_p(body, clean, size_half_pt=22)
        idx += 1

    sectPr = etree.SubElement(body, f"{{{NS_W}}}sectPr")
    etree.SubElement(sectPr, f"{{{NS_W}}}pgSz", **{f"{{{NS_W}}}w": "12240", f"{{{NS_W}}}h": "15840"})

    styles = etree.Element(f"{{{NS_W}}}styles", nsmap={"w": NS_W})
    docDefaults = etree.SubElement(styles, f"{{{NS_W}}}docDefaults")
    rPrDef = etree.SubElement(docDefaults, f"{{{NS_W}}}rPrDefault")
    rPr = etree.SubElement(rPrDef, f"{{{NS_W}}}rPr")
    etree.SubElement(rPr, f"{{{NS_W}}}rFonts", **{f"{{{NS_W}}}ascii": body_font, f"{{{NS_W}}}hAnsi": body_font})
    for sid, nm, sz in (("Heading1", "heading 1", "38"), ("Heading2", "heading 2", "30"), ("Heading3", "heading 3", "24")):
        st = etree.SubElement(styles, f"{{{NS_W}}}style", **{f"{{{NS_W}}}type": "paragraph", f"{{{NS_W}}}styleId": sid})
        etree.SubElement(st, f"{{{NS_W}}}name", **{f"{{{NS_W}}}val": nm})
        sr = etree.SubElement(st, f"{{{NS_W}}}rPr")
        etree.SubElement(sr, f"{{{NS_W}}}rFonts", **{f"{{{NS_W}}}ascii": heading_font, f"{{{NS_W}}}hAnsi": heading_font})
        etree.SubElement(sr, f"{{{NS_W}}}b")
        etree.SubElement(sr, f"{{{NS_W}}}sz", **{f"{{{NS_W}}}val": sz})

    ct = etree.Element("Types", xmlns=NS_CT)
    etree.SubElement(ct, "Default", Extension="rels", ContentType="application/vnd.openxmlformats-package.relationships+xml")
    etree.SubElement(ct, "Default", Extension="xml", ContentType="application/xml")
    etree.SubElement(ct, "Override", PartName="/word/document.xml", ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml")
    etree.SubElement(ct, "Override", PartName="/word/styles.xml", ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml")

    root_rels = etree.Element("Relationships", xmlns=NS_REL)
    etree.SubElement(root_rels, "Relationship", Id="rId1", Type=REL_OFFICE_DOC, Target="word/document.xml")

    word_rels = etree.Element("Relationships", xmlns=NS_REL)
    etree.SubElement(word_rels, "Relationship", Id="rId1", Type=REL_STYLES, Target="styles.xml")

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _xml_bytes(ct))
        zf.writestr("_rels/.rels", _xml_bytes(root_rels))
        zf.writestr("word/document.xml", _xml_bytes(doc))
        zf.writestr("word/styles.xml", _xml_bytes(styles))
        zf.writestr("word/_rels/document.xml.rels", _xml_bytes(word_rels))

    with zipfile.ZipFile(output_path, "r") as check_zf:
        if check_zf.testzip() is not None:
            raise RuntimeError("Generated DOCX ZIP archive failed integrity check.")

    return {
        "file_path": output_path,
        "format": "docx",
        "file_size_bytes": os.path.getsize(output_path),
        "sha256": _sha256_file(output_path),
    }
