# SPDX-FileCopyrightText: 2026 sia9r
# SPDX-License-Identifier: Apache-2.0
# MORP-Project: MORP
# MORP-File-ID: MORP-FILE-239ACC9768CBF2CC

from __future__ import annotations

import base64
import csv
import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import qrcode
from qrcode.constants import ERROR_CORRECT_Q
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from metaheuristic_lab.provenance import (
    canonical_json_bytes,
    read_project_metadata,
    sha256_file,
    sign_manifest,
    verify_manifest,
    write_manifest,
)

PROOF_SCHEMA = "morp.report-proof"
PROOF_SCHEMA_VERSION = "1.0"
REPORT_FILES = {
    "report.pdf",
    "report.proof.json",
    "report.qr.png",
    "provenance.json",
    "provenance.sig.json",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def _qr_payload(data: dict[str, Any]) -> str:
    encoded = base64.urlsafe_b64encode(canonical_json_bytes(data)).decode("ascii").rstrip("=")
    return f"MORP-PROOF-V1:{encoded}"


def _write_qr(payload: str, destination: Path) -> None:
    code = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_Q,
        box_size=7,
        border=3,
    )
    code.add_data(payload)
    code.make(fit=True)
    image = code.make_image(fill_color="#10232d", back_color="white")
    image.save(destination)


def _number(value: Any, digits: int = 6) -> str:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "—"
    if number == 0:
        return "0"
    return f"{number:.{digits}g}"


