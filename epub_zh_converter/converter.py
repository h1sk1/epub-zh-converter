from __future__ import annotations

import codecs
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path

from opencc import OpenCC


TEXT_SUFFIXES = {".xhtml", ".html", ".htm", ".xml", ".opf", ".ncx", ".txt", ".css"}


@dataclass(frozen=True)
class ConversionMode:
    direction: str
    opencc_config: str
    output_label: str
    target_language_tag: str
    source_language_pattern: str


@dataclass(frozen=True)
class ConversionStats:
    converted_files: int
    processed_characters: int


DEFAULT_MODES = {
    "t2s": ConversionMode(
        direction="t2s",
        opencc_config="t2s",
        output_label="simplified",
        target_language_tag="zh-Hans",
        source_language_pattern=r"zh-(?:TW|HK|MO|Hant)(?:-[A-Za-z0-9]+)*",
    ),
    "s2t": ConversionMode(
        direction="s2t",
        opencc_config="s2t",
        output_label="traditional",
        target_language_tag="zh-Hant",
        source_language_pattern=r"zh-(?:CN|SG|Hans)(?:-[A-Za-z0-9]+)*",
    ),
}


def resolve_mode(direction: str, config: str | None = None) -> ConversionMode:
    base_mode = DEFAULT_MODES[direction]
    if config is None:
        return base_mode
    return ConversionMode(
        direction=base_mode.direction,
        opencc_config=config,
        output_label=base_mode.output_label,
        target_language_tag=base_mode.target_language_tag,
        source_language_pattern=base_mode.source_language_pattern,
    )


def default_output_path(input_path: Path, mode: ConversionMode) -> Path:
    return input_path.with_name(f"{input_path.stem}.{mode.output_label}{input_path.suffix}")


def decode_text(data: bytes) -> tuple[str, bool] | tuple[None, None]:
    has_bom = data.startswith(codecs.BOM_UTF8)
    try:
        text = data.decode("utf-8-sig" if has_bom else "utf-8")
    except UnicodeDecodeError:
        return None, None
    return text, has_bom


def update_language_tags(text: str, mode: ConversionMode) -> str:
    dc_language_pattern = re.compile(
        rf"(<dc:language>\s*){mode.source_language_pattern}(\s*</dc:language>)",
        flags=re.IGNORECASE,
    )
    attr_pattern = re.compile(
        rf"((?:xml:lang|lang)\s*=\s*[\"']){mode.source_language_pattern}([\"'])",
        flags=re.IGNORECASE,
    )
    text = dc_language_pattern.sub(rf"\1{mode.target_language_tag}\2", text)
    text = attr_pattern.sub(rf"\1{mode.target_language_tag}\2", text)
    return text


def build_zipinfo(info: zipfile.ZipInfo, stored: bool) -> zipfile.ZipInfo:
    new_info = zipfile.ZipInfo(info.filename, date_time=info.date_time)
    new_info.compress_type = zipfile.ZIP_STORED if stored else info.compress_type
    new_info.comment = info.comment
    new_info.extra = info.extra
    new_info.create_system = info.create_system
    new_info.create_version = info.create_version
    new_info.extract_version = info.extract_version
    new_info.flag_bits = info.flag_bits
    new_info.volume = info.volume
    new_info.internal_attr = info.internal_attr
    new_info.external_attr = info.external_attr
    return new_info


def convert_epub(input_path: Path, output_path: Path, mode: ConversionMode) -> ConversionStats:
    cc = OpenCC(mode.opencc_config)
    converted_files = 0
    processed_characters = 0

    with zipfile.ZipFile(input_path, "r") as source:
        infos = source.infolist()
        infos.sort(key=lambda item: (item.filename != "mimetype", item.filename))

        with zipfile.ZipFile(output_path, "w") as target:
            for info in infos:
                data = source.read(info.filename)
                output_data = data

                suffix = Path(info.filename).suffix.lower()
                if info.filename != "mimetype" and suffix in TEXT_SUFFIXES:
                    text, has_bom = decode_text(data)
                    if text is not None:
                        updated = update_language_tags(cc.convert(text), mode)
                        if updated != text:
                            converted_files += 1
                            processed_characters += len(text)
                        output_data = (codecs.BOM_UTF8 if has_bom else b"") + updated.encode("utf-8")

                target.writestr(build_zipinfo(info, stored=info.filename == "mimetype"), output_data)

    return ConversionStats(
        converted_files=converted_files,
        processed_characters=processed_characters,
    )
