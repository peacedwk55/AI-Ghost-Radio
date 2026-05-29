"""อัปโหลดวิดีโอขึ้น YouTube ด้วย YouTube Data API v3"""
import os
from pathlib import Path

from src.utils.logger import get_logger

logger = get_logger(__name__)

# path ของ OAuth2 credentials file (download จาก Google Cloud Console)
CREDENTIALS_FILE = Path("credentials/youtube_oauth.json")
# token ที่ได้หลัง authorize ครั้งแรก (จะ auto refresh)
TOKEN_FILE = Path("credentials/youtube_token.json")

# scopes ที่ต้องการ
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


class YouTubeUploader:
    """อัปโหลดวิดีโอขึ้น YouTube"""

    def __init__(self):
        self._youtube = None

    def _get_service(self):
        """สร้าง YouTube API service (authorize ถ้ายังไม่มี token)"""
        if self._youtube:
            return self._youtube

        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build

        creds = None

        # โหลด token ที่มีอยู่แล้ว
        if TOKEN_FILE.exists():
            creds = Credentials.from_authorized_user_file(str(TOKEN_FILE), SCOPES)

        # ถ้า token หมดอายุหรือไม่มี ให้ login ใหม่
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                logger.info("Refresh YouTube token แล้ว")
            else:
                if not CREDENTIALS_FILE.exists():
                    raise FileNotFoundError(
                        f"ไม่พบ {CREDENTIALS_FILE}\n"
                        "วิธีสร้าง: Google Cloud Console → APIs → YouTube Data API v3 → Credentials → OAuth 2.0"
                    )
                flow = InstalledAppFlow.from_client_secrets_file(str(CREDENTIALS_FILE), SCOPES)
                # เปิด browser ให้ user login ครั้งแรก
                creds = flow.run_local_server(port=8080)
                logger.info("Login YouTube สำเร็จ")

            # บันทึก token ไว้ใช้ครั้งต่อไป
            TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
            TOKEN_FILE.write_text(creds.to_json())

        self._youtube = build("youtube", "v3", credentials=creds)
        return self._youtube

    def upload(
        self,
        video_path: str | Path,
        title: str,
        description: str,
        tags: list[str],
        privacy: str = "private",  # private ก่อน user approve แล้วค่อยเปลี่ยน
        thumbnail_path: str | Path | None = None,
    ) -> str:
        """อัปโหลดวิดีโอ — คืนค่า YouTube URL"""
        from googleapiclient.http import MediaFileUpload

        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"ไม่พบวิดีโอ: {video_path}")

        logger.info(f"อัปโหลด: {video_path.name} ({video_path.stat().st_size / 1_000_000:.1f}MB)...")

        youtube = self._get_service()

        body = {
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "tags": tags[:15],
                "categoryId": "22",  # People & Blogs
                "defaultLanguage": "th",
            },
            "status": {
                "privacyStatus": privacy,
                "selfDeclaredMadeForKids": False,
            },
        }

        media = MediaFileUpload(
            str(video_path),
            mimetype="video/mp4",
            resumable=True,  # resumable upload สำหรับไฟล์ใหญ่
            chunksize=1024 * 1024 * 5,  # 5MB chunks
        )

        request = youtube.videos().insert(
            part="snippet,status",
            body=body,
            media_body=media,
        )

        # upload แบบ resumable พร้อม progress
        response = None
        while response is None:
            status, response = request.next_chunk()
            if status:
                progress = int(status.progress() * 100)
                logger.info(f"อัปโหลด... {progress}%")

        video_id = response["id"]
        url = f"https://www.youtube.com/watch?v={video_id}"
        logger.info(f"อัปโหลดเสร็จ: {url}")

        # ใส่ thumbnail ถ้ามี
        if thumbnail_path and Path(thumbnail_path).exists():
            try:
                from googleapiclient.http import MediaFileUpload as MFU
                youtube.thumbnails().set(
                    videoId=video_id,
                    media_body=MFU(str(thumbnail_path)),
                ).execute()
                logger.info("ใส่ thumbnail แล้ว")
            except Exception as e:
                logger.warning(f"ใส่ thumbnail ไม่ได้: {e}")

        return url

    def make_public(self, video_url: str) -> None:
        """เปลี่ยน privacy จาก private → public (หลัง user approve)"""
        video_id = video_url.split("v=")[-1]
        youtube = self._get_service()
        youtube.videos().update(
            part="status",
            body={"id": video_id, "status": {"privacyStatus": "public"}},
        ).execute()
        logger.info(f"เปลี่ยนเป็น public: {video_url}")