def _build_pdf(
    destination: Path,
    qr_path: Path,
    *,
    report_id: str,
    project: dict[str, Any],
    source_root: str,
    config: dict[str, Any],
    summary_rows: list[dict[str, str]],
    created_at: str,
) -> None:
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="MorpTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=27,
        textColor=colors.HexColor("#16384a"),
        alignment=TA_CENTER,
        spaceAfter=5 * mm,
    ))
    styles.add(ParagraphStyle(
        name="MorpSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#526a78"),
        alignment=TA_CENTER,
        spaceAfter=8 * mm,
    ))
    styles.add(ParagraphStyle(
        name="MorpSection",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=15,
        textColor=colors.HexColor("#176b69"),
        spaceBefore=5 * mm,
        spaceAfter=2.5 * mm,
    ))
    styles.add(ParagraphStyle(
        name="MorpSmall",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#334955"),
    ))
    styles.add(ParagraphStyle(
        name="MorpNote",
        parent=styles["Normal"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#536875"),
        borderColor=colors.HexColor("#c8d8dc"),
        borderWidth=0.5,
        borderPadding=7,
        backColor=colors.HexColor("#f3f8f8"),
    ))

    doc = SimpleDocTemplate(
        str(destination),
        pagesize=A4,
        rightMargin=17 * mm,
        leftMargin=17 * mm,
        topMargin=19 * mm,
        bottomMargin=20 * mm,
        title=f"MORP Research Report — {report_id}",
        author=str(project.get("author", "MORP project authors")),
        subject="Reproducible optimization experiment report",
        creator=f"MORP {project.get('version', '0.8.0')} ProofMark Report Studio",
    )

    def decorate(canvas, document):
        canvas.saveState()
        canvas.setTitle(f"MORP Research Report — {report_id}")
        canvas.setAuthor(str(project.get("author", "MORP project authors")))
        canvas.setSubject(
            f"Experiment report {report_id}; source Merkle root {source_root}"
        )
        canvas.setCreator(f"MORP {project.get('version', '0.8.0')} ProofMark Report Studio")
        canvas.setKeywords(
            f"MORP, {report_id}, SHA-256, {source_root}, reproducible research"
        )
        width, height = A4
        canvas.translate(width / 2, height / 2)
        canvas.rotate(34)
        try:
            canvas.setFillAlpha(0.075)
        except AttributeError:
            pass
        canvas.setFillColor(colors.HexColor("#72b8b2"))
        canvas.setFont("Helvetica-Bold", 27)
        canvas.drawCentredString(0, 0, f"MORP  •  {report_id}")
        canvas.restoreState()

        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#d6e1e4"))
        canvas.setLineWidth(0.5)
        canvas.line(17 * mm, 15 * mm, width - 17 * mm, 15 * mm)
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(colors.HexColor("#607783"))
        canvas.drawString(17 * mm, 10 * mm, f"MORP · {report_id} · {project.get('version', '0.8.0')}")
        canvas.drawRightString(width - 17 * mm, 10 * mm, f"Page {document.page}")
        canvas.restoreState()

    story: list[Any] = [
        Spacer(1, 4 * mm),
        Paragraph("MORP", styles["MorpTitle"]),
        Paragraph(
            "METAHEURISTIC OPTIMIZATION RESEARCH PLATFORM<br/>"
            "REPRODUCIBLE EXPERIMENT REPORT",
            styles["MorpSubtitle"],
        ),
    ]

    metadata_rows = [
        ["Report ID", report_id],
        ["Project / author", f"{project.get('name', 'MORP')} / {project.get('author', 'Unknown')}"],
        ["Project version", str(project.get("version", "unknown"))],
        ["Generated (UTC)", created_at],
        ["Dimension", str(config.get("dimension", "—"))],
        ["Independent runs", str(config.get("runs", "—"))],
        ["Maximum NFE / run", str(config.get("max_evals", "—"))],
        ["Base seed", str(config.get("base_seed", "—"))],
        ["Algorithms", ", ".join(map(str, config.get("algorithms", [])))],
        ["Benchmarks", ", ".join(map(str, config.get("benchmarks", [])))],
    ]
    metadata_table = Table(metadata_rows, colWidths=[43 * mm, 130 * mm], hAlign="LEFT")
    metadata_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#edf4f5")),
        ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#254b58")),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEADING", (0, 0), (-1, -1), 11),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d6e1e4")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.extend([
        Paragraph("Experiment protocol", styles["MorpSection"]),
        metadata_table,
        Spacer(1, 4 * mm),
        Paragraph("Optimization results", styles["MorpSection"]),
    ])

    columns = [
        ("algorithm", "Algorithm"),
        ("function", "Benchmark"),
        ("best", "Best"),
        ("mean", "Mean"),
        ("median", "Median"),
        ("std_sample", "Std."),
        ("success_rate", "Success"),
        ("runs", "Runs"),
    ]
    table_data = [[label for _, label in columns]]
    for row in summary_rows:
        table_data.append([
            str(row.get("algorithm", "—")),
            str(row.get("function", "—")),
            _number(row.get("best")),
            _number(row.get("mean")),
            _number(row.get("median")),
            _number(row.get("std_sample")),
            f"{100 * float(row.get('success_rate', 0) or 0):.1f}%",
            str(row.get("runs", "—")),
        ])
    results_table = Table(
        table_data,
        repeatRows=1,
        colWidths=[28 * mm, 26 * mm, 22 * mm, 22 * mm, 22 * mm, 18 * mm, 20 * mm, 18 * mm],
        hAlign="LEFT",
    )
    results_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#163e4b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 7),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d6e1e4")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f4f8f9")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(results_table)
    story.append(Spacer(1, 4 * mm))
    story.append(Paragraph(
        "Interpretation note: the table reports descriptive statistics from the archived "
        "independent runs. Lower objective values are not universally better for every possible "
        "problem; interpret values using the benchmark's documented optimization direction "
        "and reference optimum. A success rate is meaningful only relative to the configured "
        "absolute tolerance.",
        styles["MorpNote"],
    ))
    story.append(Paragraph("Source integrity and provenance", styles["MorpSection"]))
    story.append(Paragraph(
        f"Source experiment Merkle root: <font name='Courier'>{source_root}</font><br/>"
        "The QR code carries the report identifier, project identity and source manifest root. "
        "The accompanying report.proof.json records the final PDF SHA-256 digest. "
        "The report folder also contains its own provenance manifest.",
        styles["MorpSmall"],
    ))
    story.extend([
        Spacer(1, 5 * mm),
        Image(str(qr_path), width=34 * mm, height=34 * mm),
        Paragraph(
            f"<b>Report verification ID:</b> {report_id}<br/>"
            "<b>Verification:</b> keep report.pdf, report.proof.json and provenance.json together. "
            "Run <font name='Courier'>morp-report verify --report-dir PATH</font> to check integrity.",
            styles["MorpSmall"],
        ),
    ])
    doc.build(story, onFirstPage=decorate, onLaterPages=decorate)


