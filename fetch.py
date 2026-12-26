"""Downloads a recording from a public https link."""
import ipaddress, mimetypes, re, socket, urllib.request, uuid
from urllib.parse import urlparse

LIMIT = 200 * 1024 * 1024

def check(url):
    """Blocks non-https links and addresses inside your own computer or network."""
    u = urlparse(url)
    if u.scheme != "https" or not u.hostname:
        raise ValueError("Use an https link")
    for info in socket.getaddrinfo(u.hostname, 443):
        if not ipaddress.ip_address(info[4][0]).is_global:
            raise ValueError("That address is not allowed")

class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)

def download(url, folder):
    drive = re.search(r"drive\.google\.com/file/d/([\w-]+)", url)
    if drive:
        url = f"https://drive.google.com/uc?export=download&id={drive.group(1)}"
    check(url)
    with urllib.request.build_opener(SafeRedirect).open(url, timeout=60) as r:
        kind = r.headers.get_content_type()
        if not (kind.startswith(("audio/", "video/")) or kind == "application/octet-stream"):
            raise ValueError("The link does not give an audio file. Make sure it is public and direct.")
        ext = mimetypes.guess_extension(kind)
        if not ext or ext == ".bin":
            ext = ".mp3"
        path, size = folder / (uuid.uuid4().hex + ext), 0
        with open(path, "wb") as f:
            while chunk := r.read(1 << 20):
                size += len(chunk)
                if size > LIMIT:
                    f.close(); path.unlink()
                    raise ValueError("File is larger than 200 MB")
                f.write(chunk)
    return path

_direct = download

def download(url, folder):
    if urlparse(url).hostname not in {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}:
        return _direct(url, folder)
    check(url)
    from yt_dlp import YoutubeDL
    name = uuid.uuid4().hex
    options = {"format": "best[height<=480][vcodec!=none][acodec!=none]/bestaudio",
               "outtmpl": str(folder / (name + ".%(ext)s")), "noplaylist": True}
    with YoutubeDL(options) as y:
        y.download([url])
    files = [f for f in folder.glob(name + ".*") if f.suffix != ".part"]
    if not files:
        raise ValueError("YouTube download failed")
    return files[0]
