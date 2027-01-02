"""Publish a baked Raid Report HTML to Discord via a send_file callback."""

import zipfile
from dataclasses import dataclass
from pathlib import Path

# Discord's default applies per file, not to the entire multipart request.
# https://docs.discord.com/developers/reference#uploading-files
DISCORD_WEBHOOK_LIMIT = 20 * 1024 * 1024
_UNCONFIRMED = (
    "The report is saved locally. Discord did not confirm the upload. "
    "Check the channel before posting it again."
)


@dataclass
class PublishResult:
    posted_path: Path
    zipped: bool
    size_bytes: int


def publish_report(html_path: Path, send_file, caption: str = "",
                   always_zip: bool = False, embed=None,
                   extra_files=None, *, compact_if_oversize=False) -> PublishResult:
    file_size = html_path.stat().st_size

    # Never switch attachment formats or remove replay data to fit an HTML upload.
    if not always_zip:
        if file_size > DISCORD_WEBHOOK_LIMIT:
            raise ValueError(
                f"The full HTML report ({file_size:,} bytes) exceeds Discord's "
                "20 MiB default. Nothing was posted. The full report is saved "
                "locally. Select fewer fights to send a smaller HTML report."
            )
        if not send_file(html_path, caption, embed=embed,
                         extra_files=extra_files):
            raise RuntimeError(_UNCONFIRMED)
        return PublishResult(posted_path=html_path, zipped=False,
                             size_bytes=file_size)

    zip_path = html_path.with_suffix(".zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(html_path, arcname=html_path.name)

    zip_size = zip_path.stat().st_size
    if zip_size > DISCORD_WEBHOOK_LIMIT and compact_if_oversize:
        from core.report_viewer import compact_report
        full = html_path.read_text(encoding="utf-8")
        compact = compact_report(full)
        if compact != full:
            # Only the copy sent to Discord loses replay tracks, never the
            # local HTML, the Classic report, or the fight timeline.
            zip_path = html_path.with_suffix(".compact.zip")
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr(html_path.with_suffix(".compact.html").name, compact.encode("utf-8"))
            zip_size = zip_path.stat().st_size
            if embed is not None:
                embed = dict(embed, footer={"text": "Session report attached without map replay"})
    if zip_size > DISCORD_WEBHOOK_LIMIT:
        raise ValueError(
            f"Compressed report ({zip_size:,} bytes) exceeds "
            "Discord's 20 MiB default. Nothing was posted. "
            "The full report is saved locally. Select fewer fights to send a smaller report."
        )

    if not send_file(zip_path, caption, embed=embed,
                     extra_files=extra_files):
        raise RuntimeError(_UNCONFIRMED)

    return PublishResult(posted_path=zip_path, zipped=True,
                         size_bytes=zip_size)