def generate_research_report(
    experiment_dir: str | Path,
    output_dir: str | Path,
    *,
    project_root: str | Path | None = None,
    private_key_path: str | Path | None = None,
    passphrase: str | None = None,
) -> dict[str, Any]:
    """Generate a watermarked PDF, QR identity, proof sidecar and report manifest."""
    source = Path(experiment_dir).expanduser().resolve()
    destination = Path(output_dir).expanduser().resolve()
    required = [source / "summary.csv", source / "experiment_config.json", source / "provenance.json"]
    missing = [path.name for path in required if not path.is_file()]
    if missing:
        raise ValueError(f"experiment is missing required archived files: {', '.join(missing)}")

    source_verification = verify_manifest(source)
    if not source_verification.get("integrity_valid"):
        raise ValueError(
            "source experiment provenance verification failed; repair or re-run integrity "
            "verification before generating a report"
        )

    source_manifest_path = source / "provenance.json"
    source_manifest = json.loads(source_manifest_path.read_text(encoding="utf-8"))
    config = json.loads((source / "experiment_config.json").read_text(encoding="utf-8"))
    summary_rows = _read_csv(source / "summary.csv")
    if not summary_rows:
        raise ValueError("summary.csv contains no result rows")

    project = dict(source_manifest.get("project") or {})
    if project_root is not None:
        configured = read_project_metadata(Path(project_root).expanduser().resolve())
        if configured.get("name"):
            project = configured
    report_id = f"MORP-RPT-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid.uuid4().hex[:10].upper()}"
    created_at = _utc_now()
    source_root = str(source_manifest["artifact"]["merkle_root"])

    destination.mkdir(parents=True, exist_ok=True)
    for old in ("provenance.json", "provenance.sig.json"):
        old_path = destination / old
        if old_path.exists():
            old_path.unlink()

    qr_data = {
        "schema": "morp.proofmark",
        "version": "1",
        "report_id": report_id,
        "project": str(project.get("name", "MORP")),
        "author": str(project.get("author", "Unknown")),
        "project_version": str(project.get("version", "unknown")),
        "source_merkle_root": source_root,
        "repository": project.get("repository_url"),
        "verification": "Use report.proof.json and morp-report verify to validate the downloaded artifact.",
    }
    qr_payload = _qr_payload(qr_data)
    qr_path = destination / "report.qr.png"
    pdf_path = destination / "report.pdf"
    proof_path = destination / "report.proof.json"
    _write_qr(qr_payload, qr_path)
    _build_pdf(
        pdf_path,
        qr_path,
        report_id=report_id,
        project=project,
        source_root=source_root,
        config=config,
        summary_rows=summary_rows,
        created_at=created_at,
    )

    proof = {
        "schema": PROOF_SCHEMA,
        "schema_version": PROOF_SCHEMA_VERSION,
        "report_id": report_id,
        "generated_at_utc": created_at,
        "project": project,
        "source": {
            "experiment_directory_name": source.name,
            "experiment_name": str(config.get("experiment_name", source.name)),
            "manifest_file": "provenance.json",
            "manifest_sha256": sha256_file(source_manifest_path),
            "merkle_root": source_root,
            "file_count": int(source_manifest["artifact"]["file_count"]),
        },
        "report": {
            "pdf_file": pdf_path.name,
            "pdf_sha256": sha256_file(pdf_path),
            "pdf_size_bytes": pdf_path.stat().st_size,
            "qr_file": qr_path.name,
            "qr_sha256": sha256_file(qr_path),
            "qr_payload_sha256": hashlib.sha256(qr_payload.encode("utf-8")).hexdigest(),
            "watermark": {
                "visible": True,
                "style": "low-opacity diagonal page overlay plus report ID footer",
                "metadata": "PDF document information fields",
            },
        },
        "qr_payload": qr_payload,
        "limitations": [
            "A visible watermark can be cropped or edited out.",
            "PDF metadata and QR codes can be removed or replaced.",
            "Integrity verification depends on retaining a trusted copy of the proof or signed manifest.",
            "A valid hash does not by itself prove legal ownership or identify an author.",
        ],
    }
    proof_path.write_text(
        json.dumps(proof, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    manifest = write_manifest(
        destination,
        artifact_type="research_report",
        project_metadata=project,
        context={
            "report_id": report_id,
            "source_merkle_root": source_root,
            "source_manifest_sha256": proof["source"]["manifest_sha256"],
        },
    )
    signature = None
    if private_key_path is not None:
        signature = sign_manifest(
            destination,
            private_key_path,
            passphrase=passphrase,
        )

    return {
        "report_id": report_id,
        "output_dir": str(destination),
        "files": ["report.pdf", "report.proof.json", "report.qr.png", "provenance.json"]
        + (["provenance.sig.json"] if signature else []),
        "pdf_sha256": proof["report"]["pdf_sha256"],
        "source_merkle_root": source_root,
        "report_merkle_root": manifest["artifact"]["merkle_root"],
        "signed": signature is not None,
        "signature_key_id": signature.get("key_id_sha256") if signature else None,
    }


def verify_research_report(
    report_dir: str | Path,
    *,
    trusted_public_key: str | Path | None = None,
) -> dict[str, Any]:
    """Verify PDF/QR digests and the detached report-folder provenance manifest."""
    root = Path(report_dir).expanduser().resolve()
    proof_path = root / "report.proof.json"
    pdf_path = root / "report.pdf"
    qr_path = root / "report.qr.png"
    if not proof_path.is_file():
        return {
            "status": "proof_missing",
            "integrity_valid": False,
            "report_id": None,
            "pdf_valid": False,
            "qr_valid": False,
            "manifest": None,
        }
    try:
        proof = json.loads(proof_path.read_text(encoding="utf-8"))
        if proof.get("schema") != PROOF_SCHEMA or proof.get("schema_version") != PROOF_SCHEMA_VERSION:
            raise ValueError("unsupported report proof schema")
        expected_pdf_hash = proof["report"]["pdf_sha256"]
        expected_qr_hash = proof["report"]["qr_sha256"]
        pdf_valid = pdf_path.is_file() and sha256_file(pdf_path) == expected_pdf_hash
        qr_valid = qr_path.is_file() and sha256_file(qr_path) == expected_qr_hash
        payload_valid = (
            hashlib.sha256(str(proof.get("qr_payload", "")).encode("utf-8")).hexdigest()
            == proof["report"]["qr_payload_sha256"]
        )
        manifest_result = verify_manifest(root, trusted_public_key=trusted_public_key)
        valid = bool(
            pdf_valid
            and qr_valid
            and payload_valid
            and manifest_result.get("integrity_valid")
        )
        status = (
            "signed_and_verified"
            if valid and manifest_result.get("status") == "signed_and_verified"
            else "integrity_verified"
            if valid
            else "integrity_failed"
        )
        return {
            "status": status,
            "integrity_valid": valid,
            "report_id": proof.get("report_id"),
            "pdf_valid": pdf_valid,
            "qr_valid": qr_valid,
            "qr_payload_valid": payload_valid,
            "pdf_sha256": sha256_file(pdf_path) if pdf_path.is_file() else None,
            "source_merkle_root": proof.get("source", {}).get("merkle_root"),
            "report_merkle_root": manifest_result.get("merkle_root"),
            "signature_present": manifest_result.get("signature_present", False),
            "signature_valid": manifest_result.get("signature_valid"),
            "identity_trusted": manifest_result.get("identity_trusted"),
            "manifest": manifest_result,
        }
    except (OSError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
        return {
            "status": "proof_invalid",
            "integrity_valid": False,
            "report_id": None,
            "pdf_valid": False,
            "qr_valid": False,
            "message": str(exc),
            "manifest": None,
        }


def apply_image_proofmark(
    input_path: str | Path,
    output_path: str | Path,
    *,
    report_id: str,
    source_merkle_root: str,
    visible: bool = True,
) -> dict[str, Any]:
    """Add a subtle repeated visual mark and non-rendered provenance metadata to PNG/JPEG.

    Metadata is a convenience marker and can be stripped by image editors. The
    sidecar/report manifest remains the integrity mechanism.
    """
    try:
        from PIL import Image as PILImage
        from PIL import ImageDraw, ImageFont, PngImagePlugin
    except ImportError as exc:
        raise RuntimeError("Image ProofMark requires Pillow; install the base MORP dependencies.") from exc

    source = Path(input_path).expanduser().resolve()
    destination = Path(output_path).expanduser().resolve()
    if source.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("image ProofMark currently supports PNG and JPEG input")
    destination.parent.mkdir(parents=True, exist_ok=True)

    image = PILImage.open(source)
    image.load()
    image = image.convert("RGBA")
    payload = {
        "marker": "MORP-ProofMark/1",
        "report_id": report_id,
        "source_merkle_root": source_merkle_root,
        "created_at_utc": _utc_now(),
        "project": "MORP",
    }
    if visible:
        overlay = PILImage.new("RGBA", image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        font_size = max(12, min(30, image.width // 42))
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", font_size)
        except OSError:
            font = ImageFont.load_default()
        label = f"MORP  |  {report_id}"
        step_x = max(260, image.width // 2)
        step_y = max(130, image.height // 3)
        for y in range(-image.height, image.height * 2, step_y):
            for x in range(-image.width, image.width * 2, step_x):
                draw.text((x, y), label, font=font, fill=(65, 155, 150, 25))
        overlay = overlay.rotate(28, resample=PILImage.Resampling.BICUBIC)
        image = PILImage.alpha_composite(image, overlay)

    if destination.suffix.lower() == ".png":
        metadata = PngImagePlugin.PngInfo()
        metadata.add_text("MORP-ProofMark", json.dumps(payload, sort_keys=True))
        image.save(destination, format="PNG", pnginfo=metadata, optimize=True)
    elif destination.suffix.lower() in {".jpg", ".jpeg"}:
        exif = image.getexif()
        encoded = canonical_json_bytes(payload)
        exif[37510] = b"ASCII\x00\x00\x00" + encoded
        image.convert("RGB").save(destination, format="JPEG", quality=95, exif=exif)
    else:
        raise ValueError("output extension must be PNG or JPEG")

    return {
        "output_path": str(destination),
        "sha256": sha256_file(destination),
        "size_bytes": destination.stat().st_size,
        "report_id": report_id,
        "metadata_marker_written": True,
        "visible_watermark_written": bool(visible),
        "note": "The metadata marker can be stripped; preserve the signed proof package separately.",
    }
